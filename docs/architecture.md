# Three connected loops

```mermaid
flowchart TD
  A[Ticket] --> B{Deterministic routing}
  B -->|Known| C[Reuse approved workflow]
  B -->|Known combination| D[Compose approved Finance steps]
  B -->|Prohibited| E[Block and record]
  B -->|Missing| F[Read-only diagnosis and human handoff]
  C --> G[Check each tool and request approvals]
  D --> G
  G -->|Allowed| H[Execute and verify]
  H -->|Failure| I[Restore local snapshot]
  H -->|Pass| J[Close with evidence]
  F --> K[Read-only history plus human resolutions]
  K --> L[Rank groups by total handling minutes]
  L --> M[Propose restricted report template]
  M --> N{Sandbox and historical replay}
  N -->|Fail| O[Reject]
  N -->|Pass| P[Engineering and security sign]
  P --> Q[Operator pins release]
  Q -->|Future tickets| C
  J --> R[Observe outcomes by version]
  I --> R
  R --> S[Compare with historical outcomes]
  S --> T[Service owner prevention review]
  S -->|Capability gap for review| K
```

## Online service

Built-in playbooks come from reviewed policy in policies/l1.yaml. A local AgentTrust-derived gate checks each call. One mutation means one synthetic resource operation, not a bound on individual rows of a report. The optional second check runs with `uvicorn app.sidecar:app --host 127.0.0.1 --port 8011` and GATE_MODE=sidecar on the ticket service. Unavailable or conflicting decisions deny execution.

Approval applies to the pending ticket, plan, policy, registry and initial state for 15 minutes. Changes require a new decision. A separate verifier compares expected and actual records. SQLite rollback and snapshot restoration cover local state only. Ticket text routing and identity are simulated.

## Offline runbook

1. Use three distinct synthetic duplicate-report tickets before enabling a release. Record their IDs from GET /executions. Have an analyst review each resolution. Provide a JSON array in labels.json with one object per ticket like the following.

```json
[{"ticket_id":"replace-with-execution-id","minutes":20,"action":"deduplicate_by_id","outcome":"resolved"}]
```

2. Run `python -m src.skill_factory labels.json reviews/report-v1 --version 1.0.0` with DB pointing to a read-only copy of the history. Use a fresh output directory. The CLI checks the journal chain, groups escalations and scores report examples on copies. The demo requires three samples, 95% agreement with resolved deduplication labels, zero policy violations and passing fixture checks. A rejected score produces no bundle. These thresholds demonstrate mechanics only.
3. Inspect score.json, the input evidence, tests, policy and bundle.json. Independently reproduce the digest and run the regression suite. Each reviewer provisions an Ed25519 key outside the checkout using `python -m scripts.review keygen /secure/engineering.key` or the corresponding security key. Send the public hex string to the deployment operator through a trusted channel.
4. Each reviewer signs only the reviewed digest on their own machine. Replace DIGEST with the reviewed value. Collect the two signature files beside the unchanged bundle.

```sh
python -m scripts.review engineering /secure/engineering.key --bundle reviews/report-v1 --digest DIGEST
python -m scripts.review security /secure/security.key --bundle reviews/report-v1 --digest DIGEST
```

5. The operator mounts the release read-only and sets ACTIVE_RELEASE to its directory, RELEASE_PIN to the reviewed digest, and ENGINEERING_PUBLIC and SECURITY_PUBLIC to distinct trusted public keys. Restart the API. A new matching ticket still requires a ticket approval. Earlier escalations stay with their owners.
6. To withdraw the release, stop the API, remove ACTIVE_RELEASE and RELEASE_PIN or restore the previous trusted pair, then restart. Verify the registry and process a fresh synthetic test. Separately investigate any earlier writes.

For the console, set FACTORY_SCORE to the score.json path. The default template works offline. FACTORY_PROVIDER=ollama uses localhost. The openai-compatible option requires an approved HTTPS FACTORY_ENDPOINT, FACTORY_MODEL and FACTORY_TOKEN. Only a fixed synthetic prompt goes to the model.

## Loop 3 — Outcomes and prevention

GET /intelligence returns execution counts by intent and workflow version along with the current catalog. The dashboard separately accepts a minimized UTF-8 CSV in the format of [the sample](evidence/history.csv). Each row represents a distinct closed ticket with an opaque unique ID, ISO closing date, normalized service, sanitized summary, resolution code, actual human minutes including rework, mode (manual, assisted or automatic), reopened and failed flags (yes or no), and version (manual or a three-part numeric version). Use a consistent follow-up period for reopens.

The offline engine compares adjacent equal windows ending on the selected day. Confirm both periods have complete records. A deterministic classifier groups summaries with matching service, intent and resolution. The built-in mapping covers CRM unlocks, cache recovery, Finance grants and duplicate reports. Unmapped combinations require scope review. Catalog coverage reflects the current registry. It does not establish past eligibility.

Rank groups by human minutes. Failures or reopens take priority within a group. Rising volume with at least three current tickets prompts a cause review. A remaining known gap with at least three tickets goes to offline review. Manual handling of covered cases prompts an adoption check. All thresholds are illustrative. Higher counts can reflect changes in demand or missing observations. No causal diagnosis, automatic policy change or deployment occurs.

The dashboard shares a session-local advisory queue with the Offline factory tab. Export it for human routing. Changing the file replaces this analysis. The aggregate export excludes raw summaries and ticket IDs. Protect service and resolution names as potentially sensitive. The browser site only reads the precomputed synthetic report.
