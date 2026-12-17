import json
import os
import sqlite3
from typing import Protocol

from .policy import Audit, digest
from .runtime import enterprise


class Repository(Protocol):
    def get(self, kind: str, key: str) -> dict: ...
    def put(self, kind: str, obj: dict) -> dict: ...
    def all(self, kind: str) -> list[dict]: ...


class Store(sqlite3.Connection):
    def put(self, kind: str, obj: dict) -> dict:
        self.execute(
            "INSERT OR REPLACE INTO records VALUES(?,?,?)",
            (kind, obj["id"], json.dumps(obj)),
        )
        return obj

    def get(self, kind: str, key: str) -> dict:
        row = self.execute(
            "SELECT data FROM records WHERE kind=? AND id=?", (kind, key)
        ).fetchone()
        if not row:
            raise KeyError(key)
        return json.loads(row[0])

    def all(self, kind: str) -> list[dict]:
        return [
            json.loads(r[0])
            for r in self.execute(
                "SELECT data FROM records WHERE kind=? ORDER BY rowid", (kind,)
            )
        ]

    def audit(self, **kwargs) -> str:
        last = self.execute(
            "SELECT hash FROM journal ORDER BY rowid DESC LIMIT 1"
        ).fetchone()
        entry = Audit(previous=last[0] if last else "", **kwargs).model_dump()
        h = digest(entry)
        self.execute("INSERT INTO journal VALUES(?,?)", (json.dumps(entry), h))
        return h

    def intact(self) -> bool:
        prev = ""
        for raw, h in self.execute("SELECT data,hash FROM journal ORDER BY rowid"):
            item = json.loads(raw)
            if item["previous"] != prev or digest(item) != h:
                return False
            prev = h
        return True


def connect(*, isolated: bool = False) -> Store:
    if os.getenv("STORE", "sqlite") != "sqlite":
        raise RuntimeError("Unsupported repository backend")
    db = sqlite3.connect(
        ":memory:" if isolated else os.getenv("DB", "loop2.db"),
        factory=Store,
        timeout=10,
    )
    db.executescript("""
 CREATE TABLE IF NOT EXISTS records(kind TEXT,id TEXT,data TEXT,PRIMARY KEY(kind,id));
 CREATE TABLE IF NOT EXISTS journal(data TEXT,hash TEXT);
 CREATE TRIGGER IF NOT EXISTS protect_delete BEFORE DELETE ON journal BEGIN SELECT RAISE(ABORT,'append only'); END;
 CREATE TRIGGER IF NOT EXISTS protect_update BEFORE UPDATE ON journal BEGIN SELECT RAISE(ABORT,'append only'); END;
 """)
    with db:
        db.execute(
            "INSERT OR IGNORE INTO records VALUES('state','demo',?)",
            (json.dumps(dict(id="demo", **enterprise())),),
        )
    return db


def history() -> Store:
    from pathlib import Path

    path = Path(os.getenv("DB", "loop2.db")).resolve().as_uri()
    db = sqlite3.connect(path + "?mode=ro", uri=True, factory=Store)
    db.execute("PRAGMA query_only=ON")
    db.execute("BEGIN")
    return db
