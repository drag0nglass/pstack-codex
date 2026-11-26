---
name: setup-pstack
description: "Set up pstack and persist per-role GPT models, reasoning budgets, or review panels for a Codex project."
---

# Set up pstack

Confirm that the plugin appears in the current client's picker. Run a simple Poteto Mode task in a fresh chat. Use [Poteto Help](../poteto-help/SKILL.md) if the user wants an entry point for a specific task.

## Configure roles

1. Read existing project-owned settings before proposing changes. Get selectable GPT models from the current client or ask which confirmed choices to use. Leave a role on inheritance if no supported choice is known.
2. Copy the [role example](references/roles.example.toml) to a user-owned TOML file in the project. Choose the budget or retain inheritance. A role can be a model string or a table such as `{ model = "inherit-parent", reasoning_effort = "high" }`. Each panel entry yields one named profile. Configure the Arena judging pool in preference order. Retain unrelated role choices on updates.
3. Preview with the [configuration command](scripts/configure.py). Pass each non-inherited GPT model confirmed in the client as a separate `--available` argument. Apply with `--write` if the user wants the settings persisted. Open a fresh project chat and inspect the available agents when the client supports them.

```sh
python3 <skill-dir>/scripts/configure.py --project . --config pstack-roles.toml
python3 <skill-dir>/scripts/configure.py --project . --config pstack-roles.toml --write
```

The command manages only pstack-generated agent files under the project's Codex configuration. It previews retirements when a panel gets shorter. Small, medium and large budgets set medium, high and xhigh effort, respectively. `inherit` or a role with `auto` uses the current GPT model. An inherited model can still have a role-specific reasoning effort. If the client rejects a particular model and effort combination, use supported choices or inherit and state the fallback.

If the project has no reproducible product or formal check, use [Create Verification Skill](../create-verification-skill/SKILL.md) or [Create Formal Verification Skill](../create-formal-verification-skill/SKILL.md) when one matches the user's work.
