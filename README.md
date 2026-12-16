# Agent Cast Research

**简体中文** · [English](README.en.md)　｜　[快速上手](#在-mac-上安装完整工作流) · [操作手册](docs/GUIDE.md) · [科研示例](docs/RESEARCH.md) · [安全与隐私](SECURITY.md)

**在 Cage 里和 Claude 讨论一个难题，让 Mac 上的 Codex 查代码、Gemini 设计实验。两份意见都会回到你和 Claude 的对话里。**

Agent Cast Research 是一套 macOS 协作工具，面向中国内地等地区通过 [Cage](https://claude-cage.com/) 使用 Claude 的科研人员和开发者。你可以在 Claude Code 里直接分工，也可以让 Claude 自己判断什么时候需要帮手。Agent Cast 负责传递任务和回复，省去你在三个窗口之间反复复制上下文的麻烦。

![戴眼镜的狐狸用放大镜核对实验记录，身旁的小猫检查代码，猫头鹰举起一张对比图。](docs/images/collaboration.jpg)

## 准确率涨了 8 个点，新版能上线吗？

*一个虚构的论文返修故事*

周四晚上，离交返修稿还剩 36 小时。你们给文献检索助手加了一步，让它把找来的论文按相关性重新排序。你刚在摘要里写下全文最满意的一句话。

> 加入重排模块后，文献检索助手的准确率从 82% 提升到 90%。

你又读了一遍审稿意见。**“你们还把候选文献从 20 篇增加到了 40 篇。怎么知道是哪项改动起了作用？”**

负责周五上线的同事也发来消息。**“同样跑了 100 道题，新版怎么只交回 80 份答案？”**

预算只够再跑两组实验。你在 Cage 里打开 Claude Code，把这两条消息、评测摘要和脚本片段放进同一段对话。

> 摘要里这句话还能留吗？明天能合并代码吗？请找人独立审查评分逻辑，再帮我设计两组最有用的对照。先别跑实验。

**Claude 把问题分成两路。** 一路请 Codex 看评分脚本里的筛选条件，另一路请 Gemini 设计对照。Agent Cast 把两段简短的任务说明分别发到 Mac 上，两家可以同时开工。

**Codex 找到了那 20 道题。** 它们都超时了。脚本先删掉超时记录，再算出 72 ÷ 80 = 90%。可用户关心的是，问 100 次，有几次能在 30 秒内拿到正确答案？旧版没有超时，答对 82 题，新版只有 72 题。

**Gemini 建议把两个改动拆开。** 第一组保留 20 篇候选，只加重排。第二组取 40 篇，但关掉重排。加上已有结果，正好凑齐四种组合。

两份回复回到原对话。Claude 提议，四组都用同一批题、同一份文献库和同样的 30 秒时限。你确认后，在[项目接手](#用菜单栏交接项目)里把目录交给 Codex。它修正评分脚本，补上超时测试，跑完两组对照。

Claude 接回项目，核对日志，把开启重排前后的分数画在一张图上。两条线，一条向上，一条向下。

| 30 秒内答对的题数（每组 100 题） | 不重排 | 重排 |
|---|---:|---:|
| 取 20 篇 | 82（旧版） | **86**（补测） |
| 取 40 篇 | 80（补测） | 72（拟上线版） |

周五早上，你删掉了摘要里那句最喜欢的话。Gemini 帮你起草审稿回复，Claude 对照图表逐句核查。**在这组题上，取 20 篇时，开启重排后多答对了 4 题。取 40 篇时，反而少答对了 8 题。**

给同事的回复更短。

> 先别合并。查查时间花在了哪一步。下一轮换一批题，试试 20 篇加重排。

[查看从实验设计到审稿回复的分步指令](docs/RESEARCH.md#论文返修中的三家协作)

## 三家怎样协作

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.svg">
  <img src="docs/workflow.svg" width="1060" alt="Cage 内的 Claude 负责规划和核验。Mac 上的 Agent Cast 将任务摘要发给 Codex 或 Gemini，再把建议带回原对话。交接时先停止写入，再选择下一位助手继续处理同一项目。">
</picture>

- **想听第二种意见，就在原对话里问。** 普通咨询只传任务文字，不会自动共享项目目录。改一段图注，Claude 自己就能做。也可以直接说「这次只请 Codex 找反例」或「让 Gemini 先提一个不同的方案」。
- **需要换人改文件，就交接项目。** 下一家打开同一目录，从已保存的文件和进度接着做。聊天记录和临时附件留在原客户端。

## 在 Mac 上安装完整工作流

### 准备客户端

1. 在 Mac 上安装 Xcode Command Line Tools。下载仓库，解压到云盘外的固定位置，在终端进入含有 `configure.py` 的目录。
2. 安装并启动 [Cage](https://claude-cage.com/)。确认隔离检查通过，在 Cage 内登录 Claude Code。
3. 在 Mac 本机安装并登录 [Codex CLI](https://developers.openai.com/codex/cli/) 和 [Antigravity CLI](https://antigravity.google/docs/cli/overview)（用于 Gemini）。终端应能找到 `codex` 和 `agy`。

### 接入 Claude 原生对话

首次安装前，先查看[插件权限](native/agent-cast/plugin.json)和[源码](native/agent-cast/server.py)。在仓库根目录运行以下命令。

```sh
/usr/bin/python3 -I -B configure.py
/usr/bin/python3 -I -B configure.py --install-plugin
```

在 Cage 的「插件」页点「重新加载插件」，确认 Agent Cast 已启用。新开 Claude Code 对话，或在 `/mcp` 中重新连接 `computer`。看到 `agent_cast` 后，就可以[发出第一条协作请求](docs/RESEARCH.md#规划和方案设计)。

Claude 留在 Cage 内。Codex 和 Gemini 使用 Mac 的网络和各自的账号。请只在任务说明里写入可以发给相应服务的内容。

[安装与升级](docs/GUIDE.md#更新和维护) · [可选的「始终允许」](docs/GUIDE.md#插件授权) · [如何节省用量](docs/GUIDE.md#按需派活)

## 用菜单栏交接项目

想查看三家额度、换人跑实验，或在 Claude 额度用完时继续工作，可以安装 **Cast Meter**。在仓库根目录运行以下命令，构建后把应用留在原处。

```sh
./meter/build.sh
open "./Cast Meter.app"
```

左键点菜单栏的「额度」查看用量，右键打开「项目接手」。截图使用虚构数据，点击可放大。

<p align="center">
  <a href="docs/images/quota-zh.png"><img src="docs/images/quota-zh.png" width="334" alt="中文额度面板，显示三家账号的 5 小时和 7 天剩余额度、重置时间及近 7 天用量"></a>
  <a href="docs/images/handoff-zh.png"><img src="docs/images/handoff-zh.png" width="438" alt="中文项目接手窗口，查看 ScoreCheck 进度和下一步，准备从 Claude 切换到 Codex"></a>
</p>

1. **选项目。** 打开已有项目或点「新建项目」。主持人默认是 Claude，也可选 Codex 或 Gemini。共用文件直接放进项目目录，使用 Claude 时只向 Cage 登记该目录。
2. **停下原任务。** 保存文件并确认原客户端停止写入，再点「结束桌面接手」或退出接手终端。若额度突然用完，刷新后查看最近的文件变化。
3. **继续工作。** 选择接手方，点「复制接手语」，再点「交给…」。在新客户端核对目录，粘贴并发送。

Cast Meter 跟随 macOS 语言，支持简体中文和英文。[额度与登录启动](docs/GUIDE.md#看额度) · [桌面接手](docs/GUIDE.md#桌面接手和文件) · [额度突然用完怎么办](docs/GUIDE.md#claude-额度突然用完)

## 来源与许可

协作方法参考数字生命卡兹克的[三模型协作指南](https://x.com/Khazix0918/status/2124680457623425334)和 [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast)。本项目按 [MIT 许可证](LICENSE) 开源。[上游代码、技术参考与致谢](NOTICE.md)
