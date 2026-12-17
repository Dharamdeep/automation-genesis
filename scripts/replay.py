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
        finally:
            session.close()
    return dict(samples=SAMPLES, traces=traces)


if __name__ == "__main__":
    Path("docs/evidence/desk.json").write_text(json.dumps(generate(), indent=2))
