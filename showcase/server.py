"""Local-only demonstration server. The operator API is deliberately separate."""

import asyncio
import json
import os
import secrets
import time
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import Field
from starlette.concurrency import run_in_threadpool

from app.bootstrap import ARTIFACT, approved, build
from app.intake import Channel
from app.policy import digest, load
from app.runtime import Strict

from .session import ROOT, SAMPLES, Session


async def reap():
    while True:
        await asyncio.sleep(60)
        for token, (last, session) in list(sessions.items()):
            if time.monotonic() - last > 1800:
                sessions.pop(token)
                session.close()


@asynccontextmanager
async def lifespan(app):
    cleanup = asyncio.create_task(reap())
    try:
        yield
    finally:
        cleanup.cancel()
        await asyncio.gather(cleanup, return_exceptions=True)
        for _, session in sessions.values():
            session.close()
        sessions.clear()


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
worker = ThreadPoolExecutor(max_workers=2, thread_name_prefix="offline-agent")
sessions: OrderedDict[str, tuple[float, Session]] = OrderedDict()
MODEL = Path(os.getenv("VOSK_MODEL", ROOT / ".models/vosk-model-small-en-us-0.15"))


class Step(Strict):
    token: str = Field(default="", max_length=80)
    revision: int = Field(default=0, ge=0)
    channel: Channel = "call"
    scenario: Literal["reuse", "compose", "build", "prevent", "block", "human"] = (
        "reuse"
    )
    action: str = Field(max_length=20)
    message: str = Field(default="", max_length=800)
    confidence: float = Field(default=1, ge=0, le=1)


def lookup(token: str) -> Session:
    if token not in sessions:
        raise HTTPException(404, "Session expired. Start a new case.")
    last, session = sessions.pop(token)
    if time.monotonic() - last > 1800:
        session.close()
        raise HTTPException(404, "Session expired. Start a new case.")
    sessions[token] = (time.monotonic(), session)
    return session


@app.get("/desk/initial")
def initial_build():
    candidate = build(ARTIFACT.with_name("history.csv").read_bytes())
    policy = load()
    if digest(candidate) != policy.initial_digest or set(approved(policy)) != {
        "unlock",
        "recover",
    }:
        raise HTTPException(409, "Build requires review")
    return candidate


@app.get("/desk/config")
async def config():
    return dict(live=True, speech=(MODEL / "am/final.mdl").is_file(), samples=SAMPLES)


@app.post("/desk/step")
async def step(s: Step):
    token = s.token
    if not token:
        if s.action != "send" or s.revision:
            raise HTTPException(409, "Start with a customer message")
        while len(sessions) >= 40:
            sessions.popitem(last=False)[1][1].close()
        token = secrets.token_urlsafe(32)
        sessions[token] = (time.monotonic(), Session(s.channel, s.scenario))
    session = lookup(token)
    session.worker = worker
    if s.action == "agent_result" and session.job and s.action in session.options:
        try:
            await asyncio.shield(session.job)
        except Exception:
            session.options = []
            raise HTTPException(
                409, "Offline tests stopped. No release created."
            ) from None
    if s.revision != len(session.turns):
        raise HTTPException(409, "Stale turn. Reload this case.")
    try:
        row = session.advance(s.action, s.message, s.confidence)
    except (ValueError, KeyError) as exc:
        raise HTTPException(
            409, "Step unavailable. Check the case and release state."
        ) from exc
    return dict(token=token, revision=len(session.turns), turn=row)


@app.get("/desk/evidence")
async def evidence(request: Request):
    session = lookup(request.headers.get("x-case", ""))
    return dict(
        turns=session.turns,
        tickets=session.db.all("tickets"),
        executions=session.db.all("executions"),
        prevention=session.db.all("prevention"),
        chain_valid=session.db.intact(),
    )


@lru_cache(maxsize=1)
def model():
    import vosk

    vosk.SetLogLevel(-1)
    return vosk.Model(str(MODEL))


def recognize(pcm: bytes) -> dict:
    import vosk

    rec = vosk.KaldiRecognizer(model(), 16000)
    rec.SetWords(True)
    rec.AcceptWaveform(pcm)
    output = json.loads(rec.FinalResult())
    words = output.get("result", [])
    return dict(
        text=output.get("text", ""),
        confidence=sum(w["conf"] for w in words) / len(words) if words else 0,
    )


@app.post("/desk/speech")
async def speech(request: Request):
    if not (MODEL / "am/final.mdl").is_file():
        raise HTTPException(503, "Install the offline model first.")
    if request.headers.get("content-type") != "application/octet-stream":
        raise HTTPException(415, "Expected mono signed PCM16 at 16 kHz")
    audio = bytearray()
    async for block in request.stream():
        if len(block) + len(audio) > 480000:
            raise HTTPException(413, "Maximum 15 seconds")
        audio.extend(block)
    if not audio or len(audio) % 2:
        raise HTTPException(400, "Invalid audio")
    return await run_in_threadpool(recognize, bytes(audio))


@app.get("/desk-mode.js")
async def mode():
    from fastapi.responses import Response

    return Response(
        "window.genesisLive=true",
        media_type="text/javascript",
        headers={"Cache-Control": "no-store"},
    )


app.mount(
    "/",
    StaticFiles(directory=os.getenv("SHOWCASE_DOCS", ROOT / "docs"), html=True),
    name="site",
)
