"""Build a small synthetic registry from successful manual incident resolutions."""

import argparse
import json
from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from src.intelligence import MAPPING, read_csv

from .policy import ROOT, digest, load
from .runtime import classify, enterprise, verify
from .tools import apply_initial

ARTIFACT = ROOT / "docs/evidence/initial.json"


def build(data: bytes) -> dict:
    policy = load()
    groups = defaultdict(list)
    rows = read_csv(data)
    for row in rows:
        if row.mode != "manual" or row.reopened == "yes" or row.failed == "yes":
            continue
        key = (row.service.lower(), classify(row.summary), row.resolution)
        intent = MAPPING.get(key)
        if intent in ("unlock", "recover"):
            groups[intent].append(row)
    workflows = {}
    for intent, cases in sorted(groups.items()):
        if len(cases) < 2:
            continue
        # Select a permitted operation by testing its effect against the intent oracle.
        for tool in policy.agents.get(intent, []):
            if tool not in ("unlock", "recover") or tool not in policy.roles["support"]:
                continue
            passed = 0
            for case in cases:
                before = enterprise()
                before["ops"]["cache"] = max(1, case.minutes)
                before["ops"]["logs"].append(case.id)
                after = deepcopy(before)
                apply_initial(tool, after)
                passed += int(verify(intent, before, after))
            if passed == len(cases):
                workflows[intent] = dict(
                    steps=[tool],
                    passed=passed,
                    resolution=cases[0].resolution,
                    approval=tool in policy.approval,
                )
                break
    return dict(
        source=sha256(data).hexdigest(),
        tickets=len(rows),
        version=policy.version,
        workflows=workflows,
    )


def approved(policy, path=ARTIFACT):
    try:
        artifact = json.loads(path.read_text())
        if (
            digest(artifact) != policy.initial_digest
            or artifact["version"] != policy.version
        ):
            return {}
        return {
            key: dict(
                id=key,
                steps=item["steps"],
                version=policy.version,
                origin="historical replay",
                evidence=item["passed"],
            )
            for key, item in artifact["workflows"].items()
            if key in ("unlock", "recover")
            and item["steps"] == [key]
            and item["passed"] >= 2
            and item["approval"] == (key in policy.approval)
        }
    except (OSError, ValueError, TypeError, KeyError):
        return {}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("history", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    candidate = build(args.history.read_bytes())
    with args.candidate.open("x") as output:
        json.dump(candidate, output, indent=2)
    print("Review candidate before pinning", digest(candidate))
