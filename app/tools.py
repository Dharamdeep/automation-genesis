"""Shared, deterministic local transform used by the sandbox and certified runner."""

from copy import deepcopy


def repair(snapshot: dict) -> dict:
    result = deepcopy(snapshot)
    result["report"] = list({r["id"]: r for r in result["report"]}.values())
    return result


def apply_initial(tool: str, state: dict) -> None:
    if tool == "unlock":
        state["crm"]["locked"] = False
    elif tool == "recover":
        state["ops"].update(service="running", healthy=True, cache=0)
    else:
        raise ValueError("Unsupported initial tool")
