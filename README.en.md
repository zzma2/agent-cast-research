# Agent Cast Research

[简体中文](README.md) · **English**　|　[Install](#install-on-macos) · [Project handoff](#hand-off-a-project) · [User guide](docs/GUIDE.en.md) · [Research guide](docs/RESEARCH.en.md)

**Give Claude Code inside Cage one task. Codex on your Mac can revise the code while Gemini updates the docs. Claude reviews both changes in the same chat and applies them to your project when requested.**

This macOS workflow is for researchers and developers in mainland China and elsewhere who use Claude through [Cage](https://claude-cage.com/). **Agent Cast** lets Claude delegate as needed or follow your assignments. **Cast Meter** shows quota in the menu bar and lets another assistant pick up the same project.

![A fox checks experiment notes with a magnifying glass while a kitten reviews code and an owl holds up a chart.](docs/images/collaboration.jpg)

## Who does what

These starting points draw on [Khazix’s collaboration guide](https://x.com/Khazix0918/status/2124680457623425334). Change the assignments whenever the task changes.

| Assistant | Strengths | What to ask for |
|---|---|---|
| **Claude Code** inside Cage | Keeping track of the goal, breaking down problems and weighing evidence | Synthesize papers or requirements, plan experiments, coordinate reviews, verify results and design figures |
| **Codex** on the Mac | Implementation, debugging and spotting edge cases | Audit a scoring function, fix code, add tests and run them offline in a copy |
| **Gemini** on the Mac via Antigravity | Independent design and writing | Propose controls, compare architectures, draft a paper section, a reviewer response or product documentation |

### Ask in the Claude conversation

**Let Claude decide.** Give it the goal and constraints. Claude can work alone, ask one assistant for a second opinion or consult both in parallel on independent questions.

> The new algorithm gains two percentage points in accuracy but doubles training time. We can afford two more experiments. Identify gaps in the evidence, seek independent input where useful and tell me which two experiments you’d run and why.

**Assign the work yourself.** Name the assistants and tell Claude what to keep for itself.

> Our client retries every timed-out request. Ask Codex when that could make a job run twice. Have Gemini independently design a way to prevent duplicate submissions. Compare their recommendations and list the tests we need before release. Leave the code unchanged for now.

**Put the plan into practice.** With a single project folder registered in Cage and open for Claude to edit, continue in the same chat.

> Use the design we chose. Have Codex inspect `src/` and `tests/` in one copy, fix retries, add a regression test and run it. In parallel, have Gemini update the retry instructions in `docs/` in another copy. Check that the code and docs agree. Rerun the key tests before applying the changes. Flag anything unverified.

<picture>
  <source media="(max-width: 670px)" srcset="docs/workflow-mobile.en.svg">
  <img src="docs/workflow.en.svg" width="1060" alt="Claude plans and verifies inside Cage. Agent Cast sends a brief to Codex or Gemini on the Mac and returns replies to the original conversation. Stop editing before the next assistant takes over the same folder.">
</picture>

**Keep everyday work in Claude.** For advice, Claude sends a short brief. For hands-on work, Codex and Gemini each get a temporary copy on the Mac. They find relevant files, edit them and check their work. Claude reviews the actual diffs and short reports. To review first, say “Show me the diffs and leave the originals unchanged.”

**Use [Project Handoff](#hand-off-a-project) to change who works directly in the folder.** For instance, Codex can open the repository, edit the code and run experiments, or Gemini can take over writing when Claude runs out of quota. Any of the three can lead a project. Only Claude inside Cage can dispatch work through the native chat plugin.

## Install on macOS

### Set up the clients

To delegate from a Claude chat and have Claude apply the results, finish this section and connect the plugin below. Add [Cast Meter](#hand-off-a-project) when you want to check quota or give another assistant the project files to edit.

**1. Prepare the Mac.** Run shell commands in **Terminal on your Mac**. Press ⌘ Space and search for Terminal. Check for [Apple’s Command Line Tools](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools/).

```sh
xcode-select -p || xcode-select --install
```

If an installer opens, wait for it to finish. Running `xcode-select -p` again should print a directory.

**2. Set up the three clients.** You need access to each service and available quota. Skip any clients you’ve already installed and signed in to.

- **Claude**　On macOS 14 or later, install [Cage](https://claude-cage.com/) in Applications. The plugin requires Cage 0.2.0 or later. Follow the setup wizard, configure networking and start the environment. Once the isolation checks pass, open Claude Code **inside Cage** and sign in. Keep Cage unlocked and running. You can leave host mode off and keep Claude entirely inside Cage.
- **Codex and Gemini**　On **the Mac**, follow the official instructions for [Codex CLI](https://developers.openai.com/codex/cli/) and [Antigravity CLI](https://antigravity.google/docs/getting-started/) (select CLI, command `agy`). You need both command-line tools even if you have the desktop apps. Open a new Terminal window. Run one line at a time, completing each sign-in when prompted.

```sh
command -v codex
command -v agy
codex login
agy login
```

The first two lines should each print an executable path. If either is blank, check where the tool was installed. You can use its full path to sign in, for example `"$HOME/.local/bin/agy" login`, and supply that path during configuration.

**3. Choose a permanent location.** On the GitHub repository page, click **Code → Download ZIP**. Extract it and rename the folder containing `configure.py` to `agent-cast-research`. In Finder, choose **Go → Home** and put the folder there, outside cloud storage. The plugin records this location. Keep the folder in place.

```sh
cd "$HOME/agent-cast-research" && ls configure.py
```

Continue when you see `configure.py`. If you chose a different location, type `cd ` with a trailing space, drag the extracted folder into Terminal and press Return. Whenever you open a new Terminal window for the commands below, enter this same directory first.

### Connect the native plugin

Review the [permissions](native/agent-cast/plugin.json) and [source](native/agent-cast/server.py). In Mac Terminal, run the following lines one at a time. The first confirms local configuration (已准备派活和额度配置). The second confirms plugin installation (已写入本地插件). Resolve any error before continuing.

```sh
/usr/bin/python3 -I -B configure.py
/usr/bin/python3 -I -B configure.py --install-plugin
```

- If a client is missing, append `--agy "/actual/path/to/agy"` or `--codex "/actual/path/to/codex"` to the first line. Substitute the absolute path to the executable. Once it succeeds, run the second line.
- If you see “请先初始化 Cage”, finish starting the environment in Cage and retry the second line. For an older plugin, follow the [upgrade instructions](docs/GUIDE.en.md#updates-and-maintenance).

In **Cage → Plugins**, turn on plugins, reload them and check that Agent Cast is enabled. Open a fresh Claude Code session inside Cage. Enter `/mcp` and look for `agent_cast` and `agent_cast_result` under `computer`. If missing, reconnect `computer` or open a new Claude Code terminal.

### Your first consultation

Send this in **Claude Code inside Cage**. You can do this without a shared project. It uses Claude and Codex quota.

> Use Agent Cast to ask Codex once. How can I rerun a script without overwriting the previous output? Give one suggestion and leave files untouched.

Check the recipient and summary in Cage, then approve this request. **Look for a successful `agent_cast` call and a suggestion from Codex in the original chat.** If Claude answers on its own, check the tool connection. For `pending`, see the collection step below. To check Gemini separately, substitute Gemini for Codex in the prompt.

### Your first edit in a copy

1. Open a project bound to a single folder in Cage, or create one in [Cast Meter](#hand-off-a-project) with Claude as lead. For managed projects, Claude must be the current writer. For cross-Mac projects, open a Claude handoff session on this Mac first.
2. In Claude Code, say “Have Codex find and fix this issue in a copy of `src/` and run the relevant offline tests. Have Gemini update the instructions in a copy of `docs/`. Show me both diffs first.” Substitute your paths and issue. For a single draft, just ask “Have Gemini shorten the first paragraph of `draft.md` in a copy.”
3. Check the project, recipients and paths in the prompt. Each client gets eligible source and text files under its assigned paths. It can read them as needed and run local tests. Select only trusted material you can share with that service. Once the results arrive, try “Rerun the key tests and apply these edits if they pass.”

Give each assistant a separate scope. There is no file count or individual file quota. A 128 MiB memory guard applies to the combined input snapshot. The plugin never merges automatically. Collect long diffs in parts without rerunning the task. [Scope, sandbox requirements and troubleshooting](docs/GUIDE.en.md#independent-project-copies)

Upgrading? Update the checkout in place and run `/usr/bin/python3 -I -B configure.py --upgrade-plugin`. Reload plugins in Cage. Under **Agent Cast → Tools**, look for “运行离线测试” (run offline tests) in the `agent_cast` description, then open a fresh Claude Code session. If your project still requires text briefs or individual files only, see [updating project rules](docs/GUIDE.en.md#updates-and-maintenance).

### Common tasks

| Goal | How to do it |
|---|---|
| Avoid duplicate calls | Send only the necessary context. Each plugin process skips identical successful consultations per recipient for three minutes. Explicitly request a fresh calculation to repeat one |
| Collect a slow reply | If you see `pending`, ask Claude to collect the result in the same chat. `agent_cast_result` uses a single-use code valid for 15 minutes in the same plugin process. It makes no new call to Codex or Gemini |
| Get a deeper review or a small implementation | Ask for a deep review or say “Use Codex in work mode to create a new source file.” Codex writes to a fresh folder for you to inspect |
| Reduce prompts | Cage asks each time by default. Select **Plugins → Agent Cast → Permissions → Always allow** to skip prompts for routine consultations and retrieval. Copy requests, file generation, deep review and forced recalculation still require confirmation. [Permissions and limits](docs/GUIDE.en.md#plugin-permissions) |
| Start a separate round with all three | Unlock Cage and double-click `Agent Cast.command` and enter a task. The launcher always asks both assistants. Claude plans and reviews the work. Look for `RESULT.md` in the run folder under `runs/`. [Launcher options](docs/GUIDE.en.md#standalone-mac-launcher) |

**The standalone launcher and Claude quota checks** require an empty, registered default Cage workspace at `~/.claude-cage-downloads`. If either fails, check the default folder in Cage and move any downloads you want to keep to a safe location. Consultations in a Claude chat work without this empty folder.

Claude stays inside Cage. Codex and Gemini use the Mac’s network and their own accounts. Share only material you may send to each service. Register only the project subfolder you need in Cage. [Security](SECURITY.en.md) · [Client paths and upgrades](docs/GUIDE.en.md#updates-and-maintenance)

## Hand off a project

Build **Cast Meter** from the repository root to check quota and switch writers. Leave the app there so it can find the scripts it uses.

```sh
zsh meter/build.sh && open "./Cast Meter.app"
```

The app opens in the menu bar without a main window. **Click Quota in the menu bar to see usage. Right-click to open Project Handoff.** The upper panel shows remaining quota and reset times for each available five-hour or seven-day window. The lower panel shows Codex usage and Gemini estimates for Agent Cast requests over the last seven days. The screenshots use fictional data. Click either to enlarge it.

<p align="center">
  <a href="docs/images/quota-en.png"><img src="docs/images/quota-en.png" width="334" alt="Cast Meter showing five-hour and seven-day quota remaining, reset times and recent usage for the three assistants"></a>
  <a href="docs/images/handoff-en.png"><img src="docs/images/handoff-en.png" width="438" alt="Project Handoff showing progress and the next step for ScoreCheck, ready to pass from Claude to Codex"></a>
</p>

### Open your first project and switch assistants

1. **Create the project.** Right-click **Quota** to open **Project Handoff**. Click **New project** and enter a name. Choose one lead.
   - **Claude (default)**　Click **Create and add to Cage**. If registration fails, unlock Cage, check isolation, refresh the panel, select the project you just created and click **Add to Cage**.
   - **Codex or Gemini**　Click **Create only**. You can skip registration if you only use these two. If Claude will need access later, click **Add to Cage** before adding files or editing the template.
2. **Check the scope.** In default local mode, automatic registration requires an untouched template. Registration gives Cage read and write access to the project. Register only the project folder. Keep its parent and the installation folder private.
3. **Add shared files.** Click **Open folder**. Put your materials there and keep the generated rules and progress files intact. Start with a plain document. Symlinks and files such as `.env` block handoff. With the installation path above, the folder is `~/共享项目/<project name>`. The local list shows projects created through the handoff tool. Folders created separately in Claude and chat attachments stay outside it.
4. **Start the lead.** Select the lead. If you only installed the CLIs, switch to **Terminal**, click **Open Claude** or the corresponding assistant, complete any first-run prompts and enter your task. Creating the project alone leaves the client closed.
5. **Switch assistants.** Click **Copy wrap-up** and send the prompt in the original chat to update `PROGRESS.md`. Save the files, stop the task and exit the managed terminal or click **End desktop handoff**. Select the next assistant, click **Copy handoff**, then **Hand to…**. Confirm the folder, paste the prompt and send it. Ask the new assistant to read the progress note and state the next step before editing.

**Prefer the desktop?** Choose **Desktop** in steps 4 and 5. For Claude, use Claude Desktop → Code inside Cage. On the Mac, the launcher looks for `/Applications/ChatGPT.app` (a supported build with Codex) and `/Applications/Antigravity.app`. Select and trust only the intended project folder. If your app name or build differs, switch to Terminal. [Desktop folders and attachments](docs/GUIDE.en.md#desktop-handoff-and-files)

**If quota runs out mid-task**, stop editing, end the desktop handoff or exit the managed terminal, then click **Refresh**. The panel shows recent file changes alongside the last progress note so the next assistant knows what to check. Add a short next step if needed. No extra summary from Claude is required. Unsaved edits and chat history stay behind. [Recovering from a quota interruption](docs/GUIDE.en.md#when-quota-runs-out)

- **Other entry points.** With Cast Meter installed, double-click `Handoff.command` for the handoff window or run `./Handoff.command --terminal` for the terminal interface.
- **Switch Macs.** [Set up sync](docs/GUIDE.en.md#optional-handoff-between-macs) on both Macs and use **Connect project** for an existing folder. End the handoff on the first Mac and wait for both copies to sync.
- **Language and startup.** Cast Meter follows the macOS language preference and supports Simplified Chinese and English. Run `/usr/bin/python3 -I -B configure.py --login-item` to launch it at login. [Quota requirements](docs/GUIDE.en.md#check-quota)

## Acknowledgments and license

Thank you to the [Cage](https://claude-cage.com/) team for the isolated Claude environment and host plugin interface, and to [Khazix](https://x.com/Khazix0918/status/2124680457623425334) for sharing the collaboration guide and open-sourcing [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast). This project adds on-demand dispatch from native Claude conversations inside Cage, the quota panel and project handoff.

[MIT license](LICENSE) · [Upstream code and references](NOTICE.en.md)
