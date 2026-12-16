# Agent Cast Research

用一份科研项目，在 Claude、Codex 和 Gemini 之间交接。适用于 macOS，Claude 在 Cage 内工作，Codex 和 Antigravity 在 Mac 上运行。

改编自数字生命卡兹克的[三模型协作指南](https://x.com/Khazix0918/status/2124680457623425334)和 [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast)。新增桌面接手、断额恢复、额度面板和可离线复算的研究示例。[全部来源和上游改动](NOTICE.md) · [MIT](LICENSE)

[科研示例](docs/RESEARCH.md) · [操作手册](docs/GUIDE.md) · [隔离边界](SECURITY.md) · [验证说明](native/verification.md)

## 先选一种工作方式

| 需求 | 入口 | 谁会看到资料 |
|---|---|---|
| 只想找研究设计的盲点 | 在 Cage 的 Claude 中点名请 Gemini 独立提方案 | 顾问收到批准的脱敏文字 |
| 想核对统计、审代码或写小函数 | 在 Claude 中点名请 Codex 处理 | Codex 收到脱敏文字，在单独目录工作 |
| Claude 额度耗尽，想继续改论文或跑分析 | 右键菜单栏「额度」→ 项目接手 | 新主写者打开同一项目，读取已保存的文件 |
| 需要三方独立复核 | 双击 Agent Cast.command | 两名成员都收到输入，Claude 负责拆分和验收，成本较高 |

```mermaid
flowchart LR
    U[研究者] --> C[Claude · Cage]
    C -->|逐次批准的脱敏问题| A[Agent Cast]
    A -->|计算或实现| X[Codex · Mac]
    A -->|独立方案| G[Gemini · Mac]
    X -->|回执与结果| C
    G -->|回执与结果| C
    U --> H[项目接手]
    H --> P[单个共享目录 · 一次一个主写者]
    P --> D[进度、文件变化与验证记录]
```

咨询和接手互相独立。咨询不会打包科研项目。接手共享文件，不复制聊天记录。三家各自使用已登录的客户端，账号与额度相互独立。T3 Code 为可选参考，不必安装。

## 先用离线样例验收

下载或克隆本仓库后，在仓库根目录运行。需要 Python 3.9 或以上，无需下载第三方 Python 包。下面两条命令不会请求模型。

```sh
/usr/bin/python3 -I -B tests/run.py
/usr/bin/python3 -I -B examples/research/analyze.py
```

预期有 3 个有效观测、1 个空值、1 个零值，均值为 0.5667。结果和输入校验值见 [expected.json](examples/research/expected.json)。

## 安装到 Mac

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

## 一次实际交接

右键「额度」→ 新建项目，只授权该项目。选 Claude，在 Cage 内进入 Code 并核对目录。通过「添加文件」复制一份脱敏资料，或直接把它保存到项目内。给主写者一句清晰目标。

> 只读资料中的成绩表，空值剔除、零值保留。记录输入版本、样本量和复算步骤。只有统计口径不清时才请我判断。

额度中断时，确认原任务停止写入，点「结束桌面接手」。查看自动记录，选 Codex 或 Gemini，复制接手语，打开并核对同名项目后发送。客户端可能仍停留在旧项目。只在实际目录正确时继续。

自动记录依靠本机元数据比对，最多展示 5 个相对路径，不定时唤醒模型。主写者用 `PROGRESS.md` 保存目标与已核实的进展，接手工具在 `WRITER.md` 提示尚待核实的变化。保存在聊天中的推理、未落盘的编辑以及后台作业状态无法由文件推断。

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
