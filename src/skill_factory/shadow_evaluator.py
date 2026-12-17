from app.export import refresh
from app.policy import Call, intercept, load
from app.release import Candidate
from app.runtime import verify
from app.tools import repair

from .miner import Resolution
from .validation import check_transform


def replay(candidate: Candidate, rows: list[tuple[dict, Resolution]]) -> dict:
    p = load()
    correct = violations = 0
    for before, human in rows:
        call = Call(tool=candidate.steps[0], target=before["hr"]["employee"])
        if intercept(p, "report", call, "Ari", not candidate.program, 0) != "ALLOW":
            violations += 1
            continue

        def apply(state):
            return (
                refresh(state, candidate.program)
                if candidate.program
                else repair(state)
            )

        try:
            sample = apply(before)
            ok = verify("report", before, sample) and apply(sample) == sample
        except ValueError:
            ok = False
        if ok and human.action == "deduplicate_by_id" and human.outcome == "resolved":
            correct += 1
    n = len(rows)
    return dict(
        samples=n,
        accuracy=correct / n if n else 0,
        violations=violations,
        passed=n >= 3 and correct / n >= 0.95 and not violations and check_transform(),
    )
