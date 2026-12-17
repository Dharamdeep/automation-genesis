"""Synthetic omnichannel intake. Transcripts and sender addresses are never persisted."""

import re
import uuid
from typing import Literal

from pydantic import Field

from .policy import digest
from .repository import Store
from .runtime import SCENARIOS, Strict, classify

Channel = Literal["call", "web", "chat", "email"]


class Contact(Strict):
    channel: Channel
    event_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,80}$")
    message: str = Field(min_length=1, max_length=800)
    confidence: float | None = Field(default=None, ge=0, le=1)
    consent: bool = False


# Classification may suggest a route. Only a whole approved phrase can become a draft.
EXAMPLES = {
    0: [
        "I am locked out of CRM",
        "My CRM account is locked",
        "I can't log into CRM",
        "Unlock my CRM account",
    ],
    1: ["I need Finance dashboard access"],
    2: ["My report has duplicate rows", "The report has duplicate transactions"],
    7: ["Recover the cache service"],
}


def normalize(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def identify(contact: Contact) -> tuple[str, int | None]:
    if contact.channel == "call" and not contact.consent:
        return "Human requested or voice consent missing", None
    if re.search(
        r"\b(agent|human|representative|operator|person)\b", contact.message, re.I
    ):
        return "Human requested", None
    if contact.channel == "call" and (
        contact.confidence is None or contact.confidence < 0.90
    ):
        return "Uncertain transcript", None
    if classify(contact.message) in ("deny", "approval"):
        return "Restricted request", None
    for index, phrases in EXAMPLES.items():
        if normalize(contact.message) in [
            normalize(x) for x in [*phrases, SCENARIOS[index]]
        ]:
            return "Confirm request and verify identity", index
    return "Ambiguous or unsupported request", None


def receive(db: Store, contact: Contact) -> dict:
    key = digest([contact.channel, contact.event_id])
    reason, index = identify(contact)
    with db:
        db.execute("BEGIN IMMEDIATE")
        try:
            old = db.get("contacts", key)
        except KeyError:
            old = None
        if old:
            if old["original_route"] != reason or old["scenario"] != index:
                raise ValueError("Event already used for another route")
            return old
        return db.put(
            "contacts",
            dict(
                id=key,
                channel=contact.channel,
                scenario=index,
                summary=SCENARIOS[index]
                if index is not None
                else "Human review required",
                status="Review" if index is not None else "Handoff",
                reason=reason,
                original_route=reason,
            ),
        )


class Decision(Strict):
    confirmed: bool
    simulated_identity_check: bool


def decide_contact(db: Store, key: str, decision: Decision) -> dict:
    from .engine import Ticket, now

    with db:
        db.execute("BEGIN IMMEDIATE")
        item = db.get("contacts", key)
        if item["status"] != "Review":
            return item
        if not decision.confirmed or not decision.simulated_identity_check:
            return db.put(
                "contacts",
                item
                | dict(
                    status="Handoff",
                    reason="Confirmation or simulated verification failed",
                ),
            )
        ticket = Ticket(description=item["summary"])
        tid = uuid.uuid4().hex
        db.put(
            "tickets",
            dict(
                id=tid,
                created=now(),
                status="Open",
                channel=item["channel"],
                **ticket.model_dump(),
            ),
        )
        return db.put(
            "contacts",
            item | dict(status="Submitted", ticket_id=tid, reason="Ready for Loop 1"),
        )
