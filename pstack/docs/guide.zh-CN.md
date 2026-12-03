# 在 Codex 中使用 pstack

[English (US)](guide.md) · [本地安装](../README.zh-CN.md)

新建一个对话，选择技能或输入技能名。告诉 Codex 要检查什么，以及你希望看到什么结果。附上可用的文件、命令或示例。

## 选择技能

| 你想做什么 | 技能 | Codex 会做什么 |
| --- | --- | --- |
| 修复失败的测试或开发功能 | [Poteto Mode](../skills/poteto-mode/SKILL.md) | 调查问题，按要求修改代码，然后检查结果。 |
| 了解代码如何运行 | [How](../skills/how/SKILL.md) | 沿着代码追踪一次请求，指出相关文件。 |
| 审查改动 | [Blast Radius](../skills/blast-radius/SKILL.md) | 找出这次改动可能影响的代码、数据和测试。 |
| 比较两个设计 | [Arena](../skills/arena/SKILL.md) | 用相同的示例检查两个设计，并报告差异。 |
| 查看拉取请求（PR） | [PR 监看](../skills/poteto-mode/references/delivery.md#watch-a-pull-request) | 报告请求状态、审查意见和测试结果。 |
| 了解进展 | [Ketchup](../skills/ketchup/SKILL.md) | 报告有哪些变化、哪些检查通过、还有哪些决定待做。 |
| 保存自己的工作习惯 | [Automate Me](../skills/automate-me/SKILL.md) | 根据你确认的习惯，创建或更新一个技能。 |

[技能列表](skills.md)列出全部名称。如果不知道选哪个，可以问 [Poteto Help](../skills/poteto-help/SKILL.md)。

## 给 Codex 一个具体示例

要排查失败的测试，可以输入以下消息。

```text
$pstack:poteto-mode 购物车为空时，结账测试失败。
找出原因。修复后重新运行同一项测试。
```

要审查改动，可以输入以下消息。

```text
$pstack:blast-radius 审查订单状态字段的改动。
列出它可能影响的代码和数据。请以只读方式检查。
```

如果任务耗时较长，可以让 Codex [记录重要决定](../skills/show-me-your-work/SKILL.md)。请给出一个可检查的完成条件。

## 可选工具

插件使用当前对话中选择的模型。需要其他代理、连接应用或定时运行的功能，取决于 Codex 客户端提供的工具和权限。

| 功能 | 需要什么 |
| --- | --- |
| [PR 监看](../skills/poteto-mode/references/delivery.md#watch-a-pull-request) | 有读取权限的 GitHub 命令行工具（`gh`），以及 Node 或 Bun。 |
| [状态图](../skills/statechart/SKILL.md) | 受支持的 JavaScript 运行环境。检查 TLA+ 模型时，需要 Java 和本地 TLC 1.7.4 JAR 文件。分析 Lean 证明时，需要 Lean 4.34.1 和 Lake。 |

如需解释 Lean 证明，请向 Codex 提供文件路径和定理名。状态图技能会绘制引理依赖图。如果定理使用了 tactic，还会绘制证明步骤图。查看报告，可以找到 `sorry` 等证明缺口及自定义公理等依赖。请使用可信项目的临时副本，因为 Lake 可能写入构建文件。
| [进展视频](../skills/ketchup-video/SKILL.md) | Python，以及支持字幕和 H.264 的 FFmpeg。 |
| [Benny 问题处理](../skills/setup-benny/SKILL.md) | Python，以及你选定的问题来源和问题跟踪系统的访问权限。定时运行需要客户端支持自动化。 |
| [本地操作面板](../skills/make-bot-ui/SKILL.md) | Python 和本地浏览器。 |

PR 监看仅使用 GitHub 的读取权限。更改外部服务的操作需要你授予相应权限。

## 如果找不到技能

1. 在终端运行 `codex plugin list`，确认 pstack 已安装。
2. 重启桌面应用。新建一个 Codex 对话。
3. 查看工作区是否允许从本地或 Git 安装插件。如果技能已出现但命令无法运行，请检查该功能的工具要求。
