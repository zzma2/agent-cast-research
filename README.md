# Agent Cast Research

**简体中文** · [English](README.en.md)　｜　[安装](#在-mac-上安装完整工作流) · [项目接手](#用菜单栏交接项目) · [操作手册](docs/GUIDE.md) · [科研手册](docs/RESEARCH.md)

**在 Cage 里的 Claude Code 说一次需求，让 Mac 上的 Codex 改代码、Gemini 改文稿。Claude 在同一对话里核对两份修改，按你的要求写回项目。**

这套 macOS 工作流面向中国内地等地区通过 [Cage](https://claude-cage.com/) 使用 Claude 的科研人员和开发者。**Agent Cast** 让 Claude 自主分工，也支持你直接点名。**Cast Meter** 在菜单栏显示三家额度，也能把同一个项目交给下一位助手继续做。

![戴眼镜的狐狸用放大镜核对实验记录，身旁的小猫检查代码，猫头鹰举起一张对比图。](docs/images/collaboration.jpg)

## 三家怎样分工

参考[数字生命卡兹克的协作思路](https://x.com/Khazix0918/status/2124680457623425334)，可以从下面的分工开始。每次任务都能重新安排。

| 助手 | 优势 | 科研和开发中可以交给它的工作 |
|---|---|---|
| **Claude Code** · Cage 内 | 跟进上下文、拆解问题、综合判断 | 梳理论文与需求、规划实验、协调分工、核对结果、设计图表和汇报材料 |
| **Codex** · Mac 本机 | 把算法落实到代码，从边界条件里找问题 | 审查统计逻辑，在副本里修代码、补测试并运行离线验证 |
| **Gemini** · Mac 本机，通过 Antigravity | 从不同角度设计方案、组织文字 | 提出独立对照、比较技术路线、起草论文段落、审稿回复或产品文档 |

### 在 Claude 里直接说你需要什么

**自动分工。** 只说目标和限制。简单任务由 Claude 自己完成，需要复核时可请一家帮忙。两项工作彼此独立时，可同时咨询两家。

> 新算法准确率高了 2 个百分点，训练时间却翻了一倍。预算只够补两组实验。请判断还缺什么证据，必要时请其他助手独立复核，最后告诉我该跑哪两组、为什么。

**手动分工。** 直接点名，也可以限定某一步由 Claude 独立完成。

> 我们的客户端遇到超时就重发请求。请 Codex 找出可能导致任务重复执行的情况，让 Gemini 独立设计防重复提交的方案。你比较两份意见，列出上线前要补的测试，先别改代码。

**接着让两家改文件。** 在 Cage 中打开已登记的单个项目文件夹。Claude 有写入权限时，在原对话接着说就行。

> 按我们选定的方案，让 Codex 在一份副本里检查 `src/` 和 `tests/`，修复重试逻辑、补回归测试并跑一遍。让 Gemini 同时在另一份副本里更新 `docs/` 的重试说明。你核对代码和文档是否一致，复跑关键测试，通过再写回。没验证的地方单独告诉我。

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.svg">
  <img src="docs/workflow.svg" width="1060" alt="Cage 内的 Claude 负责规划和核验。Mac 上的 Agent Cast 将任务摘要发给 Codex 或 Gemini，再把建议带回原对话。交接时先停止写入，再选择下一位助手继续处理同一项目。">
</picture>

**日常协作留在 Claude 对话里。** 只要建议时，Claude 发一段任务摘要。需要动手时，Codex 和 Gemini 各自在 Mac 的临时副本里找文件、修改、验证。Claude 收到实际差异和简短报告，负责验收。想先看一眼就说「先展示差异，别写回」。

**要换人直接操作项目，再用[项目接手](#用菜单栏交接项目)。** 比如让 Codex 自己打开仓库、改代码并跑实验，或者 Claude 额度用完后让 Gemini 接着写。三家都能主持项目，原生对话里的 Agent Cast 调度由 Cage 内的 Claude 发起。

## 在 Mac 上安装完整工作流

### 准备客户端

在 Claude 对话里分工并由 Claude 写入项目，完成本节和下一节即可。看额度或让另一家直接改项目文件时，再安装 [Cast Meter](#用菜单栏交接项目)。

**1. 准备 Mac。** 以下命令都在 **Mac 自带的「终端」** 中运行。按 ⌘ 空格，搜索「终端」。先检查 [Apple 命令行工具](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools/)。

```sh
xcode-select -p || xcode-select --install
```

如果弹出安装窗口，完成安装后再继续。重新运行 `xcode-select -p` 应显示工具目录。

**2. 准备三个账号和客户端。** 需要相应服务的访问权限和可用额度。已经装好并登录的可以跳过。

- **Claude**　在 macOS 14 或更高版本上，把 [Cage](https://claude-cage.com/)（插件要求 0.2.0 或更高版本）装到「应用程序」。按向导配置网络、启动环境，确认隔离检查通过，在 **Cage 内** 打开 Claude Code 并登录。保持 Cage 解锁、运行。无需在 Mac 本机运行 Claude 或打开 Cage 主机模式。
- **Codex 和 Gemini**　在 **Mac 本机** 按官方指引安装 [Codex CLI](https://developers.openai.com/codex/cli/) 和 [Antigravity CLI](https://antigravity.google/docs/getting-started/)（选 CLI，命令名为 `agy`）。桌面应用不能代替这两个命令行工具。新开终端，逐行运行，每次按提示完成登录。

```sh
command -v codex
command -v agy
codex login
agy login
```

前两行应各显示一个可执行文件路径。若其中一行没有输出，先检查安装位置。已知路径时，可用完整路径登录，例如 `"$HOME/.local/bin/agy" login`，下一步配置时也可指定路径。

**3. 放好安装目录。** 在 GitHub 仓库首页点 **Code → Download ZIP**，解压后把含 `configure.py` 的文件夹改名为 `agent-cast-research`，用访达「前往 → 个人」把它放在个人目录下，避开云盘。插件会记住这个位置，安装后请保留原目录。

```sh
cd "$HOME/agent-cast-research" && ls configure.py
```

看到 `configure.py` 后继续。若放在别处，在终端输入 `cd `（末尾留空格），把解压后的文件夹拖进去，按回车。以后每次新开终端执行本页命令前，都先进入这个目录。

### 接入 Claude 原生对话

先核对[插件权限](native/agent-cast/plugin.json)和[源码](native/agent-cast/server.py)。在 Mac 终端逐行执行。第一行会提示配置已准备好，第二行会提示插件已写入。任何一步报错都先停在该步。

```sh
/usr/bin/python3 -I -B configure.py
/usr/bin/python3 -I -B configure.py --install-plugin
```

- 提示找不到客户端时，在第一行末尾加 `--agy "/实际路径/agy"` 或 `--codex "/实际路径/codex"`，换成对应可执行文件的绝对路径，再执行第二行。
- 提示「请先初始化 Cage」时，回到 Cage 完成首次环境启动，再执行第二行。已有旧版插件请看[更新步骤](docs/GUIDE.md#更新和维护)。

回到 **Cage → 插件**，打开插件总开关，点「重新加载插件」，确认 Agent Cast 已启用。新开 Cage 内的 Claude Code 对话，输入 `/mcp`，在 `computer` 下检查 `agent_cast` 和 `agent_cast_result`。看不到时，重新连接 `computer` 或新开一个 Claude Code 终端。

### 第一次咨询

在刚才的 **Claude Code 对话** 中发送下面这句话。无需创建共享项目。此操作会使用 Claude 和 Codex 的额度。

> 请用 Agent Cast 只问 Codex 一次。脚本重跑时怎样避免覆盖上次的输出？只给一条建议，不读写文件。

核对 Cage 弹窗中的接收方和摘要后允许本次调用。**看到 `agent_cast` 调用成功，且原对话收到 Codex 的建议**，就完成了第一次协作。若只看到 Claude 自己的回答，先检查工具连接。若出现 `pending`，按下表领取。想单独检查 Gemini，把请求中的 Codex 换成 Gemini 即可。

### 第一次用独立副本

1. 在 Cage 中打开一个只绑定单个文件夹的项目。也可以用 [Cast Meter](#用菜单栏交接项目) 新建项目并选 Claude 主持。接手工具管理的项目须由 Claude 主写，跨 Mac 模式下请先在本机打开接手会话。
2. 在 Claude Code 里说「请 Codex 在 `src/` 的副本里查找并修复这个问题，跑相关离线测试。请 Gemini 在 `docs/` 的副本里更新说明。先给我看差异」。换成自己的目录和问题。只有一份文稿时，说「请 Gemini 用副本精简 `draft.md` 第一段」就够了。
3. 确认弹窗中的项目、接收方和路径。目录内符合条件的源码和文稿都会复制给对应客户端，它可以按需读取并运行本地测试。只选可信、允许发给该服务的内容。结果回来后，可以说「把关键测试再跑一遍，通过后采用这版」。

两家分配的范围不能重叠。没有固定文件数或单文件配额，单次输入快照共有 128 MiB 内存保护上限。插件不会自动合并。长差异可分段领取，不用重新派活。[文件范围、沙盒要求与失败处理](docs/GUIDE.md#独立项目副本)

旧版用户在原安装目录更新代码后，运行 `/usr/bin/python3 -I -B configure.py --upgrade-plugin`。在 Cage 的插件页点击「重新加载插件」，进入「Agent Cast → 工具」，确认 `agent_cast` 说明中出现「运行离线测试」，再新开 Claude Code 对话。旧项目若仍要求只传摘要或只列单个文件，请检查[项目规则升级步骤](docs/GUIDE.md#更新和维护)。

### 常用操作

| 想做什么 | 怎么做 |
|---|---|
| 减少重复调用 | 只发必要摘要。插件在同一进程内分别检查每位助手的记录，3 分钟内跳过已成功的相同咨询。确需再算时明确说「重新计算」 |
| 领取慢任务的回复 | 出现 `pending` 时，在原对话说「请领取刚才的结果」。`agent_cast_result` 凭码领取，不会再次请求 Codex 或 Gemini。领取码在当前插件进程内有效 15 分钟 |
| 深入复核或生成小段源码 | 明确说「请深度分析」或「请 Codex 用 work 模式新建源码」。代码只写入独立的新目录，供你检查后采用 |
| 减少弹窗 | 默认每次询问。可在 Cage 的「插件 → Agent Cast → 授权与权限」选「始终允许」。普通咨询和领取可免弹窗，副本派活、生成源码、深度分析和强制重算仍单独确认。[授权与限额](docs/GUIDE.md#插件授权) |
| 单独发起一轮三家协作 | 解锁 Cage 后双击 `Agent Cast.command` 并输入任务。独立启动器每次都会请两家参与，由 Claude 拆题和复核，结果保存在 `runs/` 下本轮的 `RESULT.md`。[启动器用法](docs/GUIDE.md#备用入口--mac-独立启动器) |

**独立启动器和 Claude 额度查询** 要求 Cage 已登记默认工作目录 `~/.claude-cage-downloads` 且目录为空。若失败，先核对 Cage 默认目录和下载内容，把要保留的文件妥善移走。原对话里的普通咨询无需这个空目录。

Claude 留在 Cage 内。Codex 和 Gemini 通过 Mac 的网络和各自的账号访问服务。只发送获准分享的内容，只向 Cage 登记需要使用的项目子目录。[安全与隐私](SECURITY.md) · [客户端路径与升级](docs/GUIDE.md#更新和维护)

## 用菜单栏交接项目

想查看额度或换人继续工作时，在仓库根目录构建 **Cast Meter**。应用依赖仓库里的脚本，构建后请留在原处。

```sh
zsh meter/build.sh && open "./Cast Meter.app"
```

启动后应用常驻菜单栏，没有独立主窗口。**左键点菜单栏的「额度」看用量，右键打开「项目接手」。** 上半栏显示各家提供的 5 小时、7 天剩余额度和重置时间。下半栏列出近 7 天 Agent Cast 派活中的 Codex 用量和 Gemini 估算用量。截图使用虚构数据，点击可放大。

<p align="center">
  <a href="docs/images/quota-zh.png"><img src="docs/images/quota-zh.png" width="334" alt="中文额度面板，显示三家账号的 5 小时和 7 天剩余额度、重置时间及近 7 天用量"></a>
  <a href="docs/images/handoff-zh.png"><img src="docs/images/handoff-zh.png" width="438" alt="中文项目接手窗口，查看 ScoreCheck 进度和下一步，准备从 Claude 切换到 Codex"></a>
</p>

### 第一次打开项目和换人

1. **新建项目。** 右键点「额度」打开「项目接手」，点「新建项目」，填项目名。选择首任主持人，按下方对应的一项操作。
   - **Claude（默认）**　点「新建并登记到 Cage」。若登记失败，先解锁 Cage、确认隔离检查通过，再刷新并选中刚建的项目，点「登记到 Cage」。
   - **Codex 或 Gemini**　点「只新建项目」。只用这两家可以跳过登记。以后要让 Claude 接手，请在放文件或修改模板前点「登记到 Cage」。
2. **确认共享范围。** 默认本地模式只允许自动登记未改动的空白模板。登记后 Cage 能读写该项目。只登记项目本身，请勿共享上级目录或安装目录。
3. **放入文件。** 点「打开目录」，把需要共用的材料放进去，保留已有的规则和进度文件。先用一份普通文档试用，链接、`.env` 等文件会阻止接手。按上面的安装位置，项目在 `~/共享项目/项目名`。本地列表只显示通过接手工具新建的项目。在 Claude 里单独建的目录和聊天附件不会自动加入。
4. **启动第一位助手。** 选中主持人。只装了命令行工具时，切到「终端」，点「打开 Claude」或对应助手，按客户端提示完成首次确认，再输入任务。新建项目本身不会启动对话。
5. **交给下一位。** 点「复制收尾语」，发到原对话，请它更新 `PROGRESS.md`。保存并停止原任务，退出接手终端或点「结束桌面接手」。选下一位，点「复制接手语」和「交给…」。核对项目目录，再粘贴发送。请它先读进度、复述下一步，确认项目无误后再修改文件。

**想用桌面端？** 第 4、5 步可选「桌面端」。Claude 需要 Cage 内的 Claude Desktop → Code。Mac 上的启动器分别查找 `/Applications/ChatGPT.app`（带 Codex 的受支持版本）和 `/Applications/Antigravity.app`。首次打开时仅选择并信任当前项目文件夹。应用名称或版本不匹配时可改用终端。[桌面端选目录和附件](docs/GUIDE.md#桌面接手和文件)

**如果额度突然用完**，先停止写入，结束桌面接手或退出接手终端，再点「刷新」。面板会列出已保存的进度和近期文件变动，提示接手方从哪里查起。必要时补一句下一步即可，不用再请 Claude 总结。未保存的修改和聊天记录不会转交。[断额接手](docs/GUIDE.md#claude-额度突然用完)

- **其他入口**　安装面板后，也可双击 `Handoff.command` 打开接手窗口。仅用终端时可运行 `./Handoff.command --terminal`。
- **跨 Mac 接手**　按[同步设置](docs/GUIDE.md#可选的跨-mac-接手)在两台 Mac 上配置同一同步目录，用「接入项目」添加已有文件夹。先结束原电脑的接手，等两端同步完成再换机。
- **语言与自启动**　Cast Meter 跟随 macOS 语言，支持简体中文和英文。想让它登录时自动启动，运行 `/usr/bin/python3 -I -B configure.py --login-item`。[额度查询条件](docs/GUIDE.md#看额度)

## 致谢与许可

感谢 [Cage](https://claude-cage.com/) 提供 Claude 的隔离运行环境和主机插件接口。感谢数字生命卡兹克分享[三模型协作指南](https://x.com/Khazix0918/status/2124680457623425334)并开源 [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast)。本项目在此基础上接入 Cage 原生对话，增加了按需分工、额度面板和项目接手。

[MIT 许可证](LICENSE) · [上游代码与技术参考](NOTICE.md)
