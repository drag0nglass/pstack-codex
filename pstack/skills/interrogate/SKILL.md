---
name: interrogate
description: "Adversarially review a design or code change for defensively relevant failure modes."
---

# Interrogate

Define the claim under review and limits. Use independent review angles for behavior, data and operations; delegate only within authorization. Treat speculative findings as hypotheses. Confirm with source evidence or a benign behavioral check. Report severity, impact, file pointer, and a concrete correction for each supported finding; report unresolved questions separately.

Use the [agent role guidance](../poteto-mode/references/roles.md) for independent reviews.

## Run a defensive review

Write the exact decision or change under review, which claims would block it, and the evidence needed. Assign different lenses to independent readers when authorized: domain invariants, callers and data, product failures, and operational consequences. Use configured GPT seats and read-only scopes. Run the lenses locally when delegation is unavailable.

For each candidate finding, identify trigger, scope, observed impact and the first wrong assumption. Confirm what the code does with static evidence or an authorized benign check, and discard speculation. Rank findings by concrete impact. State what would make a remaining unverified hypothesis testable.
