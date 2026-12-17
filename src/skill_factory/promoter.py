import json
from pathlib import Path

from app.policy import digest
from app.release import Bundle, validate
from app.repository import Store

from .agent import engineer
from .miner import Resolution, mine
from .shadow_evaluator import replay
from .synthesizer import synthesize


def package(
    db: Store,
    labels: list[Resolution],
    out: Path,
    version: str,
    *,
    auto_export: bool = False,
    incident: dict | None = None,
) -> dict:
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
    trace = {}
    if auto_export:
        candidate, trace = engineer(samples, version)
    else:
        candidate = synthesize(version)
    score = (
        replay(candidate, samples)
        if candidate
        else dict(passed=False, samples=len(samples), accuracy=0, violations=0)
    )
    if candidate and candidate.program and incident is not None:
        from app.export import refresh

        try:
            refresh(incident, candidate.program)
        except (ValueError, KeyError, TypeError):
            score["passed"] = False
            trace["reason"] = "Current incident does not reconcile"
        trace["incident_digest"] = digest(incident)
    summary = dict(
        clusters=clusters,
        agent=trace,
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
            evidence=digest(
                [trace, [[digest(s), label.model_dump()] for s, label in samples]]
            ),
        )
        summary["digest"] = validate(bundle)
        summary["workflow"] = candidate.model_dump()
        (out / "bundle.json").write_text(bundle.model_dump_json(indent=2))
        (out / "REVIEW.md").write_text(f"""# Report export review

Owner: reporting. Scope: one derived report. Source ledger stays read-only.

Review digest `{summary["digest"]}`. Replay matched {score["accuracy"]:.1%} of {score["samples"]} cases.
Inspect score.json for failed drafts and generated checks. Confirm source equivalence, repeat execution and restore on failure.
Engineering and security sign the same digest separately. Reject unexpected scope or inadequate history.
""")
    (out / "score.json").write_text(json.dumps(summary, indent=2))
    return summary
