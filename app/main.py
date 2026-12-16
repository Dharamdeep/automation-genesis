from contextlib import closing

from fastapi import FastAPI, HTTPException
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from . import engine as core

app = FastAPI(title="Automation Genesis")
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
)


def call(fn, *args):
    with closing(core.connect()) as db:
        try:
            return fn(db, *args)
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
