"""Offline analysis of minimized incident records. Outputs are advisory only."""

import csv
import io
from collections import defaultdict
from datetime import date, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.runtime import classify


class Incident(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    id: str = Field(pattern=r"^[\w-]{1,80}$")
    closed: date
    service: str = Field(pattern=r"^[A-Za-z][A-Za-z0-9 _-]{0,49}$")
    summary: str = Field(min_length=3, max_length=500)
    resolution: str = Field(pattern=r"^[a-z][a-z0-9_]{0,49}$")
    minutes: int = Field(ge=0, le=525600)
    mode: Literal["manual", "assisted", "automatic"]
    reopened: Literal["yes", "no"]
    failed: Literal["yes", "no"]
    version: str = Field(pattern=r"^(manual|[0-9]+\.[0-9]+\.[0-9]+)$")


# Explicit mappings prevent a shared keyword from implying workflow coverage.
MAPPING = {
    ("crm", "unlock", "unlock"): "unlock",
    ("reporting", "report", "deduplicate_by_id"): "report",
    ("cache", "recover", "restart"): "recover",
    ("finance", "access", "grant_reports"): "access",
}


def read_csv(data: bytes) -> list[Incident]:
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")), strict=True)
    if sorted(reader.fieldnames or []) != sorted(Incident.model_fields):
        raise ValueError("Expected columns: " + ", ".join(Incident.model_fields))
    rows = []
    seen = set()
    try:
        for raw in reader:
            try:
                item = Incident.model_validate(raw)
                if item.id in seen or (item.version == "manual") != (
                    item.mode == "manual"
                ):
                    raise ValueError
            except (ValidationError, ValueError, TypeError):
                raise ValueError(
                    f"Invalid or duplicate record at line {reader.line_num}"
                ) from None
            seen.add(item.id)
            rows.append(item)
    except csv.Error:
        raise ValueError("Malformed CSV") from None
    if not rows:
        raise ValueError("Empty history")
    return rows


def stats(rows: list[Incident]) -> dict:
    return dict(
        tickets=len(rows),
        minutes=sum(x.minutes for x in rows),
        reopened=sum(x.reopened == "yes" for x in rows),
        failed=sum(x.failed == "yes" for x in rows),
        clean_auto=sum(
            x.mode == "automatic" and x.failed == x.reopened == "no" for x in rows
        ),
    )


def analyze(rows: list[Incident], registry: dict, end: date, days: int = 30) -> dict:
    if not 1 <= days <= 365:
        raise ValueError("Choose 1 to 365 days")
    start = end - timedelta(days=days - 1)
    first = start - timedelta(days=days)
    groups = defaultdict(list)
    for r in rows:
        if first <= r.closed <= end:
            groups[(r.service.lower(), classify(r.summary), r.resolution)].append(r)
    results = []
    for (service, intent, resolution), items in groups.items():
        recent = [x for x in items if x.closed >= start]
        now = stats(recent)
        prior = stats([x for x in items if x.closed < start])
        capability = MAPPING.get((service, intent, resolution))
        coverage = (
            "Review scope"
            if not capability
            else "Approved steps"
            if capability == "access"
            else "Certified"
            if capability in registry
            else "Gap"
        )
        versions = {
            v: stats([r for r in recent if r.version == v])
            for v in sorted({r.version for r in recent})
        }
        if not recent:
            action = "Monitor"
        elif now["failed"] or now["reopened"]:
            action = "Investigate outcomes"
        elif not capability:
            action = "Review scope"
        elif now["tickets"] >= 3 and now["tickets"] > prior["tickets"]:
            action = "Investigate recurring cause"
        elif coverage == "Gap" and now["tickets"] >= 3:
            action = "Propose offline review"
        elif coverage in ("Certified", "Approved steps") and any(
            x.mode == "manual" for x in recent
        ):
            action = "Review adoption"
        else:
            action = "Monitor"
        results.append(
            dict(
                service=service,
                intent=intent,
                resolution=resolution,
                coverage=coverage,
                action=action,
                current=now,
                previous=prior,
                versions=versions,
            )
        )
    results.sort(
        key=lambda g: (
            -g["current"]["minutes"],
            g["service"],
            g["intent"],
            g["resolution"],
        )
    )
    return dict(
        start=str(start),
        end=str(end),
        previous_start=str(first),
        days=days,
        excluded=len(rows) - sum(map(len, groups.values())),
        groups=results,
        totals=stats([x for x in rows if start <= x.closed <= end]),
    )


def live(executions: list[dict]) -> list[dict]:
    counts = defaultdict(lambda: dict(processed=0, verified=0, handoffs=0, restores=0))
    for e in executions:
        item = counts[(e["intent"], e.get("version", "unversioned"))]
        item["processed"] += 1
        item["verified"] += int(e["verified"])
        item["handoffs"] += int(e["status"] == "Escalated")
        item["restores"] += int(any(x["decision"] == "RESTORE" for x in e["events"]))
    return [dict(intent=k, version=v, **counts[k, v]) for k, v in sorted(counts)]


def review_queue(report: dict) -> list[dict]:
    """Project safe advisory fields only. No executable plans or approval tokens."""
    return [
        dict(
            owner="Offline factory"
            if group["action"] == "Propose offline review"
            else "Service owner",
            service=group["service"],
            intent=group["intent"],
            resolution=group["resolution"],
            action=group["action"],
            minutes=group["current"]["minutes"],
            tickets=group["current"]["tickets"],
            end=report["end"],
        )
        for group in report["groups"]
        if group["action"] != "Monitor"
    ]
