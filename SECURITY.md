# Security boundary

Run on loopback with fictional input only. Anyone with local API access can claim the demo identity Ari, read all tickets and trigger writes to synthetic data. There is no authentication, encryption, external approval integration or tamper-proof audit storage. Keep the DB private. Model prompts include ticket text and fictional records. Use a trusted local Ollama endpoint.

A deterministic scope check precedes inference. Text filters are incomplete. Scope and exact postconditions bound model output even if a prompt manipulates classification. Only the operations in app/runtime.py are executable. No arbitrary Python, subprocess, SQL from tickets, network tools or file tools exist in the language. Independent fixtures check postconditions and repeated execution. SHA-256 detects accidental changes and cannot defend against a writer who replaces both data and digest. The local operator and database are trusted.

SQLite serializes writers during model calls. Retries are capped, HTTP timeouts bound individual waits and a deadline prevents late writes. This is unsuitable for untrusted multi-user traffic. Report issues privately to the maintainer with a synthetic reproducer. Never post secrets.
