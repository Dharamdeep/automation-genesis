# Verification

Run `python -m pytest --cov=app --cov-fail-under=90`, `ruff check app dashboard.py src scripts tests` and `bandit -r app dashboard.py src`. Install Playwright and Chromium, then run `python scripts/site_test.py`. Set CHROMIUM to a local browser executable when needed.

The suite checks escalation isolation, policy denial, replay rejection, missing signatures, approval binding, write restoration, dashboard behavior and responsive browser interactions. Coverage measures app only. The three fixture tickets share synthetic state and cannot establish real-world accuracy. Use a held-out time period, independent expert labels and per-service safety limits for pilot evaluation.
