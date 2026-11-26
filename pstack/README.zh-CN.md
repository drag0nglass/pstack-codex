# pstack 插件包

[English (US)](README.md)

这个插件包为 Codex 提供软件开发技能。你可以选择技能来排查错误、审查代码改动，或检查功能是否正常。

## 从本地文件夹安装

1. 找到同时包含本说明和 `plugin.json` 的文件夹。如果下载的是 ZIP 文件，请先解压。
2. 在该文件夹中打开终端。运行以下命令。

   ```sh
   codex plugin marketplace add .
   codex plugin add pstack@pstack-local
   ```

3. 将文件夹保存在固定位置。Codex 从此处读取更新。
4. 如果桌面应用已打开，请重启。新建一个 Codex 对话。

## 使用技能

在技能选择器中选择一个技能。你也可以在消息中输入技能名。例如，输入 `$pstack:poteto-mode 找出这个测试失败的原因。`

[使用指南](docs/guide.zh-CN.md)提供示例和工具要求。[技能列表](docs/skills.md)列出全部技能名称。

## 更新本地安装

更新已登记文件夹中的插件文件。再次运行 `codex plugin add pstack@pstack-local`。如果桌面应用已打开，请重启。

## 许可证

pstack 使用 [MIT 许可证](LICENSE)。如果要修改或测试插件包，请查阅[维护指南](docs/maintenance.md)。
