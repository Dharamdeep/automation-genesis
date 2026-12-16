# Local validation

Python 3.12, Chromium and Ollama 0.6.8 with qwen2.5:0.5b on CPU. Only synthetic inputs were used.

- The deterministic suite passed 27 tests including FastAPI TestClient requests, actual SQLite restart and rollback, model mocks, malformed and unauthorized programs, failed verification, bounded retry, input rejection and Streamlit AppTest. All 343 executable statements under app/ ran. This is statement coverage only. It excludes dashboard.py, JavaScript, deployment and the model itself. The test client emitted an HTTPX deprecation warning.
- Ruff passed and Bandit reported no findings for app/ and dashboard.py. This is a limited static check. No independent security audit was performed.
- Playwright ran all seven browser scenarios, a reload, learning reset, zero-resolution ROI and a 375-pixel layout check. A separate Chromium session verified Streamlit CRM unlock. Run scripts/site_test.py with Playwright and its Chromium installed.
- The offline JSON files in examples/ are regenerated with python -m scripts.capture. Live files are separate captures. Report generation took about 88 seconds and equivalent-ticket reuse about 73 seconds on the test host. Both used artifact 8af25fb7… . Reuse still requires model classification. These individual measurements are not performance benchmarks.
- Early live experiments encountered intent disagreement, timeout and invalid access ordering. The system preserved unresolved status. The adapter now asks for explicit intent confirmation and compact typed programs. The scheduler enforces dependencies before certification. Real model output can still fail.
- The GitHub CLI returned 401 and unauthenticated project and Pages URLs returned 404. No public release or hosted CI result is asserted. See PUBLISH.md.

The live-enabled run passed 27 tests including real Ollama generation. It started before the Streamlit test was added. The subsequent deterministic run included Streamlit and excluded the optional live test. Across both runs 28 distinct tests passed. Live CRM unlock, access composition, report generation and equivalent-ticket reuse have saved traces. In the corrected Finance run the model proposed grant first. Scheduling moved it after profile, permission inspection and policy lookup. The full Finance run took 212 seconds under concurrent CPU load. Use offline mode for predictable demonstration timing.
