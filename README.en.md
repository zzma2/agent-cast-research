# Agent Cast Research

[简体中文](README.md) · **English**　|　[Install](#install-on-macos) · [User guide](docs/GUIDE.en.md) · [Research examples](docs/RESEARCH.en.md) · [Security](SECURITY.en.md)

Work with **Claude Code inside Cage** and **Codex and Gemini on your Mac**. Ask Claude to bring a second opinion into the conversation, or use **Cast Meter** in the menu bar to let another assistant continue editing the same project.

This workflow is designed for researchers and developers who use Claude through Cage in mainland China and elsewhere. Any of the three assistants can lead a project. Claude is the default. Codex and Gemini can start without opening Cage.

## Cast Meter

Click **Quota** in the menu bar to see account limits, reset times and recent Agent Cast usage. Right-click it to open **Project Handoff** directly.

<p align="center">
  <a href="docs/images/quota-en.png"><img src="docs/images/quota-en.png" width="334" alt="Cast Meter showing five-hour and seven-day quota remaining, reset times and recent usage for the three assistants"></a>
  <a href="docs/images/handoff-en.png"><img src="docs/images/handoff-en.png" width="438" alt="Project Handoff showing progress and the next step for ScoreCheck, ready to pass from Claude to Codex"></a>
</p>

*Click either screenshot to enlarge it. The project, quota, timestamps and usage figures are fictional.*

Claude has **6%** left in the five-hour window. Instead of waiting for the limit, the researcher chooses Codex to check the mean in Table 2. The next step points straight to the script and the result to verify.

## Consultation or handoff?

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.en.svg">
  <img src="docs/workflow.en.svg" width="1060" alt="Claude in Cage asks Codex or Gemini on the Mac for advice through Agent Cast with approval each time. To change editors, stop the first task and hand off the same project folder.">
</picture>

- **Consultation.** Tell Claude what you need. Name an assistant or let Claude decide whether to ask for help. Review the recipient and task text in Cage and choose **Allow once** for each request. Agent Cast returns the reply to the same chat. A normal consultation leaves the project unchanged and sends no project folder.
- **Handoff.** You choose who edits next. The next assistant can read the project files and saved progress. Chat history and temporary attachments stay in the original client. Allow one writer at a time.

### Hand off a project

1. **Choose the project.** Click **New project** and select a lead, or [connect an existing OneDrive project](docs/GUIDE.en.md#project-folders-and-onedrive). Put shared files directly in the project. For Claude, register only the verified subfolder with Cage.
2. **Stop the current task.** Save the files and confirm that edits have stopped. Click **End desktop handoff** or exit the managed terminal. If quota ran out, refresh and review recent changes. A changed file tells you what to check, but cannot establish that tests passed.
3. **Continue in the next client.** Choose an assistant, click **Copy handoff**, then **Hand to…**. Verify the folder before pasting and sending the prompt. The tool reads `PROGRESS.md` and `WRITER.md` without an extra model call for a summary.

Before switching Macs, end the handoff, wait for OneDrive to sync both copies and refresh on the second Mac. The synced marker cannot prevent simultaneous offline edits.

### Example paper revision

A reviewer asks whether a few random seeds account for the improvement and whether the gain justifies longer training. Start with Claude.

> We can afford ten more training runs. Review the existing results and propose a plan. Then ask Gemini for an independent control design. Compare the plans and wait for approval before training.

| Assistant | Suggested assignment | What to check |
|---|---|---|
| Claude | Plan the experiments, design figures and review conclusions against the logs | Do the figures, tables and text agree? |
| Codex | Take over the code, run paired experiments by seed and add tests | Check data splits, failures, missing pairs and timing. |
| Gemini | Propose alternatives and draft a reply from verified results | Separate evidence from conjecture. |

For a small change such as revising a caption, one assistant is usually enough. The [full revision example](docs/RESEARCH.en.md#revising-a-paper) includes prompts and checks for each step.

## Install on macOS

Set up Xcode Command Line Tools, [Cage](https://claude-cage.com/), [Codex CLI](https://developers.openai.com/codex/cli/) and [Antigravity CLI](https://antigravity.google/docs/cli/overview). Sign in to Claude only inside Cage. Codex and Gemini use their own clients and accounts on the Mac.

Keep the repository outside cloud storage. Run these commands from the repository root and leave the app there.

```sh
/usr/bin/python3 -I -B configure.py
./meter/build.sh
open "./Cast Meter.app"
```

Cast Meter follows the macOS language preference at launch. It supports Simplified Chinese and English. To open it at login, run `/usr/bin/python3 -I -B configure.py --login-item`. Claude quota checks require an empty, registered default Cage workspace at `~/.claude-cage-downloads`.

### Connect the native plugin

To ask for help from a Claude conversation, review the [server](native/agent-cast/server.py) and [permissions](native/agent-cast/plugin.json), then install the plugin.

```sh
/usr/bin/python3 -I -B configure.py --install-plugin
```

Enable Agent Cast in Cage with per-request approval. Start a new Claude Code conversation or reconnect `computer` and look for `agent_cast`. Only Claude inside Cage can dispatch work through this plugin. [Usage and permissions](docs/GUIDE.en.md#requesting-help)

### Manual handoff

You can start with Codex or Gemini. Without the panel, write the verified progress, next step and relevant paths in `PROGRESS.md`. Stop editing before opening the same folder with the next assistant.

## Try the offline example

Run these commands with Python 3.9 or later. No model sign-in is required.

```sh
/usr/bin/python3 -I -B examples/research/analyze.py
/usr/bin/python3 -I -B tests/run.py
```

The first command checks the [sample data](examples/research/scores.csv) shown in the screenshots. One of the four records is blank. Keeping 0.80, 0.90 and 0 gives a mean of **0.5667**. The second command runs the offline tests. [Expected result](examples/research/expected.json) · [Verification scope](docs/GUIDE.en.md#verification-scope)

## Credits and license

The collaboration method draws on [Khazix’s guide](https://x.com/Khazix0918/status/2124680457623425334) and [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast). Released under the [MIT license](LICENSE). [Upstream code, references and acknowledgments](NOTICE.en.md)
