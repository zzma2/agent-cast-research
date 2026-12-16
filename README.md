# Agent Cast Research

**Agent Cast Research 让科研人员和开发者在 Mac 上用多个 AI 助手接力完成同一个项目。** 你可以在菜单栏查看额度，按任务选择助手。切换时，下一位助手可以从项目文件和进度记录接着做。

如果你在中国内地等无法正常使用 Claude 的地区工作，可以从[手动交接](#不使用-claude-时如何交接)开始，用当地可用的工具协作。三家服务都可用时，可以让 Claude 梳理需求、Gemini 独立检查方案、Codex 写代码和跑测试。

比如，论文数据分析做到一半，Claude 额度用完了。你可以让 Codex 打开同一个项目，先看哪些数据已经清洗、哪些结果尚未验证，再继续分析。如果只是想请 Gemini 检查统计方法，发一段脱敏问题就够了，无需上传整个项目。

[科研示例](docs/RESEARCH.md) · [操作手册](docs/GUIDE.md) · [隔离与隐私](SECURITY.md) · [验证说明](native/verification.md) · [来源与致谢](NOTICE.md)

## 适合谁

- **科研人员和学生**可以让一个模型整理研究问题，另一个独立检查统计口径，再用脚本复算论文里的数字。
- **开发者**可以让一个模型设计方案，另一个编写代码或补测试。切换客户端后，代码、测试和待办仍在原目录里。

> [!IMPORTANT]
> **中国内地目前不在 [Anthropic 官方支持地区](https://www.anthropic.com/legal/supported-regions) 内。** Cage 用于隔离 Claude 的运行环境，不能改变服务的地区限制。本项目不提供账号或服务接入。使用各家在线服务前，请分别确认所在地区、所属机构和账号符合相应服务的要求。

## 从哪里开始

| 你的情况 | 可以怎么做 | 需要 Claude 吗 |
|---|---|---|
| 想先看一个能复算的结果 | [离线运行四行数据样例](#离线运行示例)，用 Python 检查样本量和均值 | 不需要任何模型账号 |
| 已有项目，Claude 当前不可用 | [查看已保存的进度和文件](#不使用-claude-时如何交接)，用可用的客户端打开同一目录。已在面板登记的项目可直接选择 Codex 或 Gemini 接手 | 不需要原来的 Claude 会话在线 |
| 希望在 Claude 对话中请另一家复核 | 安装 [Agent Cast 插件](#可选的原生派活和开机启动)，在 Cage 内点名请 Codex 或 Gemini 回答 | 需要 Claude 和所选成员可用 |
| 希望一次得到两份独立意见和一份汇总 | 双击 `Agent Cast.command`，由 Claude 分工并核验两家的回复。这个入口通常会调用 Claude 两次 | 需要三家都可用 |

### 不使用 Claude 时如何交接

在本地项目根目录新建 `PROGRESS.md`，用下面的模板记录任务。已有进度文件时直接更新即可。手动交接不用安装 Cage、插件或菜单栏应用。

```text
目标：核对论文表 2 的有效样本量和均值。
已完成：整理了脱敏数据，空白表示缺失，0 是有效观测。
已验证：输入有 4 行，其中 1 行空白、1 行为 0。
下一步：复算均值并核对表 2。表中的数字尚未验证。
相关文件：data/scores.csv、analysis/mean.py、paper/table2.md
```

先保存文件并停止原任务，再用另一个工具打开同一目录。若接手的助手能读取项目文件，可直接发这句话。

> 先读 PROGRESS.md，只查看其中列出的相关文件。核对上次做到哪一步，继续完成下一步，最后把验证结果写回进度文件。

手动交接需要自己记录变化。使用「项目接手」面板管理项目时，工具还会列出近期变动的文件，标明当前由谁负责修改。

## 三家模型怎样分工

完整工作流参考数字生命卡兹克的[三模型协作指南](https://x.com/Khazix0918/status/2124680457623425334)和 [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast)。Claude 在 Cage 内运行，Codex 和 Gemini（通过 Antigravity）在 Mac 本机运行。下面是一种常用分工，可以按任务调整。

| 场景 | Claude 整理目标、核验结果 | Gemini 独立提出方案、寻找遗漏 | Codex 实现和测试 |
|---|---|---|---|
| 科研 · 复核论文数据 | 明确纳入标准，对照结果表核对结论 | 检查缺失值处理是否会引入偏差 | 写复算脚本，测试空值和零值是否被混淆 |
| 开发 · 修复 CSV 导入错误 | 明确预期行为和验收条件 | 补充重复编号、空文件、异常编码等情况 | 复现错误，修改解析函数，运行回归测试 |

**请另一家给意见**时，Agent Cast 只向指定成员发送你批准的文字，不会自动打包项目。若委托 Codex 生成小段代码，代码会放在单独的目录中，核验后再决定是否采用。

**直接改项目**时，使用「项目接手」让一个模型负责写入。整个项目目录里的文件都可供接手方读取，`资料/` 只是「添加文件」的默认存放位置。对话附件和聊天历史不会自动交接。涉及受试者资料、未公开研究或私有代码时，先确认可以向对应服务提供哪些内容。

**想节省额度**，小任务只用一家，需要独立复核再点名另一家。三家账号和额度各自独立。交接工具在本机比较文件变化，不会为了更新进度而定时调用模型。

## 离线运行示例

下载或克隆本仓库，在仓库根目录运行以下命令。需要 Python 3.9 或以上，无需安装第三方 Python 包、Cage 或模型客户端。第一条复算示例，第二条运行完整离线测试。

```sh
/usr/bin/python3 -I -B examples/research/analyze.py
/usr/bin/python3 -I -B tests/run.py
```

[示例数据](examples/research/scores.csv) 有 4 行。去掉 1 个空值，保留数值 0，有效观测为 0.80、0.90 和 0，均值为 **0.5667**。如果算出 0.8500，说明可能误删了零值。完整结果和输入校验值见 [expected.json](examples/research/expected.json)。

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

### 可选的原生派活和开机启动

按需单独运行。安装插件前请阅读 [server.py](native/agent-cast/server.py) 和 [权限声明](native/agent-cast/plugin.json)。已有不同的配置会保留，安装程序会提示冲突。

```sh
/usr/bin/python3 -I -B configure.py --install-plugin
/usr/bin/python3 -I -B configure.py --login-item
```

- 插件安装到当前用户的 `~/.claude-cage/plugins/agent-cast/`。在 Cage 中核对插件并启用，保留逐次确认。在 Claude Code 重连 computer 或新建会话，查找 `agent_cast`。不要开启通用主机命令权限。
- 登录项在下次登录 macOS 时生效。只想手动使用时跳过第二条。迁移或卸载前，先停止接手任务、退出面板、在 Cage 撤销对应共享和插件，移除本工具的登录项 `~/Library/LaunchAgents/local.agentcast.quotameter.login.plist`。另行备份共享项目和私有状态，删除仓库不会自动清除其他位置的文件。
- 独立启动器与 Claude 额度查询要求 Cage 默认工作目录为已登记且为空的 `~/.claude-cage-downloads`。条件不满足时会停止，保留现有下载内容。其他两家可单独接手。

## 用菜单栏交接项目

1. 右键点击菜单栏「额度」，在「项目接手」窗口选「新建项目」，只授权这个项目文件夹。新建时工具会尝试向 Cage 登记该目录。
2. 用「添加文件」导入一份脱敏资料，或直接把它放入项目目录。
3. 选择负责修改文件的模型。使用 Claude 时，在 Cage 内进入 Code 并核对目录。给它一句清晰目标。

> 只读资料中的成绩表，空值剔除、零值保留。记录输入版本、样本量和复算步骤。只有统计口径不清时才请我判断。

额度中断时，确认原任务停止写入，点「结束桌面接手」。查看自动记录，选 Codex 或 Gemini，复制接手语，打开并核对同名项目后发送。客户端可能仍停留在旧项目。只在实际目录正确时继续。

打开或刷新面板时，工具会对比文件名、大小和修改时间等信息，最多显示 5 条路径。交接时，`WRITER.md` 会列出待核实的文件变化，`PROGRESS.md` 保留已记录的目标和进展。文件变动无法证明测试通过，也无法恢复未保存的修改或判断后台作业是否完成。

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

本项目按 [MIT 许可证](LICENSE) 开源。[上游项目、技术参考和修改说明](NOTICE.md)
