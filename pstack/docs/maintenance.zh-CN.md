# 维护 pstack

[English (US)](maintenance.md)

在包含 `plugin.json` 的文件夹中运行本指南中的命令。请保留插件名和已发布的技能名。Codex 用这些名称识别插件和技能。

## 修改技能

1. 编辑技能的 `SKILL.md`。说明何时使用该技能，以及它会给出什么结果。
2. 查看链接到该技能的其他技能。如果行为有变化，请更新相关链接或步骤。
3. 新增技能、工作流程或必需文件时，更新 `tools/compatibility.json`。
4. 在 `plugin.json` 中设置发布版本。运行检查命令。

   ```sh
   python3 tools/check_package.py --write-catalog
   python3 tools/check_package.py
   ```

## 检查安装

运行 `python3 tools/smoke_install.py`。该命令使用单独的 Codex 配置检查安装和更新。

如果改动涉及状态图，请先安装 Java 和 Node。把 `TLA2TOOLS` 设为本地 JAR 文件的路径，再运行以下命令。如果终端找不到 Java，请把 `JAVA` 设为 Java 可执行文件的路径。

```sh
TLA2TOOLS=/path/to/tla2tools.jar python3 tools/smoke_install.py --statechart
```

如需通过已安装的技能检查 Lean 证明，请安装 Lean 4.34.1 和 Lake。把 `LEAN_SYSROOT` 设为工具链目录。

```sh
LEAN_SYSROOT=/path/to/lean python3 tools/smoke_install.py --lean
```

如果改动涉及技能的启动条件，请先试一个应当使用该技能的请求。再试一个相似但应当使用其他技能的请求。确认启动了哪个技能，并检查结果。

## 运行测试

请使用插件包的临时副本。使用 Python 3.11 或更高版本。PR 监看测试需要 Bun。Node 可使用 22.18 起的 22 系列，或 23.6 及更高版本。TLC 对照测试需要 Java 开发工具包（JDK）来运行 Java 源文件。

```sh
PSTACK_FFMPEG=/path/to/ffmpeg python3 tools/smoke_tools.py
bun test skills/poteto-mode/scripts/watch-pr
npm ci --prefix tools/test-deps
tools/test-deps/node_modules/.bin/tsc --project tools/test-deps/tsconfig.json
PSTACK_TEST_DEPS="$PWD/tools/test-deps" TLA2TOOLS=/path/to/tla2tools.jar \
  LEAN_SYSROOT=/path/to/lean \
  node --test skills/statechart/scripts/test/*.test.ts
```

视频测试需要支持 libass 和 libx264 的 FFmpeg。Python 测试使用本地网页服务器和示例 GitHub 响应。npm 安装的是测试用的软件包。

如果改动会写入其他服务或定时运行，请用测试账户或测试项目检查。发布前，打开新的 Codex 对话，确认已安装的版本。
