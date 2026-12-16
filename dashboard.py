"""Operator console. No database connection, model or release signing keys."""

import json
import os

import httpx
import streamlit as st

from app.runtime import SCENARIOS

st.set_page_config(page_title="Genesis • Governed operations", layout="wide")
st.title("Automation Genesis")
st.caption("Two-loop operations  /  Synthetic records only")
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
ops, review, factory, registry, audit, analytics = st.tabs(
    ["Operations", "Approvals", "Offline factory", "Registry", "Evidence", "Outcomes"]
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
