---
name: create-formal-verification-skill
description: "Create a project skill that checks an important invariant of a stateful or concurrent system."
---

# Create formal verification skill

Choose a small model with a clear code boundary and name its assumptions, actions and properties. Use the project's established checker if suitable. Pin the input and run a known violation and a known valid case when feasible. Write a project-local skill with the command, limits, interpretation of results and how to replay a counterexample. A model check covers the model and its stated bounds.

Use [Statechart](../statechart/SKILL.md) when the chosen model is TLA+.

## Choose a meaningful proof target

Start with the invariant whose failure costs the most. Write the boundary between the model and implementation, what is abstracted away, and what variables and transitions witness each rule. Choose a checker that fits the project and can run reproducibly.

Create a small executable proof or model, its assumptions and a checked command. Exercise a known-good case and an intentional violation. If modeling TLA+, use [Statechart](../statechart/SKILL.md) to inspect a replayable trace. Include a manual or automated comparison with the real application and cap the state space or search budget. A clean result applies to the stated model and bounds.
