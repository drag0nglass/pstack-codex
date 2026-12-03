# 适用于 Codex 的 pstack

[English (US)](README.md)

pstack 是一组为 Codex 提供的软件开发技能。你可以用它排查错误、审查代码改动，或检查功能是否正常。每个技能会告诉 Codex 完成一类任务的步骤。

## 安装

请使用支持 `codex plugin` 命令的 Codex 版本。在终端运行以下命令。

```sh
codex plugin marketplace add drag0nglass/pstack-codex
codex plugin add pstack@pstack-codex
```

第一条命令把此仓库加入插件列表。第二条命令安装 pstack。如果 ChatGPT 桌面应用已打开，请重启。新建一个 Codex 对话，在技能选择器中查找 `pstack`。

如需本地安装，请从 [GitHub 发布页](https://github.com/drag0nglass/pstack-codex/releases)下载插件 ZIP，再按[本地安装步骤](pstack/README.zh-CN.md#从本地文件夹安装)操作。如果你已下载此仓库，也可以使用其中的 `pstack` 文件夹。

## 试用技能

| 你想做什么 | 在 Codex 中输入 |
| --- | --- |
| 找到测试失败的原因 | `$pstack:poteto-mode 找出这个测试失败的原因。修复后重新运行测试。` |
| 检查改动的影响 | `$pstack:blast-radius 找出这次改动可能影响的代码和数据。` |
| 了解进展 | `$pstack:ketchup 告诉我有哪些变化，以及哪些决定需要我来做。` |
| 理解 Lean 4 证明 | `$pstack:statechart 画出 Example.lean 中 Demo.main 定理的依赖关系，并说明证明中是否有缺口。` |

[使用指南](pstack/docs/guide.zh-CN.md)介绍如何选技能、技能可以调用哪些工具，以及你会看到什么结果。[技能列表](pstack/docs/skills.md)列出全部技能名称。

## 更新

```sh
codex plugin marketplace upgrade pstack-codex
codex plugin add pstack@pstack-codex
```

如果桌面应用已打开，请重启。新建一个对话即可使用更新后的技能。

## 作者与许可证

pstack 由 Lauren Tan 创建。[原版 README](https://github.com/cursor/plugins/blob/eb55343ae3a4756eb49fee9367d1e870992414b4/pstack/README.md)保留了原项目的介绍和示例。在 Codex 中使用时，请按本页的步骤安装。

pstack 使用 [MIT 许可证](LICENSE)。
