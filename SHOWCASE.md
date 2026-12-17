# Present the Genesis support desk

## Run on a Mac

Install Python 3.12 from python.org if needed. Open Terminal in the extracted project folder and run the following command.

```bash
bash Start-Genesis.command
```

First launch installs the free Python dependencies in a local virtual environment and downloads a checksum-verified English speech model (about 40 MB). Subsequent launches work offline. Keep Terminal running and open [the support desk](http://127.0.0.1:8090/#contact) in Chrome. Press Control+C in Terminal to stop. If port 8090 is taken, use another free port with the manual command below.

On Linux or Windows, activate a Python 3.12 virtual environment in the project directory and run the following commands.

```sh
python -m pip install -r requirements-voice.txt
python -m scripts.setup_voice
python -m uvicorn showcase.server:app --host 127.0.0.1 --port 8090
```

## Three-minute walkthrough

1. **Reuse** — Click Play sample call. A recorded customer says “My CRM account is locked.” The browser sends the decoded audio to Vosk on your laptop. Show the transcript, the new case ID after verification, the unlock and independent state check. The response plays only after the result is available.
2. **Compose** — Select Finance access. Use Send request and step through manually. Show the pending state. Decline the change to demonstrate a safe stop. Repeat with simulated approval to verify the entitlement.
3. **Build offline** — Open [Layer 3](http://127.0.0.1:8090/#agent). Select Web and submit the sample. Confirm, simulate identity verification and run Genesis. Read the engineer’s repair guide while the agent works independently. Inspect the draft failures and replay evidence. Simulate Engineering and Security approval to activate the signed workflow in this session. Send a repeat case and complete verification. The new case closes automatically after reconciliation. The original stays with support. Reset and reject a draft to show that the library stays unchanged.
4. **Prevent** — Select Repeat lockouts. The history engine compares two sample windows and queues a service-owner review. The evidence contains the signal. A reviewer still needs to investigate the cause.
5. **Use your own voice** — Select Call and click Use mic. Say a short example such as “My CRM account is locked”, “I need Finance dashboard access”, “The report has duplicate transactions” or “I need a human”. Press Stop & transcribe, check the text and click Send request. Capture stops after 14 seconds. Buttons handle subsequent confirmation, identity and reviewer choices. Unknown requests get one clarification attempt followed by handoff. Use headphones to avoid feedback.
6. Try Web, Chat or Email to exercise the same engine with text. Download Case evidence before starting over. The demo accepts fictional input only.

## Boundaries

This is a single-process sandbox. No paid API, cloud account, external LLM, public phone number, live inbox or ServiceNow connection is required. A browser microphone is the call leg. Speech recognition uses the [Vosk small US English model](https://alphacephei.com/vosk/models) locally. Synthetic audio clips were generated with [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) using af_heart and am_michael. Replies are selected by state. The application is a constrained turn-based assistant. It cannot hold an unrestricted conversation or transfer a real telephone call.

The hosted preview sends microphone audio to the preview server. On localhost all inference stays on the computer. The application discards captured audio after recognition. The transcript is displayed in the current browser page. Stored case records contain normalized summaries. Downloaded evidence persists wherever you save it. Never enter private details, credentials or access codes.

Each walkthrough has an isolated in-memory SQLite database. It uses the actual router, policy checks, synthetic applications, verification and audit chain. The factory uses three synthetic examples and two disposable keys on one machine. These demonstrate approval mechanics only. Demo approvals never enter the operator API or its trust configuration. Sessions expire after 30 minutes of inactivity or earlier when 40 sessions are exceeded. Run only one server worker. Never expose the demo to production networks.

The GitHub Pages version replays exported example outcomes from docs/evidence/desk.json. It cannot execute Python, take microphone input, accept free text or make real approvals. Run python -m scripts.replay to refresh the recorded traces. The individual workflow sandbox and historical analysis below the support desk are separate exercises.

## Integration contract

The UI loads GET /desk/config. POST /desk/speech accepts up to 15 seconds of mono 16 kHz signed little-endian PCM16 with application/octet-stream content type. POST /desk/step starts with action send and returns an opaque session token, revision and legal next options. Send the current token and revision with each next action. Stale actions return HTTP 409. GET /desk/evidence takes the token in X-Case. These endpoints are isolated from the separate operator API.
