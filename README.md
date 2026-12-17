# Agent Cast Research

**简体中文** · [English](README.en.md)　｜　[安装](#在-mac-上安装完整工作流) · [第一次协作](#第一次咨询) · [怎么提问](#常用操作) · [Cast Meter](#用菜单栏交接项目) · [升级与排错](#升级与排错)

**在 Cage 里和 Claude 对话，让 Mac 上的 Codex 和 Gemini 一起解决问题。** 你决定何时协作。可以点名分工，也可以只给目标和限制，让 Claude 安排、核验并汇总。

这套 macOS 工作流面向中国内地等地区通过 [Cage](https://claude-cage.com/) 使用 Claude 的科研人员和开发者。日常协作只需安装 **Agent Cast** 插件。想看进度、查额度或换人继续写项目，再加菜单栏应用 **Cast Meter**。

![戴眼镜的狐狸用放大镜核对实验记录，身旁的小猫检查代码，猫头鹰举起一张对比图。](docs/images/collaboration.jpg)

## 三家怎样分工

假设你要在组会上解释一个结果。新系统在答过的题里正确率更高，却跳过了五分之一的题。能直接说它更好吗？

> 这次请 Codex 和 Gemini 一起看。给定同一批 100 道题，A 全答、答对 84 道，B 答了 80 道、答对 72 道。请你分工，核对比较是否公平，再给我一张结果表和一句可以用在汇报里的结论。

参考[数字生命卡兹克的协作思路](https://x.com/Khazix0918/status/2124680457623425334)，这一轮可以这样安排。

| 助手 | 适合的工作 | 这一轮的贡献 |
|---|---|---|
| Codex · Mac | 计算、实现、测试和查漏 | 分开计算答题覆盖率、已答题正确率和全部题中答对的比例 |
| Gemini · Mac 上的 Antigravity | 独立方案、反例和写作 | 追问跳过的题是否更难，指出现有数据不足以支持哪些说法 |
| Claude Code · Cage | 规划、核验、整合和图表呈现 | 核对分母，将三项指标并排展示，解释取舍 |

**B 在已答题上的正确率为 90%，高于 A 的 84%，但 B 总共少答对 12 道。** 如果任务允许拒答，还要知道拒答和错答各有什么代价，才能决定选谁。

开发任务也可以直接点名。「客户端超时后重试，偶尔重复扣库存。请 Codex 查重复执行的路径，Gemini 独立设计防重方案。你比较取舍，先别改代码。」

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.svg">
  <img src="docs/workflow.svg" width="1060" alt="Cage 内的 Claude 负责规划和核验。Mac 上的 Agent Cast 将任务摘要发给 Codex 或 Gemini，再把建议带回原对话。交接时先停止写入，再选择下一位助手继续处理同一项目。">
</picture>

**咨询、派活、接手有什么区别？**

- **文字咨询**（`ask`）只发必要的摘要。审方案或审改动时，可以另请助手查阅只读副本，交回意见。
- **副本派活**（`copy`）让两家各自读写独立副本、跑离线测试。可以改同一文件。Claude 比较差异、解决冲突、验证后按你的要求写回。日常协作无需换窗口。
- **项目接手**适合 Claude 额度用完或想换桌面端时使用。先停止原助手写入，再让接手方直接操作原件。插件派活仍需在 Cage 内的 Claude 对话发起。

## 在 Mac 上安装完整工作流

已有旧版请看[升级与排错](#升级与排错)。首次安装需要 macOS 14 或更新版本、三家可用账号和额度。下面的命令都在 **Mac 自带的「终端」** 运行，按 ⌘ 空格搜索「终端」。每行执行成功再继续。

### 准备客户端

**1. 安装 [Apple 命令行工具](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools/)。**

```sh
xcode-select -p || xcode-select --install
```

如有弹窗，等安装完成。再次执行 `xcode-select -p` 应显示工具目录。

**2. 在 Cage 内准备 Claude。** 按[安装指南](https://claude-cage.com/docs/installation/)把 Cage 0.2.0 或更新版放到「应用程序」。解锁、启动环境，确认网络与隔离检查通过，保持主机模式关闭。

已有项目可以直接选。第一次用 Cage 时，先在访达「前往 → 个人」下建一个空文件夹 `CastPractice`，在[工作台](https://claude-cage.com/docs/workbench/)点「项目」旁的 **＋ → 添加本机项目**，只选这个文件夹并创建项目。从项目行打开 Claude Code 终端并登录。无需在 Mac 本机安装 Claude。

**3. 在 Mac 上安装 [Codex CLI](https://developers.openai.com/codex/cli/) 和 [Antigravity CLI](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli)。** 需要两个命令行工具，桌面端可选。装好后新开终端。

```sh
command -v codex
command -v agy
```

应各显示一个路径。还没登录时分别执行以下命令，完成授权。

```sh
codex login
agy login
```

**4. 下载本仓库。** 在 GitHub 首页点 **Code → Download ZIP**。解压，把含 `configure.py` 的文件夹改名为 `agent-cast-research`，放到访达「前往 → 个人」下。安装目录留在本机，和项目目录分开，不要共享给 Cage。

```sh
cd "$HOME/agent-cast-research" && ls configure.py
```

看到 `configure.py` 再继续。另选位置时，输入 `cd ` 后把文件夹拖入终端并回车。以后每次新开终端运行本仓库命令，先回到这个目录。

### 接入 Claude 原生对话

[插件](native/agent-cast/server.py)运行在 Mac 上，需要[文件、命令和网络权限](native/agent-cast/plugin.json)。Claude 仍留在 Cage 内。Codex 和 Gemini 通过 Mac 的网络访问各自服务，只发送获准分享的内容。[安全边界](SECURITY.md)

```sh
/usr/bin/python3 -I -B configure.py
/usr/bin/python3 -I -B configure.py --install-plugin
```

第一行配置客户端，第二行安装插件，均不调用模型。回到 **Cage → 插件**，启用插件总开关，点「重新加载插件」。打开 **Agent Cast → 工具**，确认能看到 `agent_cast` 和 `agent_cast_result`。在项目里新开 Claude Code 对话，输入 `/mcp`，确认 `computer` 已连接。

### 第一次咨询

在刚才的 Claude Code 对话发送下面这句话。只用 Claude 和 Codex 的额度，项目里可以是空的。

> 请用 Agent Cast 只问 Codex 一次。脚本重跑时怎样避免覆盖上次的输出？只给一条建议，不读写文件。

出现授权窗口时核对接收方和摘要。**看到 `agent_cast` 成功调用，且原对话收到 Codex 的建议**，就跑通了。想检查 Gemini，可以把 Codex 换成 Gemini。只想咨询，到这里就可以开始工作。

### 第一次用独立副本

用刚才的 `CastPractice` 练习。若以后还想从菜单栏换人，建议改用 [Cast Meter 新建项目](#第一次打开项目和换人)并选 Claude 主持。两种方式选一种即可。

1. **准备文件。** 在空项目里先对 Claude 说「请独立新建 `results.md`，只写入这组虚构记录。同一批 100 道题，A 全答、答对 84 道，B 答了 80 道、答对 72 道。」每位助手的范围里至少要有一个可用文件。
2. **在原对话派活。**「请两家各用完整副本。Codex 新建 `metrics.py` 计算覆盖率和已答题正确率，运行验证。Gemini 在 `results.md` 补一张比较表和一句结论。你核对两份结果，先展示合并建议，暂不写回。」
3. **验收后再写回。** 核对表中 B 的覆盖率为 80%、已答题正确率为 90%。查看实际运行结果和未验证项。满意后说「请验证合并版本，通过后写回」。最后确认项目里有 `metrics.py` 和更新后的 `results.md`。

`./` 表示选定项目中通过筛选的源码和文稿。只想分享一部分时，点明 `src/` 或 `results.md` 即可。PDF、CSV、隐藏项和常见数据目录不会进入副本。链接、未下载文件或敏感内容可能使任务停止。共同输入快照上限 128 MiB。[文件范围、冲突和验收](docs/GUIDE.md#独立项目副本)

### 常用操作

| 想做什么 | 在 Claude 中怎么说或怎么做 |
|---|---|
| 独立出方案 `plan` | 「请两家分别提出验证方案，不透露你的初判。」 |
| 交叉审方案 `check` | 「请 Codex 对照项目查可行性，Gemini 找出没有排除的解释。只提意见。」 |
| 接着追问 `follow` | 「接着问 Gemini，如果只能增加一组对照，它会选哪组？」文字追问会延续该助手的会话并消耗额度。最新续问码在插件重载前有效，最长 30 分钟 |
| 只审改动 `review` | 「我已写回。让 Codex 复核刚修的部分，不改文件。」项目复核重建同一范围的副本，优先查变化。初审后最多再复核一次 |
| 领取慢任务 | 看到 `pending` 时说「请领取刚才的结果」。15 分钟内在原对话领取，不重新调用两家。长差异要领完 |
| 临时提高推理强度 | 「这次只有 Codex 深度分析，Gemini 保持普通档。」深度请求另行确认 |
| 从零写小段源码 `work` | 「请 Codex 用 work 模式新建一个去重函数。」只在新目录生成源码。改现有项目请用副本派活 `copy` |
| 无需协作 | 「这次你独立完成。」普通请求默认由 Claude 处理 |

**默认模型。** Codex 沿用 CLI 默认模型，Gemini 普通咨询用 Gemini 4 Neon Medium。可[查看推理档位和重算规则](docs/GUIDE.md#按需派活)。

**控制调用次数。** 默认逐次确认。可在 Cage 的「插件 → Agent Cast → 授权与权限」选择「始终允许」，副本免确认还需[单独开启](docs/GUIDE.md#插件授权)。插件跳过 3 分钟内相同的成功咨询。确需重算时说「请重新计算这次咨询」。副本客户端运行失败后该助手冷却 5 分钟，不自动重试。领取码和续问码不同，Claude 会处理。[追问与增量复核](docs/GUIDE.md#追问与复核)

**其他用法。** 研究任务可看[读论文、做实验和返修](docs/RESEARCH.md)。不打开原对话时，可双击 [Agent Cast.command](docs/GUIDE.md#备用入口--mac-独立启动器) 单独讨论。每次都会调用三家，写入 `runs/` 下该轮的 `RESULT.md`，不会接续当前项目。

## 用菜单栏交接项目

**Cast Meter 可选。** 在安装目录运行下面的命令，构建后让应用留在原处。默认跟随 macOS 语言，支持简体中文和英文。

```sh
zsh meter/build.sh && open "./Cast Meter.app"
```

想在每次登录 Mac 时自动启动，运行 `/usr/bin/python3 -I -B configure.py --login-item`。

- **左键点「额度」** 看三家额度、重置时间、协作进度和近 7 天的子模型用量。面板打开时每秒读一次本地进度，不额外消耗 token。点轮次编号切换记录。「已回传 Claude」只表示结果送达，最终合并情况看原对话。[进度](docs/GUIDE.md#协作进度) · [额度与估算](docs/GUIDE.md#看额度)
- **右键点「额度」** 打开「项目接手」。下面两张图均为虚构数据，点击放大。

<p align="center">
  <a href="docs/images/quota-zh.png"><img src="docs/images/quota-zh.png" width="283" alt="Cast Meter 显示三家额度、协作进度与用时。Claude 等待结果，Codex 运行测试，Gemini 修改文件"></a>
  <a href="docs/images/handoff-zh.png"><img src="docs/images/handoff-zh.png" width="438" alt="中文项目接手窗口，查看 ScoreCheck 进度和下一步，准备从 Claude 切换到 Codex"></a>
</p>

### 第一次打开项目和换人

1. 点「新建项目」，例如 `PaperDraft`。默认 Claude 主持，点「新建并登记到 Cage」。选 Codex 或 Gemini 时点「只新建项目」。本地模式若以后还要用 Claude，**在放文件或修改模板前**点「登记到 Cage」。
2. 点「打开目录」，把共用材料放进去，保留规则和进度文件。按上面的安装位置，默认目录为 `~/共享项目/PaperDraft`。在 Cage 单独创建的项目不会自动出现在本地接手列表，聊天附件也不会自动共享。
3. 选主持人和「终端」或「桌面端」，点「打开…」。新建项目本身不会启动对话。只有命令行工具时选「终端」。桌面端使用 Cage 内的 Claude Desktop → Code，以及 Mac 上的 ChatGPT（含 Codex）或 Antigravity。[桌面端如何选目录](docs/GUIDE.md#桌面接手和文件)
4. 换人前点「复制收尾语」，发给原助手更新 `PROGRESS.md`。保存并停止写入，退出接手终端或点「结束桌面接手」。这不会替你停止桌面任务。
5. 选下一位，点「复制接手语」和「交给…」。核对新窗口的文件夹，再粘贴发送。下一位可以读文件和进度，无法继承原聊天。

**突然断额**时可跳过收尾语。先保存并停止原任务，结束接手后刷新。查看近期文件变化，按需补一句下一步，交给新助手核实后继续。[断额接手](docs/GUIDE.md#claude-额度突然用完)

**项目没出现在列表里？** 如果你直接在 Cage 绑定了 Mac 上的文件夹，保存并停止原任务后，可用 Codex 或 Antigravity 打开同一个本地文件夹。让它先核对已保存的文件，并补充只在聊天里说过的目标。无需新建同名项目。

也可以双击 `Handoff.command`，或运行 `./Handoff.command --terminal` 使用纯终端入口。需要换电脑时，先在两台 Mac [配置同步目录](docs/GUIDE.md#可选的跨-mac-接手)，用「接入项目」连接已有文件夹，等原电脑停止写入且同步完成后再接手。

## 升级与排错

| 遇到的问题 | 先检查这里 |
|---|---|
| 找不到 `codex` 或 `agy` | 新开终端重新检查路径。已知可执行文件位置时，在配置命令末尾加 `--codex "/实际路径/codex"` 或 `--agy "/实际路径/agy"`，再安装插件 |
| Claude 只自己回答 | 确认已明确邀请另一家。检查 Cage 已解锁、隔离检查通过，重新加载插件，再用 `/mcp` 重连 `computer` 或新开对话 |
| 咨询成功，副本没发出 | 确认只绑定一个文件夹，名称唯一且[符合命名要求](docs/GUIDE.md#独立项目副本)，范围内有可用文件。接手项目应由 Claude 主写，同步项目还需在本机启动 Claude 接手 |
| Claude 额度无法读取或独立启动器停止 | 两者要求 Cage 已登记默认空目录 `~/.claude-cage-downloads`。先妥善移走需保留的下载内容。原生对话咨询无需这个空目录 |

**升级已有安装。** 先收齐结果并停止任务。按[升级步骤](docs/GUIDE.md#更新和维护)在原位置更新代码，再运行 `/usr/bin/python3 -I -B configure.py --upgrade-plugin`。在 Cage 重新加载插件，打开「Agent Cast → 工具」。确认版本 1.8.0，工具说明中出现「独立方案 plan」和「只读审改动 review」。如果只更新了版本号，旧服务可能还在运行。

[完整操作手册](docs/GUIDE.md) · [安全与隐私](SECURITY.md) · [备份与卸载](docs/GUIDE.md#更新和维护)

## 致谢与许可

感谢 [Cage](https://claude-cage.com/) 提供 Claude 的隔离运行环境和主机插件接口。感谢数字生命卡兹克分享[三模型协作指南](https://x.com/Khazix0918/status/2124680457623425334)并开源 [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast)。本项目在此基础上接入 Cage 原生对话，增加了协作进度、额度面板和项目接手。

[MIT 许可证](LICENSE) · [上游代码与技术参考](NOTICE.md)
