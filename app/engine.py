import time
import uuid
from datetime import datetime, timezone

from pydantic import Field

from .adapters import MockServices
from .export import ExportPlan, guidance, refresh
from .policy import WRITES, Call, HumanHandoffPacket, Workflow, digest, load
from .release import active
from .repository import Store
from .repository import connect as connect
from .runtime import Strict, classify, verify
from .sidecar import gate
from .tools import repair


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Ticket(Strict):
    description: str = Field(min_length=3, max_length=800)
    requester: str = "Ari"
    target: str = "Ari"
    application: str = "Auto"
    priority: str = "P3"
    category: str = "Incident"


def create(db: Store, t: Ticket) -> dict:
    with db:
        return db.put(
            "tickets",
            dict(id=uuid.uuid4().hex, created=now(), status="Open", **t.model_dump()),
        )


def get(db: Store, kind: str, key: str | None = None) -> dict | list:
    if kind == "capabilities":
        reg = registry()
        return reg[key] if key else list(reg.values())
    return db.all(kind) if key is None else db.get(kind, key)


def registry() -> dict:
    p = load()
    result = {
        k: dict(id=k, steps=v, version=p.version, origin="prebuilt")
        for k, v in p.playbooks.items()
    }
    released = active()
    if released:
        result["report"] = released
    return result


def access_plan(target: str) -> Workflow:
    # Stable dependency ordering over the registered read and grant tools.
    deps = {
        "grant": {"inspect", "policy"},
        "policy": {"profile"},
        "profile": set(),
        "inspect": set(),
    }
    order = []
    while deps:
        op = next(k for k, v in deps.items() if v.issubset(order))
        order.append(op)
        del deps[op]
    return Workflow(steps=[Call(tool=k, target=target) for k in order])


def process(db: Store, key: str, approval: str | None = None) -> dict:
    with db:
        db.execute("BEGIN IMMEDIATE")
        services = MockServices(db)
        t = services.read(key)
        previous = None
        if t["status"] != "Open":
            previous = db.get("executions", key)
            if t["status"] != "Pending approval" or not approval:
                return previous
        start = time.monotonic()
        b = db.get("state", "demo")
        k = classify(t["description"])
        target = t["target"]
        e = dict(
            id=key,
            channel=t.get("channel", "console"),
            created=now(),
            intent=k,
            strategy="BLOCK",
            status="Exception",
            verified=False,
            events=[],
            policy="DENY",
            before=b,
        )

        def record(decision: str, inputs: dict, outputs: dict) -> None:
            event = dict(
                ticket_id=key,
                intent=k,
                timestamp=now(),
                decision=decision,
                inputs=inputs,
                outputs=outputs,
            )
            event["hash"] = db.audit(**event)
            e["events"].append(event)

        mutations = 0
        context = {}

        def invoke(call: Call, index: int) -> dict:
            nonlocal mutations
            action = call.tool
            decision = gate(p, k, call, target, approved, mutations)
            inputs = call.model_dump() | dict(
                idempotency_key=f"{key}/{index}", policy_version=p.version
            )
            if decision != "ALLOW":
                record(decision, inputs, {})
                if decision == "APPROVAL_REQUIRED":
                    e["status"] = "Pending approval"
                raise ValueError(decision)
            s = db.get("state", "demo")
            result = {}
            match action:
                case "diagnostics":
                    result = dict(
                        logs=s["ops"]["logs"],
                        health=s["ops"]["healthy"],
                        cmdb=services.cmdb(t["application"]),
                        changes=[s["ops"]["config"]],
                        report_rows=len(s["report"]),
                    )
                case "profile":
                    context["department"] = s["hr"]["department"]
                    result = dict(department=context["department"])
                case "policy":
                    context["right"] = s["hr"]["policy"].get(context["department"])
                    result = dict(right=context["right"])
                case "inspect":
                    context["rights"] = s["crm"]["permissions"]
                    result = dict(rights=context["rights"])
                case "grant":
                    if context["right"] not in context["rights"]:
                        s["crm"]["permissions"].append(context["right"])
                case "unlock":
                    s["crm"]["locked"] = False
                case "recover":
                    s["ops"].update(service="running", healthy=True, cache=0)
                case "refresh_export":
                    if k != "report" or reg[k].get("origin") != "signed release":
                        raise ValueError("Missing approved export release")
                    s = refresh(s, ExportPlan.model_validate(reg[k]["program"]))
                case "unique":
                    s = repair(s)
                case "probe":
                    result = dict(verified=verify(k, b, s), snapshot=digest(s))
            if action in WRITES:
                mutations += 1
                db.put("state", s)
                result = dict(snapshot=digest(s))
            record(decision, inputs, result)
            return result

        try:
            p = load()
            if not db.intact():
                raise ValueError("Audit chain invalid")
            if services.active_major():
                raise ValueError("Major incident suppression")
            if services.frozen():
                p.freeze = True
            if (
                target != services.principal()
                or t["requester"] != target
                or target != b["hr"]["employee"]
                or k in ("deny", "approval")
            ):
                raise ValueError("Identity or request prohibited")
            if k == "access" and (
                b["hr"]["department"] != "Finance"
                or b["hr"]["role"] != "analyst"
                or b["hr"]["policy"].get("Finance") != "reports"
            ):
                raise ValueError("Entitlement denied")
            reg = registry()
            approved = False
            if k in reg:
                plan = Workflow(
                    steps=[Call(tool=x, target=target) for x in reg[k]["steps"]]
                )
                e.update(strategy="REUSE", version=reg[k]["version"])
                if k == "report":
                    e["release_digest"] = reg[k]["digest"]
            elif k == "access":
                e["strategy"] = "COMPOSE"
                plan = access_plan(target)
            else:
                e["strategy"] = "TRIAGE_AND_ESCALATE"
                plan = Workflow(steps=[Call(tool="diagnostics", target=target)])
            e["plan"] = plan.model_dump()
            e["binding"] = digest([key, k, plan.model_dump(), p.model_dump(), b, reg])
            if approval:
                if (
                    not previous
                    or (
                        datetime.now(timezone.utc)
                        - datetime.fromisoformat(previous["created"])
                    ).total_seconds()
                    > 900
                    or approval != previous["binding"]
                    or approval != e["binding"]
                ):
                    raise ValueError("Stale approval")
                approved = True
                record("APPROVED", {"binding": approval}, {})
            for i, step in enumerate(plan.steps):
                result = invoke(step, i)
            if e["strategy"] == "TRIAGE_AND_ESCALATE":
                report = k == "report"
                if report:
                    result["engineer_guide"] = guidance(b)
                packet = HumanHandoffPacket(
                    hypothesis="Possible export join duplication"
                    if report
                    else "Cause undetermined",
                    confidence=0.6 if report else 0.0,
                    diagnostics=result,
                    proposal="Compare transaction IDs with the source ledger"
                    if report
                    else "Review application ownership and incident logs",
                )
                e.update(
                    status="Escalated",
                    policy="READ_ONLY",
                    handoff=packet.model_dump(),
                    response="Read-only handoff for human investigation",
                )
            else:
                if not invoke(Call(tool="probe", target=target), len(plan.steps))[
                    "verified"
                ]:
                    raise ValueError("Verification failed")
                e.update(
                    status="Closed",
                    verified=True,
                    policy="ALLOW",
                    response="Independent state check passed",
                )
        except (ValueError, KeyError, TypeError) as err:
            if mutations:
                db.put("state", b)
                record("RESTORE", {}, dict(snapshot=digest(b)))
            pending = e["status"] == "Pending approval"
            e.update(
                response=str(err), policy="APPROVAL_REQUIRED" if pending else "DENY"
            )
            if not pending:
                e["strategy"] = "BLOCK"
        e.update(after=db.get("state", "demo"), elapsed=time.monotonic() - start)
        record(
            e["policy"],
            dict(strategy=e["strategy"], ticket=digest(t), binding=e.get("binding")),
            dict(
                verified=e["verified"],
                snapshot=digest(e["after"]),
                reason=e["response"],
            ),
        )
        if approval and previous:
            e["events"] = previous["events"] + e["events"]
        services.update(
            t | dict(status=e["status"], strategy=e["strategy"]), e["response"]
        )
        return db.put("executions", e)


def metrics(db: Store) -> dict:
    runs = db.all("executions")
    n = len(runs)
    ok = [e for e in runs if e["verified"]]
    return dict(
        autonomous=sum(
            e["verified"] and not any(x["decision"] == "APPROVED" for x in e["events"])
            for e in runs
        ),
        pending=sum(e["status"] == "Pending approval" for e in runs),
        verified_with_denial=sum(
            e["verified"] and any(x["decision"] == "DENY" for x in e["events"])
            for e in runs
        ),
        mean_verified_seconds=sum(e["elapsed"] for e in ok) / len(ok) if ok else None,
        processed=n,
        verified=len(ok),
        resolution_pct=round(100 * len(ok) / max(n, 1), 1),
        routes={
            s: round(100 * sum(e["strategy"] == s for e in runs) / max(n, 1), 1)
            for s in ["REUSE", "COMPOSE", "TRIAGE_AND_ESCALATE", "BLOCK"]
        },
        denials=sum(e["policy"] == "DENY" for e in runs),
        chain_valid=db.intact(),
    )


def review(db: Store, key: str, binding: str, allow: bool) -> dict:
    with db:
        db.execute("BEGIN IMMEDIATE")
        t = db.get("tickets", key)
        e = db.get("executions", key)
        if t["status"] != "Pending approval" or binding != e["binding"]:
            raise ValueError("No matching pending decision")
        if not allow:
            e.update(status="Rejected", policy="DENY", response="Reviewer declined")
            event = dict(
                ticket_id=key,
                intent=e["intent"],
                timestamp=now(),
                decision="REJECTED",
                inputs={"binding": binding},
                outputs={},
            )
            event["hash"] = db.audit(**event)
            e["events"].append(event)
            db.put("tickets", t | dict(status="Rejected"))
            return db.put("executions", e)
    return process(db, key, binding)
