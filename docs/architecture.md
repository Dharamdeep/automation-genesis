# Execution boundaries

```mermaid
flowchart LR
  A[API or Streamlit] --> B[Ticket and snapshot]
  B --> C{Scope and discovery}
  C -->|Known| D[Registry]
  C -->|Primitives| E[Composer]
  C -->|Missing repair| F[Genesis]
  E --> G[Validate plan]
  F --> G
  D --> G
  G --> H[Policy and isolated fixtures]
  H --> I[SQLite savepoint]
  I --> J[Read and verify]
  J -->|Pass| K[Close and register]
  K --> D
  C -->|Deny or approval| L[Exception queue]
  J -->|Fail| M[Rollback]
  M --> L
```

The API and dashboard share app.engine and a SQLite file. A ticket ID is the idempotency key. Processing locks writers, checks for an existing result and reads a snapshot. Discovery matches a structured intent to a unique registry key. Report repair and access composition compile model-generated operation lists into typed steps. The report language supports distinct rows by field, ordering and rebuilding from immutable source. The access language maps profile department to entitlement, and current permissions plus entitlement to an idempotent grant. A missing input aborts execution. A retry can correct an invalid candidate using validation feedback.

Each proposed program supplies a test fixture index. The certifier also exercises all four indices and repeats execution. Independent verification compares every record, including unchanged source and unrelated systems, after writing but before commit. A mismatch rolls back the operation while retaining attempted state for diagnosis. Registry updates, final ticket status and evidence commit together. An exception is terminal for that ticket ID. Submit a new ticket to retry after remediation. Approval requests stay in the exception queue.

The website runs its own JavaScript state machine. Its correction lab is isolated from the simulated registry. The local dashboard uses actual stored capabilities across modes. Reset learning before demonstrating fresh AI synthesis.

## Model output and scheduling

The access composer uses the model's ordered list as preferences. It selects the first ready operation at each step, preserving model order among independent reads. The policy read requires a profile. A grant requires both the policy and current permissions. The scheduler cannot add missing operations. A scope check rejects duplicates and incomplete sets. See the rejected pre-scheduling example for the failure this addresses.

Report programs retain model order exactly. Their transformations run on a private copy, and only the final result can be persisted. Redundant operations are possible. For instance the captured Qwen report program groups by amount, sorts and then regenerates from the trusted source. The first operation alone would lose legitimate transactions. Regeneration restores every source row. The independent check compares IDs, totals, all row data and the entire source before allowing closure.
