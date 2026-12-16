# Agent Cast Research

**简体中文** · [English](README.en.md)　｜　[安装](#在-mac-上安装完整工作流) · [操作手册](docs/GUIDE.md) · [科研示例](docs/RESEARCH.md) · [安全与隐私](SECURITY.md)

**在 Cage 里和 Claude Code 聊天，就能请 Mac 上的 Codex 查代码、Gemini 想方案。两份意见都会回到原来的对话。**

![小猫在电脑前查代码，猫头鹰拿着图表，狐狸用放大镜找到了论文里漏掉的零。](docs/images/collaboration.jpg)

## 表 2 里消失的那个零

明早要交返修稿。最后一次核对时，你发现表 2 的均值是 **0.8500**，图里的均值却是 **0.5667**。同一份数据，两个数字都能复算出来。

打开[示例数据](examples/research/scores.csv)，总共只有四行。分数依次是 `0.80`、空白、`0.90` 和 `0`。

假设你在 Cage 里这样问 Claude。

> 表和图用的是同一列分数，均值为什么不一样？请 Codex 找一个能复现差异的代码例子，让 Gemini 从审稿人的角度检查方法部分漏了什么。你来核对原始记录，告诉我该改哪儿。

**Codex** 给出一个反例。假设分数已经转换成数值，Python 里的 `if score` 会把 `0` 和 `None` 一起过滤掉。剩下两个数，平均值正好是 0.8500。

**Gemini** 想先弄清一件事。零分代表一次真实观测，还是缺失值的代号？光看代码，回答不了这个问题。

**Claude** 回到这份示例的计分规则。只有空白算缺失，零分有效。所以分母是 3，均值是 **0.5667**。接下来要核对表 2 的筛选条件，在方法里写清缺失值如何处理，再给脚本补一条零值测试。

[自己跑一遍这个例子](#离线运行示例)

## 三家怎样在一段对话里协作

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.svg">
  <img src="docs/workflow.svg" width="1060" alt="Cage 内的 Claude 负责规划和核验。Mac 上的 Agent Cast 将任务摘要发给 Codex 或 Gemini，再把建议带回原对话。交接时先停止写入，再选择下一位助手继续处理同一项目。">
</picture>

这套 macOS 工作流面向在中国内地等地区通过 Cage 使用 Claude 的科研人员和开发者。Claude 只在 Cage 内运行，Codex 和 Gemini（通过 Antigravity）使用本机客户端。

- **让 Claude 自己判断。** 直接说任务。改一句图注，Claude 可以自己完成。遇到需要独立复核的问题，它可以只请一家帮忙，也可以把两项独立任务分给两家。
- **自己安排分工。** 比如「这次只让 Codex 查边界条件」或「先听 Gemini 的备选方案，暂时别改代码」。下一个任务仍可重新安排。

Agent Cast 传递任务摘要，把建议带回 Claude 当前的对话。普通咨询只传任务文字，不会自动共享项目目录。需要让另一家实际改文件或跑实验时，再用[项目接手](#用菜单栏交接项目)。

### 三家怎样协作完成一次论文返修

审稿人又问，提升会不会只来自少数随机种子？多花的训练时间值得吗？这次需要补实验，分工也随之改变。

| 阶段 | 谁来做 | 交付什么 |
|---|---|---|
| 设计对照 | Claude 盘点已有结果，Gemini 独立提方案 | 在最多补跑 10 次训练的预算内，列出最值得补齐的配对 |
| 实验与复核 | Codex 接手项目，检查数据划分、重复提交和失败记录 | 每次运行的种子、指标、耗时和日志位置 |
| 制图与回复 | Claude 按种子画出性能差异和训练耗时，Gemini 起草回复 | Claude 逐项对照结果表，标出证据不足的结论 |

[查看完整返修案例和可直接使用的指令](docs/RESEARCH.md#论文返修中的三家协作)

## 用菜单栏交接项目

回到表 2。刚找到线索，你点开菜单栏里的 Cast Meter，发现 Claude 的 5 小时额度只剩 **6%**。这时可以把项目交给 Codex，让它打开脚本验证猜想。

<p align="center">
  <a href="docs/images/quota-zh.png"><img src="docs/images/quota-zh.png" width="334" alt="中文额度面板，显示三家账号的 5 小时和 7 天剩余额度、重置时间及近 7 天用量"></a>
  <a href="docs/images/handoff-zh.png"><img src="docs/images/handoff-zh.png" width="438" alt="中文项目接手窗口，查看 ScoreCheck 进度和下一步，准备从 Claude 切换到 Codex"></a>
</p>

*点击截图可放大。项目、额度、时间和用量均为虚构数据。*

接手方打开同一个项目目录，能看到文件和已保存的进度。原对话和临时附件留在原客户端。一次只让一家写入。

1. **选项目。** 右键点菜单栏的「额度」，选择已有项目或点「新建项目」。主持人默认是 Claude，也可以选 Codex 或 Gemini。把共用文件直接放进项目目录。使用 Claude 时只向 Cage 登记这个目录。
2. **停下原任务。** 保存文件并确认原客户端停止写入，再点「结束桌面接手」或退出接手终端。若额度突然用完，刷新后查看最近的文件变化。文件变动只能提示需要核对的内容，不能证明测试通过。
3. **继续工作。** 选下一位助手，点「复制接手语」，再点「交给…」。在新客户端核对项目目录，粘贴并发送。工具会读取 `PROGRESS.md` 和 `WRITER.md`，无需额外调用模型总结。

## 在 Mac 上安装完整工作流

准备 Xcode Command Line Tools、[Cage](https://claude-cage.com/)、[Codex CLI](https://developers.openai.com/codex/cli/) 和 [Antigravity CLI](https://antigravity.google/docs/cli/overview)。Claude 只在 Cage 内登录。Codex 和 Gemini 分别使用 Mac 上的客户端和账号。

将仓库放在云盘外，在仓库根目录运行以下命令。应用需要读取仓库中的脚本，构建后请将它留在原处。

```sh
/usr/bin/python3 -I -B configure.py
./meter/build.sh
open "./Cast Meter.app"
```

### 接入 Claude 原生对话

如需从 Claude 对话中按需咨询其他助手，先检查[插件源码](native/agent-cast/server.py)和[权限声明](native/agent-cast/plugin.json)，再安装插件。

```sh
/usr/bin/python3 -I -B configure.py --install-plugin
```

在 Cage 中启用 Agent Cast，在[插件授权](docs/GUIDE.md#插件授权)里可选「始终允许」来简化普通咨询和结果领取。打开新的 Claude Code 会话或重新连接 `computer`，确认可以找到 `agent_cast`。只有 Cage 内的 Claude 可以通过这个插件派活。[查看使用方法与权限边界](docs/GUIDE.md#按需派活)

### Cast Meter 设置

Cast Meter 启动时跟随 macOS 首选语言，支持简体中文和英文。要在登录 Mac 时自动打开，运行 `/usr/bin/python3 -I -B configure.py --login-item`。Claude 额度查询需要 Cage 默认工作目录为已登记且为空的 `~/.claude-cage-downloads`。

### 不使用 Claude 时如何交接

直接选择 Codex 或 Gemini 主持项目即可。若不用面板，先在 `PROGRESS.md` 写下已核验的进展、下一步和相关文件路径。停止写入后，用另一家打开同一目录继续。

## 离线运行示例

用 Python 3.9 或更高版本运行以下命令，无需登录模型账号。

```sh
/usr/bin/python3 -I -B examples/research/analyze.py
/usr/bin/python3 -I -B tests/run.py
```

第一条命令用[示例脚本](examples/research/analyze.py)复算表 2。它先跳过空字符串，再把剩余分数转成数字，所以字符串 `0` 会保留下来。4 条记录中有 1 条空白，保留 0.80、0.90 和 0 后，均值为 **0.5667**。第二条命令运行离线测试。[预期结果](examples/research/expected.json) · [验证范围](docs/GUIDE.md#验证范围)

## 来源与许可

协作方法参考数字生命卡兹克的[三模型协作指南](https://x.com/Khazix0918/status/2124680457623425334)和 [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast)。本项目按 [MIT 许可证](LICENSE) 开源。[上游代码、技术参考与致谢](NOTICE.md)
