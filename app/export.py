"""Constrained workflow language for derived reports. No code execution."""

from collections import Counter
from copy import deepcopy
from typing import Literal

from .runtime import Strict, verify


class ExportPlan(Strict):
    key: Literal["amount", "id"]
    collision: Literal["keep_last", "require_equal"]
    source: Literal["transactions"] = "transactions"
    target: Literal["report"] = "report"


def transform(snapshot: dict, plan: ExportPlan) -> dict:
    rows = {}
    for row in snapshot[plan.target]:
        key = row[plan.key]
        if key in rows and rows[key] != row and plan.collision == "require_equal":
            raise ValueError("Conflicting values for the same key")
        rows[key] = row
    output = deepcopy(snapshot)
    output[plan.target] = deepcopy(list(rows.values()))
    return output


def refresh(snapshot: dict, plan: ExportPlan) -> dict:
    if plan.key != "id" or plan.collision != "require_equal":
        raise ValueError("Uncertified transform")
    result = transform(snapshot, plan)
    if not verify("report", snapshot, result):
        raise ValueError("Report differs from source. Specialist review required.")
    return result


def guidance(snapshot: dict) -> dict:
    counts = Counter(row["id"] for row in snapshot["report"])
    repeated = [k for k, n in counts.items() if n > 1]
    expected = snapshot["transactions"]
    return dict(
        observations=f"{len(snapshot['report'])} report rows for {len(expected)} ledger entries. Repeated IDs: {repeated}.",
        cause="Check whether the latest export join repeats rows. Confirm against the ledger before making a change.",
        fix="Save the current export. In a copy, keep one row per transaction ID only when copies agree. Stop on conflicting records. Never edit the ledger.",
        verify=f"Compare all IDs and amounts to the ledger. Expect {len(expected)} entries and a total of {sum(x['amount'] for x in expected)}.",
        rollback="Discard a failed copy. If already published, restore the saved export and notify the reporting owner.",
    )
