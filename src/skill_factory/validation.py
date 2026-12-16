"""Exercise the same transform and independent verifier on disposable fixtures."""

from copy import deepcopy

from app.runtime import enterprise, verify
from app.tools import repair


def check_transform() -> bool:
    original = enterprise()
    working = deepcopy(original)
    repaired = repair(working)
    if working != original or not verify("report", original, repaired):
        return False
    if repair(repaired) != repaired:
        return False
    # A conflicting row with the same ID must fail reconciliation.
    invalid = deepcopy(original)
    invalid["report"][-1]["amount"] += 1
    return not verify("report", invalid, repair(invalid))
