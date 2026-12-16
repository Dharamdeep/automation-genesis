from typing import Literal

from pydantic import Field

from app.repository import Store
from app.runtime import Strict


class Resolution(Strict):
    ticket_id: str
    minutes: int = Field(gt=0, le=525600)
    action: Literal["deduplicate_by_id", "rebuild", "manual_review"]
    outcome: Literal["resolved", "unresolved"]


def mine(db: Store, labels: list[Resolution]) -> list[dict]:
    # Use allowlisted fields only. Never export ticket text, employee IDs or logs.
    by_id = {x.ticket_id: x for x in labels}
    if len(labels) != len(by_id):
        raise ValueError("Duplicate resolution")
    clusters = {}
    for e in db.all("executions"):
        if e["status"] != "Escalated":
            continue
        label = by_id.get(e["id"])
        key = (e["intent"], label.action if label else "unlabelled")
        item = clusters.setdefault(
            key, dict(intent=key[0], action=key[1], volume=0, total_minutes=0)
        )
        item["volume"] += 1
        if label:
            item["total_minutes"] += label.minutes
    return sorted(clusters.values(), key=lambda x: -x["total_minutes"])
