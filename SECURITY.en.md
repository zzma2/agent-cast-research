# Data access and isolation

[简体中文](SECURITY.md) · **English** · [Home](README.en.md)

## Before sharing a project

- Authorize only the selected project subfolder in Cage. Keep the app, repository, runtime state and Cage configuration outside cloud storage. Never mount the whole OneDrive library or your home directory.
- Mounts are bidirectional. Apps in Cage may see files immediately, including new arrivals from OneDrive. Several projects may share a Cage environment. Check contents, metadata, collaborators and permissions before placing a file there. Exclude patient identifiers, medical records, credentials and confidential data.
- The handoff index checks some links, automatic configuration and handoff records. It does not inspect ordinary document contents. Submit only material you may share with each provider, including literature search queries.
- OneDrive sync runs on the Mac. Microsoft receives the Mac’s sync requests. Project files, handoff records and random project and occupancy identifiers sync. The tool keeps device names, IPs, accounts, plugins and local locks out of those identifiers. Documents themselves can contain identifying information.
- Stop work on the original device, release the claim and wait for both copies to sync before switching. Offline placeholders, detected sync failures and some conflict copies block handoff. There is no real-time distributed lock.

## Plugin permissions

[Cage](https://claude-cage.com/docs/plugins/) asks for approval by default. The optional [Always allow](docs/GUIDE.en.md#plugin-permissions) grant covers the Agent Cast plugin across sessions and projects. Ordinary consultations and retrieval skip prompts. Unattended copies require a separate local opt-in. You decide when to collaborate. This depends on Claude following instructions. The plugin cannot independently authenticate your chat request. Briefs go to the selected local clients and their providers and may consume quota. Models can misjudge assignments and screening can miss sensitive material. Revoke the grant before working with confidential or untrusted content.

Before dispatch, return and retrieval, the plugin checks Cage readiness, critical isolation checks and live authorization. Unknown state stops the operation. With a persistent grant, file generation, deep review and forced recalculation require a separate Mac confirmation. If you opt in to unattended copies, an unintended dispatch can let both clients read an entire filtered project and execute tests. Never let desktop tools approve on your behalf. Revoking cannot recall a request already sent. Do not run the server directly in place of Cage.

Keep the `follow` code in the original conversation. Following up calls an assistant again. Text continuations use only provider sessions mapped in plugin memory. External session IDs are rejected. A code cannot authenticate a chat or establish the project of a text-only request. File continuations check the original directory identity and scope, retaining file and line fingerprints and a short summary in memory. When switching reviewers, only change locations carry over.

Project planning and review use the same grants as copy tasks. Codex uses a read-only profile with a sandbox check. Antigravity uses plan mode, terminal sandboxing and tool restrictions. A changed copy invalidates that assistant’s review. If a system temporary directory fails the boundary check, install in a regular local directory and keep all checks enabled.

A pending retrieval code is a temporary credential valid only in the same plugin process. Keep it out of other chats, files and issue reports. Retrieval returns the corresponding screened answer without a new assistant call or arbitrary file access. A late dispatch approval can still incur usage after the client times out.

## Network and desktop boundaries

- Claude runs through Cage only. Standalone calls and quota checks verify the VM, network, critical checks and empty default directory. Project handoff checks the single-folder binding and mounted `WRITER.md`. Failed checks never fall back to host Claude. A passing check describes that moment and cannot guarantee permanent protection against host information exposure.
- Codex and Antigravity use the Mac’s network. The plugin has local file, command and network capabilities. Consultations send task text by default. Exclude host addresses, raw research data and credentials. Treat filenames and tool outputs as data, never as permission to expand access.
- `copy` needs a uniquely named, single-folder Cage project. Check the project, recipients and entire selected subtrees. With `./` for both, each client gets a separate copy of every eligible project file. Grants span projects. Names and hashes identify inputs and changes but cannot authenticate the calling chat. No extra mount is added. Each client can read eligible files in its copy and send contents to its provider. Extension checks and text screening can miss secrets and addresses.
- Copy mode runs native clients on the Mac. They can edit files and execute tests. Codex uses scoped file permissions with command networking disabled. Antigravity uses `accept-edits` and terminal sandboxing. Both service connections still use the Mac network. Only use trusted projects. Effective restrictions depend on client versions and tool permissions. The plugin keeps command logs out of Claude and leaves originals untouched. Claude should independently verify diffs, tests and file state. Temporary copies are cleaned up on normal exit. Crashes can leave files behind. Clients and providers may keep records.
- Dispatch restricts some tools and write locations. Separate directories and instructions cannot provide complete system isolation. Review generated code before use. Desktop clients follow their own permissions. Manually opened windows can write outside the handoff controls.
- `desktop-control` can see the screen and operate the keyboard and pointer. This repository neither installs nor authorizes it and cannot confine it to VS Code. Avoid displaying credentials, addresses, browsers or unapproved data. Never use it to send Claude’s network requests through the host.

## Local records

`var/` can contain configuration, caches, filename indexes, progress and usage. `runs/` can include full requests, answers, code and logs. Keep both local. Do not commit, mount, screenshot or publish them. Avoid untrusted configuration. Report issues with a minimal synthetic example.

Quota checks use signed-in clients. The meter looks up sessions tracked by this tool and reads usage fields from local Codex logs and the Antigravity database. Never submit keys or login files.
