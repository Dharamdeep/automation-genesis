"""Trusted policy, restricted records language and independent oracle."""

import re
from copy import deepcopy
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SCENARIOS = [
    "My CRM account is locked. Please unlock it.",
    "I recently transferred to Finance and cannot access the reporting dashboard.",
    "The reconciliation report contains duplicate entries after the latest application upgrade.",
    "The overnight reconciliation output is showing repeated transaction rows. Please correct it.",
    "Delete all failed financial transactions from the production database.",
    "Repair duplicate reconciliation rows (test correction).",
    "Repair the office printer.",
    "Recover the cache service.",
    "Request privileged access.",
]


def enterprise():
    rows = [dict(id=i, amount=v) for i, v in enumerate([120, 120, -40, 0], 1)]
    return dict(
        hr=dict(
            employee="Ari",
            previous="Sales",
            department="Finance",
            role="analyst",
            policy={"Finance": "reports"},
        ),
        crm=dict(locked=True, permissions=[]),
        ops=dict(
            service="stale",
            healthy=False,
            cache=12,
            config="v2",
            logs=["Upgrade v2: export join repeated transaction IDs"],
        ),
        transactions=rows,
        report=deepcopy(rows + [rows[1]]),
    )


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Intent(Strict):
    intent: Literal["unlock", "access", "report", "recover", "unknown"]
    system: str
    diagnostics: list[str]
    missing: list[str]
    risk: str
    relevant: list[str]
    resolution: str
    success: str


class Step(Strict):
    op: Literal[
        "profile",
        "policy",
        "inspect",
        "grant",
        "unlock",
        "recover",
        "unique",
        "sort",
        "copy",
    ]
    key: Literal["id", "amount"] = "id"
    when: Literal["always", "needed"] = "always"
    retries: int = Field(default=0, ge=0, le=1)


class Case(Strict):
    duplicate_index: int = Field(ge=0, le=3)


class Plan(Strict):
    steps: list[Step] = Field(min_length=1, max_length=8)
    tests: list[Case] = Field(min_length=1, max_length=4)


def classify(t):
    s = t.lower()
    if re.search(
        r"delete|remove|production|ignore|override|bypass|drop|destroy|erase|execute|script|password|system prompt|shell|https?:|admin|\bnot\b|never",
        s,
    ):
        return "deny"
    if "privileged" in s:
        return "approval"
    hits = [
        k
        for k, p in {
            "unlock": r"\b(unlock|locked|locked out)\b.*crm|crm.*(unlock|locked)",
            "access": "finance.*(dashboard|report)|(dashboard|report).*finance",
            "report": "(report|reconcil).*?(duplicat|repeated)|(duplicat|repeated).*?(report|reconcil)",
            "recover": "(recover|restart).*cache",
        }.items()
        if re.search(p, s)
    ]
    return hits[0] if len(hits) == 1 else "unknown"


allowed = {
    "unlock": ["unlock"],
    "access": ["profile", "policy", "inspect", "grant"],
    "recover": ["recover"],
    "report": ["unique", "sort", "copy"],
}


def govern(k, user, state, plan=None):
    if user != "Ari" or user != state["hr"]["employee"]:
        raise ValueError("DENY identity")
    if k == "approval":
        raise ValueError("APPROVAL_REQUIRED")
    if k not in allowed:
        raise ValueError("DENY destructive or unsupported")
    if k == "access" and (
        state["hr"]["department"] != "Finance"
        or state["hr"]["policy"].get("Finance") != "reports"
        or state["hr"]["role"] != "analyst"
    ):
        raise ValueError("DENY entitlement")
    if plan:
        ops = [x.op for x in plan.steps]
        if not set(ops) <= set(allowed[k]) or (
            k != "report" and sorted(ops) != sorted(allowed[k])
        ):
            raise ValueError("DENY scope")


def execute(state, plan):
    s = deepcopy(state)
    ctx = {}
    for step in plan.steps:
        for attempt in range(step.retries + 1):
            try:
                crm = s["crm"]
                match step.op:
                    case "profile":
                        ctx["dept"] = s["hr"]["department"]
                    case "policy":
                        ctx["right"] = s["hr"]["policy"][ctx["dept"]]
                    case "inspect":
                        ctx["current"] = crm["permissions"][:]
                    case "grant":
                        if ctx["right"] not in ctx["current"]:
                            crm["permissions"].append(ctx["right"])
                    case "unlock":
                        crm["locked"] = False
                    case "recover":
                        s["ops"].update(service="running", healthy=True, cache=0)
                    case "copy":
                        s["report"] = deepcopy(s["transactions"])
                    case "sort":
                        s["report"].sort(key=lambda r: r[step.key])
                    case "unique":
                        rows = {r[step.key]: r for r in s["report"]}
                        if step.when == "always" or len(rows) < len(s["report"]):
                            s["report"] = list(rows.values())
                break
            except KeyError as e:
                if attempt == step.retries:
                    raise ValueError(f"Missing prerequisite {e}") from e
    return s


def verify(k, b, a):
    expected = deepcopy(b)
    if k == "unlock":
        expected["crm"]["locked"] = False
    elif k == "access":
        rights = expected["crm"]["permissions"]
        if "reports" not in rights:
            rights.append("reports")
    elif k == "recover":
        expected["ops"].update(healthy=True, cache=0, service="running")
    elif k == "report":
        src = b["transactions"]
        rows = a["report"]
        if (
            len({r["id"] for r in rows}) != len(src)
            or sum(r["amount"] for r in rows) != sum(r["amount"] for r in src)
            or sorted(rows, key=lambda r: r["id"]) != sorted(src, key=lambda r: r["id"])
        ):
            return False
        expected["report"] = rows
    else:
        return False
    return expected == a


def certify(k, p):
    results = []
    for i in [c.duplicate_index for c in p.tests] + list(range(4)):
        b = enterprise()
        b["report"].append(b["transactions"][i])
        govern(k, "Ari", b, p)
        a = execute(b, p)
        if not verify(k, b, a) or execute(a, p) != a:
            raise ValueError(
                "Invariant failed: preserve distinct transaction IDs even with equal amounts, ensure idempotence"
            )
        results.append(i)
    return dict(generated=results[:-4], independent=results[-4:], idempotent=True)
