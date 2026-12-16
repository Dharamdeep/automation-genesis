"""Shared, deterministic local transform used by the sandbox and certified runner."""

from copy import deepcopy


def repair(snapshot: dict) -> dict:
    result = deepcopy(snapshot)
    result["report"] = list({r["id"]: r for r in result["report"]}.values())
    return result
