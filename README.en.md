# Agent Cast Research

[简体中文](README.md) · **English**　|　[Quick start](#install-on-macos) · [User guide](docs/GUIDE.en.md) · [Research examples](docs/RESEARCH.en.md) · [Security](SECURITY.en.md)

**Start a conversation with Claude inside Cage. Have Codex review the code and Gemini design the experiment on your Mac. Both replies come back to the same chat.**

Agent Cast Research is a macOS toolkit for researchers and developers in mainland China and elsewhere who use Claude through [Cage](https://claude-cage.com/). Assign the work in Claude Code or let Claude decide when to ask for help. Agent Cast carries the briefs and replies between clients, so you can stop copying context across three windows.

![A fox checks experiment notes with a magnifying glass while a kitten reviews code and an owl holds up a chart.](docs/images/collaboration.jpg)

## Accuracy is up eight points. Would you ship it?

*A fictional story about a paper revision and a release deadline.*

It’s Thursday evening. Your revision is due in 36 hours. Your team has added a step to the literature search assistant that reorders papers by relevance. You’ve just written your favorite sentence in the abstract.

> Adding a reranker improved the accuracy of our literature search assistant from 82% to 90%.

Then you reread the reviewer’s question. **“You also doubled the number of candidate papers from 20 to 40. How do you know which change made the difference?”**

A message arrives from the engineer handling Friday’s release. **“We sent both versions 100 questions. Why did the new one return only 80 answers?”**

You have the budget for two more experiments. You open Claude Code in Cage, paste both questions alongside the evaluation summary and scoring snippet, and ask for help.

> Can we keep that sentence? Should we merge tomorrow? Get an independent review of the scoring logic and a design for the two most informative controls. Give me a plan first.

**Claude splits the work.** Codex gets the filter from the scoring script. Gemini gets the experiment settings and the remaining budget. Agent Cast sends the briefs to the two clients on your Mac so both can start at once.

**Codex finds the missing 20 questions.** They all timed out. The script drops them before dividing 72 correct answers by 80 responses. That gives 90%. But how often does someone get a correct answer within 30 seconds? On the same 100 questions, the old version managed 82. The new one managed 72.

**Gemini suggests changing one thing at a time.** Add reranking to the original pool of 20 papers. Then try 40 papers without reranking. Together with the original runs, that covers all four combinations.

Both replies arrive in the original chat. Claude proposes using the same questions, corpus and 30-second deadline for all four conditions. You approve the plan and [hand the project to Codex](#hand-off-a-project). It fixes the scorer, adds a regression test for timeouts and runs both controls.

Claude takes the project back, checks the logs and plots the effect of switching on reranking. The two lines slope in opposite directions.

| Correct within 30 seconds (out of 100) | Without reranking | With reranking |
|---|---:|---:|
| 20 papers | 82 (original) | **86** (new control) |
| 40 papers | 80 (new control) | 72 (release candidate) |

On Friday morning, you delete your favorite sentence. Gemini drafts the response to the reviewer. Claude checks the wording against the figure. **On this set of questions, reranking produced four more correct answers with 20 candidates and eight fewer with 40.**

Your reply to the engineer is shorter.

> Hold the merge. Let’s find out where we’re losing time, then try 20 papers with reranking on a fresh set of questions.

[Adapt the prompts for each stage to your project](docs/RESEARCH.en.md#revising-a-paper)

## How the three assistants work together

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.en.svg">
  <img src="docs/workflow.en.svg" width="1060" alt="Claude plans and verifies inside Cage. Agent Cast sends a brief to Codex or Gemini on the Mac and returns replies to the original conversation. Stop editing before the next assistant takes over the same folder.">
</picture>

- **For a second opinion, stay in the chat.** A consultation sends a short text brief without granting access to your project folder. Claude can handle a caption edit alone. For specific help, try “Ask only Codex for a counterexample” or “Have Gemini propose an alternative design.”
- **For hands-on work, hand off the project.** One assistant at a time works in the same folder using the saved files and progress notes. Chat history and temporary attachments stay in the original client.

## Install on macOS

### Set up the clients

1. Install Xcode Command Line Tools. Download and extract the repository to a permanent location outside cloud storage. In Terminal, change to the folder containing `configure.py`.
2. Install and start [Cage](https://claude-cage.com/). Wait for the isolation checks to pass, then sign in to Claude Code inside Cage.
3. On the Mac, install and sign in to [Codex CLI](https://developers.openai.com/codex/cli/) and [Antigravity CLI](https://antigravity.google/docs/cli/overview) for Gemini. Make sure Terminal can find `codex` and `agy`.

### Connect the native plugin

Review the [permissions](native/agent-cast/plugin.json) and [source](native/agent-cast/server.py). For a first installation, run these commands from the repository root.

```sh
/usr/bin/python3 -I -B configure.py
/usr/bin/python3 -I -B configure.py --install-plugin
```

Open **Plugins** in Cage, reload the plugins and check that Agent Cast is enabled. Start a new Claude Code chat or reconnect `computer` via `/mcp`. Once you see `agent_cast`, you can [send your first request](docs/RESEARCH.en.md#plan-the-comparison).

Claude stays inside Cage. The Codex and Gemini clients use your Mac’s network and their own accounts. Include only material you can share with the providers receiving the brief.

[Installation and upgrades](docs/GUIDE.en.md#updates-and-maintenance) · [Optional Always allow mode](docs/GUIDE.en.md#plugin-permissions) · [Managing usage](docs/GUIDE.en.md#requesting-help)

## Hand off a project

Install **Cast Meter** to check quota, switch who runs an experiment or keep working when Claude reaches a limit. Run these commands from the repository root and leave the app there.

```sh
./meter/build.sh
open "./Cast Meter.app"
```

Click **Quota** in the menu bar to check usage. Right-click to open **Project Handoff**. The screenshots use fictional data. Click either to enlarge it.

<p align="center">
  <a href="docs/images/quota-en.png"><img src="docs/images/quota-en.png" width="334" alt="Cast Meter showing five-hour and seven-day quota remaining, reset times and recent usage for the three assistants"></a>
  <a href="docs/images/handoff-en.png"><img src="docs/images/handoff-en.png" width="438" alt="Project Handoff showing progress and the next step for ScoreCheck, ready to pass from Claude to Codex"></a>
</p>

1. **Choose a project.** Select an existing project or click **New project**. Claude is the default lead. You can also start with Codex or Gemini. Put shared files in the project folder. For Claude, register only that folder with Cage.
2. **Stop the current task.** Save the files and confirm that edits have stopped. Click **End desktop handoff** or exit the managed terminal. If quota ran out unexpectedly, refresh to see recent file changes.
3. **Continue in the next client.** Choose an assistant, click **Copy handoff**, then **Hand to…**. Verify the folder before pasting and sending the prompt.

Cast Meter follows your macOS language preference and supports Simplified Chinese and English. [Quota and launch at login](docs/GUIDE.en.md#check-quota) · [Desktop handoff](docs/GUIDE.en.md#desktop-handoff-and-files) · [When quota runs out](docs/GUIDE.en.md#when-quota-runs-out)

## Credits and license

The collaboration method draws on [Khazix’s guide](https://x.com/Khazix0918/status/2124680457623425334) and [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast). Released under the [MIT license](LICENSE). [Upstream code, references and acknowledgments](NOTICE.en.md)
