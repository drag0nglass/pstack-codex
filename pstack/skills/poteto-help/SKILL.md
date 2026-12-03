---
name: poteto-help
description: "Find the pstack skill or playbook that fits an engineering task, or help the user get started with pstack."
---

# Poteto Help

Identify the job the user wants to do. Recommend a single first step and give a concrete example prompt.

- Start with [Poteto Mode](../poteto-mode/SKILL.md) for an end-to-end task, or [Figure It Out](../figure-it-out/SKILL.md) for a broad task with an uncertain approach.
- For code understanding, use [How](../how/SKILL.md) for execution, [Why](../why/SKILL.md) for rationale, or [Teach](../teach/SKILL.md) for both.
- Use [Architect](../architect/SKILL.md) to choose an interface, [Blast Radius](../blast-radius/SKILL.md) to check affected callers, or [Interrogate](../interrogate/SKILL.md) to challenge a design.
- Use [Statechart](../statechart/SKILL.md) to check a TLA+ model or explain a Lean 4 proof, [Create Verification Skill](../create-verification-skill/SKILL.md) for a repeatable product check, or [Ketchup](../ketchup/SKILL.md) to summarize recent progress.
- Use [Set Up pstack](../setup-pstack/SKILL.md) for session or role settings. The [skill catalog](../../docs/skills.md) lists all entry points.

The skill picker can invoke a specific pstack skill. A direct prompt can name the plugin and workflow in natural language. When the current client lacks the requested capability, describe the available fallback.

The [prompting guide](references/prompting.md) explains how to start and recover a run. The [recipes](references/recipes.md) combine skills for common tasks.
