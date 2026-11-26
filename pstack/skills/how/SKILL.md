---
name: how
description: "Explain how a subsystem works or where a change should live."
---

# How

Start from the relevant entry point and follow one real request through functions, data, effects and returned behavior. Cite the files or symbols that establish the path. Draw a small diagram when it makes ownership or timing clearer. Mark inferences and point to the layer responsible for the behavior.

## Trace an example

Identify the entry point, the owner of each state change and the effect a real caller sees. Follow specific files and symbols through the normal path and one meaningful edge case. If there are two plausible owners, show the point at which their responsibilities diverge.

Use a small sequence diagram when it makes timing or data flow clearer. Cite the code that establishes the explanation. Offer the likely layer for a new behavior when asked and use [Why](../why/SKILL.md) for rationale.
