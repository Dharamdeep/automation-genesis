# Security boundary

Local synthetic demonstration only. Keep the API, dashboard and sidecar on loopback. The reviewer bearer secret protects decisions only. Other endpoints are local development interfaces. Never put secrets, customer records, signing keys or private evidence in Git or docs.

The built-in policy, application and deployment configuration are trusted. Two independent keys establish two signatures. Separate humans and key custody require organizational controls. The SQLite journal detects accidental changes but a database owner can rewrite history.

Before a pilot, isolate worker identities, enforce SSO and per-resource authorization, restrict network egress, use a managed signing service, protect builds and audit storage, and validate external rollback and emergency stops. Start with read-only shadow traffic. Report issues privately to the repository owner using synthetic reproductions.
