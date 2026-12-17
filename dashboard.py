"""Operator console. No database connection, model or release signing keys."""

import json
import os
from datetime import date
from pathlib import Path

import httpx
import streamlit as st

from app.runtime import SCENARIOS
from src.intelligence import analyze, read_csv, review_queue

st.set_page_config(page_title="Genesis • Governed operations", layout="wide")
st.title("Automation Genesis")
st.caption("Three-loop operations  /  Synthetic records only")
base = os.getenv("GENESIS_API", "http://127.0.0.1:8000")


def request(path: str, body: dict | None = None, token: str | None = None):
    try:
        r = httpx.request(
            "GET" if body is None else "POST",
            base + path,
            json=body,
            headers={"Authorization": "Bearer " + token} if token else {},
            timeout=10,
            trust_env=False,
        )
        r.raise_for_status()
        return r.json()
    except httpx.HTTPError as exc:
        st.error(
            f"API request failed. Check the local API, release and review credentials. {exc}"
        )
        st.stop()


m = request("/metrics")
runs = request("/executions")
for col, label, v in zip(
    st.columns(4),
    ["Processed", "Verified", "Autonomous", "Pending review"],
    [m["processed"], m["verified"], m["autonomous"], m["pending"]],
    strict=True,
):
    col.metric(label, v)
ops, review, factory, registry, audit, analytics, intelligence, intake = st.tabs(
    [
        "Operations",
        "Approvals",
        "Offline factory",
        "Registry",
        "Evidence",
        "Outcomes",
        "Loop 3 · Intelligence",
        "Contact intake",
    ]
)
with ops:
    scenario = st.selectbox("Incident", SCENARIOS)
    text = st.text_area("Request", scenario, key=scenario, max_chars=800)
    if st.button("Process ticket", type="primary", disabled=len(text.strip()) < 3):
        t = request("/tickets", {"description": text})
        request("/tickets/" + t["id"] + "/process", {})
        st.rerun()
    if runs:
        e = runs[-1]
        st.subheader(e["strategy"] + " · " + e["status"])
        st.write(e["response"])
        st.json(e.get("handoff", e.get("plan", {})))
    with st.expander("Synthetic enterprise state"):
        st.json(request("/state"))
with review:
    st.write(
        "Review the exact change. A ticket decision never releases a new capability."
    )
    for e in runs:
        if e["status"] == "Pending approval":
            key = e["id"]
            st.json(
                {
                    "id": key,
                    "plan": e["plan"],
                    "before": e["before"],
                    "binding": e["binding"],
                }
            )
            with st.form(key):
                tok = st.text_input(
                    "Reviewer credential", type="password", key="token" + key
                )
                yes = st.form_submit_button("Approve and recheck")
                no = st.form_submit_button("Reject")
                if yes or no:
                    request(
                        "/tickets/" + key + "/decision",
                        dict(binding=e["binding"], allow=yes),
                        tok,
                    )
                    st.rerun()
    if not m["pending"]:
        st.info("No pending decisions")
with factory:
    advisory = st.container()
    st.subheader("Read-only handoffs")
    f = request("/factory")
    if f["queue"]:
        st.dataframe(f["queue"])
    else:
        st.info("No escalations yet. Try a duplicate report ticket.")
    st.write("Latest offline review package")
    if f["latest"]:
        st.json(f["latest"])
    else:
        st.caption(
            "No score attached. Run the separate offline batch with human resolution labels and configure FACTORY_SCORE."
        )
    st.caption(
        "Candidate creation, dual review and deployment happen outside this console."
    )
with registry:
    st.json(request("/capabilities"))
with audit:
    st.write(
        "Audit chain valid",
        m["chain_valid"],
        "Denied decisions",
        m["denials"],
        "Verified with a denied tool",
        m["verified_with_denial"],
    )
    for e in reversed(runs):
        with st.expander(e["id"] + " · " + e["status"]):
            st.json(e)
            st.download_button(
                "Download evidence",
                json.dumps(e, indent=2),
                e["id"] + ".json",
                key="export" + e["id"],
            )
with analytics:
    st.write("Routing share (%)")
    st.bar_chart(m["routes"])
    st.write(
        "Autonomous resolution rate",
        f"{100 * m['autonomous'] / max(m['processed'], 1):.1f}%",
    )
    st.write(
        "Mean verified processing seconds (excludes approval waits)",
        m["mean_verified_seconds"],
    )
    st.caption("Illustrative effort only. Processing time is not incident MTTR.")
    mins = st.number_input(
        "Manual minutes per autonomous ticket", min_value=0, value=15
    )
    rate = st.number_input("Loaded hourly cost", min_value=0, value=50)
    hours = m["autonomous"] * mins / 60
    st.write(
        "Potential hours released",
        round(hours, 2),
        "Gross capacity value",
        round(hours * rate, 2),
    )
with intelligence:
    st.subheader("Outcomes by workflow version")
    source = request("/intelligence")
    if source["outcomes"]:
        st.dataframe(source["outcomes"])
    else:
        st.caption(
            "Process a ticket to see local verification, handoff and restore counts."
        )
    st.subheader("Historical intelligence")
    st.caption(
        "Use minimized, de-identified CSV only. Reopens and handling minutes come from this export. Suggestions require human review."
    )
    sample = (Path(__file__).parent / "docs/evidence/history.csv").read_bytes()
    st.download_button("Download CSV template", sample, "history.csv")
    upload = st.file_uploader(
        "Use your own history or explore the synthetic sample", type="csv"
    )
    try:
        rows = read_csv(upload.getvalue() if upload else sample)
        end = st.date_input(
            "Last complete day",
            value=max(r.closed for r in rows) if upload else date(2026, 5, 30),
            key="end" + (upload.file_id if upload else "sample"),
        )
        days = st.number_input("Days per comparison window", 1, 365, 30)
        report = analyze(rows, source["registry"], end, days)
        queue = review_queue(report)
        with advisory:
            st.subheader("Loop 3 · Advisory queue")
            st.caption(
                ("Imported history" if upload else "Synthetic sample")
                + " · Proposals only. Confirm the evidence before routing."
            )
            if queue:
                st.dataframe(queue)
                st.download_button(
                    "Export review queue",
                    json.dumps(queue, indent=2),
                    "review-queue.json",
                )
            else:
                st.caption("No review signals in this window.")
        st.write(
            "Current period",
            report["start"],
            "to",
            report["end"],
            "· Excluded outside both periods",
            report["excluded"],
        )
        st.dataframe(
            [
                dict(
                    service=g["service"],
                    issue=g["intent"],
                    resolution=g["resolution"],
                    coverage=g["coverage"],
                    previous=g["previous"]["tickets"],
                    **g["current"],
                    recommendation=g["action"],
                )
                for g in report["groups"]
            ]
        )
        st.caption(
            "Ranked by total recorded human minutes. Confirm export completeness and review each signal before acting."
        )
        st.download_button(
            "Download aggregate review",
            json.dumps(report, indent=2),
            "opportunities.json",
        )
        with st.expander("Compare windows and versions"):
            st.json(report)
    except ValueError as error:
        st.error(str(error))

with intake:
    import uuid

    st.subheader("One support queue · Synthetic contacts")
    st.caption(
        "Use examples only. Paste a final speech transcript for calls. This console simulates identity checks and does not answer phones."
    )
    with st.form("contact"):
        channel = st.selectbox("Channel", ["call", "web", "chat", "email"])
        body = st.text_area(
            "Contact message", "My CRM account is locked", max_chars=800
        )
        consent = st.checkbox("Caller opted into transcription")
        confidence = st.slider("Speech recognition confidence", 0.0, 1.0, 0.97)
        if st.form_submit_button("Review contact") and body.strip():
            st.session_state.draft = request(
                "/contacts",
                dict(
                    channel=channel,
                    event_id=uuid.uuid4().hex,
                    message=body,
                    confidence=confidence,
                    consent=consent,
                ),
            )
    item = st.session_state.get("draft")
    if item:
        st.write(item["channel"], item["summary"], item["reason"])
        if item["status"] == "Review":
            ok = st.checkbox("Simulate secure identity check", key=item["id"])
            submit = st.button("Confirm and create ticket", disabled=not ok)
            if submit or st.button("Hand off to human"):
                st.session_state.draft = request(
                    "/contacts/" + item["id"] + "/simulate-confirmation",
                    dict(confirmed=submit, simulated_identity_check=ok),
                )
                st.rerun()
        if item["status"] == "Submitted" and st.button("Process through Loop 1"):
            request("/tickets/" + item["ticket_id"] + "/process", {})
            st.rerun()
    st.write("Processed tickets by channel")
    st.json(
        {
            ch: sum(e.get("channel", "console") == ch for e in runs)
            for ch in ["call", "web", "chat", "email", "console"]
        }
    )
