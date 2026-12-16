"""Synthetic connectors. Production connectors must implement the contracts independently."""

import os
from typing import Protocol

from .repository import Repository


class ServiceNowAdapter(Protocol):
    def read(self, key: str) -> dict: ...
    def update(self, ticket: dict, note: str) -> None: ...
    def cmdb(self, app: str) -> dict: ...
    def frozen(self) -> bool: ...


class IdentityAdapter(Protocol):
    def principal(self) -> str: ...
    def obo(self, audience: str) -> str: ...


class MonitoringAdapter(Protocol):
    def active_major(self) -> bool: ...


class MockServices:
    def __init__(self, db: Repository):
        self.db = db

    def read(self, key: str) -> dict:
        return self.db.get("tickets", key)

    def update(self, ticket: dict, note: str) -> None:
        self.db.put("tickets", ticket | {"notes": ticket.get("notes", []) + [note]})

    def cmdb(self, app: str) -> dict:
        return dict(system=app, owner="Synthetic ICX")

    def frozen(self) -> bool:
        return os.getenv("CHANGE_FREEZE", "0") != "0"

    def principal(self) -> str:
        return "Ari"

    def obo(self, audience: str) -> str:
        raise NotImplementedError("No delegated production credentials")

    def active_major(self) -> bool:
        return os.getenv("MAJOR_INCIDENT", "none") != "none"
