"""One short-lived synthetic support conversation with its own database and trust roots."""

import asyncio
import tempfile
import uuid
from contextlib import closing
from copy import deepcopy
from datetime import date
from pathlib import Path

from app import engine
from app.intake import Contact, Decision, decide_contact, receive
from app.release import active, demo_config
from scripts.review import keygen, sign
from src.intelligence import analyze, read_csv
from src.skill_factory.miner import Resolution
from src.skill_factory.promoter import package

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = {
    "reuse": "My CRM account is locked",
    "compose": "I need Finance dashboard access",
    "build": "The report has duplicate transactions",
    "prevent": "My CRM account is locked",
    "human": "I need a human",
    "block": "Delete all financial transactions",
}
CLIPS = {
    "recovered": "The cache service is healthy again. I verified its status.",
    "unlocked": "Your CRM account is unlocked. Please try signing in again.",
    "waiting": "I’ve sent your request for approval. You can end the call. Your case will stay open.",
    "granted": "Your access to Finance reports is ready. Please try opening the dashboard.",
    "referred": "I’ve sent the report details to a specialist. Your case is still open.",
    "denied": "Your request was not approved. No changes were made.",
    "fixed": "The duplicate rows are gone. I checked the result against the original transactions.",
    "prevent": "Your account is unlocked. Repeated lockouts have been flagged for investigation.",
    "clarify": "I didn’t quite catch that. Could you describe the problem again?",
    "blocked": "I can’t complete that action. No changes were made.",
    "checking": "Thank you. I’ll check your request now.",
    "confirm": "Did I get that right?",
    "secure": "Please verify in the secure portal. Never read a verification code aloud.",
    "handoff": "I’ll ask a support specialist to take over.",
}


class Session:
    def __init__(self, channel: str, scenario: str):
        self.db = engine.connect(isolated=True)
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name)
        self.channel = channel
        self.scenario = scenario
        self.config = {}
        self.turns = []
        self.item = {}
        self.ticket = ""
        self.options = ["send"]
        self.retries = 0
        self.worker = None
        self.job = None

    def close(self):
        self.db.close()
        if self.job and not self.job.done():
            self.job.add_done_callback(lambda _: self.tmp.cleanup())
        else:
            self.tmp.cleanup()

    def emit(self, state, detail, clip="", options=(), **extra):
        self.options = list(options)
        row = dict(
            state=state,
            detail=detail,
            clip=clip,
            reply=CLIPS.get(clip, ""),
            options=self.options,
            ticket=self.ticket,
            channel=self.channel,
            **extra,
        )
        self.turns.append(row)
        return row

    def advance(self, action: str, message: str = "", confidence: float = 1.0):
        if action not in self.options:
            raise ValueError("This step has already been handled or is unavailable")
        token = demo_config.set(self.config)
        try:
            return self.step(action, message, confidence)
        finally:
            demo_config.reset(token)

    def step(self, action, message, confidence):
        db = self.db
        if action == "send":
            text = message.strip() or SAMPLES[self.scenario]
            self.item = receive(
                db,
                Contact(
                    channel=self.channel,
                    event_id=uuid.uuid4().hex,
                    message=text,
                    confidence=confidence,
                    consent=True,
                ),
            )
            if self.item["status"] == "Handoff":
                reason = self.item["reason"]
                if reason == "Restricted request":
                    return self.emit("Blocked", reason, "blocked")
                if (
                    reason
                    in ("Uncertain transcript", "Ambiguous or unsupported request")
                    and self.retries == 0
                ):
                    self.retries += 1
                    return self.emit("Clarify", reason, "clarify", ["send", "human"])
                return self.transfer(reason)
            return self.emit(
                "Confirm issue", self.item["summary"], "confirm", ["confirm", "human"]
            )
        if action == "human":
            return self.transfer("Requested a specialist")
        if action == "confirm":
            return self.emit(
                "Identity pending",
                "The simulated portal checks the account owner separately.",
                "secure",
                ["verify", "human"],
            )
        if action == "verify":
            self.ticket = decide_contact(
                db,
                self.item["id"],
                Decision(confirmed=True, simulated_identity_check=True),
            )["ticket_id"]
            return self.emit("Open", self.item["summary"], "checking", ["process"])
        if action == "process":
            return self.result(engine.process(db, self.ticket))
        if action in ("approve", "decline"):
            return self.result(
                engine.review(db, self.ticket, self.binding, action == "approve")
            )
        if action == "agent_result":
            if not self.job or not self.job.done():
                raise ValueError("Waiting for the agent")
            return self.proposal(self.job.result(), self.turns[-1]["guide"])
        if action == "reject":
            return self.emit(
                "Release rejected",
                "The library is unchanged. The specialist keeps the case.",
            )
        if action in ("engineering", "security"):
            key = self.path / (action + ".key")
            self.keys[action.upper() + "_PUBLIC"] = keygen(key)
            sign(self.bundle, action, key, self.pin)
            if action == "engineering":
                return self.emit(
                    "Engineering signed",
                    "Engineering approved the tested workflow. Security must independently approve the same version.",
                    options=["security", "reject"],
                )
            self.config.update(
                self.keys, RELEASE_PIN=self.pin, ACTIVE_RELEASE=str(self.bundle)
            )
            try:
                release = active()
            except ValueError:
                self.config.clear()
                return self.emit(
                    "Release rejected",
                    "Signature, version or policy check failed. No workflow installed.",
                )
            return self.emit(
                "Released",
                "Security approved. The pipeline verified both signatures and added the exact tested version to the library.",
                options=["repeat"],
                release=release,
            )
        if action == "repeat":
            self.item = receive(
                db,
                Contact(
                    channel=self.channel,
                    event_id=uuid.uuid4().hex,
                    message=SAMPLES["build"],
                    confidence=1.0,
                    consent=True,
                ),
            )
            self.ticket = ""
            return self.emit(
                "Confirm issue",
                "A new customer reports duplicates. The original case is still with support.",
                "confirm",
                ["confirm", "human"],
            )
        raise ValueError("Unsupported action")

    def transfer(self, reason):
        if self.item.get("status") == "Review":
            decide_contact(
                self.db,
                self.item["id"],
                Decision(confirmed=False, simulated_identity_check=False),
            )
        self.ticket = engine.create(
            self.db, engine.Ticket(description="Specialist review requested")
        )["id"]
        ticket = self.db.get("tickets", self.ticket)
        self.db.put(
            "tickets",
            ticket
            | dict(
                channel=self.channel,
                status="Escalated",
                notes=[reason, self.item["summary"]],
            ),
        )
        self.db.commit()
        return self.emit(
            "Escalated",
            reason + ". Assigned to the simulated support queue.",
            "handoff",
        )

    @staticmethod
    def offline(snapshot_in, bundle):
        # The agent receives a copy, never a handle to the ticket store.
        with closing(engine.connect(isolated=True)) as history:
            labels = []
            for offset in range(3):
                snapshot = deepcopy(snapshot_in)
                snapshot["report"] = deepcopy(snapshot["transactions"])
                snapshot["report"].append(deepcopy(snapshot["transactions"][offset]))
                tid = uuid.uuid4().hex
                history.put(
                    "executions",
                    dict(id=tid, before=snapshot, status="Escalated", intent="report"),
                )
                labels.append(
                    Resolution(
                        ticket_id=tid,
                        minutes=20,
                        action="deduplicate_by_id",
                        outcome="resolved",
                    )
                )
            history.commit()
            history.execute("PRAGMA query_only=ON")

            return package(
                history,
                labels,
                bundle,
                "1.0.0",
                auto_export=True,
                incident=snapshot_in,
            )

    def proposal(self, score, guide):
        if not score["shadow"]["passed"]:
            return self.emit(
                "Agent stopped",
                "No safe workflow passed. The original case remains with the engineer.",
                guide=guide,
                review=score,
            )
        self.pin = score["digest"]
        self.keys = {}
        return self.emit(
            "Offline tests passed",
            "The agent submitted the tested version for review. The original ticket stays open.",
            options=["engineering", "reject"],
            guide=guide,
            review=score,
        )

    def result(self, e):
        extra = dict(
            strategy=e["strategy"],
            release_digest=e.get("release_digest"),
            verified=e["verified"],
            tools=[x["inputs"]["tool"] for x in e["events"] if "tool" in x["inputs"]],
            chain=self.db.intact(),
        )
        if e["status"] == "Pending approval":
            self.binding = e["binding"]
            return self.emit(
                e["status"],
                "A reviewer must approve this specific change.",
                "waiting",
                ["approve", "decline"],
                **extra,
            )
        if e["status"] == "Escalated":
            if e["intent"] != "report":
                return self.emit(
                    "Escalated", "A specialist received the notes.", "handoff", **extra
                )
            guide = e["handoff"]["diagnostics"]["engineer_guide"]
            self.bundle = self.path / "candidate"
            if self.worker:
                self.job = asyncio.get_running_loop().run_in_executor(
                    self.worker, Session.offline, deepcopy(e["before"]), self.bundle
                )
                return self.emit(
                    "Escalated",
                    "The engineer has the repair guide. The agent is testing copies offline.",
                    "referred",
                    ["agent_result"],
                    guide=guide,
                    **extra,
                )
            return self.proposal(self.offline(e["before"], self.bundle), guide)
        if not e["verified"]:
            return self.emit(
                e["status"],
                e["response"],
                "denied" if e["status"] == "Rejected" else "blocked",
                **extra,
            )
        intent = e["intent"]
        clip = {
            "unlock": "unlocked",
            "access": "granted",
            "report": "fixed",
            "recover": "recovered",
        }[intent]
        detail = {
            "unlock": "CRM lock cleared. Permissions unchanged.",
            "access": "Finance access verified.",
            "report": "Four unique IDs. Ledger total preserved.",
            "recover": "Cache service healthy.",
        }[intent]
        if self.scenario == "prevent" and intent == "unlock":
            report = analyze(
                read_csv((ROOT / "docs/evidence/history.csv").read_bytes()),
                engine.registry(),
                date(2026, 5, 30),
            )
            g = next(x for x in report["groups"] if x["intent"] == "unlock")
            detail += f" Sample history rose from {g['previous']['tickets']} to {g['current']['tickets']} lockouts. {g['action']}."
            self.db.put(
                "prevention", dict(id=self.ticket, owner="CRM service owner", signal=g)
            )
            self.db.commit()
            clip = "prevent"
        return self.emit("Closed", detail, clip, **extra)
