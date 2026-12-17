# Sources and modifications

[简体中文](NOTICE.md) · **English** · [Home](README.en.md)

## Collaboration method and upstream code

- [Khazix](https://x.com/Khazix0918) described a three-assistant workflow in the [original guide](https://x.com/Khazix0918/status/2124680457623425334) ([reprint](https://web3.coffee/vault/3)). Claude coordinates and verifies, Gemini proposes independent designs and GPT calculates and reviews. This adaptation adds project handoff, quota interruption recovery and live activity reporting.
- [KKKKhazix/khazix-skills · agent-cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast) is pinned to `d7d6b2b20e6372e9be012d57897b7113d49b4f96`. The [upstream MIT license](https://github.com/KKKKhazix/khazix-skills/blob/d7d6b2b20e6372e9be012d57897b7113d49b4f96/LICENSE) and copyright notice are preserved in [LICENSE](LICENSE).
- This repository keeps seven files in `upstream/`. The client configuration and five scene files match the pinned commit. The three changes to `cast.py` enable plain-text initial and follow-up ask prompts under an environment flag, use read-only for Codex consultations and ignore user configuration in Codex exec. Independent plans, proposal checks, change reviews and rechecks adapt the upstream [scenes](upstream/scenes/) with short instructions and local fingerprints. Although upstream supports more clients, the wrappers here dispatch only to Codex and Antigravity. Avoid upstream setup that could discover Claude on the host.

## References and external dependencies

- Research examples draw on [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) and paper-search metadata fields. Earlier versions queried [Europe PMC](https://europepmc.org/RestfulWebService) and [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/). The panel no longer performs literature searches.
- [T3 Code](https://github.com/pingdotgg/t3code) provided references for [usage reporting](https://t3.codes/docs/usage) and the [Antigravity usage reader](https://github.com/pingdotgg/t3code/blob/6782b7d5a6d88eb67aba3553d6a358bec18c5f03/apps/server/src/provider/Drivers/antigravityUsageReader.ts). This project implements the field interpretation and estimation in Python and requires no running T3 service. Credit to T3 Tools Inc. under its [MIT license](https://github.com/pingdotgg/t3code/blob/6782b7d5a6d88eb67aba3553d6a358bec18c5f03/LICENSE).
- [Claude Cage](https://claude-cage.com/) provides the isolated environment. See the [workbench](https://claude-cage.com/docs/workbench/), [plugin approvals](https://claude-cage.com/docs/plugins/), [network checks](https://claude-cage.com/docs/network/), [agent API](https://claude-cage.com/docs/agent/) and [Claude Desktop](https://claude-cage.com/docs/desktop/).
- The clients are [Anthropic Claude Code](https://code.claude.com/docs/en/overview), [OpenAI Codex CLI](https://developers.openai.com/codex/cli/) and [Google Antigravity CLI](https://antigravity.google/docs/cli/overview). See also [Antigravity projects](https://antigravity.google/docs/projects/).
- The plugin uses the [Model Context Protocol](https://modelcontextprotocol.io/). [VS Code Remote-SSH](https://code.visualstudio.com/docs/remote/ssh) is optional for remote work.

This is an independent community adaptation. Obtain external clients, accounts and subscriptions separately and follow their terms. This repository distributes no third-party client binaries, login credentials or service content.
