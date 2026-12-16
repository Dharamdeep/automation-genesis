"""Generate evidence with an isolated in-memory database. Run as python -m scripts.capture."""

import json
import os
from pathlib import Path

from app import engine as c
from app.runtime import SCENARIOS

os.environ["DB"] = ":memory:"
db = c.connect()
for i in [0, 1, 2, 3, 4, 5, 6]:
    c.reset(db, "state")
    if i == 5:
        c.reset(db, "capabilities")
    e = c.process(
        db, c.create(db, c.Ticket(description=SCENARIOS[i], mode="offline"))["id"]
    )
    Path(f"examples/{i + 1}-{e['strategy']}.json").write_text(json.dumps(e, indent=2))
