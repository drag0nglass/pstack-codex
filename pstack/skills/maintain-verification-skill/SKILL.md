---
name: maintain-verification-skill
description: "Audit a project's verification skill and feature map against running behavior."
---

# Maintain verification skill

Review the feature inventory and source for drift. Exercise each in-scope flow using the project driver or client tools in a disposable environment. Link each proposed documentation or driver correction to an observed discrepancy. Preserve valid checks and distinguish a broken product flow from a stale verification step.

## Audit the inventory against the real product

Identify the last verified revision and changed features. For each entry, compare current source and user-visible behavior with the recorded steps and expected results. Assign independent source reads only if available and authorized. Keep one driver per shared test environment or split isolated environments.

Exercise the inventory through the normal product surface. Classify each mismatch as a product defect, stale test instruction, obsolete feature or inaccessible prerequisite. Preserve still-valid expected behavior. Patch only verified instructions, fixture or driver drift in scope, then rerun those flows and report any remaining blockers.
