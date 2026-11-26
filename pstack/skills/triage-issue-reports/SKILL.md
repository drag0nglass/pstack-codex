---
name: triage-issue-reports
description: "Classify incoming reports, deduplicate them against the tracker, and prepare or post a scoped verdict."
---

# Triage issue reports

1. Read the original report from the configured channel, freeze the source coordinates, and claim the item through the [Benny runbook](../setup-benny/references/benny.md). If scope cannot be proven or the item is already in progress, report the result without external actions.
2. Read replies, media and observable product evidence. Identify expected and observed behavior, the build and relevant timing. Trace the first useful boundary where the behavior diverges. Mark unconfirmed assumptions.
3. Distinguish bug, performance, feature request, feedback, and reroute. Apply the routing map and search the configured tracker by stable report key and symptom. Use the existing item if it matches. Prepare a tracker draft only when the classification warrants it. Identify an actual feature owner when the route is unclear.
4. Where explicitly authorized, write and verify the tracker record before the thread verdict. If an operation is uncertain, reconcile it by the stable key before retrying. The coordinator alone may post the appropriate terminal marker in the original thread. Report a blocked or preview result when capabilities or permissions are missing.
5. Record the result and inspect at most the agreed follow-up window. Treat a new report or owner request as a separate scoped decision.
