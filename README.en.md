# Agent Cast Research

[简体中文](README.md) · **English**　|　[Install](#install-on-macos) · [User guide](docs/GUIDE.en.md) · [Research examples](docs/RESEARCH.en.md) · [Security](SECURITY.en.md)

**Stay in Claude Code inside Cage while Codex checks the code and Gemini proposes a design on your Mac. Both replies come back to the same conversation.**

![A kitten at a laptop and an owl with a chart help a fox spot the missing zero in a manuscript.](docs/images/collaboration.jpg)

## The zero that went missing from Table 2

Your revision is due tomorrow. On the last pass, you notice a mean of **0.8500** in Table 2 and **0.5667** in the figure. You can reproduce both numbers from the same data.

The [sample file](examples/research/scores.csv) has just four scores, in order — `0.80`, a blank, `0.90` and `0`.

Here’s one way the conversation could go. Start with Claude inside Cage.

> The table and figure use the same score column. Why do the means disagree? Ask Codex for a minimal example that reproduces the difference. Have Gemini read the methods as a reviewer. Check their answers against the records and tell me what needs fixing.

**Codex** finds a way to reproduce the larger number. Once scores are numeric, Python’s `if score` drops both `0` and `None`. The two remaining values average exactly 0.8500.

**Gemini** asks a question the code can’t answer. Does zero mean an observed score, or is it a missing-value code?

**Claude** checks the scoring rule for this example. Only blanks count as missing, so zero stays in the denominator. Three valid scores give **0.5667**. The next steps are to inspect the table’s filter, document the missing-value rule and add a regression test for zero.

[Run the example locally](#try-the-offline-example)

## Three assistants in one conversation

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.en.svg">
  <img src="docs/workflow.en.svg" width="1060" alt="Claude plans and verifies inside Cage. Agent Cast sends a brief to Codex or Gemini on the Mac and returns replies to the original conversation. Stop editing before the next assistant takes over the same folder.">
</picture>

This macOS workflow is for researchers and developers who use Claude through Cage in mainland China and elsewhere. Claude runs inside Cage. Codex and Gemini (via Antigravity) run on the Mac.

- **Let Claude decide.** Describe the task. Claude can revise a caption alone, ask one assistant for a second opinion or give each assistant a different question.
- **Assign the work yourself.** Try “Ask only Codex to check edge cases” or “Get an alternative design from Gemini before editing any code.” Change the assignments whenever the task changes.

Agent Cast sends a short brief and returns advice to the current Claude conversation. During a consultation, the other assistants receive only the text you send. When someone else needs to edit files or run experiments, use [Project Handoff](#hand-off-a-project).

### Example paper revision

A reviewer asks whether a handful of random seeds explain the improvement and whether the gain justifies longer training. Here’s how the team could tackle both questions.

| Stage | Who does what | What to keep |
|---|---|---|
| Design | Claude inventories existing runs. Gemini proposes an independent control. | The missing pairs worth completing within a budget of ten more runs |
| Experiment | Codex takes over the project and checks data splits, duplicates and failures. | Seed, metric, time and log path for each run |
| Figures and response | Claude plots performance differences and training time by seed. Gemini drafts the reply. | A response Claude has checked against the results, with unsupported claims flagged |

[See the full revision example and prompts](docs/RESEARCH.en.md#revising-a-paper)

## Hand off a project

Back at Table 2, you have a lead. A glance at Cast Meter in the menu bar tells you Claude has **6%** left in the five-hour window. You can hand the project to Codex to check the actual script.

<p align="center">
  <a href="docs/images/quota-en.png"><img src="docs/images/quota-en.png" width="334" alt="Cast Meter showing five-hour and seven-day quota remaining, reset times and recent usage for the three assistants"></a>
  <a href="docs/images/handoff-en.png"><img src="docs/images/handoff-en.png" width="438" alt="Project Handoff showing progress and the next step for ScoreCheck, ready to pass from Claude to Codex"></a>
</p>

*Click either screenshot to enlarge it. The project, quota, timestamps and usage figures are fictional.*

The next assistant opens the same files and reads the saved progress. Chat history and temporary attachments stay in the original client. Only one assistant should edit at a time.

1. **Choose the project.** Right-click **Quota** in the menu bar. Choose a project or click **New project**. Claude is the default lead. You can also start with Codex or Gemini. Put shared files in the project folder. For Claude, register only that folder with Cage.
2. **Stop the current task.** Save the files and confirm that edits have stopped. Click **End desktop handoff** or exit the managed terminal. If quota ran out, refresh and review recent changes. A changed file tells you what to check, but cannot establish that tests passed.
3. **Continue in the next client.** Choose an assistant, click **Copy handoff**, then **Hand to…**. Verify the folder before pasting and sending the prompt. The tool reads `PROGRESS.md` and `WRITER.md` without an extra model call for a summary.

## Install on macOS

Set up Xcode Command Line Tools, [Cage](https://claude-cage.com/), [Codex CLI](https://developers.openai.com/codex/cli/) and [Antigravity CLI](https://antigravity.google/docs/cli/overview). Sign in to Claude only inside Cage. Codex and Gemini use their own clients and accounts on the Mac.

Keep the repository outside cloud storage. Run these commands from the repository root and leave the app there.

```sh
/usr/bin/python3 -I -B configure.py
./meter/build.sh
open "./Cast Meter.app"
```

### Connect the native plugin

To ask for help from a Claude conversation, review the [server](native/agent-cast/server.py) and [permissions](native/agent-cast/plugin.json), then install the plugin.

```sh
/usr/bin/python3 -I -B configure.py --install-plugin
```

Enable Agent Cast in Cage and optionally select [Always allow](docs/GUIDE.en.md#plugin-permissions) for routine consultations and result retrieval. Start a new Claude Code conversation or reconnect `computer` and look for `agent_cast`. Only Claude inside Cage can dispatch work through this plugin. [Usage and permissions](docs/GUIDE.en.md#requesting-help)

### Cast Meter settings

Cast Meter follows the macOS language preference at launch. It supports Simplified Chinese and English. To open it at login, run `/usr/bin/python3 -I -B configure.py --login-item`. Claude quota checks require an empty, registered default Cage workspace at `~/.claude-cage-downloads`.

### Manual handoff

You can start with Codex or Gemini. Without the panel, write the verified progress, next step and relevant paths in `PROGRESS.md`. Stop editing before opening the same folder with the next assistant.

## Try the offline example

Run these commands with Python 3.9 or later. No model sign-in is required.

```sh
/usr/bin/python3 -I -B examples/research/analyze.py
/usr/bin/python3 -I -B tests/run.py
```

The first command runs the [sample script](examples/research/analyze.py). It skips empty strings before converting scores to numbers, so the string `0` survives. One of the four records is blank. Keeping 0.80, 0.90 and 0 gives a mean of **0.5667**. The second command runs the offline tests. [Expected result](examples/research/expected.json) · [Verification scope](docs/GUIDE.en.md#verification-scope)

## Credits and license

The collaboration method draws on [Khazix’s guide](https://x.com/Khazix0918/status/2124680457623425334) and [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast). Released under the [MIT license](LICENSE). [Upstream code, references and acknowledgments](NOTICE.en.md)
