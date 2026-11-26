---
name: create-verification-skill
description: "Create a project skill that exercises observable UI, CLI or service behavior."
---

# Create verification skill

Identify the main user flows and the real entry points. Use a disposable environment and known data. Add a compact feature map with setup, action, observable result and cleanup for each flow. Run representative flows on the real product and include an executable driver only when it adds reliability. Document any flow that needs an unavailable capability.

## Build an executable verification path

1. Inspect the product's README, known entry points, existing smoke tests and fixtures. Resolve setup from the repository before asking the user. Identify one observable check per critical flow and the environment, test data and permissions each needs.
2. Create a project-owned skill and a feature map. Use the [example](references/feature-map-example/README.md) for the map structure. Include setup, artifacts, expected observed values, and disposal. Reference real commands rather than inventing a control API.
3. Drive a representative happy path and a way it can fail using the same entry point a user relies on. Check resulting data, UI state or command output. Mark unavailable test surfaces and preserve stable evidence in the project-owned fixture when useful.
4. Hand off the repeatable command and feature map. Use [Maintain Verification Skill](../maintain-verification-skill/SKILL.md) when a later change alters a verified flow.
