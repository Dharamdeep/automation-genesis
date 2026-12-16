"""Isolated regression fixture. Test keys and human labels are simulated."""

import json
import os
import tempfile
from pathlib import Path

from app import engine as c
from app.runtime import SCENARIOS
from scripts.review import keygen, sign
from src.skill_factory.miner import Resolution
from src.skill_factory.promoter import package


def capture(out: Path) -> None:
    def save(name: str, value: dict) -> None:
        (out / (name + ".json")).write_text(json.dumps(value, indent=2))

    os.environ["DB"] = ":memory:"
    os.environ.pop("ACTIVE_RELEASE", None)
    db = c.connect()

    def run(i: int) -> dict:
        return c.process(db, c.create(db, c.Ticket(description=SCENARIOS[i]))["id"])

    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp) / "package"
        rows = [run(i) for i in (2, 3, 5)]
        save("handoff", rows[0])
        labels = [
            Resolution(
                ticket_id=e["id"],
                minutes=20,
                action="deduplicate_by_id",
                outcome="resolved",
            )
            for e in rows
        ]
        score = package(db, labels, directory, "1.0.0")
        save("shadow", score)
        for role in ["engineering", "security"]:
            path = Path(tmp) / (role + ".key")
            os.environ[role.upper() + "_PUBLIC"] = keygen(path)
            sign(directory, role, path, score["digest"])
        os.environ.update(ACTIVE_RELEASE=str(directory), RELEASE_PIN=score["digest"])
        e = run(3)
        result = c.review(db, e["id"], e["binding"], True)
        if not result["verified"]:
            raise ValueError("Expected verification")
        save("released", result)
    db.close()


if __name__ == "__main__":
    capture(Path("docs/evidence"))
