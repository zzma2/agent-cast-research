# Agent Cast Research

[简体中文](README.md) · **English**

**Work with Claude Code inside Cage and bring in Codex or Gemini on your Mac when you need a second opinion.**

This macOS workflow was designed for researchers and developers in mainland China who use Claude inside Cage. Codex and Gemini (via Antigravity) run on the Mac with their own accounts. For a small change, pick one assistant and work directly. For a paper revision involving experimental design, code, figures and writing, you can divide the work.

**Choose the first project lead.** Claude is the default. Codex or Gemini can start a project without opening Cage. A lead edits the files and records progress. Only Claude inside Cage can request help through the native Agent Cast plugin.

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.en.svg">
  <img src="docs/workflow.en.svg" width="1060" alt="Approve a request from Claude in Cage. Agent Cast asks Codex or Gemini on the Mac and returns the answer to Claude. To switch editors, stop the current task and open the same project with another assistant.">
</picture>

**For a second opinion**, tell Claude what you need. You can assign a specific assistant or let Claude decide whether to ask for help. Review the recipient and text in Cage each time and choose “Allow once” (仅允许这一次).

> Compare these two papers. Ask Gemini for an independent control design and Codex to check the statistical method. Check both answers against the papers and recommend which experiment to run.

The plugin forwards approved task text. It does not upload the project. A consultation leaves project files alone. If you explicitly request a small code sample, Codex writes it in a separate directory for review.

**To change who edits the files**, use Project Handoff in the menu bar. This also works when Claude runs out of quota. The next assistant can read the selected project folder. Save shared files there and allow one writer at a time. Chat history and attachments stay with the original client.

[Install](#install-on-macos) · [Native plugin](#connect-the-native-plugin) · [Project handoff](#hand-off-a-project) · [User guide](docs/GUIDE.en.md) · [Security](SECURITY.en.md) · [Credits](NOTICE.en.md)

[Research examples](docs/RESEARCH.en.md) · [OneDrive](docs/GUIDE.en.md#project-folders-and-onedrive) · [Upgrading](docs/GUIDE.en.md#upgrade-an-existing-installation)

## Choosing an assistant

The [Claude Code harness](https://code.claude.com/docs/en/how-claude-code-works) manages context and tool calls. In one conversation, Claude can read an authorized project, request a second opinion, check the answer against the experiment logs and prepare a figure.

| Assistant | Good starting point | What to verify |
|---|---|---|
| Claude | Plan the work, coordinate reviews and design figures | Compare the values in every figure, table and paragraph. |
| Codex | Implement a plan, run experiments, find missing cases and add tests | Check the assumptions and controls first. Ask for failed runs and missing data. |
| Gemini | Propose alternatives, interpret results and draft manuscripts or reviewer responses | Provide verified results and flag statements that lack evidence. |

These suggestions draw on [Khazix’s collaboration guide](https://x.com/Khazix0918/status/2124680457623425334) ([reprint](https://web3.coffee/vault/3)) and [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast). Performance varies with the task and model version.

## Example paper revision

A reviewer questions whether the gain comes from just a few random seeds and whether it justifies longer training. Start in Claude inside Cage.

> We can afford ten more training runs. Check the existing results and propose an experiment and figures. I want to compare your plan with an independent alternative before choosing what to run. Wait for my approval before training.

Claude can propose a plan and ask permission to send the question and budget to Gemini for an alternative. Codex can wait until the plan is settled.

1. **Run the experiments with Codex.** Approve the plan, stop Claude’s edits and [hand the project to Codex](#hand-off-a-project). Check splits and training conditions. Pair runs by seed and record metrics, time and failures.
2. **Check and plot with Claude.** Once Codex saves and stops, switch back. Show the per-seed differences alongside training time. Flag any run driving most of the average gain.
3. **Draft with Gemini and verify with Claude.** Send only the approved result summary through Agent Cast. Ask for a point-by-point reply. Have Claude verify the numbers, figure references and conclusions against the original outputs.

For a short reply, one assistant may suffice. The handoff tool compares file metadata locally without scheduled model calls. If a consultation times out, [check the existing request](docs/GUIDE.en.md#requesting-help) before repeating it.

[Copy the prompts and review checklist](docs/RESEARCH.en.md#revising-a-paper) · [What gets shared](SECURITY.en.md)

## Install on macOS

1. For the full workflow, install Xcode Command Line Tools with Swift and system Python, [Cage](https://claude-cage.com/), [Codex CLI](https://developers.openai.com/codex/cli/) and [Antigravity CLI](https://antigravity.google/docs/cli/overview). Sign in to Claude inside Cage only. Sign in to the other two clients on the Mac.
2. Install separately on each Mac. Keep the repository and runtime files outside cloud storage. Local projects default to the sibling folder `共享项目`. Never mount the repository, its parent or your home folder in Cage.
3. Run these commands from the repository root. If needed, append `--codex /path/to/codex --agy /path/to/agy` to the first command.

```sh
/usr/bin/python3 -I -B configure.py
./meter/build.sh
open "./Cast Meter.app"
```

**Cast Meter** uses the macOS language preference at launch. Chinese preferences use Simplified Chinese. English is the fallback. Quit and reopen after changing languages. Project templates and saved notes stay in their original language. If you used the old login item, [update its path](docs/GUIDE.en.md#upgrade-an-existing-installation).

Check the requesting app before granting Documents access. Keep the locally built, ad hoc signed app in the repository. Desktop mode expects Cage.app, ChatGPT.app (Codex) and Antigravity.app in `/Applications`. Try Terminal if your installation differs.

### Connect the native plugin

Read [the server](native/agent-cast/server.py) and [its permissions](native/agent-cast/plugin.json). The first command installs the plugin. The second is optional and launches the meter at login. The installer reports conflicting files and preserves them.

```sh
/usr/bin/python3 -I -B configure.py --install-plugin
/usr/bin/python3 -I -B configure.py --login-item
```

- Review and enable `~/.claude-cage/plugins/agent-cast/` in Cage. Keep per-request approval. Reconnect `computer` in Claude Code or start a new session and look for `agent_cast`. Leave general host commands disabled.
- The login item takes effect on the next macOS login. Before moving or uninstalling, stop ongoing work, end the handoff, quit the meter, revoke the shares and plugin in Cage, and remove `~/Library/LaunchAgents/local.agentcast.quotameter.login.plist` if installed. Back up projects and private state separately.
- The standalone launcher and Claude quota check require an empty, registered default directory at `~/.claude-cage-downloads`. They stop if this check fails. Preserve existing downloads.

For older project templates or plugins, follow the [upgrade instructions](docs/GUIDE.en.md#upgrade-an-existing-installation). On-demand delegation works inside the native Claude conversation. The separate `Agent Cast.command` launcher normally calls Claude twice and both other assistants once each.

## Continue on another Mac

Install the same version and sign in to the same OneDrive on each Mac. End active handoffs and quit the meter before running this once per installation.

```sh
/usr/bin/python3 -I -B configure.py --onedrive
open "./Cast Meter.app"
```

Each top-level folder in **OneDrive / Documents / Research** becomes a project option. Select an existing folder and click Connect project. Register just that folder with Cage when you need Claude. Pin the projects you use on each Mac. Local projects stay in their original location.

**End the handoff on the first Mac, wait for both copies to sync, then refresh on the second Mac.** Never edit offline on both machines. See [setup and limits](docs/GUIDE.en.md#project-folders-and-onedrive).

## Hand off a project

1. Right-click Quota in the menu bar and click New project. Choose Lead. Claude is preselected every time. You can also choose a lead when connecting a OneDrive folder that has no handoff record.
2. For a new Claude project, confirm registration of that folder with Cage. With Codex or Gemini, choose Create only. Open Cage later if needed. Click Open folder and add files in Finder.
3. Open the selected client, check the folder and send your instructions. The lead can change at any handoff. Choosing a lead sends no task.

> Read the reviews and experiment log. For each concern, list the evidence, gaps and next step in PROGRESS.md. Hold off on training.

If quota runs out, confirm the previous task stopped writing and click End desktop handoff. Review the file changes. Select Codex or Gemini, click Copy handoff, open the correct project and send the prompt there. A desktop client may still show an older conversation.

Opening or refreshing the panel compares names, sizes and timestamps. At handoff, `WRITER.md` lists up to five paths to check. `PROGRESS.md` holds the written goals and results. File changes cannot establish that tests passed, recover unsaved edits or confirm that a background job finished.

### Manual handoff

You can do this without Cage, a plugin or the meter. In a local project, create or update `PROGRESS.md`.

```text
Goal: Check the sample size and mean in Table 2.
Done: Prepared synthetic data. Blanks are missing and zero is valid.
Verified: Four input rows, one blank and one zero.
Next: Recompute the mean and check Table 2. Its values are unverified.
Files: data/scores.csv, analysis/mean.py, paper/table2.md
```

Save and stop the original task. Open the same directory in the next client and ask it to continue.

> Read PROGRESS.md and inspect only the relevant files it names. Verify the last completed step, continue the next task and record what you verified.

Keep manual notes up to date. The menu bar tool also tracks recent file changes and the current writer.

## Try the offline example

Run from the repository root with Python 3.9 or later. No third-party packages, Cage or model accounts are required for the example or offline tests.

```sh
/usr/bin/python3 -I -B examples/research/analyze.py
/usr/bin/python3 -I -B tests/run.py
```

The [four rows](examples/research/scores.csv) contain one blank. Keeping 0.80, 0.90 and 0 gives **0.5667**. A mean of 0.8500 suggests the zero was dropped. See [expected.json](examples/research/expected.json) for the result and input checksum.

## Source map

| Location | Purpose |
|---|---|
| [handoff/](handoff/) | Shared projects, writers, quota interruption recovery and terminal launches |
| [meter/](meter/) | Swift menu bar app, account limits and usage estimates |
| [native/](native/) | Cage plugin for consulting one or both assistants |
| [team.py](team.py) and [cage_guard.py](cage_guard.py) | Standalone tasks, receipts and isolation checks |
| [upstream/](upstream/) | Pinned Agent Cast sources with small adaptations |
| [tests/](tests/) | Test runner, installation checks and simulations |

Model names and account limits can change. Check provider figures and try synthetic data before using this workflow for research.

[Verification scope](native/verification.en.md) · [MIT license](LICENSE) · [Sources and modifications](NOTICE.en.md)
