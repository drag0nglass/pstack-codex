---
name: statechart
description: "Check a TLA+ state model with TLC, draw the reachable behavior in Mermaid, and explain counterexamples."
---

# Statechart

Use a small TLA+ model to show states a reader can recognize and the actions that connect them. List what the model assumes and which rules it checks.

1. Write a `.tla` spec and adjacent `.cfg` in a scratch directory. Model the observable rules as invariants or temporal properties. Give actions meaningful names and account for legitimate terminal states when checking deadlock.
2. Use the [local command](scripts/statechart) with a compatible Java runtime and a local TLC 1.7.4 jar. Set `TLA2TOOLS` to its path and optionally set `JAVA`. The command uses Node, Bun, or Deno and does not fetch tooling. Run only trusted executable view modules.
3. Read `report.md` and `tlc.out`. When present, inspect `chart.mmd` and show meaningful labels, rule violations, and the shortest paths found. Explain any exploration bounds, hidden states and rules the tool could not check.
4. When the spec models live code, replay representative paths against the supported product boundary with benign inputs. Report differences between the model and the implementation. If the client lacks the runner, deliver the model and a reproducible command and mark the result as unverified.

```sh
TLA2TOOLS=/path/to/tla2tools.jar <skill-dir>/scripts/statechart Model.tla --out model-chart
```

By default the runner finds `Model.cfg` next to the spec. Pass `--config FILE` to override it, and `--view FILE` to supply a local JavaScript or TypeScript module. Its `state(vars)` can return a label, an array of nested labels, or an object with labels for separate regions. Optional exports are `step(action, from, to)`, `group(vars)`, `colors`, and `title`. Keep labels tied to observable behavior.

Use named actions in `Next` so the tool can distinguish transitions. A valid terminal state can have an explicit terminal action with unchanged variables. TLA+ sequences reach the view as objects with keys starting at one, and sets reach it as arrays. Keep view functions deterministic. Use `step` labels for user actions and outcomes. In a regions chart, the renderer can infer conditions on other regions, so preserve those generated conditions when grouping arrows. Use `null` only for steps the reader can omit while keeping reachable states, exits and every counterexample path visible.

The command exits 0 when the rules pass, 1 when it finds a violation, and 2 on a tool or input error. Above 500 distinct states, it draws only counterexample paths. A large run with no violation can finish without a diagram. An incomplete check is visible in the report. Read the CLI usage for output and signal details.

The report distinguishes `breaks` for a bad state from `mayBreak` for a label that combines good and bad states. A constraint can cut off exploration beyond a boundary, and symmetry can combine model states into one state. Report those assumptions and any unverified rules. When the chart omits a path that TLC found, use the named `tlc-RULE.out` trace alongside the report.

To share an image, run the [bundled SVG renderer](references/render.md). Include the Mermaid source and the shortest observed path for each broken rule. Mark rules TLC could not check, and state any collapsed states or excluded transitions.
