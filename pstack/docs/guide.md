# Use pstack in Codex

[简体中文](guide.zh-CN.md) · [Local installation](../README.md)

In a new chat, select a skill or type its name. Tell Codex what to check and what result you expect. Add the file, command, or example that Codex can use.

## Choose a skill

| Task | Skill | What Codex does |
| --- | --- | --- |
| Fix a failing test or build a feature | [Poteto Mode](../skills/poteto-mode/SKILL.md) | Investigates the problem, makes the requested change, and checks it. |
| Explain code | [How](../skills/how/SKILL.md) | Follows a request through the code and points to the relevant files. |
| Review a change | [Blast Radius](../skills/blast-radius/SKILL.md) | Finds code, data, and tests that the change can affect. |
| Compare two designs | [Arena](../skills/arena/SKILL.md) | Checks the designs against the same examples and reports the differences. |
| Check a pull request | [Watch a pull request](../skills/poteto-mode/references/delivery.md#watch-a-pull-request) | Reports its status, reviews, and test results. |
| Get a progress update | [Ketchup](../skills/ketchup/SKILL.md) | Reports what changed, what passed, and what decisions remain. |
| Save your work preferences | [Automate Me](../skills/automate-me/SKILL.md) | Creates or updates a skill with your confirmed preferences. |

See the [skill list](skills.md) for all names. Ask [Poteto Help](../skills/poteto-help/SKILL.md) when you are unsure which skill to choose.

## Give Codex a useful example

To investigate a failing test, enter this message.

```text
$pstack:poteto-mode The checkout test fails when the cart is empty.
Find the cause. Fix it and run the same test again.
```

To ask for a review, enter this message.

```text
$pstack:blast-radius Review the change to the order status field.
List the code and data it can affect. Keep the files read-only.
```

For work that takes longer, ask Codex to keep a [record of important decisions](../skills/show-me-your-work/SKILL.md). Give Codex a result it can use to decide when to stop.

## Optional tools

The plugin uses the model selected in the current chat. Features that use other agents, apps, or schedules depend on the tools and permissions in your Codex client.

| Feature | Requirements |
| --- | --- |
| [Pull request watcher](../skills/poteto-mode/references/delivery.md#watch-a-pull-request) | GitHub CLI (`gh`) with read access, plus Node or Bun. |
| [Statechart](../skills/statechart/SKILL.md) | A supported JavaScript runtime. For TLA+, use Java and a local TLC 1.7.4 JAR. For Lean proofs, use Lean 4.34.1 with Lake. |
| [Ketchup Video](../skills/ketchup-video/SKILL.md) | Python and an FFmpeg build with subtitle and H.264 support. |
| [Benny issue workflow](../skills/setup-benny/SKILL.md) | Python and access to the report source and issue tracker you select. Scheduled runs need automation support. |
| [Local action panel](../skills/make-bot-ui/SKILL.md) | Python and a local web browser. |

The pull request watcher reads GitHub status. Actions that change an external service use the permissions you grant.

To explain a Lean proof, give Codex the file path and theorem name. Statechart draws the lemma dependencies and, when the theorem uses tactics, the proof steps. Read the report for gaps such as `sorry` and dependencies such as custom axioms. Use a trusted copy of the project because Lake can write build files.

## If a skill does not appear

1. Run `codex plugin list` in a terminal. Check that pstack is installed.
2. Restart the desktop app. Open a new Codex chat.
3. Check whether your workspace permits local or Git plugins. If the skill appears but cannot run a command, check the requirements for that feature.
