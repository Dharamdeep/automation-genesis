"""AgentTrust-derived L1 policy decision service. Local policy remains mandatory."""

import os
from typing import Literal

import httpx
from fastapi import FastAPI

from .policy import Call, Policy, digest, intercept, load
from .runtime import Strict


class Request(Strict):
    agent: str
    call: Call
    target: str
    approved: bool
    mutations: int
    policy_hash: str


class Decision(Strict):
    decision: Literal["DENY", "ALLOW", "APPROVAL_REQUIRED"]


app = FastAPI(title="AgentTrust L1 policy adapter")


@app.post("/decision")
def check(request: Request) -> Decision:
    p = load()
    if digest(p.model_dump()) != request.policy_hash:
        return Decision(decision="DENY")
    return Decision(
        decision=intercept(
            p,
            request.agent,
            request.call,
            request.target,
            request.approved,
            request.mutations,
        )
    )


def gate(
    p: Policy, agent: str, call: Call, target: str, approved: bool, mutations: int
) -> str:
    decision = intercept(p, agent, call, target, approved, mutations)
    mode = os.getenv("GATE_MODE", "embedded")
    if mode == "embedded":
        return decision
    if mode != "sidecar":
        return "DENY"
    payload = Request(
        agent=agent,
        call=call,
        target=target,
        approved=approved,
        mutations=mutations,
        policy_hash=digest(p.model_dump()),
    )
    try:
        response = httpx.post(
            "http://127.0.0.1:8011/decision",
            json=payload.model_dump(),
            timeout=2,
            trust_env=False,
        )
        response.raise_for_status()
        return (
            decision
            if Decision.model_validate_json(response.content).decision == decision
            else "DENY"
        )
    except (ValueError, httpx.HTTPError):
        return "DENY"
