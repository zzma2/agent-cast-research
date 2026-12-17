# Agent Cast Research

[简体中文](README.md) · **English**　|　[Install](#install-on-macos) · [First request](#your-first-consultation) · [What to ask](#common-tasks) · [Cast Meter](#hand-off-a-project) · [Updates and troubleshooting](#updates-and-troubleshooting)

**Keep your Claude conversation in Cage and bring in Codex and Gemini on your Mac.** You decide when to collaborate. Assign roles yourself or give Claude a goal and let it divide the work, check the answers and put them together.

This macOS workflow is for researchers and developers in mainland China and elsewhere who use Claude through [Cage](https://claude-cage.com/). Install **Agent Cast** for everyday collaboration. Add **Cast Meter** if you want to follow progress, check quotas or switch who edits the project.

![A fox checks experiment notes with a magnifying glass while a kitten reviews code and an owl holds up a chart.](docs/images/collaboration.jpg)

## Who does what

You’re preparing a lab meeting slide. The new system is more accurate on questions it answers, but skips one in five. Can you call it better?

> Bring in Codex and Gemini. On the same 100 questions, A answered all 100 and got 84 right. B answered 80 and got 72 right. Divide the work, check whether the comparison is fair and give me a results table and a one-sentence takeaway.

Here’s one way to split that request, inspired by [Khazix’s guide](https://x.com/Khazix0918/status/2124680457623425334).

| Assistant | Useful for | Contribution here |
|---|---|---|
| Codex on the Mac | Calculations, implementation and testing | Compute coverage, accuracy on answered questions and the fraction of all questions answered correctly |
| Gemini via Antigravity on the Mac | Alternative designs, counterexamples and writing | Ask whether the skipped questions were harder and flag claims the data cannot support |
| Claude Code in Cage | Planning, verification, synthesis and figures | Check the denominators, put all three metrics side by side and explain the trade-off |

**B scored 90% on the questions it answered, beating A’s 84%, yet got 12 fewer questions right overall.** Choosing between them depends on the cost of skipping a question compared with getting it wrong.

For a development task, you can assign roles directly. “Retries after a timeout sometimes deduct inventory twice. Ask Codex to trace the duplicate execution and Gemini to design a way to prevent it independently. Compare the options before changing any code.”

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.en.svg">
  <img src="docs/workflow.en.svg" width="1060" alt="Claude plans and verifies inside Cage. Agent Cast sends a brief to Codex or Gemini on the Mac and returns replies to the original conversation. Stop editing before the next assistant takes over the same folder.">
</picture>

**Three ways to work together**

- **Consult** (`ask`). Send a short brief. For a proposal check or change review, you can also ask an assistant to inspect a read-only project copy and return findings.
- **Delegate edits** (`copy`). Each assistant can edit its own copy and run offline tests, even on the same files. Claude compares diffs, resolves conflicts and checks the combined result before applying changes as requested. Stay in the original chat.
- **Hand off.** When you run out of quota or want to work directly in another app, stop the current writer and switch who edits the original folder. Only Claude in Cage can delegate through this plugin.

## Install on macOS

Already installed? See [updates and troubleshooting](#updates-and-troubleshooting). You need macOS 14 or later and access to all three services with available quota. Run the commands below **in Terminal on your Mac**. Press ⌘ Space and search for Terminal. Run one line at a time and stop if it fails.

### Set up the clients

**1. Install [Apple’s command-line tools](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools/).**

```sh
xcode-select -p || xcode-select --install
```

If prompted, finish installing. Run `xcode-select -p` again to confirm it prints a path.

**2. Prepare Claude inside Cage.** Follow the [installation guide](https://claude-cage.com/docs/installation/) to put Cage 0.2.0 or later in Applications. Unlock it, start the environment, check that network and isolation checks pass and leave host mode off.

Select an existing project or create an empty folder called `CastPractice` under **Finder → Go → Home**. In the [Cage workbench](https://claude-cage.com/docs/workbench/), click **+** next to Projects, choose the option to add a local project, select just that folder and create the project. Open a Claude Code terminal from the project row and sign in. You don’t need Claude installed on the host.

**3. Install [Codex CLI](https://developers.openai.com/codex/cli/) and [Antigravity CLI](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) on your Mac.** Both command-line tools are required. Desktop apps are optional. Open a new Terminal window.

```sh
command -v codex
command -v agy
```

Each command should print a path. Sign in to any client you haven’t already authorized.

```sh
codex login
agy login
```

**4. Download this repository.** On GitHub, select **Code → Download ZIP**. Unzip it, rename the folder containing `configure.py` to `agent-cast-research` and move it to **Finder → Go → Home**. Keep it on local storage, separate from projects and outside Cage shares.

```sh
cd "$HOME/agent-cast-research" && ls configure.py
```

Continue when you see `configure.py`. For a different location, type `cd ` with a trailing space, drag the folder into Terminal and press Return. Return to this directory whenever you open a new terminal to run the project commands.

### Connect the native plugin

The [plugin](native/agent-cast/server.py) runs on your Mac with [file, command and network permissions](native/agent-cast/plugin.json). Claude stays inside Cage. Codex and Gemini use the Mac’s network to contact their providers. Share only material you’re authorized to send. [Security boundaries](SECURITY.en.md)

```sh
/usr/bin/python3 -I -B configure.py
/usr/bin/python3 -I -B configure.py --install-plugin
```

The first command configures the clients. The second installs the plugin. Neither calls a model. Enable plugins in **Cage → Plugins** and reload them. Under **Agent Cast → Tools**, check for `agent_cast` and `agent_cast_result`. Start a fresh Claude Code chat in the project and type `/mcp` to check that `computer` is connected.

### Your first consultation

Send this in Claude Code. It uses Claude and Codex quota. The project folder can be empty.

> Use Agent Cast to ask Codex once. How can I rerun a script without overwriting the previous output? Give one suggestion and leave files untouched.

If prompted, check the recipient and brief before allowing the call. **Look for a successful `agent_cast` call and a suggestion from Codex in the same chat.** To check Gemini, replace Codex with Gemini. For text consultations you’re ready to go.

### Your first edit in a copy

Use `CastPractice` for this exercise. If you also want menu bar handoff, [start a project in Cast Meter](#open-your-first-project-and-switch-assistants) with Claude as lead instead. Choose one route.

1. **Give the assistants a file.** In the empty project, ask Claude “On your own, create `results.md` with these fictional counts only. On the same 100 questions, A answered 100 and got 84 right. B answered 80 and got 72 right.” Each assistant’s scope needs at least one eligible file.
2. **Delegate in the same chat.** “Give each assistant a full copy. Have Codex create and run `metrics.py` to calculate coverage and accuracy on answered questions. Have Gemini add a comparison table and one takeaway to `results.md`. Check their work and show me the proposed merge. Leave the originals untouched for now.”
3. **Check before applying.** Expect 80% coverage and 90% accuracy on answered questions for B. Check what ran and what remains unverified. When satisfied, say “Verify the combined version and apply it if the checks pass.” Look for `metrics.py` and the updated `results.md` in your project.

`./` selects eligible source files and documents in the project. To share less, name a folder such as `src/` or a file such as `results.md`. Copies exclude PDFs, CSVs, hidden items and common data directories. Links, cloud placeholders and sensitive content can stop a request. The shared input snapshot has a 128 MiB limit. [File selection, conflicts and checks](docs/GUIDE.en.md#independent-project-copies)

### Common tasks

| Goal | What to say or do |
|---|---|
| Independent designs · `plan` | “Have both propose a validation plan independently. Keep your initial idea private.” |
| Cross-check a proposal · `check` | “Ask Codex to check feasibility against the project and Gemini to look for alternative explanations. Findings only.” |
| Continue the discussion · `follow` | “Follow up with Gemini. Which control would it keep if we could add only one?” Text follow-ups resume that assistant’s session and use quota. Use the latest code within 30 minutes, before a plugin reload |
| Review changes · `review` | “I applied the fix. Have Codex recheck the changes without editing.” File reviews use fresh copies of the same scope. Each initial review allows one recheck |
| Collect a slow reply | When you see `pending`, ask Claude to collect the result in the same chat within 15 minutes. Collection makes no new call to either assistant. Collect all parts of a long diff |
| Adjust reasoning for one turn | “Use deep reasoning for Codex only this time. Keep Gemini on its regular setting.” Deep requests require separate approval |
| Small standalone code · `work` | “Ask Codex to create a deduplication function in work mode.” This produces source in a new directory. For existing projects use `copy` |
| Work alone | “Handle this yourself.” Claude handles ordinary requests independently by default |

**Default models.** Codex uses its CLI default. Gemini uses Gemini 4 Neon Medium for routine consultations. [Reasoning levels and recalculation](docs/GUIDE.en.md#requesting-help)

**Control usage.** Cage asks before each call by default. **Plugins → Agent Cast → Permissions → Always allow** can skip prompts. Unattended copies require a [separate opt-in](docs/GUIDE.en.md#plugin-permissions). The plugin skips identical successful consultations for three minutes. Say “Recalculate this consultation” to request a fresh answer. A failed copy client cools down for five minutes without automatic retries. Claude handles separate codes for [collection and follow-ups](docs/GUIDE.en.md#follow-ups-and-reviews).

**Other uses.** See the [research guide](docs/RESEARCH.en.md) for paper reading, experiments and revisions. Double-click [Agent Cast.command](docs/GUIDE.en.md#standalone-mac-launcher) for a separate discussion outside the current project. Each run calls all three assistants and saves `RESULT.md` in its folder under `runs/`.

## Hand off a project

**Cast Meter is optional.** Build it in the installation folder and leave the app there. It follows the macOS language setting and supports English and Simplified Chinese.

```sh
zsh meter/build.sh && open "./Cast Meter.app"
```

To launch it at login, run `/usr/bin/python3 -I -B configure.py --login-item`.

- **Click Quota** in the menu bar to see quotas, reset times, live activity and seven days of assistant usage. The open panel reads local progress every second without spending tokens. Click a run ID to switch runs. “Results delivered” means Claude has the results. Check the chat for the final merge. [Live activity](docs/GUIDE.en.md#live-activity) · [Understanding quota estimates](docs/GUIDE.en.md#check-quota)
- **Right-click Quota** for **Project Handoff**. Both screenshots show fictional data. Click to enlarge.

<p align="center">
  <a href="docs/images/quota-en.png"><img src="docs/images/quota-en.png" width="283" alt="Quota and elapsed time in Cast Meter. Claude waits as Codex runs tests and Gemini edits files"></a>
  <a href="docs/images/handoff-en.png"><img src="docs/images/handoff-en.png" width="438" alt="Project Handoff showing progress and the next step for ScoreCheck, ready to pass from Claude to Codex"></a>
</p>

### Open your first project and switch assistants

1. Click **New project** and enter a name such as `PaperDraft`. With Claude as lead (the default), click **Create and add to Cage**. For Codex or Gemini, click **Create only**. If you’ll need Claude later in local mode, click **Add to Cage** before you add files or change the template.
2. Click **Open folder** and add your materials. Keep the rules and progress files. With the installation path above, the default folder is `~/共享项目/PaperDraft`. Projects created separately in Cage stay outside the local handoff list. Chat attachments aren’t automatically shared.
3. Select the lead, choose **Terminal** or **Desktop** and click **Open…**. Creating the project alone leaves the client closed. Use Terminal if you only installed the CLIs. Desktop uses Claude Desktop → Code inside Cage, or ChatGPT with Codex or Antigravity on your Mac. [Picking the right desktop folder](docs/GUIDE.en.md#desktop-handoff-and-files)
4. To switch, click **Copy wrap-up** and send the prompt to the original assistant to update `PROGRESS.md`. Save and stop editing. Exit the managed terminal or click **End desktop handoff**. This releases the project marker. You still need to stop any desktop task yourself.
5. Select the next assistant, click **Copy handoff**, then **Hand to…**. Verify the project folder in the new window before pasting and sending the prompt. The next assistant can read files and progress. Chat history stays with the previous assistant.

**If quota runs out**, skip the wrap-up. Save and stop the original task, end the handoff and refresh. Check recent file changes, add a next step if needed and ask the next assistant to verify progress before continuing. [Recover after a quota interruption](docs/GUIDE.en.md#when-quota-runs-out)

**Project missing from the list?** If you bound a Mac folder directly in Cage, save your work and stop the original task. Open that same local folder in Codex or Antigravity. Ask the next assistant to check the saved files and tell it any goals that only appeared in chat. You can skip creating a new project.

You can also double-click `Handoff.command` or run `./Handoff.command --terminal` for the terminal interface. To switch Macs, [set up sync](docs/GUIDE.en.md#optional-handoff-between-macs) on both and use **Connect project** for an existing folder. Stop editing on the first Mac and wait for sync to finish.

## Updates and troubleshooting

| Symptom | What to check |
|---|---|
| Missing `codex` or `agy` | Check the path in a new terminal. If you know the executable location, add `--codex "/path/to/codex"` or `--agy "/path/to/agy"` to the configuration command before installing the plugin |
| Claude answers alone | Explicitly invite another assistant. Unlock Cage, check isolation, reload plugins and reconnect `computer` via `/mcp` or start a new chat |
| Text works but a copy request fails | Bind one folder with a [unique, supported name](docs/GUIDE.en.md#independent-project-copies) and include an eligible file. For a handoff project, Claude must be the writer. For a synced project, start the Claude handoff on this Mac |
| Claude quota unavailable or standalone launcher stops | Both need the registered default Cage folder `~/.claude-cage-downloads` to be empty. Move any downloads you need to a safe place. Native consultations work without this empty folder |

**Updating an existing installation?** Collect outstanding results and stop tasks. [Update the source in place](docs/GUIDE.en.md#updates-and-maintenance) and run `/usr/bin/python3 -I -B configure.py --upgrade-plugin`. Reload plugins in Cage. Under **Agent Cast → Tools**, check for version 1.8.0 and the phrases “独立方案 plan” and “只读审改动 review” in the tool description. An updated version number alone can hide an old service still running.

[Full guide](docs/GUIDE.en.md) · [Security and privacy](SECURITY.en.md) · [Backup and removal](docs/GUIDE.en.md#updates-and-maintenance)

## Acknowledgments and license

Thank you to the [Cage](https://claude-cage.com/) team for the isolated Claude environment and host plugin interface, and to [Khazix](https://x.com/Khazix0918/status/2124680457623425334) for sharing the collaboration guide and open-sourcing [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast). This project adds on-demand dispatch from native Claude conversations inside Cage, the quota panel and project handoff.

[MIT license](LICENSE) · [Upstream code and references](NOTICE.en.md)
