import json
from pathlib import Path

from app.policy import digest
from app.release import Bundle, validate
from app.repository import Store

from .miner import Resolution, mine
from .shadow_evaluator import replay
from .synthesizer import synthesize


def package(db: Store, labels: list[Resolution], out: Path, version: str) -> dict:
    if not db.intact():
        raise ValueError("Audit invalid")
    clusters = mine(db, labels)
    samples = []
    for label in labels:
        e = db.get("executions", label.ticket_id)
        if e["status"] != "Escalated":
            raise ValueError("Expected escalation")
        if e["intent"] == "report":
            samples.append((e["before"], label))
    candidate = synthesize(version)
    score = replay(candidate, samples)
    summary = dict(
        clusters=clusters,
        shadow=score,
        stage="Awaiting engineering and security review"
        if score["passed"]
        else "Rejected",
    )
    out.mkdir(parents=True, exist_ok=False)
    if score["passed"]:
        bundle = Bundle(
            candidate=candidate,
            shadow=score,
            evidence=digest([[digest(s), label.model_dump()] for s, label in samples]),
        )
        summary["digest"] = validate(bundle)
        (out / "bundle.json").write_text(bundle.model_dump_json(indent=2))
        (out / "REVIEW.md").write_text(
            "Review the exact digest, replay evidence, negative tests and rollback. Engineering and security must sign separately. Deployment pins the reviewed digest and public keys."
        )
    (out / "score.json").write_text(json.dumps(summary, indent=2))
    return summary
