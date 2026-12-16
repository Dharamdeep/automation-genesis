import json
import os

import httpx
import pandas as pd
import streamlit as st

from app import engine as c
from app.runtime import SCENARIOS

st.set_page_config(page_title="Genesis • Operations", layout="wide", page_icon="🧬")
st.markdown(
    """<style>.stMainBlockContainer{padding-top:3.6rem} [data-testid=stMetric]{background:#102840;color:#fff;border-radius:12px;padding:12px} [data-testid=stMetric] *{color:#aeefe3} h1{letter-spacing:-1.5px}</style>""",
    unsafe_allow_html=True,
)
db = c.connect()
with st.sidebar:
    st.header("◈ Genesis")
    st.caption("LOCAL  /  SYNTHETIC SYSTEMS")
    mode = st.radio(
        "Execution mode",
        ["offline", "ollama"],
        index=int(os.getenv("MODE") == "ollama"),
    )
    st.caption(
        "Deterministic rules" if mode == "offline" else "Real local AI • no fallback"
    )
    with st.expander("Settings"):
        url = os.getenv("OLLAMA_HOST_URL", "http://127.0.0.1:11434")
        st.write(url, os.getenv("MODEL", "qwen2.5:0.5b"))
        st.caption(
            "Configure MODEL, TIMEOUT, RETRIES and OLLAMA_HOST_URL before launch."
        )
        if st.button("Check Ollama"):
            try:
                st.json(httpx.get(url + "/api/tags", timeout=2).json())
            except Exception:
                st.error("Ollama unavailable")
        if st.button("Reset enterprise state"):
            c.reset(db, "state")
            st.rerun()
        confirm = st.checkbox("Confirm forgetting learned capabilities")
        if st.button("Reset learning", disabled=not confirm):
            c.reset(db, "capabilities")
            st.rerun()
    st.caption("Resets preserve audit history.")
st.title("Operations Command Centre")
m = c.metrics(db)
cols = st.columns(4)
for col, (label, v) in zip(cols, list(m.items())[:4]):
    col.metric(label.replace("_", " ").title(), v)
with st.expander("Executive overview"):
    st.dataframe(pd.DataFrame([m]).T.rename(columns={0: "Measured"}))
play, registry, factory, gov, analytics, state = st.tabs(
    [
        "Playground",
        "Registry",
        "Genesis Factory",
        "Governance",
        "Learning",
        "Enterprise state",
    ]
)
runs = c.get(db, "executions")


def inspect(e):
    st.subheader(e["strategy"] + "  /  " + e["status"])
    (st.success if e["verified"] else st.warning)(e["response"])
    st.caption(" → ".join(x[1] for x in e["events"]))
    if "analysis" in e:
        st.json(e["analysis"], expanded=False)
    st.write("Discovered", e["discovered"], " • Policy " + e["policy"])
    for i, a in enumerate(e["attempts"]):
        with st.expander(
            f"Candidate {i + 1} · " + ("Rejected" if "failure" in a else "Certified"),
            expanded=True,
        ):
            st.json(a)
    for col, key in zip(st.columns(2), ["before", "after"]):
        col.markdown("**" + key.title() + "**")
        col.json(e[key], expanded=1)
    st.download_button(
        "Export evidence",
        json.dumps(e, indent=2),
        e["id"] + ".json",
        key="download" + e["id"] + str(st.session_state.get("panel")),
    )


with play:
    scenario = st.selectbox("Load scenario", SCENARIOS)
    body = st.text_area("Ticket · Ari", scenario, key=scenario)
    if st.button("Process ticket", type="primary") and len(body.strip()) >= 3:
        with st.status(
            "Investigating, testing and verifying…", expanded=True
        ) as status:
            c.process(
                db,
                c.create(db, c.Ticket(description=body[:800], mode=mode))["id"],
                progress=status.write,
            )
        st.rerun()
    if runs:
        st.session_state.panel = "play"
        inspect(runs[-1])
with registry:
    query = st.text_input("Filter by capability")
    for cap in c.get(db, "capabilities"):
        if query.lower() in cap["name"].lower():
            with st.expander(
                f"{cap['name']} · {cap['origin']} · Certified v1 · {cap['uses']} uses · {cap['successes'] / max(1, cap['uses']):.0%} success"
            ):
                st.json(cap)
with factory:
    st.subheader("Investigate → Generate → Test → Govern → Verify → Learn")
    candidates = [e for e in runs[::-1] if e["strategy"] in ["GENESIS", "COMPOSE"]]
    if candidates:
        st.session_state.panel = "factory"
        inspect(
            st.selectbox(
                "Build history",
                candidates,
                format_func=lambda e: e["finished"] + " " + e["intent"],
            )
        )
    else:
        st.info("Run the duplicate reconciliation scenario to inspect a build.")
with gov:
    st.write("Audit trail • newest first")
    for e in reversed(runs):
        with st.expander(e["policy"] + " · " + e["ticket"]["description"]):
            st.json(e)
with analytics:
    if runs:
        df = pd.DataFrame(runs)
        st.line_chart(
            pd.DataFrame(
                {
                    "Acquired (lifetime)": df.registered.cumsum(),
                    "Verified": df.verified.cumsum(),
                    "Exceptions": (~df.verified).cumsum(),
                },
                dtype=int,
            )
        )
        st.bar_chart(df.strategy.value_counts())
        st.write(
            "Illustrative minutes avoided at 15 minutes per resolution",
            15 * m["verified"],
        )
with state:
    st.json(c.get(db, "state", "demo"))
db.close()
