# Agent Cast Research

**简体中文** · [English](README.en.md)　｜　[安装](#在-mac-上安装完整工作流) · [项目接手](#用菜单栏交接项目) · [操作手册](docs/GUIDE.md) · [科研手册](docs/RESEARCH.md)

**在 Cage 的 Claude Code 里说「这次请 Codex 和 Gemini 一起做，你来分工」。两家各自在 Mac 上的独立项目副本中工作，Claude 在原对话核对差异、解决冲突，按你的要求合并。**

这套 macOS 工作流面向中国内地等地区通过 [Cage](https://claude-cage.com/) 使用 Claude 的科研人员和开发者。**Agent Cast** 让你决定何时协作，既可以交给 Claude 分工，也可以直接点名。**Cast Meter** 在菜单栏显示协作进度和三家额度，也能把同一个项目交给下一位助手继续做。

![戴眼镜的狐狸用放大镜核对实验记录，身旁的小猫检查代码，猫头鹰举起一张对比图。](docs/images/collaboration.jpg)

## 三家怎样分工

参考[数字生命卡兹克的协作思路](https://x.com/Khazix0918/status/2124680457623425334)，可以从下面的分工开始。每次任务都能重新安排。

| 助手 | 优势 | 科研和开发中可以交给它的工作 |
|---|---|---|
| **Claude Code** · Cage 内 | 跟进上下文、拆解问题、综合判断 | 梳理论文与需求、规划实验、协调分工、核对结果、设计图表和汇报材料 |
| **Codex** · Mac 本机 | 把算法落实到代码，从边界条件里找问题 | 审查统计逻辑，在副本里修代码、补测试并运行离线验证 |
| **Gemini** · Mac 本机，通过 Antigravity | 从不同角度设计方案、组织文字 | 提出独立对照、比较技术路线、起草论文段落、审稿回复或产品文档 |

### 在 Claude 里直接说你需要什么

**你决定何时协作。** 直接提问时，Claude 独立完成。需要第二个视角时，明确说「这次请其他助手参与」。可以只说目标和限制，让 Claude 安排人选和分工。

> 新算法准确率高了 2 个百分点，训练时间却翻了一倍。预算只够补两组实验。这次请另外两家一起评估，你来分工。最后告诉我该跑哪两组、为什么。

**手动分工。** 直接点名，也可以限定某一步由 Claude 独立完成。

> 我们的客户端遇到超时就重发请求。请 Codex 找出可能导致任务重复执行的情况，让 Gemini 独立设计防重复提交的方案。你比较两份意见，列出上线前要补的测试，先别改代码。

**接着让两家改文件。** 在 Cage 中打开已登记的单个项目文件夹。Claude 有写入权限时，在原对话接着说就行。

> 按选定的方案，请两家在完整副本里修复重试逻辑、补回归测试、更新接口文档。你来分工。如果两家修改了同一个文件，保留合理的改动，复跑关键测试，通过后再合并。说清楚取舍和没验证的地方。

**想再查一遍时，直接在原对话里追问。** 比如「让 Gemini 接着刚才的方案说，如果请求已经成功、回执却丢了怎么办？」或者「我已经应用了修改，请 Codex 只读复核这次变化，重点查重复提交，先别改文件。」

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.svg">
  <img src="docs/workflow.svg" width="1060" alt="Cage 内的 Claude 负责规划和核验。Mac 上的 Agent Cast 将任务摘要发给 Codex 或 Gemini，再把建议带回原对话。交接时先停止写入，再选择下一位助手继续处理同一项目。">
</picture>

**两家都能看懂项目全貌。** 例如 Codex 可以对照接口文档查 `src/`，Gemini 也能读实现和测试再改文档。两个副本从同一份源码和文稿开始，各自按需读取。即使改了同一行，Claude 也会拿到各自的差异。只想听建议时用普通咨询，只发简短摘要。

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
2. 说「这次让 Codex 和 Gemini 一起做，各用完整副本。你来分工，先给我看合并建议，别写回」。补上具体目标和验收条件。若只想交出部分内容，也可以说「只给 Gemini `draft.md`，请它精简第一段」。
3. 在弹窗里核对项目、接收方和范围。`./` 指项目中通过筛选的全部源码和文稿，双方都可以用它。只授权你信任、允许发给相应服务并可在本机测试的内容。看过建议后说「验证合并结果，通过后写回」。

**完整副本包含什么？** 插件按文件类型和安全规则筛选，跳过隐藏项、数据目录和二进制附件等。无固定文件数或单文件配额，共同输入快照有 128 MiB 保护上限。同一份输入只计一次，长差异可分段领取。[文件范围、冲突处理与失败排查](docs/GUIDE.md#独立项目副本)

旧版用户在原安装目录更新代码后，运行 `/usr/bin/python3 -I -B configure.py --upgrade-plugin`。在 Cage 插件页点击「重新加载插件」，再打开「Agent Cast → 工具」。核对版本 1.8.0 和工具说明中的「独立方案 plan」「只读审改动 review」，仅看版本号可能仍在用旧服务。已有项目若还要求主动派活或禁止重叠，请先[升级项目规则](docs/GUIDE.md#更新和维护)，再新开 Claude Code 对话。

### 常用操作

| 想做什么 | 怎么做 |
|---|---|
| 独立方案与交叉审查 | 「让两家分别设计方案，不要透露你的初判。」选好后再说「请 Codex 对照项目审方案，Gemini 查遗漏的假设。只列证据和风险。」 |
| 接着问或复核修改 | 明确说「接着上轮追问」或「只复核刚修的部分」。文字追问续接原助手会话。项目复核重新读取同一范围的当前副本，优先检查变化。[追问与复核](docs/GUIDE.md#追问与复核) |
| 减少重复调用 | 只发必要摘要。插件在同一进程内分别检查每位助手的记录，3 分钟内跳过已成功的相同咨询。副本客户端运行失败后该助手冷却 5 分钟，不自动重试 |
| 领取慢任务的回复 | 出现 `pending` 时，在原对话说「请领取刚才的结果」。`agent_cast_result` 凭码领取，不会再次请求 Codex 或 Gemini。领取码在当前插件进程内有效 15 分钟 |
| 深入复核或生成小段源码 | 可只指定一家，如「这次仅请 Codex 深度分析，Gemini 用普通档」或「请 Codex 用 work 模式新建源码」。代码只写入独立的新目录，供你检查后采用 |
| 减少弹窗 | 默认每次询问。可在 Cage 的「插件 → Agent Cast → 授权与权限」选「始终允许」。普通咨询和领取可免弹窗。副本派活也可在本机单独开启免确认。[授权与限额](docs/GUIDE.md#插件授权) |
| 单独发起一轮三家协作 | 解锁 Cage 后双击 `Agent Cast.command` 并输入任务。独立启动器每次都会请两家参与，由 Claude 拆题和复核，结果保存在 `runs/` 下本轮的 `RESULT.md`。[启动器用法](docs/GUIDE.md#备用入口--mac-独立启动器) |

**独立启动器和 Claude 额度查询** 要求 Cage 已登记默认工作目录 `~/.claude-cage-downloads` 且目录为空。若失败，先核对 Cage 默认目录和下载内容，把要保留的文件妥善移走。原对话里的普通咨询无需这个空目录。

Claude 留在 Cage 内。Codex 和 Gemini 通过 Mac 的网络和各自的账号访问服务。只发送获准分享的内容，只向 Cage 登记需要使用的项目子目录。[安全与隐私](SECURITY.md) · [客户端路径与升级](docs/GUIDE.md#更新和维护)

## 用菜单栏交接项目

想看实时进度、查额度或换人继续工作时，在仓库根目录构建 **Cast Meter**。应用依赖仓库里的脚本，构建后请留在原处。

```sh
zsh meter/build.sh && open "./Cast Meter.app"
```

**协作开始后，左键点菜单栏的「额度」看进度，右键打开「项目接手」。** 例如 Claude 在等待结果，Codex 在跑测试，Gemini 在改文稿。面板打开时每秒读取一次本机状态，不用催问模型，也不额外消耗 token。看到「待领取」时，回原对话说「请领取刚才的结果」。

进度栏显示 [Agent Cast 能观察到的最近操作](docs/GUIDE.md#协作进度)。原生对话显示到「已回传 Claude」，合并是否完成请看原对话。上方是额度和重置时间，下方是近 7 天用量。以下截图使用虚构数据，点击可放大。

<p align="center">
  <a href="docs/images/quota-zh.png"><img src="docs/images/quota-zh.png" width="283" alt="Cast Meter 显示三家额度、协作进度与用时。Claude 等待结果，Codex 运行测试，Gemini 修改文件"></a>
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

感谢 [Cage](https://claude-cage.com/) 提供 Claude 的隔离运行环境和主机插件接口。感谢数字生命卡兹克分享[三模型协作指南](https://x.com/Khazix0918/status/2124680457623425334)并开源 [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast)。本项目在此基础上接入 Cage 原生对话，增加了协作进度、额度面板和项目接手。

[MIT 许可证](LICENSE) · [上游代码与技术参考](NOTICE.md)
