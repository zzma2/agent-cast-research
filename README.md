# Agent Cast Research

**在 Cage 内和 Claude 对话，按需请 Mac 本机的 Codex 写代码、Gemini 出方案。**

这套工作流面向中国内地的科研人员和开发者。只有 Claude 在 Cage 内运行，负责拆解任务、汇总结果。Codex 和 Gemini（通过 Antigravity）使用各自的本机客户端和账号，无需在 Cage 里重复安装。

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.svg">
  <img src="docs/workflow.svg" width="1060" alt="对话协作和项目交接流程。Cage 内的 Claude 经你确认后，通过 Agent Cast 调用 Mac 本机的 Codex 或 Gemini，并在原对话汇总回复。交接时先停止原任务，再选一家打开同一项目，按已保存的进度继续。">
</picture>

**想听另一家的意见**，在 Claude 对话里点名即可。Agent Cast 只发送你确认的任务文字，不会自动上传项目。委托 Codex 写的小段代码保存在单独目录，核验后再采用。

**Claude 额度用完，或想换一家继续改文件**，用菜单栏的「项目接手」。一次只让一家写入同一项目。接手方能读取整个项目目录，`资料/` 只是导入文件的默认位置。聊天记录和对话附件不会自动同步。

[安装工作流](#在-mac-上安装完整工作流) · [接入 Claude 原生对话](#接入-claude-原生对话) · [项目接手](#用菜单栏交接项目) · [操作手册](docs/GUIDE.md) · [隔离与隐私](SECURITY.md) · [来源与致谢](NOTICE.md)

## 三家模型怎样分工

分工参考数字生命卡兹克 2026 年 11 月的[三模型协作指南](https://x.com/Khazix0918/status/2124680457623425334)（[转载全文](https://web3.coffee/vault/3)）和 [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast)。优劣势概括自作者当时的使用体验，最后一列是本项目的建议。模型版本和任务不同，表现也会变化。

| 助手 | 优势 | 容易出错的地方 | 科研和开发中怎么用 |
|---|---|---|---|
| **Claude**（Cage） | 擅长理清需求、调度工具，能兼顾视觉呈现 | 可能漏改细节，没核对结果就宣布完成 | 让它拆解研究问题、设计图表、汇总分歧。验收时要求附上复算结果或测试输出 |
| **Codex**（GPT） | 目标明确时执行细致，擅长算法实现、排错和代码审查 | 可能沿用提问里的错误前提，技术汇报也偏难读 | 写复算脚本或修复程序时，先列假设，再用反例和边界测试验证 |
| **Gemini**（Antigravity） | 善于独立构思、提出备选方案，文字易读 | 可能看错细节，把推测写成事实 | 先给问题和必要背景，让它独立提出替代解释或改进交互文案。引用和数字逐条查原文 |

## 从一条 Claude 消息开始

安装并启用插件后，可以在 Cage 内的 Claude 对话里试试这个科研例子。

> 我要复核论文表 2，模拟数据为 0.80、0.90、空白、0。请 Codex 写一段 Python 代码复算有效样本量和均值，请 Gemini 独立判断空白和零值该怎么处理。最后由你核对两家的结论，列出还需要我确认的假设。

如果空白代表缺失、0 是有效观测，应该得到 **3 个有效样本，均值 0.5667**。若某个答案是 0.8500，先检查它是否把零值也删了。[查看可复算的科研示例](docs/RESEARCH.md)

做开发时也可以沿用这个分工。比如修复 CSV 导入错误，先让 Claude 明确预期行为，请 Gemini 补充空文件、重复编号等边界情况，再让 Codex [接手项目](#用菜单栏交接项目)修改解析函数并跑回归测试。

**想节省额度**，小任务交给一家就够了。只需复核统计口径时，就单独问 Gemini。交接工具在本机比对文件变化，不会为了更新进度定时调用模型。涉及受试者资料、未公开研究或私有代码时，先核对[共享范围](SECURITY.md)和材料授权。

## 在 Mac 上安装完整工作流

1. 准备 Xcode Command Line Tools（含 Swift 和系统 Python）、[Cage](https://claude-cage.com/)、[Codex CLI](https://developers.openai.com/codex/cli/) 与 [Antigravity CLI](https://antigravity.google/docs/cli/overview)。在 Cage 内完成 Claude 登录，在本机分别登录另两家。请先确认 Cage 状态正常。不需要在 Mac 上登录 Claude。
2. 仓库应放在自己拥有的独立目录，避免共享或云同步。接手工具会在**仓库旁边**创建「共享项目」目录。不要把仓库、父目录或主目录挂载到 Cage。同一套共享项目只用一份安装管理。
3. 在仓库根目录运行下面的命令。第一步会创建仅在本机使用的配置和客户端链接。找不到命令时，在第一条命令后追加 `--codex /实际路径/codex --agy /实际路径/agy`。

```sh
/usr/bin/python3 -I -B configure.py
./meter/build.sh
open ./三家额度.app
```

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

如果想一次获得两份独立意见和一份汇总，也可以双击仓库里的 `Agent Cast.command`。这个独立入口通常会调用 Claude 两次，并分别调用 Codex 和 Gemini。日常只需一家协助时，在 Claude 原生对话里点名即可。

## 用菜单栏交接项目

1. 右键点击菜单栏「额度」，在「项目接手」窗口选「新建项目」，只授权这个项目文件夹。新建时工具会尝试向 Cage 登记该目录。
2. 用「添加文件」导入一份项目资料，或直接把它放入项目目录。
3. 选择负责修改文件的模型。使用 Claude 时，在 Cage 内进入 Code 并核对目录。给它一句清晰目标。

> 只读资料中的成绩表，空值剔除、零值保留。记录输入版本、样本量和复算步骤。只有统计口径不清时才请我判断。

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
| [handoff/](handoff/) | 共享目录、写入者、导入、断额恢复和终端入口 |
| [meter/](meter/) | Swift 菜单栏应用、额度与派活用量估算 |
| [native/](native/) | Cage 本机插件，单家或双家咨询 |
| [team.py](team.py) 与 [cage_guard.py](cage_guard.py) | 独立派活、回执核对、隔离条件 |
| [upstream/](upstream/) | 固定版本的上游 Agent Cast 与少量适配 |
| [tests/](tests/) | 总测试入口、安装与本地模拟验收 |

模型名称、账号可用窗口和客户端协议会变化。用量为本机观察或估算值，请以服务商显示为准。首次使用先用虚构数据核验，再决定是否适合自己的研究。

[验证范围](native/verification.md) · 本项目按 [MIT 许可证](LICENSE) 开源。[上游项目、技术参考和修改说明](NOTICE.md)
