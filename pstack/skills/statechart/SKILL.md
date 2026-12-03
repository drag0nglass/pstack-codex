---
name: statechart
description: "Check a TLA+ state model with TLC or explain a Lean 4 proof. Draw Mermaid diagrams of reachable states, lemma dependencies, and proof steps."
---

# Statechart

Use the [local command](scripts/statechart) with Node, Bun, or Deno. Run it with a `.tla` file to check a state model, or with a `.lean` file and a theorem name to explain a proof. Use a new or empty output folder.

## Check a TLA+ model

Use a small TLA+ model to show states a reader can recognize and the actions that connect them. List what the model assumes and which rules it checks.

1. Write a `.tla` spec and adjacent `.cfg` in a scratch directory. Model the observable rules as invariants or temporal properties. Give actions meaningful names and account for legitimate terminal states when checking deadlock.
2. Use a compatible Java runtime and a local TLC 1.7.4 JAR file. Set `TLA2TOOLS` to the JAR path. Set `JAVA` if Java is outside your command search path. Run only trusted view modules.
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

## Explain a Lean 4 proof

1. Use a trusted Lean file. For a Lake project, use a temporary copy. Lake can write to `.lake/` and create `lake-manifest.json`.
2. Use Lean 4.34.1 with Lake. Set `LEAN_SYSROOT` to the installed toolchain directory, or put its `bin` directory on `PATH`. The launcher uses local tools. If the project has a `lean-toolchain` file, its version must be `v4.34.1`.
3. Give the full theorem name or a unique dotted suffix. Use `--tactics` to show tactic source inside the proof boxes. Use `--view FILE` to set plain-language labels with a trusted JavaScript or TypeScript module.
4. Read `report.md` for the verdict, axioms, and shortest paths to proof gaps. Show `lemmas.mmd` first. Use `proof.mmd` to explain the individual steps when that file is present. `facts.json` contains the extracted proof data.

```sh
LEAN_SYSROOT=/path/to/lean <skill-dir>/scripts/statechart Example.lean Demo.main --out main-proof
```

Without `--out`, the command writes `<short-theorem>-proof` beside the Lean file. A view can export `title`, `lemma(info)`, `group(info)`, `branch(info)`, and `caseLabel(tag, info)`. A view can hide a clean supporting lemma. The tool preserves the dependency paths and records the hidden count in the report. It rejects a view that hides the target or a finding.

Mermaid uses solid arrows for proof dependencies and dotted arrows for dependencies through definitions. Thick arrows show paths to findings. The lemma graph shows up to 60 nodes and can exceed this limit to preserve paths to findings. The proof tree has a limit of 40 blocks. Use the report for details that the diagrams omit.

Exit code 0 means a closed proof that uses at most `propext`, `Classical.choice`, and `Quot.sound`. Code 1 means the proof has a finding such as `sorry`, a failing tactic, an open goal, native computation, or a custom axiom. Code 2 means the command could not check the input. For example, it rejects an unsupported toolchain or an ambiguous theorem name. Only codes 0 and 1 produce an output folder. Use the normal Lean build to verify the full project.
