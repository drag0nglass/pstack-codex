---
name: reproduce-and-fix-issues
description: "Reproduce a confirmed issue, verify an existing fix, or prepare a focused draft when authorized."
---

# Reproduce and fix issues

1. If running from Benny, resolve the original report and validate the verdict identity in the same thread. Use the [Benny runbook](../setup-benny/references/benny.md) to claim the job. Confirm repository, ownership and safe environment before running a product check.
2. Check whether the issue already has an owner or review artifact. Report owned work without overlapping writes. Verify an existing fix at its exact revision using the same discriminating case and normal behavior. Retain the evidence.
3. For a new case, inspect the configured feature map and driver. Reproduce the smallest observable symptom through the real product entry point, twice when feasible. Use disposable state. Record the build, inputs, expected and observed results, and redacted evidence. Distinguish reproduced, not reproduced and blocked.
4. Qualify a fix using the agreed time, complexity, risks and authorization gates. Trace the root cause. Keep the fix bounded and isolated. Verify the old failure, the fix, and a normal path. If the behavior cannot be verified, hand off the evidence.
5. For an authorized draft, use the repository's normal forge workflow and verify the exact revision and returned link. Only the coordinator may post in the original thread within the configured policy. Record the final result, handoff and any scoped cleanup.
