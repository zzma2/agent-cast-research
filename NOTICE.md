# 来源与改动说明

**简体中文** · [English](NOTICE.en.md)

## 协作方法与上游代码

- 数字生命卡兹克（[@Khazix0918](https://x.com/Khazix0918)）的[三模型协作指南原帖](https://x.com/Khazix0918/status/2124680457623425334)及[可阅读的转载](https://web3.coffee/vault/3)。采用 Claude 拆解与核验、Gemini 独立设计、GPT 计算与审查的协作分工。项目接手、断额恢复与协作进度是本项目的扩展。
- [KKKKhazix/khazix-skills · agent-cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast)，固定提交 `d7d6b2b20e6372e9be012d57897b7113d49b4f96`，MIT。[原始许可](https://github.com/KKKKhazix/khazix-skills/blob/d7d6b2b20e6372e9be012d57897b7113d49b4f96/LICENSE)的版权与条款保留在 [LICENSE](LICENSE) 中。
- `upstream/` 保留 7 个文件，其中客户端配置与 5 个场景文件和该提交一致。`cast.py` 修改了三处，分别是开启指定环境变量后为 ask 初问与追问生成纯文本提示、Codex 在只读场景使用 read-only、Codex exec 忽略用户配置。上游通用脚本支持更多客户端。原生对话的独立方案、方案核查、改动审查与二次复核参考上游 [场景规则](upstream/scenes/)，采用简短任务说明和本机摘要对比。本工作流只通过封装入口派给 Codex 和 Antigravity。不要在这里直接使用上游 setup 自动发现主机上的 Claude。

## 设计参考与外部依赖

- 科研示例参考 [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) 的研究方法和 paper-search 的文献字段设计。旧版曾通过 [Europe PMC](https://europepmc.org/RestfulWebService) 和 [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) 查询题录，现已移除面板检索功能。

- [T3 Code](https://github.com/pingdotgg/t3code) 的[用量展示](https://t3.codes/docs/usage)和 [Antigravity 用量读取器](https://github.com/pingdotgg/t3code/blob/6782b7d5a6d88eb67aba3553d6a358bec18c5f03/apps/server/src/provider/Drivers/antigravityUsageReader.ts)。参考字段含义和估算口径，使用 Python 实现。感谢 T3 Tools Inc.，见[上游 MIT 许可](https://github.com/pingdotgg/t3code/blob/6782b7d5a6d88eb67aba3553d6a358bec18c5f03/LICENSE)。不依赖 T3 常驻服务。
- [Claude Cage](https://claude-cage.com/) 提供隔离环境。[工作台](https://claude-cage.com/docs/workbench/)、[插件与审批](https://claude-cage.com/docs/plugins/)、[网络检查](https://claude-cage.com/docs/network/)、[Agent 接口](https://claude-cage.com/docs/agent/)、[Claude Desktop](https://claude-cage.com/docs/desktop/)。
- [Anthropic Claude Code](https://code.claude.com/docs/en/overview)、[OpenAI Codex CLI](https://developers.openai.com/codex/cli/)、[Google Antigravity CLI](https://antigravity.google/docs/cli/overview)、[Antigravity 项目](https://antigravity.google/docs/projects/) 分别提供主控、代码执行和独立评审能力。
- [Model Context Protocol](https://modelcontextprotocol.io/) 是插件通信协议。[VS Code Remote-SSH](https://code.visualstudio.com/docs/remote/ssh) 仅用于可选的远端工作。

这是独立的社区适配。外部客户端、订阅、服务和账号由使用者自行取得并按其条款使用。本仓库不分发这些产品的二进制文件、登录凭据或服务内容。
