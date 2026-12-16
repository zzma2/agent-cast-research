# Agent Cast Research

**简体中文** · [English](README.en.md)

**在 Cage 内用 Claude Code 统筹项目，按需与 Mac 本机的 Codex、Gemini 协作。**

这套工作流面向中国内地的科研人员和开发者。改一段代码、润色一封邮件，通常一家就够了。要同时兼顾方案设计、代码实验、图表和写作时，再让三家分工。只有 Claude 在 Cage 内运行，Codex 和 Gemini（通过 Antigravity）使用各自的本机客户端和账号。

**新建项目时可以选择主持人。** 默认由 Claude 主持。选择 Codex 或 Gemini 时，无需先启动 Cage。主持人负责修改文件和记录进度。通过原生插件按需派活仍由 Cage 内的 Claude 发起。

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.svg">
  <img src="docs/workflow.svg" width="1060" alt="对话协作和项目交接流程。Cage 内的 Claude 经你确认后，通过 Agent Cast 调用 Mac 本机的 Codex 或 Gemini，并在原对话汇总回复。交接时先停止原任务，再选一家打开同一项目，按已保存的进度继续。">
</picture>

**直接和 Claude 说。** 你可以自己分工，也可以让 Claude 判断是否需要帮手。普通任务由 Claude 完成，需要第二意见时再请其他模型。每次派活都要在 Cage 核对接收方和内容，确认无误后选择「仅允许这一次」。

> 你先看这两篇论文，请 Gemini 独立想一个对照方案，再让 Codex 检查统计方法。你来核对，最后告诉我哪种方案值得做。

Agent Cast 只发送确认过的任务文字，不自动上传项目。普通咨询不修改文件。明确要求 Codex 生成小段源码时，文件保存在单独目录，核验后再采用。

**Claude 额度用完，或想换一家继续改文件**，用菜单栏的「项目接手」。接手方可以读取整个项目目录。把文件直接放到项目中，一次只让一家写入。聊天记录和对话附件不会自动同步。

[安装工作流](#在-mac-上安装完整工作流) · [接入 Claude 原生对话](#接入-claude-原生对话) · [项目接手](#用菜单栏交接项目) · [操作手册](docs/GUIDE.md) · [隔离与隐私](SECURITY.md) · [来源与致谢](NOTICE.md)

[可选的科研示例](docs/RESEARCH.md#从当前任务开始) · [项目目录与 OneDrive](docs/GUIDE.md#项目目录与-onedrive) · [旧项目升级](docs/GUIDE.md#升级到按需协作)

## 三家模型怎样分工

**为什么由 Claude 居中协调？** [Claude Code 的 harness](https://code.claude.com/docs/en/how-claude-code-works) 负责管理上下文和调用工具。你可以在同一段对话里让 Claude 读取已授权的项目文件、通过 Agent Cast 征求意见，再对照实验记录核验结论、制作图表。遇到分歧时，Claude 能回到脚本和结果表里查证。

| 助手 | 优势与分工 | 需要留意 |
|---|---|---|
| **Claude** | 擅长统筹复杂任务和视觉呈现，负责整体规划、协调分工和图表设计 | 可能漏掉细节。验收时让它逐项核对图、表和正文中的数字 |
| **Codex** | 目标明确时执行细致，负责写代码、跑实验、查漏补缺和补充测试 | 可能沿用错误前提。让它先检查对照条件，再报告失败的运行和缺失的数据 |
| **Gemini** | 思路灵活、表达自然，适合独立设计方案、提出替代解释、起草论文和审稿回复 | 可能把推测写成事实。给它已核验的结果，要求标出证据不足的表述 |

分工参考数字生命卡兹克的[三模型协作指南](https://x.com/Khazix0918/status/2124680457623425334)（[转载全文](https://web3.coffee/vault/3)）和 [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast)。上表结合了作者的使用体会和本项目的科研场景，实际表现随版本和任务变化。

## 三家怎样协作完成一次论文返修

假设你要在返修时补充对照实验、重画主图、撰写逐点回复。可以在 Cage 内这样请 Claude 开始规划。

> 审稿人问，新方法的提升是否只来自少数随机种子？多花的训练时间值得吗？我们最多能补跑 10 次训练。请检查已有结果，规划实验和图表。我想比较一份独立设计的备选方案，再决定补跑哪些实验。先等我确认，不要启动训练。

这条消息没有点名助手。预期 Claude 会先拟定自己的方案，提请你批准向 Gemini 发送必要的背景和预算，取得独立方案后比较两者。此时还不必调用 Codex。

1. **Codex 接手跑实验。** 确认方案并停止 Claude 写入后，用菜单栏的[项目接手](#用菜单栏交接项目)把同一目录交给 Codex。让它核对两种方法的数据划分和训练条件，按种子配对比较，记录指标、耗时和失败原因。
2. **Claude 核验并制图。** Codex 保存结果并停止写入后，切回 Claude。让它按种子画出两种方法的性能差值，并排展示训练耗时。如果平均提升主要来自一次运行，就在图中标出，并说明为什么还不能断言新方法表现稳定。
3. **Gemini 起草，Claude 复核。** 通过 Agent Cast 把已核验的结果摘要发给 Gemini，请它起草逐点回复。Claude 对照原始输出检查数字、图号和结论，最后由你决定如何回应审稿人。

**按需调用可以节省额度。** 只缺一封简短回复时，Claude 可以自己写。交接工具在本机比对文件变化，不会为了更新进度定时调用模型。若对话超时，先[检查本轮结果](docs/GUIDE.md#按需派活)，避免重复派发。

[查看各阶段可复制的指令和验收清单](docs/RESEARCH.md#论文返修中的三家协作) · [了解项目共享范围](SECURITY.md)

## 在 Mac 上安装完整工作流

1. 准备 Xcode Command Line Tools（含 Swift 和系统 Python）、[Cage](https://claude-cage.com/)、[Codex CLI](https://developers.openai.com/codex/cli/) 与 [Antigravity CLI](https://antigravity.google/docs/cli/overview)。在 Cage 内完成 Claude 登录，在本机分别登录另两家。请先确认 Cage 状态正常。不需要在 Mac 上登录 Claude。
2. 每台 Mac 独立安装，仓库和运行数据放在云盘外。默认使用仓库旁的「共享项目」。如需换机，可在每台 Mac 执行一次下方的 OneDrive 设置。不要把仓库、父目录或主目录挂载到 Cage。
3. 在仓库根目录运行下面的命令。第一步会创建仅在本机使用的配置和客户端链接。找不到命令时，在第一条命令后追加 `--codex /实际路径/codex --agy /实际路径/agy`。

```sh
/usr/bin/python3 -I -B configure.py
./meter/build.sh
open "./Cast Meter.app"
```

**Cast Meter** 启动时跟随 macOS 首选语言，中文偏好显示简体中文，英文偏好显示英文。更改语言后退出并重新打开即可。项目文件和已写的进度保留原文。[从旧版升级](docs/GUIDE.md#升级到按需协作)时，已启用的登录项需要更新路径。

第一次运行如需访问文稿目录，请核对请求的应用及用途。应用在本机编译并临时签名，不能单独移走。桌面入口按参考安装路径查找 Cage.app、ChatGPT.app（Codex）和 Antigravity.app。桌面版本或安装路径不同可用「终端」模式。

### 接入 Claude 原生对话

要在 Cage 的 Claude 原生对话中调用本机助手，运行第一条命令安装 Agent Cast 插件。第二条命令可选，用于登录 Mac 后自动打开额度面板。安装插件前请阅读 [server.py](native/agent-cast/server.py) 和 [权限声明](native/agent-cast/plugin.json)。已有不同的配置会保留，安装程序会提示冲突。

```sh
/usr/bin/python3 -I -B configure.py --install-plugin
/usr/bin/python3 -I -B configure.py --login-item
```

- 插件安装到当前用户的 `~/.claude-cage/plugins/agent-cast/`。在 Cage 中核对插件并启用，保留逐次确认。在 Claude Code 重连 computer 或新建会话，查找 `agent_cast`。不要开启通用主机命令权限。
- 登录项在下次登录 macOS 时生效。只想手动使用时跳过第二条。迁移或卸载前，先停止接手任务、退出面板、在 Cage 撤销对应共享和插件，移除本工具的登录项 `~/Library/LaunchAgents/local.agentcast.quotameter.login.plist`。另行备份共享项目和私有状态，删除仓库不会自动清除其他位置的文件。
- 独立启动器与 Claude 额度查询要求 Cage 默认工作目录为已登记且为空的 `~/.claude-cage-downloads`。条件不满足时会停止，保留现有下载内容。其他两家可单独接手。

**已有 1.1 或 1.2 版**，请先看[面板与项目规则升级步骤](docs/GUIDE.md#升级到按需协作)。升级后使用新对话，保留逐次确认。

按需选择只在 Cage 内的 Claude 原生对话中生效。独立入口 `Agent Cast.command` 仍会调用两家，通常还会调用 Claude 两次。

## 跨电脑接手

两台 Mac 安装同一版本，登录同一 OneDrive。先结束已有接手并退出面板，在各自仓库运行一次。

```sh
/usr/bin/python3 -I -B configure.py --onedrive
open "./Cast Meter.app"
```

此后面板使用 **OneDrive / Documents / Research**。已有的一级项目直接从下拉框选择，点「接入项目」。使用 Claude 时再核对并登记该项目到本机 Cage。只需固定下载要使用的项目。原有本机目录不会自动上传。

**换机前先结束接手，等两端同步完成，再在另一台电脑刷新。** 不能同时离线写入。详见[设置与限制](docs/GUIDE.md#项目目录与-onedrive)。

## 用菜单栏交接项目

只用 Claude 或向其他模型咨询，可以直接从 Cage 开始。需要面板记录进度、管理三家接手时，每个项目只需初始化一次。

1. 右键点击菜单栏「额度」，选择「新建项目」。主持人默认是 Claude，也可以选 Codex 或 Gemini。首次接入没有交接记录的 OneDrive 项目也能选。
2. 新建时选 Claude 会将这个新目录登记到 Cage。选 Codex 或 Gemini 可直接创建，无需启动 Cage。点「打开目录」，在 Finder 中放入文件。
3. 打开主持人的客户端，核对项目目录后发送任务。主持人是第一个负责推进任务、修改文件和记录进度的模型，之后可以随时交接。Agent Cast 自动派活仍由 Cage 内的 Claude 发起，每次需要批准。

> 请先读审稿意见和现有实验记录，把每条质疑对应的证据、缺口和下一步写进 PROGRESS.md。先不启动训练。

额度中断时，确认原任务停止写入，点「结束桌面接手」。查看自动记录，选 Codex 或 Gemini，复制接手语，打开并核对同名项目后发送。客户端可能仍停留在旧项目。只在实际目录正确时继续。

打开或刷新面板时，工具会对比文件名、大小和修改时间等信息，最多显示 5 条路径。交接时，`WRITER.md` 会列出待核实的文件变化，`PROGRESS.md` 保留已记录的目标和进展。文件变动无法证明测试通过，也无法恢复未保存的修改或判断后台作业是否完成。

### 不使用 Claude 时如何交接

在本地项目根目录新建 `PROGRESS.md`，用下面的模板记录任务。已有进度文件时直接更新即可。手动交接不用安装 Cage、插件或菜单栏应用。

```text
目标：核对论文表 2 的有效样本量和均值。
已完成：整理了模拟数据，空白表示缺失，0 是有效观测。
已验证：输入有 4 行，其中 1 行空白、1 行为 0。
下一步：复算均值并核对表 2。表中的数字尚未验证。
相关文件：data/scores.csv、analysis/mean.py、paper/table2.md
```

先保存文件并停止原任务，再用另一个工具打开同一目录。若接手的助手能读取项目文件，可直接发这句话。

> 先读 PROGRESS.md，只查看其中列出的相关文件。核对上次做到哪一步，继续完成下一步，最后把验证结果写回进度文件。

手动交接需要自己记录变化。使用「项目接手」面板管理项目时，工具还会列出近期变动的文件，标明当前由谁负责修改。

## 离线运行示例

下载或克隆本仓库，在仓库根目录运行以下命令。需要 Python 3.9 或以上，无需安装第三方 Python 包、Cage 或模型客户端。第一条复算示例，第二条运行完整离线测试。

```sh
/usr/bin/python3 -I -B examples/research/analyze.py
/usr/bin/python3 -I -B tests/run.py
```

[示例数据](examples/research/scores.csv) 有 4 行。去掉 1 个空值，保留数值 0，有效观测为 0.80、0.90 和 0，均值为 **0.5667**。如果算出 0.8500，说明可能误删了零值。完整结果和输入校验值见 [expected.json](examples/research/expected.json)。

## 源码导航

| 位置 | 功能 |
|---|---|
| [handoff/](handoff/) | 共享目录、写入者、断额恢复和终端入口 |
| [meter/](meter/) | Swift 菜单栏应用、额度与派活用量估算 |
| [native/](native/) | Cage 本机插件，单家或双家咨询 |
| [team.py](team.py) 与 [cage_guard.py](cage_guard.py) | 独立派活、回执核对、隔离条件 |
| [upstream/](upstream/) | 固定版本的上游 Agent Cast 与少量适配 |
| [tests/](tests/) | 总测试入口、安装与本地模拟验收 |

模型名称、账号可用窗口和客户端协议会变化。用量为本机观察或估算值，请以服务商显示为准。首次使用先用虚构数据核验，再决定是否适合自己的研究。

[验证范围](native/verification.md) · 本项目按 [MIT 许可证](LICENSE) 开源。[上游项目、技术参考和修改说明](NOTICE.md)
