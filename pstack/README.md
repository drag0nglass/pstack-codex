# pstack plugin package

[简体中文](README.zh-CN.md)

This package adds skills for software work in Codex. Use a skill to investigate a bug, review a change, or check that code works.

## Install from a local folder

1. Find the folder that contains this README and `plugin.json`. If you downloaded a ZIP file, extract it first.
2. Open a terminal in that folder. Run these commands.

   ```sh
   codex plugin marketplace add .
   codex plugin add pstack@pstack-local
   ```

3. Keep the folder in a fixed location. Codex uses it to find updates.
4. Restart the desktop app if it is open. Open a new Codex chat.

## Use a skill

Select a skill in the skill picker. You can also type its name in your message. For example, enter `$pstack:poteto-mode Find the cause of this failing test.`

Read the [user guide](docs/guide.md) for examples and tool requirements. Find all skill names in the [skill list](docs/skills.md).

## Update a local installation

Update the package files in the registered folder. Run `codex plugin add pstack@pstack-local` again. Restart the desktop app if it is open.

## License

pstack uses the [MIT License](LICENSE). See the [maintenance guide](docs/maintenance.md) to change or test the package.
