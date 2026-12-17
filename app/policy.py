"""L1 adaptation of AgentTrust's evaluate_action. See policies/AgentTrust-LICENSE."""

import hashlib
import json
import os
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import Field

from .runtime import Strict

ROOT = Path(__file__).resolve().parents[1]
Tool = Literal[
    "unlock",
    "profile",
    "policy",
    "inspect",
    "grant",
    "recover",
    "unique",
    "refresh_export",
    "diagnostics",
    "probe",
]
WRITES = {"unlock", "grant", "recover", "unique", "refresh_export"}


class Policy(Strict):
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    environment: Literal["synthetic"]
    max_records: int = Field(ge=0, le=1)
    freeze: bool
    maintenance_open: bool
    roles: dict[str, list[Tool]]
    agents: dict[str, list[Tool]]
    approval: list[Tool]
    initial_digest: str = Field(pattern=r"^[0-9a-f]{64}$")


class Call(Strict):
    tool: Tool
    target: str
    field: Literal["id"] = "id"


class Workflow(Strict):
    steps: list[Call] = Field(min_length=1, max_length=4)
    on_failure: Literal["restore_snapshot"] = "restore_snapshot"


class Audit(Strict):
    ticket_id: str
    intent: str
    timestamp: str
    decision: str
    inputs: dict[str, Any]
    outputs: dict[str, Any]
    previous: str


class HumanHandoffPacket(Strict):
    hypothesis: str
    confidence: float = Field(ge=0, le=1)
    diagnostics: dict[str, Any]
    proposal: str
    executed: Literal[False] = False


def load() -> Policy:
    return Policy.model_validate(
        yaml.safe_load((ROOT / "policies/l1.yaml").read_text())
    )


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def evaluate_action(p: Policy, agent_id: str, role: str, action: str) -> str:
    # Adapted from AgentTrust src/policy_engine.py at 951d23e4
    if agent_id not in p.agents:
        return "DENY"
    if action not in p.agents[agent_id] or action not in p.roles.get(role, []):
        return "DENY"
    return "ALLOW"


def intercept(
    p: Policy,
    agent: str,
    call: Call,
    target: str,
    approved: bool,
    mutations: int,
    role: str = "support",
) -> str:
    if call.target != target or os.getenv("ENVIRONMENT", "synthetic") != p.environment:
        return "DENY"
    if evaluate_action(p, agent, role, call.tool) != "ALLOW":
        return "DENY"
    if call.tool in WRITES:
        if p.freeze or not p.maintenance_open or mutations >= p.max_records:
            return "DENY"
        if call.tool in p.approval and not approved:
            return "APPROVAL_REQUIRED"
    return "ALLOW"
