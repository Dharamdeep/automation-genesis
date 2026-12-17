# Automation Genesis

## Try Layer 3

[Start the support desk](SHOWCASE.md), then open http://127.0.0.1:8090/#agent and select Web. Submit the sample report, confirm it, simulate identity verification and run Genesis. The original case stays with support while the agent tests a reusable repair. Review the failed drafts, simulate both signatures and send the repeat case. Confirm the new request and verify identity again. Check that Genesis closes the new ticket automatically. Reset to try rejecting the repair.

![Engineer guidance alongside the agent’s test results](docs/agent.png)


**Start the account-free support desk** with Python 3.12 and `bash Start-Genesis.command` on macOS. Open [localhost](http://127.0.0.1:8090/#contact) and choose Play sample call. See [setup, scenarios and data boundaries](SHOWCASE.md).

[Interactive site](https://dharamdeep.github.io/automation-genesis/) · [Architecture](docs/architecture.md) · [Security boundaries](SECURITY.md) · [Publishing](PUBLISH.md)

Genesis separates resolving a ticket from developing an automation. An unfamiliar incident stays with a human. A future ticket can use a new capability only after independent review and a separate release.

![Two-loop simulation](docs/overview.png)

## Run locally

Use Python 3.12 from the repository root. Use synthetic data only. The API, console and optional policy service belong on loopback.

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
export REVIEWER_TOKEN="$(openssl rand -hex 32)"
uvicorn app.main:app --host 127.0.0.1
```

Keep the reviewer token private. To use the local approval screen, save its value in your password manager before starting the API. In another terminal in this directory run the following commands.

```sh
source .venv/bin/activate
streamlit run dashboard.py --server.address 127.0.0.1
```

Visit http://127.0.0.1:8501 for the console and http://127.0.0.1:8000/docs for the API. Try a CRM unlock, a Finance transfer, then a duplicated report. Compare the verified result, pending approval and read-only handoff. The GitHub Pages demo is a standalone simulation. It has no access to this API.

## Reproduce the first two loops

Run `python -m scripts.capture` in a clean development environment to regenerate the three downloadable JSON traces. This fixture uses a temporary database, simulated labels and disposable keys for both roles. It cannot deploy a release. For manual review follow [the offline runbook](docs/architecture.md).

## Scope

This is a reference implementation with a single simulated principal, SQLite and a history-derived catalog of permitted actions. The factory currently supports one new report workflow. The offline agent searches a bounded set of export transformations. Optional Ollama can rank the choices. The historical miner uses recorded escalations and supplied outcome labels. It does not ingest an enterprise ticket archive directly.

Before making a staffing projection, measure verified resolutions without intervention, reopen rates, handling time saved after review, adverse changes and escalation quality against a representative baseline. Site estimates and fixture scores are illustrative.

MIT license. Permission logic adapted from [AgentTrust](https://github.com/dharamdeep/agent-trust) at 951d23e4. See policies for attribution. Historical v1 examples are archived under examples/legacy-v1.

## Loop 3 — Historical intelligence

[Explore outcomes](https://dharamdeep.github.io/automation-genesis/#intelligence) or run the offline analysis locally from the repository root.

```sh
python -m src.intelligence docs/evidence/history.csv --end 2026-05-30 --days 30 > opportunities.json
```

In the dashboard, open **Loop 3 · Intelligence** and choose a CSV matching the sample schema. Set the last complete day. Review aggregate trends and workflow versions, then open **Offline factory** to export the advisory queue. Keep private incident data outside the checkout. See [the method and limitations](docs/architecture.md).

![Effort ranking and recommended review](docs/intelligence.png)

## Contact centre intake

[Try a call, web form, chat or email](https://dharamdeep.github.io/automation-genesis/#contact). GitHub Pages plays a recorded walkthrough. The local desk transcribes speech with Vosk and executes the workflows in a private sandbox. The local dashboard takes final transcripts or text and preserves the channel through Loop 1. See the [contact contract and pilot sequence](docs/architecture.md#omnichannel-intake-before-loop-1). No telephony, live inbox or identity provider is connected.

![Contact walkthrough](docs/contact.png)

## Build the first automation repository

Run `python -m app.bootstrap docs/evidence/history.csv candidate.json` with a fresh output filename. The builder starts empty. It requires two distinct manual cases per supported resolution, excludes failed or reopened cases, and tests permitted actions on synthetic fixtures. The sample yields four CRM checks and two cache checks. The two-case threshold is illustrative. No source code or new tool is generated.

Compare the output with `docs/evidence/initial.json`. The included demo simulates approval with a pinned digest. For a changed build, review the evidence and tests independently before replacing that artifact and updating `initial_digest` in `policies/l1.yaml` through protected review. A missing or mismatched artifact yields no initial workflows. The pin is a configuration trust boundary, not an identity signature. Policy changes require re-signing previously signed report releases. Keep raw customer records outside docs. The website replays the bundled build and never changes policy.
