# Render the chart

Keep the Mermaid file as the editable source. To produce an SVG for a chat or review, use the included renderer with Node:

```sh
node <skill-dir>/scripts/render.mjs model-chart/chart.mmd
```

The command writes `chart.svg` beside the input. Pass a second path to choose another output. It refuses to replace an existing file. Inspect the result at the presentation size. If the chart exceeds renderer limits, show the model report and the Mermaid text, or narrow the model before checking again.

For Lean, use `lemmas.mmd` to show theorem dependencies. Use `proof.mmd` when available to show the proof steps.

```sh
node <skill-dir>/scripts/render.mjs main-proof/lemmas.mmd
```

The SVG uses bundled Pele 1.9.0. The theme preserves the colors for TLA+ rule violations and Lean proof findings. It adapts to light and dark viewers.
