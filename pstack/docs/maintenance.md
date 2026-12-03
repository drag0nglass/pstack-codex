# Maintain pstack

[简体中文](maintenance.zh-CN.md)

Run the commands in this guide from the folder that contains `plugin.json`. Keep the plugin name and existing skill names stable. These names identify the plugin and its skills in Codex.

## Change a skill

1. Edit its `SKILL.md` file. Describe when to use the skill and what result it gives.
2. Check the other skills that link to it. Update those links or steps if the behavior changes.
3. Update `tools/compatibility.json` when you add a skill, a workflow, or a required file.
4. Set the release version in `plugin.json`. Run the package checks.

   ```sh
   python3 tools/check_package.py --write-catalog
   python3 tools/check_package.py
   ```

## Check installation

Run `python3 tools/smoke_install.py`. This checks installation and updates with a separate Codex configuration.

For a Statechart change, set `TLA2TOOLS` to the local JAR file and run the next command. Install Java and Node first. Set `JAVA` to the Java executable if it is outside your command search path.

```sh
TLA2TOOLS=/path/to/tla2tools.jar python3 tools/smoke_install.py --statechart
```

To check Lean proofs through the installed skill, install Lean 4.34.1 with Lake. Set `LEAN_SYSROOT` to the toolchain directory.

```sh
LEAN_SYSROOT=/path/to/lean python3 tools/smoke_install.py --lean
```

For a change to how a skill starts, try a request that should use the skill. Then try a similar request that should use a different skill. Check which skill starts and inspect the result.

## Run the tests

Use a temporary copy of the package. Use Python 3.11 or later. Use Bun for the pull request watcher tests. Use Node 22.18 or later in the 22 series, or Node 23.6 or later. The TLC comparison tests need a Java Development Kit (JDK) to run Java source files.

```sh
PSTACK_FFMPEG=/path/to/ffmpeg python3 tools/smoke_tools.py
bun test skills/poteto-mode/scripts/watch-pr
npm ci --prefix tools/test-deps
tools/test-deps/node_modules/.bin/tsc --project tools/test-deps/tsconfig.json
PSTACK_TEST_DEPS="$PWD/tools/test-deps" TLA2TOOLS=/path/to/tla2tools.jar \
  LEAN_SYSROOT=/path/to/lean \
  node --test skills/statechart/scripts/test/*.test.ts
```

Use an FFmpeg build with libass and libx264 for the video test. The Python tests use a local web server and sample GitHub responses. The npm packages are for tests.

Use a test account or test project to check a change that writes to another service or runs on a schedule. Check the installed version in a new Codex chat before publication.
