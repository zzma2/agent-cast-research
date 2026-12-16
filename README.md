# Agent Cast Research

**简体中文** · [English](README.en.md)　｜　[安装](#在-mac-上安装完整工作流) · [操作手册](docs/GUIDE.md) · [科研示例](docs/RESEARCH.md) · [安全与隐私](SECURITY.md)

让 **Cage 内的 Claude Code** 与 **Mac 本机的 Codex 和 Gemini** 协作。想听听另一种思路，可以让 Claude 在当前对话中征求意见。需要换人改文件时，打开菜单栏里的 **Cast Meter**，把同一个项目交给下一位助手。

这套工作流面向在中国内地等地区通过 Cage 使用 Claude 的科研人员和开发者。三家都可以独立主持项目。默认由 Claude 主持，选 Codex 或 Gemini 时无需启动 Cage。

## Cast Meter

点击菜单栏的「额度」查看三家账号的剩余额度、重置时间和最近的 Agent Cast 用量。右键点击「额度」直接打开「项目接手」。

<p align="center">
  <a href="docs/images/quota-zh.png"><img src="docs/images/quota-zh.png" width="334" alt="中文额度面板，显示三家账号的 5 小时和 7 天剩余额度、重置时间及近 7 天用量"></a>
  <a href="docs/images/handoff-zh.png"><img src="docs/images/handoff-zh.png" width="438" alt="中文项目接手窗口，查看 ScoreCheck 进度和下一步，准备从 Claude 切换到 Codex"></a>
</p>

*点击截图可放大。项目、额度、时间和用量均为虚构数据。*

图中 Claude 的 5 小时额度还剩 **6%**。研究者准备将项目交给 Codex，继续核对表 2 的均值。接手窗口列出了已验证的记录、相关文件和下一步要运行的脚本。

## 咨询和接手有什么区别

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.svg">
  <img src="docs/workflow.svg" width="1060" alt="Cage 内的 Claude 经逐次批准后，通过 Agent Cast 咨询本机的 Codex 或 Gemini。换人修改文件时，先停止写入，再交接同一目录。">
</picture>

- **咨询**　直接告诉 Claude 需要什么。可以点名助手，也可以让 Claude 判断是否需要协作。每次在 Cage 核对接收方和任务文字，选择「仅允许这一次」。Agent Cast 将回复带回原对话。普通咨询不修改项目，也不会自动发送整个目录。
- **接手**　由你选择下一位主写者。接手方可以读取项目目录中的文件和已保存的进度。聊天记录和临时附件不会自动转交。一次只让一家写入。

### 用菜单栏交接项目

1. **选项目。** 点「新建项目」并选择主持人，或[接入已有的 OneDrive 项目](docs/GUIDE.md#项目目录与-onedrive)。把共用文件直接放入项目目录。使用 Claude 时只向 Cage 登记核对过的项目子目录。
2. **停下原任务。** 保存文件并确认原客户端停止写入，再点「结束桌面接手」或退出接手终端。若额度突然用完，刷新后查看最近的文件变化。文件变动只能提示需要核对的内容，不能证明测试通过。
3. **继续工作。** 选下一位助手，点「复制接手语」，再点「交给…」。在新客户端核对项目目录，粘贴并发送。工具会读取 `PROGRESS.md` 和 `WRITER.md`，无需额外调用模型总结。

换 Mac 前，先结束接手，等两端 OneDrive 同步完成后再刷新。占用标记依赖同步，不能防止两台电脑同时离线修改。

### 三家怎样协作完成一次论文返修

审稿人想知道，性能提升是否只来自少数随机种子，额外训练时间是否值得。可以先把问题交给 Claude。

> 最多能补跑 10 次训练。请盘点已有结果，先拟一份方案，再请 Gemini 独立设计对照实验。比较两份方案，等我确认后再开始训练。

| 助手 | 适合承担的工作 | 复核重点 |
|---|---|---|
| Claude | 统筹实验，设计图表，对照原始记录审阅结论 | 图、表和正文中的数字是否一致 |
| Codex | 接手代码，按种子配对运行实验，补充测试 | 数据划分、失败记录、缺失配对和计时方式 |
| Gemini | 提出备选方案，根据已核验的结果起草回复 | 推测与证据是否区分清楚 |

只需要修改一段图注时，让一家完成即可。[完整返修示例](docs/RESEARCH.md#论文返修中的三家协作)提供各阶段可复制的指令和验收清单。

## 在 Mac 上安装完整工作流

准备 Xcode Command Line Tools、[Cage](https://claude-cage.com/)、[Codex CLI](https://developers.openai.com/codex/cli/) 和 [Antigravity CLI](https://antigravity.google/docs/cli/overview)。Claude 只在 Cage 内登录。Codex 和 Gemini 分别使用 Mac 上的客户端和账号。

将仓库放在云盘外，在仓库根目录运行以下命令。应用需要读取仓库中的脚本，构建后请将它留在原处。

```sh
/usr/bin/python3 -I -B configure.py
./meter/build.sh
open "./Cast Meter.app"
```

Cast Meter 启动时跟随 macOS 首选语言，支持简体中文和英文。要在登录 Mac 时自动打开，运行 `/usr/bin/python3 -I -B configure.py --login-item`。Claude 额度查询需要 Cage 默认工作目录为已登记且为空的 `~/.claude-cage-downloads`。

### 接入 Claude 原生对话

如需从 Claude 对话中按需咨询其他助手，先检查[插件源码](native/agent-cast/server.py)和[权限声明](native/agent-cast/plugin.json)，再安装插件。

```sh
/usr/bin/python3 -I -B configure.py --install-plugin
```

在 Cage 中启用 Agent Cast，保留逐次确认。打开新的 Claude Code 会话或重新连接 `computer`，确认可以找到 `agent_cast`。只有 Cage 内的 Claude 可以通过这个插件派活。[查看使用方法与权限边界](docs/GUIDE.md#按需派活)

### 不使用 Claude 时如何交接

直接选择 Codex 或 Gemini 主持项目即可。若不用面板，先在 `PROGRESS.md` 写下已核验的进展、下一步和相关文件路径。停止写入后，用另一家打开同一目录继续。

## 离线运行示例

用 Python 3.9 或更高版本运行以下命令，无需登录模型账号。

```sh
/usr/bin/python3 -I -B examples/research/analyze.py
/usr/bin/python3 -I -B tests/run.py
```

第一条命令复算截图中的[示例数据](examples/research/scores.csv)。4 条记录中有 1 条空白，保留 0.80、0.90 和 0 后，均值为 **0.5667**。第二条命令运行离线测试。[预期结果](examples/research/expected.json) · [验证范围](docs/GUIDE.md#验证范围)

## 来源与许可

协作方法参考数字生命卡兹克的[三模型协作指南](https://x.com/Khazix0918/status/2124680457623425334)和 [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast)。本项目按 [MIT 许可证](LICENSE) 开源。[上游代码、技术参考与致谢](NOTICE.md)
