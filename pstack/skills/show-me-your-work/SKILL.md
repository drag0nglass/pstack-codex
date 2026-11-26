---
name: show-me-your-work
description: "Maintain a reviewable local decision log for a long, unattended, or multi-phase task."
---

# Show Me Your Work

Create one record for each consequential choice, failed assumption, or acceptance check. Capture the choice, rationale, evidence and result while the context is fresh. Use project-relative pointers where possible. Never record secrets, private transcript dumps or unrelated data.

Choose a scratch file when the trail is only useful during the current session. Place the log in the project only when the user wants it included. When shell and Python are available, append a record with the [logging script](scripts/log.py):

```sh
python3 <skill-dir>/scripts/log.py decisions.tsv --decision 'Keep one writer' --why 'Two workers share the same key' --evidence 'unit/check.py' --result 'Confirmed in the retry test'
```

Without shell access, keep equivalent records in the current artifact or chat. Summarize the few decisions a reviewer needs in the handoff and link to the trail when useful.

Use the [TSV header](references/decision-log-template.tsv) when creating a log by hand. Restart a long task from the last proven row and a fresh check of its active branch or run.
