---
name: maintain-formal-verification-skill
description: "Reconcile a project's model and formal verification instructions with changes in its implementation."
---

# Maintain formal verification skill

Find changes since the last verified revision. Map changed behavior to model actions, invariants and assumptions. Run the old check to capture evidence, update the model where implementation intentionally changed, and re-run the check. Replay counterexamples at the application boundary and report code defects, model drift and unchecked cases separately.

## Verify that the model still represents implementation

Find the exact revisions that touched modeled behavior. Reproduce the prior result first, then map changed events and effects to the model's transitions and assumptions. Update the model for intended changes without weakening a meaningful invariant to get a passing run.

Rerun with consistent bounds and replay any counterexample at the actual entry point. Label drift, newly discovered code defects, and unsupported cases. Leave the path to rerun and the revision that the resulting model describes.
