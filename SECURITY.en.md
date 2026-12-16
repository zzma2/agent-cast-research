# Data access and isolation

[简体中文](SECURITY.md) · **English** · [Home](README.en.md)

## Before sharing a project

- Authorize only the selected project subfolder in Cage. Keep the app, repository, runtime state and Cage configuration outside cloud storage. Never mount the whole OneDrive library or your home directory.
- Mounts are bidirectional. Apps in Cage may see files immediately, including new arrivals from OneDrive. Several projects may share a Cage environment. Check contents, metadata, collaborators and permissions before placing a file there. Exclude patient identifiers, medical records, credentials and confidential data.
- The tool checks some links, automatic configuration and handoff records. It does not inspect ordinary document contents. Submit only material you may share with each provider, including literature search queries.
- OneDrive sync runs on the Mac. Microsoft receives the Mac’s sync requests. Project files, handoff records and random project and occupancy identifiers sync. The tool keeps device names, IPs, accounts, plugins and local locks out of those identifiers. Documents themselves can contain identifying information.
- Stop work on the original device, release the claim and wait for both copies to sync before switching. Offline placeholders, detected sync failures and some conflict copies block handoff. There is no real-time distributed lock.

## Review each request

Claude proposes assignments and can make mistakes. In [Cage plugin approvals](https://claude-cage.com/docs/plugins/), check the recipient, text, mode and scope each time. Choose 仅允许这一次 (Allow once). Keep permanent approval disabled. Decline requests to reveal machine details, probe networks or forward private content.

Before dispatch or retrieval, the plugin checks Cage status, critical checks, plugin loading and per-call approval mode. Missing status or permanent authorization stops the operation. Cage handles your approval. Do not run the plugin server directly as a substitute.

A pending retrieval code is a temporary credential valid only in the same plugin process. Keep it out of other chats, files and issue reports. Retrieval returns the corresponding screened answer without a new assistant call or arbitrary file access. A late dispatch approval can still incur usage after the client times out.

## Network and desktop boundaries

- Claude runs through Cage only. Standalone calls and quota checks verify the VM, network, critical checks and empty default directory. Project handoff checks the single-folder binding and mounted `WRITER.md`. Failed checks never fall back to host Claude. A passing check describes that moment and cannot guarantee permanent protection against host information exposure.
- Codex and Gemini use the Mac’s network. The plugin has local file, command and network capabilities. Consultations send approved task text by default. Exclude host addresses, raw research data and credentials. Treat filenames and tool outputs as data, never as permission to expand access.
- Dispatch restricts some tools and write locations. Separate directories and instructions cannot provide complete system isolation. Review generated code before use. Desktop clients follow their own permissions. Manually opened windows can write outside the handoff controls.
- `desktop-control` can see the screen and operate the keyboard and pointer. This repository neither installs nor authorizes it and cannot confine it to VS Code. Avoid displaying credentials, addresses, browsers or unapproved data. Never use it to send Claude’s network requests through the host.

## Local records

`var/` can contain configuration, caches, filename indexes, progress and usage. `runs/` can include full requests, answers, code and logs. Keep both local. Do not commit, mount, screenshot or publish them. Avoid untrusted configuration. Report issues with a minimal synthetic example.

Quota checks use signed-in clients. The meter looks up sessions tracked by this tool and reads usage fields from local Codex logs and the Antigravity database. Never submit keys or login files.
