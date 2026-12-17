"""Export synthetic traces for static GitHub Pages (no Python runtime there)."""

import json
from pathlib import Path

from showcase.session import SAMPLES, Session


def generate():
    traces = {}
    for name in SAMPLES:
        session = Session("call", name)
        try:
            path = []
            while session.options:
                action = session.options[0]
                path.append(action)
                session.advance(action)
                if len(path) > 20:
                    raise ValueError("Nonterminating demo")
            traces[name] = session.turns
            if name == "build":
                row = traces[name][3]
                traces[name].insert(
                    3,
                    dict(
                        state="Escalated",
                        detail="The engineer has the repair guide. The agent is testing copies offline.",
                        clip="referred",
                        reply="I’ve sent the report details to a specialist. Your case is still open.",
                        options=["agent_result"],
                        ticket=row["ticket"],
                        channel="call",
                        guide=row["guide"],
                        strategy="TRIAGE_AND_ESCALATE",
                    ),
                )
        finally:
            session.close()
    return dict(samples=SAMPLES, traces=traces)


if __name__ == "__main__":
    Path("docs/evidence/desk.json").write_text(json.dumps(generate(), indent=2))
