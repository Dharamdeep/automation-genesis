"""Runtime trust roots come only from operator configuration."""

import os
from contextvars import ContextVar
from pathlib import Path
from typing import Literal

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from pydantic import Field

from .export import ExportPlan
from .policy import digest, load
from .runtime import Strict


class Candidate(Strict):
    id: Literal["report"] = "report"
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    owner: Literal["reporting"]
    program: ExportPlan | None = None
    steps: list[Literal["unique", "refresh_export"]] = Field(min_length=1, max_length=1)
    blast_radius: Literal[1] = 1
    on_failure: Literal["restore_snapshot"] = "restore_snapshot"
    tests: list[Literal["equal_amounts", "idempotence", "rollback"]]
    policy_hash: str


class Score(Strict):
    samples: int = Field(ge=3)
    accuracy: float = Field(ge=0.95, le=1)
    violations: Literal[0]
    passed: Literal[True]


class Bundle(Strict):
    candidate: Candidate
    shadow: Score
    evidence: str = Field(pattern="^[0-9a-f]{64}$")


ROLES = ("engineering", "security")


def validate(bundle: Bundle) -> str:
    if set(bundle.candidate.tests) != {
        "equal_amounts",
        "idempotence",
        "rollback",
    } or bundle.candidate.policy_hash != digest(load().model_dump()):
        raise ValueError("Missing tests or changed policy")
    c = bundle.candidate
    if c.steps == ["refresh_export"] and c.program != ExportPlan(
        key="id", collision="require_equal"
    ):
        raise ValueError("Automatic release requires an exact-copy guard")
    return digest(bundle.model_dump())


# An isolated demonstration can supply its own ephemeral trust roots.
demo_config: ContextVar[dict | None] = ContextVar("demo_config", default=None)


def active() -> dict | None:
    config = demo_config.get()
    if config is None:
        config = os.environ
    path = config.get("ACTIVE_RELEASE")
    if not path:
        return None
    try:
        directory = Path(path)
        bundle = Bundle.model_validate_json((directory / "bundle.json").read_bytes())
        h = validate(bundle)
        if h != config.get("RELEASE_PIN"):
            raise ValueError("Unpinned release")
        keys = [bytes.fromhex(config[r.upper() + "_PUBLIC"]) for r in ROLES]
        if keys[0] == keys[1]:
            raise ValueError("Two distinct reviewers required")
        for role, key in zip(ROLES, keys, strict=True):
            signature = bytes.fromhex((directory / (role + ".sig")).read_text())
            Ed25519PublicKey.from_public_bytes(key).verify(
                signature, (role + ":" + h).encode()
            )
        return bundle.candidate.model_dump() | {"origin": "signed release", "digest": h}
    except (InvalidSignature, OSError, ValueError, KeyError) as exc:
        raise ValueError("Invalid or incomplete release") from exc
