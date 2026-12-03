# pstack for Codex

[简体中文](README.zh-CN.md)

pstack is a set of skills for software work in Codex. Use it to investigate a bug, review a change, or check that code works. A skill gives Codex a set of steps for a task.

## Install

Use a Codex version that supports `codex plugin`. Run these commands once in a terminal.

```sh
codex plugin marketplace add drag0nglass/pstack-codex
codex plugin add pstack@pstack-codex
```

The first command adds this repository to the plugin list. The second command installs pstack. Restart the ChatGPT desktop app if it is open. Open a new Codex chat and look for `pstack` in the skill picker.

For local installation, download the plugin ZIP from [GitHub Releases](https://github.com/drag0nglass/pstack-codex/releases). Then follow the [local installation steps](pstack/README.md#install-from-a-local-folder). You can also use those steps with the `pstack` folder in a copy of this repository.

## Try a skill

| What you want to do | What to enter in Codex |
| --- | --- |
| Find the cause of a failing test | `$pstack:poteto-mode Find the cause of this failing test. Run the test again after the fix.` |
| Check what a change can affect | `$pstack:blast-radius Find the code and data that this change can affect.` |
| Get a short update | `$pstack:ketchup Tell me what changed and which decisions need my input.` |
| Understand a Lean 4 proof | `$pstack:statechart Draw the dependencies of Demo.main in Example.lean and explain any proof gaps.` |

The [user guide](pstack/docs/guide.md) explains how to choose a skill, what tools it can use, and what results to expect. The [skill list](pstack/docs/skills.md) gives all skill names.

## Update

```sh
codex plugin marketplace upgrade pstack-codex
codex plugin add pstack@pstack-codex
```

Restart the desktop app if it is open. Start a new chat to use the updated skills.

## Credits and license

Lauren Tan created pstack. Read the [original README](https://github.com/cursor/plugins/blob/eb55343ae3a4756eb49fee9367d1e870992414b4/pstack/README.md) for the original project and its examples. Use the installation steps on this page for Codex.

pstack uses the [MIT License](LICENSE).
