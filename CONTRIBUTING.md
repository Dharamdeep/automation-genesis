# Contributing
Use Python 3.12 and the README setup. Run ruff format, ruff check, bandit -r app dashboard.py and python -m pytest before proposing a change. New operations need a scoped policy, independent failure tests, an idempotence check and an explicit postcondition. Use synthetic data only. Regenerate deterministic evidence with python -m scripts.capture from the root.
