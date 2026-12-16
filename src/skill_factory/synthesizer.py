import os
from typing import Literal

import httpx

from app.policy import digest, load
from app.release import Candidate
from app.runtime import Strict


class Proposal(Strict):
    action: Literal["unique", "defer"]


def synthesize(version: str) -> Candidate:
    provider = os.getenv("FACTORY_PROVIDER", "template")
    if provider != "template":
        prompt = "Offline synthetic export with repeated transaction IDs. Choose unique by ID if appropriate or defer. Respond as JSON with action unique or defer."
        model = os.getenv("FACTORY_MODEL", "qwen2.5:0.5b")
        with httpx.Client(timeout=120, trust_env=False) as client:
            if provider == "ollama":
                r = client.post(
                    "http://127.0.0.1:11434/api/generate",
                    json=dict(
                        model=model,
                        prompt=prompt,
                        format=Proposal.model_json_schema(),
                        stream=False,
                    ),
                )
                r.raise_for_status()
                raw = r.json()["response"]
            elif provider == "openai-compatible":
                url = os.environ["FACTORY_ENDPOINT"]
                if not url.startswith("https://"):
                    raise ValueError("HTTPS required")
                r = client.post(
                    url,
                    headers={"Authorization": "Bearer " + os.environ["FACTORY_TOKEN"]},
                    json=dict(
                        model=model, messages=[dict(role="user", content=prompt)]
                    ),
                )
                r.raise_for_status()
                raw = r.json()["choices"][0]["message"]["content"]
            else:
                raise ValueError("Unknown provider")
            if Proposal.model_validate_json(raw).action != "unique":
                raise ValueError("Deferred for review")
    return Candidate(
        version=version,
        owner="reporting",
        steps=["unique"],
        tests=["equal_amounts", "idempotence", "rollback"],
        policy_hash=digest(load().model_dump()),
    )
