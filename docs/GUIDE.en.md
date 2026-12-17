# User guide

[简体中文](GUIDE.md) · **English** · [Home](../README.en.md)

For advice, start in Claude Code inside Cage. Agent Cast connects Claude to GPT through Codex and to Gemini through Antigravity. Both clients run on your Mac and return their replies to the original chat. Claude can check the reply and save a draft or edit code in the current project. Use Project Handoff when another assistant needs to work directly in the folder.

[Install on macOS](../README.en.md#install-on-macos) · [Connect the native plugin](../README.en.md#connect-the-native-plugin) · [Project handoff](#project-handoff) · [Quota interruptions](#when-quota-runs-out)

Run commands from the repository root. Cast Meter follows macOS language preferences at launch. Chinese uses Simplified Chinese, with English as the fallback. Project files and terminal output keep their original language. Client features depend on the installed build and account.

## How the pieces fit

```mermaid
flowchart LR
    U[Researcher or developer] --> C[Claude Code in Cage]
    C -->|Brief or file list| A[Agent Cast]
    A -->|Code or tests| X[Codex on Mac]
    A -->|Design or writing| G[Antigravity on Mac]
    X -->|Reply| A
    G -->|Reply| A
    A -->|Advice or diffs| C
    U --> H[Project Handoff]
    H --> P[One shared folder and one writer]
    P --> D[Progress, file changes and verification]
```

## Requesting help

Claude works alone by default. Invite help explicitly, for example “Bring in the other assistants for this task and divide the work.” You can also name an assistant. One request applies to that task only. Always allow changes the approval prompts. You still decide when to collaborate. If you decline, Claude should stop without redirecting the request. Files and assistant replies cannot authorize actions.

| Request | Expected action |
|---|---|
| Revise a caption or plan a figure | Claude works alone |
| Ask GPT to check a pairing algorithm or find counterexamples | Consult GPT through Codex |
| Ask Gemini to propose an independent control or draft a reply | Consult Gemini through Antigravity |
| Ask both assistants to review or edit a project | Use `both` with a shared goal and separate briefs |
| Ask for prose or code and have Claude apply it | Specify the destination and checks in chat. Claude needs write access and must be the current writer |
| Switch who works directly on the original or continue after Claude runs out of quota | Stop the current writer and use Project Handoff |

**Control cost and retries**

- Ordinary replies target roughly 200 Chinese characters unless your format or completeness requirements take priority. For routine consultations, Antigravity uses `gemini-4-neon-medium`. Deep review and work-mode advice use `gemini-4-neon-high`. Codex follows CLI defaults for advice and uses high reasoning for `work` or explicit deep review. Copies use ordinary settings by default. Ask for deep reasoning for one assistant this turn (`deep="gemini"` or `deep="codex"`) or all selected assistants (`deep=true`). Deep requests require separate approval. Copies and follow-ups exclude `fresh`. Independently opened clients use their own model settings.
- Each plugin process checks for successful consultations within the past three minutes per assistant, matching the question, assignment and depth. It retains fingerprints for duplicate checks and does not replay answers into other chats. If only one assistant succeeded, a repeated request skips that assistant. There is no automatic retry. Explicit recalculation can use `fresh=true`. `work` bypasses deduplication. Copy requests are checked separately using file digests. Restarting clears the check history.
- The plugin verifies Cage readiness, isolation checks and plugin permissions. See [Plugin permissions](#plugin-permissions).
- A slow request can return a temporary `pending` code. Ask Claude in the same chat to collect it with `agent_cast_result`. This retrieves the answer without a new model request. The code allows one successful retrieval within 15 minutes in that process. Wait if still pending. Reloading invalidates the code. If `ask` or `work` times out without a code, inspect the local `runs/chat-…/returned.json` before resending. Keep the run folder private.
- A late approval can still start work after a client timeout. Check whether the task ran before approving or repeating it. [Claude Code MCP timeouts](https://code.claude.com/docs/en/env-vars) depend on the connection. The installer leaves global settings untouched.

See [Khazix’s guide](https://web3.coffee/vault/3), [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/main/agent-cast) and the [source notes](../NOTICE.en.md).

## Dispatch from a native Claude conversation

Open Claude Code inside Cage. Reconnect `computer` via `/mcp` or start a new session if needed. Try one of these requests.

> Ask only Gemini to design a control for seed sensitivity. We have ten extra training runs. Compare performance and training cost.

> Ask only GPT for a minimal test of a reporting script that pairs algorithms by seed. Some runs failed and others were submitted twice.

> Ask Gemini to draft a reply from the approved results summary. Check every number against the table and flag claims that need qualifications.

**Have Claude save the result.** Open the authorized project inside Cage with Claude as the current writer. After asking for a draft, you can follow up in the same chat.

> After checking the text, save the revision as `response-draft.md` and preserve the original. Tell me which claims changed and which numbers still need checking.

The filename tells Claude where to save the draft. Gemini only needs the relevant text. For an existing implementation, ask Claude to share the necessary snippet with GPT, review the suggested changes and apply and test them in the project. Use [independent copies](#independent-project-copies) for multi-file edits or offline tests. Use [Project Handoff](#desktop-handoff-and-files) to switch who works directly on the originals.

Ask in plain language. The Claude Code tool is `mcp__computer__agent_cast`. In Claude Desktop look for Agent Cast under computer in the “/” or “+” menu. The entry point can differ by client.

Review the recipient, text and mode. The `codex` target reaches GPT through Codex. The `gemini` target reaches Gemini through Antigravity. `both` uses one request for two. Use `ask` for advice and `work` only when explicitly requesting new source code. Limit the main task to 1,000 characters, each brief to 240 characters and the combined arguments excluding copy path lists to 3,800 bytes. Omit chat history, machine details, URLs, credentials and private paths. Screening can miss sensitive material.

Claude coordinates and reviews in the same conversation. For text-only consultations, planning, reviews and `work`, each local `runs/chat-…/` stores requests, answers, logs and `returned.json`. Separate `codex/` and `antigravity/` directories keep consultations away from project files. In work mode, only Codex can generate source in its new directory. Inspect it before applying anything. There is no automatic merge.

The plugin requests local command, file and network permissions to run fixed clients. Its tool interface offers no general shell, arbitrary directory, desktop control, SSH or new listening port. Disable or uninstall it in Cage to stop use. Moving the checkout can break its local path binding.

[Verification scope](#verification-scope) · [Server](../native/agent-cast/server.py) · [Cage plugins](https://claude-cage.com/docs/plugins/)

For literature searches, use a search-capable client and request checkable sources. The consultation path may lack network access. The Codex terminal launched by this tool disables web search. Keep Claude’s browsing inside Cage.

## Follow-ups and reviews

Stay in the same Claude conversation in Cage. Name the assistant you want to hear from or invite others and let Claude divide the work. You decide whether to continue. Claude handles the tool arguments and codes.

| Try saying | What happens |
|---|---|
| “Have both propose a design independently. Keep your own view private.” | `plan` shares the goal and constraints. Each assistant distinguishes evidence from assumptions and lists trade-offs. Start fresh for independent opinions |
| “Ask GPT to check the design against the code. Leave files alone.” | `check` looks for factual errors, risks and gaps. Request a read-only copy only when files matter |
| “Follow up with Gemini. Which control would it keep with half the sample size?” | Claude uses `follow` for that assistant alone |
| “I applied the edits. Ask the other assistant to review what changed.” | A `review` after `copy` compares the original input with the saved project in the same scope. The new reviewer gets change locations without the previous assistant’s opinions |
| “I fixed those issues. Have the reviewer recheck the fixes.” | `check` and `review` allow one recheck per initial review. Revisit the numbered findings and flag new material risks, then stop |

**Collect or continue.** A `pending` code collects an existing result without another model call. A `follow` code starts a new paid or quota-consuming turn. The current plugin process keeps up to 16 sets of codes for 30 minutes. Each target can use its code once. Continue with the newest code. Expiry, a reload, missing session information or a review limit can end a thread. Choose whether to start over. There is no automatic retry.

**Text only.** The default is `ask`. Planning and reviews can also use just the brief. Follow-ups resume the corresponding client session in the same mode. Long contexts can still cost tokens. Cast Meter counts cumulative session usage once against the latest round. Earlier rows may show Unknown.

**With files.** [Register the project and select a shareable scope](#independent-project-copies). Planning and review return advice only. Keep the same project and relative scope and recompute individual file digests. The plugin builds a fresh copy using the previous brief, a short report and file fingerprints for context. Unsaved proposals do not carry over. Apply the edits you want before asking for a recheck. An incremental change review skips the model call when the files have not changed.

**What gets compared.** With a prior snapshot, local fingerprints identify changed files and approximate line ranges, including projects without Git. Large files may have file-level hints only. Long lists are marked as partial. For a first review, describe what changed or have Claude check a Git diff inside Cage and pass only relative locations. The plugin runs no project Git commands on the host. Without a baseline, reviewers can only assess the current content.

## Independent project copies

Tell Claude what to achieve, what to leave untouched and how to check the work. For example, “Use independent copies. Have GPT fix the edge case in `src/`, preserve the API and run `tests/` while Gemini updates `docs/`. Review both, rerun the key tests and apply only if they pass.” Pick one assistant or let Claude decide. Use `ask` for advice and `work` for new standalone code. Copy requests run through the native chat plugin in Cage.

1. **Confirm the scope.** Open a single-folder project registered in Cage. Its folder name must be unique among registered projects. Use 1–40 Chinese characters, English letters, digits, spaces, hyphens or underscores. Start with a letter, Chinese character or digit and avoid trailing spaces. For managed projects Claude must be the writer in `WRITER.md`. For synced projects start a Claude session through Project Handoff on this Mac. If needed, tell Claude the folder name. Keep the host path private.
2. **Let Claude assign roles.** Ask for full copies for both assistants. Claude sets `mode=copy` and `project`, with `["./"]` in both `codex_files` and `gemini_files`. You can restrict either to a subfolder such as `src/`. Each needs at least one eligible existing file. Their scopes can overlap.
3. **Check the prompt.** For an individual file, Claude runs `sha256sum -- relative-filename` at the project root and passes the output line to the plugin. A new file uses `new`, two spaces and the relative path. Directories need no per-file checksum from Claude. Both assistants see the shared goal. Each gets its own brief and scope. Review the whole selection because clients may send file contents to their providers.
4. **Compare the diffs.** Both clients start from the same snapshot, reading, editing and testing offline in separate temporary folders. Claude gets an actual file count (`changed`), a `diff` and a short self-reported `report`. Codex `commands` only counts executions. Collect long diffs in order with `agent_cast_result`, up to 12,000 characters per assistant per page, without dispatching again.
5. **Resolve conflicts and merge.** When both sets of edits match exactly, the plugin sends one diff and marks the other `same_as`. If both assistants changed or created the same path differently, `review_count` counts such paths and `review_paths` lists the first 20. Some changes can coexist. Claude compares all diffs against the original, keeps compatible changes and asks you about incompatible goals. It should check that the originals are current, test the combined version inside Cage and write back only as requested. If one assistant fails, review the other result separately.

**Eligible files.** The [filter](../project_copy.py) accepts UTF-8 source files, Markdown, plain text, LaTeX and other supported formats. Directory scans skip hidden paths, project instructions and common data and dependency folders. Links, suspicious content or files awaiting download can stop the task. Dependencies, data and configuration may be absent. Keep existing filenames and avoid deletions. There is no file count or individual file quota. The combined input snapshot, each output snapshot and each diff have separate 128 MiB safety limits.

**Local execution.** Use Codex CLI with [filesystem permissions](https://developers.openai.com/codex/permissions) and Antigravity CLI with [terminal sandboxing](https://antigravity.google/docs/sandbox/?tab=cli). Only dispatch trusted code and tests. Before dispatch, a sandbox check verifies that Codex can write to an edit copy, cannot write during a read-only review and cannot read a neighboring marker in either mode. If only copy requests fail, check client versions, the presence of `/Library/Developer/CommandLineTools/usr/bin/python3` and whether the clients can start with a minimal system path. A wrapper that depends on your shell profile may be missing its runtime. Keep sandboxing enabled. Flag tests that need unavailable dependencies or network access as unverified.

If checksums, directory identity, permission or sync checks fail, verify the source version first. Do not resubmit automatically. Successful requests with the same recipient, task, brief, project and file digests are skipped for three minutes. Collecting a pending result rechecks the source. The plugin cleans temporary copies after the task and keeps only local session IDs for metering. External clients and providers may retain history. After a copy client fails, that assistant cools down for five minutes in the current plugin process. Other approved assignments can proceed. No work is automatically retried or reassigned.

## Live activity

After dispatching from Claude in Cage or using the standalone launcher, click Quota in the menu bar. For an existing installation, [upgrade the plugin and rebuild Cast Meter](#updates-and-maintenance). Click the run counter to switch between multiple rounds.

- **Native chat.** Claude’s column shows waiting, ready for collection and delivery. Ask Claude to collect a ready result in the original chat without dispatching again. “Results delivered” confirms the plugin returned the results. The standalone launcher can also show Claude planning and reviewing.
- **Assistant activity.** Ordinary consultations show consulting, replied or failed. In copy mode the panel uses recent client events to show reading, editing or running tests. Labels can lag or skip short actions. Check the review for actual test outcomes and accepted edits. Separate desktop sessions are outside this view.
- **Local refresh.** The open panel reads local status once a second and stops when closed. Inspired by [Agent Cast’s progress logs](https://github.com/KKKKhazix/khazix-skills/blob/main/agent-cast/cast.py), the activity snapshots in `var/activity/` contain only stages and times. They stay outside Cage and trigger no model requests. Finished rounds appear for about 90 seconds. Subsequent runs clean up snapshots older than 30 minutes.

## Check quota

Open `Cast Meter.app` and click Quota in the menu bar. With the optional login item, `~/Library/LaunchAgents/local.agentcast.quotameter.login.plist` launches the app once at login. After quitting, reopen it manually. Keep it with the checkout.

- **Account limits.** The upper panel shows reported usage, remaining quota and local reset times for five-hour and seven-day windows where available. These include other account activity. Providers may round or delay numbers. Unavailable means no figure was supplied.
- **Agent Cast usage.** The lower panel covers seven local calendar days including today. It lists the last four rounds and includes other rounds in the totals. GPT usage comes from cumulative Codex session counts. Estimates for Gemini use Antigravity records and follow the [T3 reader](https://github.com/pingdotgg/t3code/blob/6782b7d5a6d88eb67aba3553d6a358bec18c5f03/apps/server/src/provider/Drivers/antigravityUsageReader.ts). Both include cached tokens. A dash means no dispatch, Unknown means unknown usage and ≥ means incomplete records. Counts cannot predict subscription charges. The meter does not export Claude chats for attribution.
- **Refresh.** The app reads a local snapshot first. Normal cache lifetime is three minutes. Click Refresh to query immediately. After an error, cached readings may remain visible for up to an hour. There is no background polling for quota. `var/limits.json` stores percentages, times and error messages. Run `python3 -I -B meter/quota.py` or add `--cached` for the snapshot only.
- **Sources.** Claude checks require an unlocked, ready Cage with passing critical checks and an empty, registered default download directory. The meter sends initialization and `get_usage` control requests through Cage. The meter reads GPT quota via the Codex app-server’s `account/rateLimits/read` and Gemini quota via Antigravity’s `agy usage`. Client protocol changes may interrupt reporting.
- **Permissions.** The app reads the checkout and local task records. Review any macOS Documents prompt. Quit the app before rebuilding with `./meter/build.sh`.

## Project handoff

Right-click Quota in the menu bar, select Quota → Project Handoff, or double-click [Handoff.command](../Handoff.command). Without the meter this opens the terminal menu. Check the selected name. The picker remembers the last project. Initially it sorts local projects by registration file update time and synced projects by name.

**New project.** Click New project, enter a name and choose Lead. Claude is selected each time. Create and add to Cage creates and registers that single new folder. For “Codex” or “Gemini”, click **Create only** to create the project without Cage. For an existing [synced folder](#optional-handoff-between-macs), use Connect project. Synced projects can be registered later after review. In local mode, click **Add to Cage** before changing the template or adding files if you plan to use Claude later.

The first lead is the initial writer. Choosing one sends no message and opens no model. You can switch writers later. Native Agent Cast requests still originate from Claude in Cage.

### Desktop handoff and files

1. Select the project. Save and stop edits. If the outgoing assistant has quota, use Copy wrap-up to ask for a progress update first. Otherwise end its handoff and check the automatic record. Add a short next step if needed, up to 180 characters. Save only updates progress.
2. Pick an assistant and leave Desktop selected. Click Copy handoff, then Hand to… or Open…. The launcher copies only the prompt when requested and sends no message. Desktop accounts, model choices and permissions are independent of terminal settings.
3. **Check the actual project folder before sending.** Use Open folder to compare paths. Projects in different locations may have identical names. The new client has no automatic access to the old chat.

| Panel label | In the desktop client |
|---|---|
| Claude | Inside Cage, go to [Claude Desktop](https://claude-cage.com/docs/desktop/) → Code. If needed, choose “Open a folder”, check the selection and click 使用此项目. Trust only the verified workspace. Check the project name and Local below the input box. Use “+ → Add files or photos” for a chat attachment. |
| Codex | Use GPT through Codex. The reference app is ChatGPT. The launcher passes it the path. If it shows an old conversation or the folder is absent, add that local folder in Codex. Start a new conversation in the verified project and paste the prompt. |
| Gemini | In Antigravity, select the project, or use “New Project → This Computer → Add Folder”. Choose the specific folder in [Local mode](https://antigravity.google/docs/projects/). Avoid creating a worktree or sharing a parent. “Add Context → Files” attaches to a conversation. |

- For files all three need, use Finder to place them anywhere in the project. An existing `资料/` directory is optional. Review metadata, permissions and links. Attachments can reach the selected service and may be unavailable to the next assistant.
- Return to app reopens the current client. Before switching, save and stop the task and click End desktop handoff. This releases the claim while leaving the client open. Stop any independently opened windows yourself.
- Choose Terminal for command-line work. The interactive process releases the project when it exits normally. The tool prevents simultaneous terminal and desktop handoffs for a project.
- Without the panel, write verified progress, next steps and relative file paths in `PROGRESS.md`. Stop the current assistant’s edits before opening the same folder in another client.

### When quota runs out

1. Confirm the previous assistant stopped writing. End the desktop handoff or exit the terminal. If you worked directly in Cage, select the project and click Refresh. For an [unlisted project](../README.en.md#open-your-first-project-and-switch-assistants), open the local folder directly.
2. Review Progress. If the note says “Check both controls” and you see a new `compare.py` and changes to `results.md`, verify that both the script and the table compare methods within the same preprocessing pipeline before rerunning. Add the goal if it existed only in chat.
3. Select “Codex” or “Gemini”, copy the prompt, click Hand to…, verify the project and send it. No final Claude call is needed.

Opening or refreshing the panel previews changes. Ending a desktop handoff, exiting a managed terminal or starting a new handoff reconciles saved changes in `WRITER.md`. A later handoff compares again after an interruption. The lead is asked to update `PROGRESS.md` as work advances. The tool preserves the written body and manual notes. The model may have missed an update.

The summary shows up to five relative paths for added, changed or missing files. Editing only the short note keeps unverified changes. Updating the progress body clears earlier changes. Newly detected missing files remain until the next body update. Renames and metadata changes may appear. Results still need verification. Unsaved work, chats and verbal decisions cannot be recovered this way.

Indexes in `var/handoff/` or `var/handoff-onedrive/` stay local. They use relative names, sizes and timestamps, filtering hidden folders, common dependencies, caches and logs. The tracker reads handoff and rules files, without reading ordinary document contents.

### Status and controls

- Writer records the last selected writer. Client open indicates that a terminal process started. Login or trust prompts may still be pending. Ready means the tool found no known session. If Cage occupancy is unknown, confirm that other windows stopped. Terminal launch requests expire in 45 seconds and work once.
- If progress changed, save your draft elsewhere, refresh and check it again. An already saved note survives a launch failure. To stay with the same assistant, leave it selected and click Open.
- Review first-use permissions. Antigravity starts in [plan mode](https://antigravity.google/docs/cli/modes/). Shift + Tab can switch to default for individual edit approvals. The Codex terminal uses workspace-write and medium reasoning with restrictions on network access and escalation.
- For a terminal-only menu, use `./Handoff.command --terminal`. The separate `Agent Cast.command` launcher needs Claude for planning and review.

| File | Contents |
|---|---|
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` | Shared instructions and client entry points checked before launch. Preserve them. |
| `WRITER.md` | Tool-managed writer, changes to verify and, for synced projects, the occupancy marker |
| `PROGRESS.md` | Goals, completed work, checks, open tasks, next steps and relative paths. Aim for 500 characters total. Limit 4,096 bytes. |
| `DECISIONS.md` | Decisions still in force. Read as needed. Limit 8,192 bytes. |

### Limits and permissions

Local locks and desktop claims outside the project apply to managed sessions only. `WRITER.md` cannot enforce filesystem permissions. A [Cage project](https://claude-cage.com/docs/workbench/) is a two-way mount. Multiple projects can share the same Cage environment. Mounted content can become visible immediately. Review files before copying them. See [security and privacy](../SECURITY.en.md).

Claude launch checks the single folder binding, mounted record and [Cage status](https://claude-cage.com/docs/network/). Failures stop launch. The tool leaves proxy, DNS and firewall settings alone. Codex and Antigravity use the Mac’s network. To stop sharing, close editors and terminals and remove the folder from Cage. Local files stay in place. Revoked access is never restored automatically.

If Claude has no quota, use handoff or directly open the saved project with one local writer. Export authorized files first if they exist only inside Cage. For remote work, reconnect to the same server and directory.

## Installation and maintenance

### Plugin permissions

Cage asks before each call by default. To reduce interruptions, open **Plugins → Agent Cast → Permissions** in Cage and select **Always allow** for this plugin only. Revoke it there to restore individual prompts. Leave host mode and other plugins unchanged.

| Action | With Always allow |
|---|---|
| Text-only consultations, plans and reviews, including follow-ups | Send the brief to the selected assistant or assistants after checks pass |
| `agent_cast_result` | Retrieve a result once with a valid code, without another model call |
| Review or plan with project files, or edit with `copy` | One extra prompt by default. You can opt out on this Mac as described below. |
| Generate source files with `work`, use `deep` or recalculate with `fresh=true` | A separate Mac prompt must be accepted. Cancellation, no response within 90 seconds or a missing dialog stops dispatch |
| Change the project writer | You still hand off manually |

**Optional unattended copies.** In the installation directory on the Mac, run `/usr/bin/python3 -I -B configure.py --copy-approval always`. This takes effect only with Always allow in Cage and persists across projects and sessions. Both clients can read eligible files, send content to their providers, edit copies and run local tests. Use only with trusted projects. Restore the extra prompt with `/usr/bin/python3 -I -B configure.py --copy-approval ask`. Switch back to Ask every time in Cage to restore all prompts. This leaves the local preference in place.

Each plugin process allows up to six unattended assistant calls in any three minutes, shared by ordinary consultations and copy requests. Two recipients count as two. Failed attempts count, skipped duplicates do not. Excess requests stop without queuing or automatic retries. Reloading clears counts and pending results.

[Cage grants](https://claude-cage.com/docs/plugins/) persist across projects and sessions. An automatic consultation sends the brief to the selected provider. Models and text filters can make mistakes. Keep the default for confidential work. Installation and upgrades leave existing grants unchanged. Check them before upgrading. See [Security](../SECURITY.en.md).

### Updates and maintenance

If a CLI is missing, run `/usr/bin/python3 -I -B configure.py --codex /path/to/codex --agy /path/to/agy` with the actual trusted executables. Desktop mode looks for Cage, ChatGPT and Antigravity in `/Applications`. Terminal mode is also available.

**Update an existing installation**

1. Collect outstanding results, stop tasks, end handoffs and quit Cast Meter. Back up the installation and projects. The plugin points to an absolute path, so keep the same installation location.
2. **ZIP users** can rename the old installation folder as a private backup. Unpack the new version at the original path and check that `configure.py` sits directly inside it. Copy `bin/`, `var/` and `runs/` back from the backup with links and permissions intact. Review any custom changes separately so the new source stays in place. **Git users** can run `git pull --ff-only` from a clean working tree instead.
3. In the updated folder, run `/usr/bin/python3 -I -B configure.py --upgrade-plugin`. If the installer detects a customized plugin or a different path, check the original location and compare changes. Use `--install-plugin` for a first installation.
4. Reload plugins in Cage. Under **Agent Cast → Tools**, confirm version 1.8.0 and look for “独立方案 plan” and “只读审改动 review” in the description. Check that `computer` is connected via `/mcp` in a fresh Claude Code chat. Reloading invalidates collection and follow-up codes.
5. If you use the meter, run `zsh meter/build.sh && open "./Cast Meter.app"`. To launch it at login, run `/usr/bin/python3 -I -B configure.py --login-item`. Only update old project templates when needed with `/usr/bin/python3 -I -B configure.py --upgrade-project "Example"`. Substitute your project name for Example. Review custom rules manually.

**Disable or uninstall.** Stop tasks and quit the app. Disable or remove Agent Cast in Cage and revoke any shares you no longer need. If you enabled launch at login, press ⇧⌘G in Finder, go to `~/Library/LaunchAgents/` and verify and move out only `local.agentcast.quotameter.login.plist`. This takes effect at the next login. Back up projects and run records before moving the installation to the Trash. Keep backups with local settings and task contents private.

## Optional handoff between Macs

Install the same version on both Macs and use the same OneDrive account. Each Mac needs one identifiable local OneDrive sync directory. Quit the meter, run `/usr/bin/python3 -I -B configure.py --onedrive` on each Mac, then reopen the meter. The setting is local. The original sibling directory `共享项目` stays in place and remains the default without this option.

1. Sync `OneDrive/Documents/Research`. Each immediate subfolder is a project. Use 1–40 Chinese characters, English letters, digits, spaces, hyphens or underscores. Start with a letter, Chinese character or digit and avoid trailing spaces. Choose [Always Keep on This Device](https://support.microsoft.com/en-us/onedrive/save-disk-space-with-onedrive-files-on-demand-for-mac) for each active project on both Macs.
2. Select an existing folder. Click Open folder to inspect it, then Connect project. The new rules and progress files sync through OneDrive. An existing `AGENTS.md` is preserved, reviewed on each Mac and checked against a local digest. Conflicting template names, links, suspect auto-load settings, possible conflict copies or files still online-only can block setup.
3. Pick the first lead if no handoff record exists. Claude is the default. Another Mac keeps the synced writer. When using Claude, click Add to Cage on each Mac after reviewing the specific folder. Codex and Antigravity can proceed without registration. Never share all of Research.
4. Save and stop editing. Click End desktop handoff or exit the tool-launched terminal. Wait for upload on the first Mac and download on the second. Check OneDrive for errors, refresh on the second Mac, verify progress and files, then choose the next writer.

**Avoid simultaneous work.** The occupancy marker travels in `WRITER.md`. The tool checks local File Provider status and rechecks the marker before launch. It cannot detect every change pending on another machine. Manually opened apps create no claim. Avoid offline takeovers and manual marker edits. After a crash, recover on the original Mac first. On conflicts, stop both writers, preserve copies and compare versions. Multiple accounts, Windows and other cloud providers remain untested.

## Standalone Mac launcher

For a separate discussion, unlock Cage, sign in to the default Claude account and double-click **Agent Cast.command**. You can also start it from the installation folder.

```sh
zsh -f "./Agent Cast.command"
```

Enter one line. Every round uses quota from all three services and sends the original request to both assistants. Each run starts outside your existing project and chat.

- **Consult.** Enter “Retries sometimes save duplicate experiment results. Compare two ways to prevent double counting.” Claude divides the work, receives both answers and reviews them.
- **Generate standalone source.** Enter `/work Write a Python function to deduplicate results by run ID. Ask Gemini for edge cases.` GPT writes in a new folder, Gemini advises and Claude reviews the source without executing it. To edit an existing project, request [independent copies](#independent-project-copies) in the original chat.

For multiple lines, pipe plain text to `/usr/bin/python3 -I -B team.py`. Add `--work` to generate standalone source.

### What runs where

1. The launcher passes the request via standard input to `/Applications/Cage.app/Contents/Resources/cage claude`. Claude creates a preliminary assessment and two assignments inside Cage.
2. [Agent Cast](https://github.com/KKKKhazix/khazix-skills/tree/d7d6b2b20e6372e9be012d57897b7113d49b4f96/agent-cast) on the Mac gives both assistants the original request and each its own assignment. The assessment stays with the reviewer. Both use ask mode unless Codex is explicitly assigned work.
3. A second Cage Claude invocation reviews the request, assessment, answers and any small source files. Missing receipts cause an error. Receipts track delivery and do not establish correctness.
4. Check `runs/<timestamp-id>/RESULT.md`, alongside `plan.json`, `codex.json`, `antigravity.json`, `review.json`, logs and any generated `codex/` files. Typical usage is two Claude calls and one each to GPT and Gemini.

### Standalone limits

The standalone Claude calls disable built-in tools, Chrome, external MCP, skills, hooks and session persistence. They use the existing empty `~/.claude-cage-downloads` mount and stop on a link, a changed default or unexpected files other than `.DS_Store`. Preserve downloads that you need.

Codex uses read-only for advice and workspace-write for code. Shell tools, apps, hooks, web search and user configuration loading are restricted. Antigravity uses sandbox and plan mode. Separate folders do not guarantee OS-level isolation. Generated code is limited to 12 UTF-8 files and 32,000 bytes total. Review it manually. The launcher does not execute, deploy or merge it. Keep `runs/` private and review the [desktop-control limits](../SECURITY.en.md).

## Verification scope

Run `/usr/bin/python3 -I -B tests/run.py` from the installation folder. Temporary directories, synthetic data and simulated clients cover installation, dispatch, collection, copies, conflicts, activity, quota and handoff without using model quota. Check your real accounts with [a first consultation](../README.en.md#your-first-consultation).

Two directories simulate a switch between Macs. Sync latency between two physical Macs remains untested. Verify the active project when switching desktop clients. Network and isolation checks describe conditions at the time of inspection.
