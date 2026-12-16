# Agent Cast Research

**简体中文** · [English](README.en.md)　｜　[安装](#在-mac-上安装完整工作流) · [项目接手](#用菜单栏交接项目) · [操作手册](docs/GUIDE.md) · [科研示例](docs/RESEARCH.md)

**在 Cage 里用 Claude Code 统筹任务，按需请 Mac 上的 Codex 检查代码、Gemini 设计方案。在原对话里就能看到两家的建议。**

这套 macOS 工作流面向中国内地等地区通过 [Cage](https://claude-cage.com/) 使用 Claude 的科研人员和开发者。**Agent Cast** 让 Claude 自主分工，也支持你直接点名。**Cast Meter** 在菜单栏显示三家额度，也能把同一个项目交给下一位助手继续做。

![戴眼镜的狐狸用放大镜核对实验记录，身旁的小猫检查代码，猫头鹰举起一张对比图。](docs/images/collaboration.jpg)

## 三家怎样分工

参考[数字生命卡兹克的协作思路](https://x.com/Khazix0918/status/2124680457623425334)，可以从下面的分工开始。每次任务都能重新安排。

| 助手 | 优势 | 科研和开发中可以交给它的工作 |
|---|---|---|
| **Claude Code** · Cage 内 | 跟进上下文、拆解问题、综合判断 | 梳理论文与需求、规划实验、协调分工、核对结果、设计图表和汇报材料 |
| **Codex** · Mac 本机 | 把算法落实到代码，从边界条件里找问题 | 审查统计逻辑、排查故障、补测试。接手项目后可修改代码、运行实验 |
| **Gemini** · Mac 本机，通过 Antigravity | 从不同角度设计方案、组织文字 | 提出独立对照、比较技术路线、起草论文段落、审稿回复或产品文档 |

### 在 Claude 里直接说你需要什么

**自动分工。** 只说目标和限制。简单任务由 Claude 自己完成，需要复核时可请一家帮忙。两项工作彼此独立时，可同时咨询两家。

> 新算法准确率高了 2 个百分点，训练时间却翻了一倍。预算只够补两组实验。请判断还缺什么证据，必要时请其他助手独立复核，最后告诉我该跑哪两组、为什么。

**手动分工。** 直接点名，也可以限定某一步由 Claude 独立完成。

> 我们的客户端遇到超时就重发请求。请 Codex 找出可能导致任务重复执行的情况，让 Gemini 独立设计防重复提交的方案。你比较两份意见，列出上线前要补的测试，先别改代码。

随时可以改成「这次只问 Gemini」或「你自己做」。更多用法见[从读论文到写作](docs/RESEARCH.md#从当前任务开始)和[实验与返修](docs/RESEARCH.md#论文返修中的三家协作)。

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.svg">
  <img src="docs/workflow.svg" width="1060" alt="Cage 内的 Claude 负责规划和核验。Mac 上的 Agent Cast 将任务摘要发给 Codex 或 Gemini，再把建议带回原对话。交接时先停止写入，再选择下一位助手继续处理同一项目。">
</picture>

**想听意见，用对话咨询。** Agent Cast 的普通咨询只发送简短的任务文字，不会自动共享项目目录。Claude 收到回复后负责核验、取舍和汇总。

**要改现有文件，用项目接手。** 你选择下一位助手，它在同一目录里继续工作。三家都能担任项目主持人，原生对话中的 Agent Cast 调度由 Cage 内的 Claude 发起。

## 在 Mac 上安装完整工作流

### 准备客户端

1. 安装 Xcode Command Line Tools。下载仓库并解压到云盘外的固定位置，在终端进入含有 `configure.py` 的目录。
2. 安装并启动 [Cage](https://claude-cage.com/)，确认隔离检查通过，在 Cage 内登录 Claude Code。
3. 在 Mac 本机安装并登录 [Codex CLI](https://developers.openai.com/codex/cli/) 和 [Antigravity CLI](https://antigravity.google/docs/cli/overview)（用于 Gemini）。确认终端能找到 `codex` 和 `agy`。

### 接入 Claude 原生对话

首次安装前，查看[插件权限](native/agent-cast/plugin.json)和[源码](native/agent-cast/server.py)。在仓库根目录运行以下命令。

```sh
/usr/bin/python3 -I -B configure.py
/usr/bin/python3 -I -B configure.py --install-plugin
```

在 Cage 的「插件」页点「重新加载插件」，确认 Agent Cast 已启用。新开 Claude Code 对话，或在 `/mcp` 中重新连接 `computer`。看到 `agent_cast` 后，就能试试[上面的分工示例](#在-claude-里直接说你需要什么)。

### 常用操作

| 想做什么 | 怎么做 |
|---|---|
| 减少重复调用 | 只发必要摘要。插件在同一进程内分别检查每位助手的记录，3 分钟内跳过已成功的相同咨询。确需再算时明确说「重新计算」 |
| 领取慢任务的回复 | 出现 `pending` 时，在原对话说「请领取刚才的结果」。`agent_cast_result` 凭码领取，不会再次请求 Codex 或 Gemini。领取码在当前插件进程内有效 15 分钟 |
| 深入复核或生成小段源码 | 明确说「请深度分析」或「请 Codex 用 work 模式新建源码」。代码只写入独立的新目录，供你检查后采用 |
| 减少弹窗 | 默认每次询问。可在 Cage 的「插件 → Agent Cast → 授权与权限」选「始终允许」。普通咨询和领取可免弹窗，生成源码、深度分析和强制重算仍单独确认。[授权与限额](docs/GUIDE.md#插件授权) |
| 单独发起一轮三家协作 | 解锁 Cage 后双击 `Agent Cast.command` 并输入任务。独立启动器每次都会请两家参与，由 Claude 拆题和复核，结果保存在`runs/` 下本轮的 `RESULT.md`。[启动器用法](docs/GUIDE.md#备用入口--mac-独立启动器) |

独立启动器和 Claude 额度查询都需要 Cage 的默认工作目录 `~/.claude-cage-downloads` 已登记且为空。

Claude 留在 Cage 内。Codex 和 Gemini 通过 Mac 的网络和各自的账号访问服务。只发送获准分享的内容，只向 Cage 登记需要使用的项目子目录。[安全与隐私](SECURITY.md) · [客户端路径与升级](docs/GUIDE.md#更新和维护)

## 用菜单栏交接项目

想查看额度或换人继续工作时，在仓库根目录构建 **Cast Meter**。应用依赖仓库里的脚本，构建后请留在原处。

```sh
./meter/build.sh
open "./Cast Meter.app"
```

**左键点菜单栏的「额度」看用量，右键打开「项目接手」。** 上半栏显示各家提供的 5 小时、7 天剩余额度和重置时间。下半栏列出近 7 天 Agent Cast 派活中的 Codex 用量和 Gemini 估算用量。截图使用虚构数据，点击可放大。

<p align="center">
  <a href="docs/images/quota-zh.png"><img src="docs/images/quota-zh.png" width="334" alt="中文额度面板，显示三家账号的 5 小时和 7 天剩余额度、重置时间及近 7 天用量"></a>
  <a href="docs/images/handoff-zh.png"><img src="docs/images/handoff-zh.png" width="438" alt="中文项目接手窗口，查看 ScoreCheck 进度和下一步，准备从 Claude 切换到 Codex"></a>
</p>

1. **建项目，选主持人。** 点「新建项目」，默认由 Claude 主持，也可选 Codex 或 Gemini。把共用文件直接放进项目目录。原聊天和临时附件不会随项目转交。
2. **保存进度，停止写入。** 可点「复制收尾语」，粘贴到原对话，请它更新 `PROGRESS.md`。保存文件并停止原任务后，点「结束桌面接手」或退出接手终端。
3. **换人继续。** 选项目和接手方，选择桌面端或终端。终端打开后可直接输入任务。使用桌面端时，点「复制接手语」，再点「交给…」，核对新客户端里的项目目录，粘贴并发送。[三家桌面端操作](docs/GUIDE.md#桌面接手和文件)

**如果额度突然用完**，先停止写入，结束桌面接手或退出接手终端，再点「刷新」。面板会列出已保存的进度和近期文件变动，提示接手方从哪里查起。必要时补一句下一步即可，不用再请 Claude 总结。未保存的修改和聊天记录不会转交。[断额接手](docs/GUIDE.md#claude-额度突然用完)

- **其他入口**　安装面板后，也可双击 `Handoff.command` 打开接手窗口。仅用终端时可运行 `./Handoff.command --terminal`。
- **跨 Mac 接手**　按[同步设置](docs/GUIDE.md#可选的跨-mac-接手)在两台 Mac 上配置同一同步目录，用「接入项目」添加已有文件夹。先结束原电脑的接手，等两端同步完成再换机。
- **语言与自启动**　Cast Meter 跟随 macOS 语言，支持简体中文和英文。想让它登录时自动启动，运行 `/usr/bin/python3 -I -B configure.py --login-item`。[额度查询条件](docs/GUIDE.md#看额度)

## 致谢与许可

感谢 [Cage](https://claude-cage.com/) 提供 Claude 的隔离运行环境和主机插件接口。感谢数字生命卡兹克分享[三模型协作指南](https://x.com/Khazix0918/status/2124680457623425334)并开源 [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast)。本项目在此基础上接入 Cage 原生对话，增加了按需分工、额度面板和项目接手。

[MIT 许可证](LICENSE) · [上游代码与技术参考](NOTICE.md)
