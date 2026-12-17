# Four layers of support

![Reuse, compose, build offline and prevent](layers.png)

The ticket service handles layers 1 and 2. Layer 3 tests and releases new fixes offline. Layer 4 reviews outcomes from every path. The three underlying services remain separate.

## Technical flow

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
  L --> M[Generate export plan and checks]
  M --> N{Sandbox and historical replay}
  N -->|Failed check with alternatives| M
  N -->|No safe plan| O[Reject]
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

The initial registry loads the history-derived artifact pinned by policies/l1.yaml. A local AgentTrust-derived gate checks each call. One mutation means one synthetic resource operation, not a bound on individual rows of a report. The optional second check runs with `uvicorn app.sidecar:app --host 127.0.0.1 --port 8011` and GATE_MODE=sidecar on the ticket service. Unavailable or conflicting decisions deny execution.

Approval applies to the pending ticket, plan, policy, registry and initial state for 15 minutes. Changes require a new decision. A separate verifier compares expected and actual records. SQLite rollback and snapshot restoration cover local state only. Ticket text routing and identity are simulated.

## Offline runbook

1. Use three distinct synthetic duplicate-report tickets before enabling a release. Record their IDs from GET /executions. Have an analyst review each resolution. Provide a JSON array in labels.json with one object per ticket like the following.

```json
[{"ticket_id":"replace-with-execution-id","minutes":20,"action":"deduplicate_by_id","outcome":"resolved"}]
```

2. Run `python -m src.skill_factory labels.json reviews/report-v1 --version 1.0.0 --auto-export` with DB pointing to a read-only copy of the history. Use a fresh output directory. The CLI checks the journal chain, groups escalations and scores report examples on copies. The demo requires three samples, 95% agreement with resolved deduplication labels, zero policy violations and passing fixture checks. A rejected score produces no bundle. These thresholds demonstrate mechanics only.
3. Inspect score.json, the input evidence, tests, policy and bundle.json. Independently reproduce the digest and run the regression suite. Each reviewer provisions an Ed25519 key outside the checkout using `python -m scripts.review keygen /secure/engineering.key` or the corresponding security key. Send the public hex string to the deployment operator through a trusted channel.
4. Each reviewer signs only the reviewed digest on their own machine. Replace DIGEST with the reviewed value. Collect the two signature files beside the unchanged bundle.

```sh
python -m scripts.review engineering /secure/engineering.key --bundle reviews/report-v1 --digest DIGEST
python -m scripts.review security /secure/security.key --bundle reviews/report-v1 --digest DIGEST
```

5. The operator mounts the release read-only and sets ACTIVE_RELEASE to its directory, RELEASE_PIN to the reviewed digest, and ENGINEERING_PUBLIC and SECURITY_PUBLIC to distinct trusted public keys. Restart the API. Only a verified matching ticket using the signed refresh_export workflow can refresh the derived report automatically. Conflicting records or failed reconciliation prevent closure. Legacy workflows still require ticket approval. Rebuild and sign releases again after any policy digest change. Earlier escalations stay with their owners.
6. To withdraw the release, stop the API, remove ACTIVE_RELEASE and RELEASE_PIN or restore the previous trusted pair, then restart. Verify the registry and process a fresh synthetic test. Separately investigate any earlier writes.

For the console, set FACTORY_SCORE to the score.json path. The offline agent tries combinations of grouping key and conflict handling against copied examples and generated counterexamples. The default search runs locally. Set FACTORY_PROVIDER=ollama before startup to have a local model rank candidates. Tests and release checks remain mandatory. The service desk uses disposable review keys and activates releases automatically within one demonstration session. The operator procedure above is separate.

## Layer 4 — Outcomes and prevention

GET /intelligence returns execution counts by intent and workflow version along with the current catalog. The dashboard separately accepts a minimized UTF-8 CSV in the format of [the sample](evidence/history.csv). Each row represents a distinct closed ticket with an opaque unique ID, ISO closing date, normalized service, sanitized summary, resolution code, actual human minutes including rework, mode (manual, assisted or automatic), reopened and failed flags (yes or no), and version (manual or a three-part numeric version). Use a consistent follow-up period for reopens.

The offline engine compares adjacent equal windows ending on the selected day. Confirm both periods have complete records. A deterministic classifier groups summaries with matching service, intent and resolution. The built-in mapping covers CRM unlocks, cache recovery, Finance grants and duplicate reports. Unmapped combinations require scope review. Catalog coverage reflects the current registry. It does not establish past eligibility.

Rank groups by human minutes. Failures or reopens take priority within a group. Rising volume with at least three current tickets prompts a cause review. A remaining known gap with at least three tickets goes to offline review. Manual handling of covered cases prompts an adoption check. All thresholds are illustrative. Higher counts can reflect changes in demand or missing observations. No causal diagnosis, automatic policy change or deployment occurs.

The dashboard shares a session-local advisory queue with the Offline factory tab. Export it for human routing. Changing the file replaces this analysis. The aggregate export excludes raw summaries and ticket IDs. Protect service and resolution names as potentially sensitive. The browser site only reads the precomputed synthetic report.

## Omnichannel intake before Loop 1

The local API accepts one final customer message per event. The dashboard's Contact intake tab uses the same contract. GitHub Pages replays exported traces. The local support desk sends microphone audio only to its own Vosk server. See SHOWCASE.md in the repository. Use fictional data only. Typed examples bypass the speech-quality check.

| Source | Input to a production adapter | Safeguard |
|---|---|---|
| Call | Final customer utterance, recognition confidence and consent evidence | Separate speakers, discard partial transcripts, offer a person and keypad fallback |
| Web | Explicitly submitted support form | Bind to a trusted session and recheck account scope |
| Chat | Confirmed customer turn and conversation reference | Exclude agent messages and bot replies |
| Email | New message body and provider event ID | Exclude quoted threads, attachments and automatic replies. Verify through a signed-in portal |

Try POST /contacts with a synthetic body.

```json
{"channel":"call","event_id":"test-001","consent":true,"confidence":0.98,"message":"My CRM account is locked"}
```

Review the proposed summary. A human request, missing call consent, missing or low speech confidence, restricted wording or an unsupported phrase produces a handoff. The example 0.90 threshold is illustrative. Full phrases map to four canned intents. Call transcripts and sender details are excluded from saved contact records.

For a reviewed draft only, POST /contacts/{id}/simulate-confirmation with {"confirmed":true,"simulated_identity_check":true}. The response contains a ticket_id for POST /tickets/{ticket_id}/process. The confirmation step creates a synthetic ticket only. Processing still uses the normal policy gate. Repeated provider event IDs within a channel reuse the original contact. Cross-channel case matching requires separate identity and case checks.

### Pilot sequence

1. Begin in agent-assist mode. Connect a test contact-centre queue to consent-aware speech recognition. Keep the human agent responsible for decisions. Provide a human route before transcription. On refusal or provider failure route directly without collecting audio.
2. Use authenticated, replay-protected adapters and sanitize all transcripts and logs. Replace simulated identity with short-lived server-validated proof tied to the case, user, target and proposed action. Never accept caller ID, an email sender or a client flag as identity. Keep this demo service isolated.
3. Write reviewed summaries and handoff reasons to the sandbox ITSM queue. Pass the case reference to a human agent. Link contacts only after verifying ownership and obtaining confirmation. Send results through a verified channel.
4. Compare a human-led queue with a limited voice-first trial. Track incorrect routing, transfer completion, repeat contact within seven days, verified first-contact resolution, human handling minutes and customer satisfaction by channel and language. Review failures before expanding. No unattended financial or privileged changes.
