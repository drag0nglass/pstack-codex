---
name: poteto-mode
description: "Use when the user asks for Poteto Mode or wants pstack to carry an engineering task through design, implementation, and verification."
---

# Poteto Mode

Apply this workflow to the requested task. Follow the current project instructions and the client's permissions.

1. State the intended result and the most direct way to prove it. For an existing codebase, inspect the current behavior and the closest callers before choosing a design.
2. Choose one route from the [engineering playbook](references/engineering.md) or the [delivery playbook](references/delivery.md). Read the relevant section and any specific skill it names. Keep its verification gates in the current plan. Switch routes when new evidence changes the task. For a cross-cutting task without a fit, use [Figure It Out](../figure-it-out/SKILL.md).
3. Start with the current GPT model and effort. If delegation is authorized and available, follow the [roles and handoff guidance](references/roles.md). The main chat owns the final diff and verification.
4. Make reversible choices from evidence and keep the work moving. Before a consequential external action, confirm that the task and project instructions authorize that specific action.
5. Run the smallest check that proves each change through its intended entry point. Keep a [decision trail](../show-me-your-work/SKILL.md) for work the user will review after stepping away.
6. Report the outcome, evidence, and material limits. Name each principle that materially changed a decision and say what it changed. Read the linked skill before applying it.

## Route by the work

| Trigger | Read before proceeding |
| --- | --- |
| A reversible fork that an experiment can settle | [Prototype](references/engineering.md#prototype) |
| Coding across a function or module boundary | [Architect](../architect/SKILL.md) |
| Independent work items, competing implementations, or a contested choice | [Swarm](../swarm/SKILL.md), [Arena](../arena/SKILL.md), or [Interrogate](../interrogate/SKILL.md), respectively |
| Editing prose, writing docs or preparing a PR description | [Unslop](../unslop/SKILL.md) and, for lasting documentation, [Technical Writing](../technical-writing/SKILL.md) |
| Reviewing code before a handoff | [No Comments](../no-comments/SKILL.md) for comment quality and [Blast Radius](../blast-radius/SKILL.md) for affected callers, plus the project's review checks |
| Measuring a number, showing a user flow, or testing a CLI | [Benchmark Checklist](../benchmark-checklist/SKILL.md) for numbers. Use the actual client UI, browser, or executable for the behavior |
| Checking or landing a PR | [Watch a pull request](references/delivery.md#watch-a-pull-request) or [Ship](references/delivery.md#ship) |
| Long or unattended work | [Show Me Your Work](../show-me-your-work/SKILL.md) for durable checkpoints |

Use the [principle index](references/principles.md) to select the rule for the decision at hand.
