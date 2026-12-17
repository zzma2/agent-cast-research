# Agent Cast Research

[简体中文](README.md) · **English**　|　[Install](#install-on-macos) · [First request](#your-first-consultation) · [What to ask](#common-tasks) · [Cast Meter](#hand-off-a-project) · [Troubleshooting](#troubleshooting)

**Bring Claude, GPT and Gemini into one conversation for research and development.**

Agent Cast Research connects **Claude Code** inside [Cage](https://claude-cage.com/) with GPT via **Codex** and Gemini via **Antigravity** on your Mac.

![A fox checks experiment notes with a magnifying glass while a kitten reviews code and an owl holds up a chart.](docs/images/collaboration.jpg)

## Why Agent Cast Research?

Claude, GPT and Gemini each have their strengths. The more we used them, the more we wanted them working on the same project, developing ideas together, testing them and catching each other’s mistakes.

| Model | Strengths | Where it can fall short |
|---|---|---|
| **Claude** | Breaking down complex tasks, coordinating work and designing figures and interfaces | When reviewing its own plan, it may overlook a flawed assumption behind it |
| **GPT** | Logical reasoning, implementation, debugging and test coverage | When requirements are vague, it can focus on a local fix and miss the user’s underlying goal |
| **Gemini** | Synthesizing long documents and images, exploring alternatives and structuring a draft | Ideas can sprawl, and polished prose can make weak evidence sound convincing |

Strengths and limitations vary by model version and task. Adjust the roles as you go.

But getting all three to work together can leave you doing most of the coordination. You switch apps, explain the project again, pass files around and keep everyone up to date.

We wanted researchers and developers in China to work with all three models in one conversation while keeping each running reliably in its own environment.

**That’s why we built Agent Cast Research.**

Inspired by [Khazix’s Agent Cast workflow](https://x.com/Khazix0918/status/2124680457623425334), we use Claude Code to coordinate the work. Cage isolates Claude Code in a virtual machine with its own network settings. Codex and Antigravity keep using their own accounts and your Mac’s network. The **Agent Cast** plugin carries tasks and results between the two environments.

You can work with Claude alone. When you want help, describe your goal in Claude Code. Assign roles yourself or let Claude coordinate GPT and Gemini as they work in parallel and cross-check each other’s findings. The results come back to the same chat. If you run out of quota with one model, the **Cast Meter** menu bar app lets you hand the project to another.

**One project. One conversation. The strengths of all three.**

## Who does what

### Research · From an idea to a paper

> I have an early idea and some notes on the literature. Bring in GPT and Gemini and coordinate the work. Which open questions are worth pursuing? What would count as convincing evidence?

**Gemini** identifies disagreements in the literature and proposes competing explanations. **Claude** helps you choose a research question and design an experiment to distinguish between them. **GPT** reproduces the baseline, writes the experiment scripts and checks that the comparison is fair.

What if the results contradict your prediction? GPT can check the code while Gemini challenges the assumptions as a reviewer would. Claude weighs the evidence with you. Is another experiment warranted, or does the claim need revising? As you write, Claude designs the figures, Gemini drafts the text and GPT checks the numbers against the experiment logs.

### Software development · From a product idea to launch

> I want to turn this idea into a product people can try. Bring in GPT and Gemini and divide the work. Let's figure out what users need most and build the first version together.

**Gemini** maps out what users need and how they'll get it done. **Claude** sketches the interface and designs the architecture. **GPT** builds the core features, writes tests and checks edge cases.

If the tests pass but users still can't finish the task, share their feedback in the same chat. Gemini can spot confusing steps and labels while GPT tries to reproduce the problem. Claude can then refine the interface, integrate the changes and help you decide whether to ship.

### Three ways to work together

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.en.svg">
  <img src="docs/workflow.en.svg" width="1060" alt="Claude coordinates in Claude Code inside Cage. Agent Cast brings suggestions and changes from GPT and Gemini back to the original conversation. Stop editing before the next assistant takes over the same folder.">
</picture>

- **Consult** (`ask`). Send a short brief. For a proposal check or change review, you can also ask an assistant to inspect a read-only project copy and return findings.
- **Delegate edits** (`copy`). Each assistant can edit its own copy and run offline tests, even on the same files. Claude compares diffs, resolves conflicts and checks the combined result before applying changes as requested. Stay in the original chat.
- **Hand off.** When you run out of quota or want to work directly in another app, stop the current writer and switch who edits the original folder. Only Claude in Cage can delegate through this plugin.

## Install on macOS

You need macOS 14 or later and access to all three services with available quota. Run the commands below **in Terminal on your Mac**. Press ⌘ Space and search for Terminal. Run one line at a time and stop if it fails.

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

The [plugin](native/agent-cast/server.py) runs on your Mac with [file, command and network permissions](native/agent-cast/plugin.json). Claude Code stays inside Cage. Codex and Antigravity use the Mac’s network to contact their providers. Share only material you’re authorized to send. [Security boundaries](SECURITY.en.md)

```sh
/usr/bin/python3 -I -B configure.py
/usr/bin/python3 -I -B configure.py --install-plugin
```

The first command configures the clients. The second installs the plugin. Neither calls a model. Enable plugins in **Cage → Plugins** and reload them. Under **Agent Cast → Tools**, check for `agent_cast` and `agent_cast_result`. Start a fresh Claude Code chat in the project and type `/mcp` to check that `computer` is connected.

### Your first consultation

Send this in Claude Code. It uses Claude and GPT quota. The project folder can be empty.

> Use Agent Cast to ask GPT via Codex once. How can I rerun an experiment without overwriting the previous output? Give one suggestion and leave files untouched.

If prompted, check the recipient and brief before allowing the call. **Look for a successful `agent_cast` call and a suggestion from GPT in the same chat.** To check Gemini separately, replace “GPT via Codex” with “Gemini via Antigravity”. For text consultations you’re ready to go.

### Your first edit in a copy

Use the empty `CastPractice` project or [create a project in Cast Meter](#open-your-first-project-and-switch-assistants) with Claude Code as the lead app. In this exercise, a score goes from 70 to 76 after both the method and the preprocessing pipeline change. Use fictional results to check how much the method alone accounts for. No training is required.

1. **Prepare a file.** In the empty project, tell Claude “On your own, create `results.md` with two columns, original method and new method. The scores are 70 and 71 with the original preprocessing pipeline, 75 and 76 with the new one. Higher is better.” Each copy needs at least one eligible file.
2. **Delegate in the same chat.** “Give GPT and Gemini separate full copies. Have GPT create and run `compare.py` to calculate the score gain within each row. Have Gemini add a results paragraph and figure caption to `results.md`. Check both edits and show me the proposed merge. Leave the originals untouched for now.”
3. **Check before applying.** Check that the script ran and the text distinguishes the six-point gain when both factors changed from the +1 gain within each pipeline. When satisfied, say “Verify the combined version and apply it if the checks pass.” Look for `compare.py` and the updated `results.md` in your project.

`./` selects eligible source files and documents in the project. To share less, name a folder such as `src/` or a file such as `results.md`. Copies exclude PDFs, CSVs, hidden items and common data directories. Links, cloud placeholders and sensitive content can stop a request. The shared input snapshot has a 128 MiB limit. [File selection, conflicts and checks](docs/GUIDE.en.md#independent-project-copies)

### Common tasks

| Goal | What to say or do |
|---|---|
| Independent designs · `plan` | “Have both propose a validation plan independently. Keep your initial idea private.” |
| Cross-check a proposal · `check` | “Ask GPT to check feasibility against the project and Gemini to look for alternative explanations. Findings only.” |
| Continue the discussion · `follow` | “Follow up with Gemini. Which control would it keep if we could add only one?” Text follow-ups resume that assistant’s session and use quota. Use the latest code within 30 minutes, before a plugin reload |
| Review changes · `review` | “I applied the fix. Have GPT recheck the changes without editing.” File reviews use fresh copies of the same scope. Each initial review allows one recheck |
| Collect a slow reply | When you see `pending`, ask Claude to collect the result in the same chat within 15 minutes. Collection makes no new call to either assistant. Collect all parts of a long diff |
| Adjust reasoning for one turn | “Use deep reasoning for GPT only this time. Keep Gemini on its regular setting.” Deep requests require separate approval |
| Small standalone code · `work` | “Ask GPT via Codex to create a deduplication function in work mode.” This produces source in a new directory. For existing projects use `copy` |
| Work alone | “Handle this yourself.” Claude handles ordinary requests independently by default |

**Model selection.** Claude Code uses the model in the current session. Codex CLI uses its default model without pinning a GPT version. Antigravity CLI uses Gemini 4 Neon Medium for routine consultations. [Reasoning levels and recalculation](docs/GUIDE.en.md#requesting-help)

**Control usage.** Cage asks before each call by default. **Plugins → Agent Cast → Permissions → Always allow** can skip prompts. Unattended copies require a [separate opt-in](docs/GUIDE.en.md#plugin-permissions). The plugin skips identical successful consultations for three minutes. Say “Recalculate this consultation” to request a fresh answer. A failed copy client cools down for five minutes without automatic retries. Claude handles separate codes for [collection and follow-ups](docs/GUIDE.en.md#follow-ups-and-reviews).

**Other uses.** See the [research guide](docs/RESEARCH.en.md) for paper reading, experiments and revisions. Double-click [Agent Cast.command](docs/GUIDE.en.md#standalone-mac-launcher) for a separate discussion outside the current project. Each run calls all three assistants and saves `RESULT.md` in its folder under `runs/`.

## Hand off a project

**Cast Meter is optional.** Build it in the installation folder and leave the app there. It follows the macOS language setting and supports English and Simplified Chinese.

```sh
zsh meter/build.sh && open "./Cast Meter.app"
```

To launch it at login, run `/usr/bin/python3 -I -B configure.py --login-item`.

- **Click Quota to check the models.** See account limits, reset times and live activity for Claude, GPT and Gemini. The lower panel shows seven days of GPT and Gemini usage through Agent Cast. The open panel reads local progress every second without spending tokens. Click a run ID to switch runs. “Results delivered” means Claude has the results. Check the chat for the final merge. [Live activity](docs/GUIDE.en.md#live-activity) · [Understanding quota estimates](docs/GUIDE.en.md#check-quota)
- **Right-click Quota to choose an app.** In **Project Handoff**, select Claude Code, Codex or Antigravity to continue in the same project.

Both screenshots use fictional data. Click to enlarge.

<p align="center">
  <a href="docs/images/quota-en.png"><img src="docs/images/quota-en.png" width="283" alt="Quota and elapsed time in Cast Meter. Claude waits as GPT runs tests and Gemini edits files"></a>
  <a href="docs/images/handoff-en.png"><img src="docs/images/handoff-en.png" width="438" alt="Project Handoff showing progress and the next step for CastPractice, ready to pass from Claude Code to Codex"></a>
</p>

### Open your first project and switch assistants

1. Click **New project** and enter a name such as `PaperDraft`. The default **Lead app** is Claude Code. Click **Create and add to Cage**. For Codex or Antigravity, click **Create only**. If you’ll need Claude Code later in local mode, click **Add to Cage** before you add files or change the template.
2. Click **Open folder** and add your materials. Keep the rules and progress files. With the installation path above, the default folder is `~/共享项目/PaperDraft`. Projects created separately in Cage stay outside the local handoff list. Chat attachments aren’t automatically shared.
3. Select an app under **Next app**, choose **Terminal** or **Desktop** and click **Open…**. Creating the project alone leaves the client closed. Use Terminal if you only installed the CLIs. Desktop uses Claude Desktop → Code inside Cage, or ChatGPT with Codex or Antigravity on your Mac. [Picking the right desktop folder](docs/GUIDE.en.md#desktop-handoff-and-files)
4. To switch, click **Copy wrap-up** and send the prompt to the original assistant to update `PROGRESS.md`. Save and stop editing. Exit the managed terminal or click **End desktop handoff**. This releases the project marker. You still need to stop any desktop task yourself.
5. Select the next app, click **Copy handoff**, then **Hand to…**. Verify the project folder in the new window before pasting and sending the prompt. The next assistant can read files and progress. Chat history stays with the previous assistant.

**If quota runs out**, skip the wrap-up. Save and stop the original task, end the handoff and refresh. Check recent file changes, add a next step if needed and ask the next assistant to verify progress before continuing. [Recover after a quota interruption](docs/GUIDE.en.md#when-quota-runs-out)

**Project missing from the list?** If you bound a Mac folder directly in Cage, save your work and stop the original task. Open that same local folder in Codex or Antigravity. Ask the next assistant to check the saved files and tell it any goals that only appeared in chat. You can skip creating a new project.

You can also double-click `Handoff.command` or run `./Handoff.command --terminal` for the terminal interface. To switch Macs, [set up sync](docs/GUIDE.en.md#optional-handoff-between-macs) on both and use **Connect project** for an existing folder. Stop editing on the first Mac and wait for sync to finish.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Missing `codex` or `agy` | Check the path in a new terminal. If you know the executable location, add `--codex "/path/to/codex"` or `--agy "/path/to/agy"` to the configuration command before installing the plugin |
| Claude answers alone | Explicitly invite another assistant. Unlock Cage, check isolation, reload plugins and reconnect `computer` via `/mcp` or start a new chat |
| Text works but a copy request fails | Bind one folder with a [unique, supported name](docs/GUIDE.en.md#independent-project-copies) and include an eligible file. For a handoff project, Claude must be the writer. For a synced project, start the Claude handoff on this Mac |
| Claude quota unavailable or standalone launcher stops | Both need the registered default Cage folder `~/.claude-cage-downloads` to be empty. Move any downloads you need to a safe place. Native consultations work without this empty folder |

[Full guide](docs/GUIDE.en.md) · [Security and privacy](SECURITY.en.md) · [Backup and removal](docs/GUIDE.en.md#maintenance-and-removal)

## Acknowledgments and license

Thank you to the [Cage](https://claude-cage.com/) team for the isolated Claude environment and host plugin interface, and to [Khazix](https://x.com/Khazix0918/status/2124680457623425334) for sharing the collaboration guide and open-sourcing [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast). This project adds on-demand dispatch from native Claude conversations inside Cage, the quota panel and project handoff.

[MIT license](LICENSE) · [Upstream code and references](NOTICE.en.md)
