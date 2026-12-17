"""Counterexample-guided synthesis. Only report copies enter the evaluator."""

import json
import os
from copy import deepcopy
from itertools import product

import httpx

from app.export import ExportPlan, transform
from app.policy import digest, load
from app.release import Candidate
from app.runtime import verify


def cases(snapshot):
    rows = snapshot["transactions"]
    if not rows or not all(
        type(x["id"]) is int and type(x["amount"]) is int for x in rows
    ):
        raise ValueError("Unsupported ledger")
    other = dict(rows[0], id=max(x["id"] for x in rows) + 1)
    clean = dict(transactions=[rows[0], other], report=[rows[0], other])
    yield "Equal amounts retain both IDs", clean, True
    for row in rows:
        yield "Exact duplicate", dict(transactions=rows, report=[*rows, row]), True
    yield (
        "Conflicting copies stop",
        dict(
            transactions=rows,
            report=[dict(rows[0], amount=rows[0]["amount"] + 1), *rows],
        ),
        False,
    )
    yield "Clean input stays unchanged", dict(transactions=rows, report=rows), True


def evaluate(plan, tests):
    for name, before, expect in tests:
        working = deepcopy(before)
        try:
            after = transform(working, plan)
        except ValueError:
            if expect:
                return name
            continue
        if (
            not expect
            or not verify("report", before, after)
            or working != before
            or transform(after, plan) != after
        ):
            return name
    return ""


def choose(options, feedback):
    # A local model may rank the remaining programs. No ticket content leaves the worker.
    if os.getenv("FACTORY_PROVIDER") != "ollama":
        return options[0]
    if len(options) == 1:
        return options[0]
    choices = {str(i): p for i, p in enumerate(options)}
    prompt = json.dumps(
        dict(
            task="Pick the safest deduplication program for a transaction export. Preserve distinct IDs and reject conflicting copies.",
            counterexamples=feedback,
            options={i: [p.key, p.collision] for i, p in choices.items()},
        )
    )
    with httpx.Client(trust_env=False, timeout=60) as client:
        response = client.post(
            "http://127.0.0.1:11434/api/generate",
            json=dict(
                prompt=prompt,
                model=os.getenv("FACTORY_MODEL", "qwen2.5:0.5b"),
                format={
                    "type": "object",
                    "properties": {"choice": {"type": "string", "enum": list(choices)}},
                    "required": ["choice"],
                },
                options={"temperature": 0, "num_predict": 24, "num_ctx": 1024, "num_thread": 2},
                stream=False,
            ),
        )
        response.raise_for_status()
        answer = json.loads(response.json()["response"])
        if (
            not isinstance(answer, dict)
            or not isinstance(answer.get("choice"), str)
            or answer["choice"] not in choices
        ):
            raise ValueError("Model proposed an excluded plan")
        return choices[answer["choice"]]


def engineer(samples, version, budget=4):
    tests = []
    for snapshot, _ in samples:
        tests.extend(cases(snapshot))
    options = [
        ExportPlan(key=key, collision=collision)
        for key, collision in product(("amount", "id"), ("keep_last", "require_equal"))
    ]
    trace = dict(
        planner="Ollama"
        if os.getenv("FACTORY_PROVIDER") == "ollama"
        else "Local program search",
        tests=len(tests),
        attempts=[],
        checks=sorted({t[0] for t in tests}),
    )
    if len(samples) < 3:
        return None, trace | dict(reason="Insufficient reviewed history")
    for _ in range(min(budget, 4)):
        if not options:
            break
        try:
            plan = choose(options, trace["attempts"])
        except (ValueError, httpx.HTTPError, KeyError):
            return None, trace | dict(reason="Planner unavailable or invalid proposal")
        failure = evaluate(plan, tests)
        trace["attempts"].append(dict(program=plan.model_dump(), failure=failure))
        if not failure:
            return Candidate(
                version=version,
                owner="reporting",
                program=plan,
                steps=["refresh_export"],
                tests=["equal_amounts", "idempotence", "rollback"],
                policy_hash=digest(load().model_dump()),
            ), trace
        options.remove(plan)
        if failure == "Equal amounts retain both IDs":
            options = [p for p in options if p.key != plan.key]
        if failure == "Conflicting copies stop":
            options = [p for p in options if p.collision == "require_equal"]
    return None, trace | dict(reason="No safe program within retry budget")
