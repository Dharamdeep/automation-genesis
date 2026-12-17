import json
import os
import secrets
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from src.intelligence import live
from src.skill_factory.miner import mine

from . import engine as core
from .intake import Contact, Decision, decide_contact, receive
from .runtime import Strict

app = FastAPI(title="Automation Genesis")
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
)


def call(fn, *args):
    with closing(core.connect()) as db:
        try:
            return fn(db, *args)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
        except KeyError as exc:
            raise HTTPException(404, "Unknown ID") from exc


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/metrics")
def metrics():
    return call(core.metrics)


@app.post("/tickets")
def create(ticket: core.Ticket):
    return call(core.create, ticket)


@app.get("/tickets")
def tickets():
    return call(core.get, "tickets")


@app.get("/tickets/{ticket_id}")
def ticket_info(ticket_id: str):
    return call(core.get, "tickets", ticket_id)


@app.post("/tickets/{ticket_id}/process")
def run(ticket_id: str):
    return call(core.process, ticket_id)


@app.get("/capabilities")
def capabilities():
    return call(core.get, "capabilities")


@app.get("/capabilities/{capability_id}")
def capability(capability_id: str):
    return call(core.get, "capabilities", capability_id)


@app.get("/executions")
def executions():
    return call(core.get, "executions")


@app.get("/executions/{execution_id}")
def execution(execution_id: str):
    return call(core.get, "executions", execution_id)


@app.get("/executions/{execution_id}/evidence")
def evidence(execution_id: str):
    return JSONResponse(
        execution(execution_id),
        headers={"Content-Disposition": "attachment; filename=evidence.json"},
    )


class Review(Strict):
    binding: str
    allow: bool


@app.post("/tickets/{ticket_id}/decision")
def decide(
    ticket_id: str, decision: Review, authorization: str = Header(default="")
) -> dict:
    token = os.getenv("REVIEWER_TOKEN", "")
    if len(token) < 32 or not secrets.compare_digest(
        authorization.encode(), ("Bearer " + token).encode()
    ):
        raise HTTPException(403, "Independent reviewer token required")
    return call(core.review, ticket_id, decision.binding, decision.allow)


@app.get("/factory")
def factory() -> dict:
    score = os.getenv("FACTORY_SCORE")
    return {
        "queue": call(mine, []),
        "latest": json.loads(Path(score).read_text()) if score else None,
    }


@app.get("/state")
def state() -> dict:
    return call(core.get, "state", "demo")


@app.get("/intelligence")
def intelligence() -> dict:
    return {"outcomes": live(call(core.get, "executions")), "registry": core.registry()}


@app.post("/contacts")
def contact(item: Contact):
    return call(receive, item)


@app.post("/contacts/{key}/simulate-confirmation")
def confirm_contact(key: str, decision: Decision):
    return call(decide_contact, key, decision)
