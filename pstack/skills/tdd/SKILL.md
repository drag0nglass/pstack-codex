---
name: tdd
description: "Use a failing behavioral test to guide a bug fix or feature when the user asks for TDD."
---

# TDD

## Run a behavior check

Use this workflow when explicitly requested or when a change has an obvious, cheap regression target and project guidance permits adding it. Identify the user-visible behavior and the smallest stable boundary. Run the check before the fix and verify the expected failure, then implement the smallest change that makes it pass. Rerun the normal path and only then refactor.

If a failing automated check would require a broad harness, use an equivalent narrow reproducible observation when possible. Report what failed, what now passes, and evidence for both.
