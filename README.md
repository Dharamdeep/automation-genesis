# Automation Genesis
**The Self-Building Automation Engine**

Don't build every automation. Build a system that builds automations.

[Pages destination](https://dharamdeep.github.io/automation-genesis/) · [Architecture](docs/architecture.md) · [Security boundaries](SECURITY.md) · [Captured runs](examples/)

An L1 team can spend hours investigating incidents outside its runbooks. This local proof of concept turns a supported incident into a reusable, verified program. The enterprise is fictional. The generated operations, SQLite changes, tests and verification run locally. The standalone website is an interactive simulation.

![Browser simulation](docs/command.png)

## Run locally
Use Python 3.12 from the repository root. The API and Streamlit use the same SQLite file and can run independently. Use a separate activated terminal for each long-running command.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q --cov=app --cov-report=term-missing
uvicorn app.main:app --host 127.0.0.1 --port 8000
# Second terminal
source .venv/bin/activate
streamlit run dashboard.py --server.address 127.0.0.1
# Optional standalone website
python -m http.server 8080 --bind 127.0.0.1 -d docs
```

Open [dashboard](http://127.0.0.1:8501), [OpenAPI](http://127.0.0.1:8000/docs) or [simulation](http://127.0.0.1:8080). On Windows activate with .venv\Scripts\Activate.ps1 in PowerShell.

### Local AI
Install Ollama and start its server if the desktop application has not already started it.

```bash
ollama serve
# Separate terminal
ollama pull qwen2.5:0.5b
export MODEL=qwen2.5:0.5b MODE=ollama
export OLLAMA_HOST_URL=http://127.0.0.1:11434 TIMEOUT=180 RETRIES=1 DEADLINE=420
source .venv/bin/activate
LIVE=1 python -m pytest tests/test_engine.py::test_live -q
streamlit run dashboard.py
```

Set variables before starting each process. See .env.example for defaults. The dashboard can also select mode at runtime. Settings checks connectivity. Offline uses deterministic rules. Ollama asks a real model to confirm intent and generate missing programs plus test indices. No automatic fallback. Small models can be slow, misclassify or generate invalid programs. Run the offline demo first. Clear learning when switching if you want a fresh generation.

### REST example
```bash
curl -X POST http://127.0.0.1:8000/tickets -H 'Content-Type: application/json' -d '{"description":"Duplicate reconciliation rows","mode":"offline"}'
# Substitute the returned ticket ID below
curl -X POST http://127.0.0.1:8000/tickets/ID/process
curl http://127.0.0.1:8000/executions/ID/evidence
```

## Five-minute demonstration

| Time | Show |
|---|---|
| 0:00–0:30 | Imagine a 2,000-person first-line organization. Unknown cases accumulate while engineers wait for new workflows. Reset learning and state separately. |
| 0:30–1:15 | Unlock Ari's CRM account. Inspect verified REUSE and the before/after state. |
| 1:15–2:00 | Choose the Finance transfer. COMPOSE reads HR, policy and permissions and grants reports only. |
| 2:00–3:30 | Run the duplicate report scenario. Inspect the gap, program, tests, policy, transaction integrity, independent verification and registration in Genesis Factory. |
| 3:30–4:00 | Reset enterprise state only. Submit the overnight wording. The same program now resolves a fresh incident by REUSE. |
| 4:00–4:30 | Submit the deletion request. Show BLOCK, unchanged records and the exception in Governance. |
| 4:30–5:00 | Show measured reuse and the website's illustrative capacity assumptions. No actual workforce savings are claimed. |

For a rejection and correction, reset learning and state, then select the correction lab in offline mode. Grouping by amount loses valid equal-value transactions. The next candidate uses unique IDs. In real mode retries depend on model output. Try an unsupported printer request, privileged approval or cache recovery as additional cases.

![Streamlit dashboard](docs/local.png)

### Thirty-second pitch

Every new support issue can create another automation backlog item. Genesis asks whether a verified repair can become the next runbook. It reuses trusted actions, assembles existing tools or generates a constrained program. Independent checks protect the original data. A successful repair becomes available for the next equivalent ticket. The potential benefit is less repeated investigation and more consistent evidence for support teams.

## Implementation and limits
Python, FastAPI, Pydantic, HTTPX, SQLite, Ollama, Streamlit, pytest and static HTML/CSS/JavaScript. The registry stores executable programs. Built-in primitives live in app/runtime.py. No model-generated Python runs. AgentTrust explores whether autonomous actions should be authorized. Genesis applies similar principles to capability creation. There is no runtime dependency on [AgentTrust](https://github.com/dharamdeep/agent-trust).

The language is intentionally small. Ticket matching uses English patterns. Identity and role checks simulate policy, with no real authentication. The approval queue records exceptions only. The dashboard reads audit history on rerun. Human interventions are not instrumented beyond the absence of manual execution paths. Cost estimates are illustrative. Future work includes authenticated connectors, signed evidence, concurrency controls and a human approval workflow.

## Publishing
The designated public target is dharamdeep/automation-genesis. The workflow tests main, collects coverage, validates static files and deploys docs using Pages. After authenticating with GitHub CLI as dharamdeep, run bash scripts/publish.sh from the Git checkout. The script refuses existing repositories and never force-pushes. For a source archive without .git, initialize main, stage and commit before publishing. If setup stops after repository creation, inspect the remote and Actions before resuming. A configured target alone does not establish deployment.

MIT licensed. See CONTRIBUTING.md for checks.
