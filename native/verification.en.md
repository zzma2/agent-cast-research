# Verification scope

[简体中文](verification.md) · **English** · [Home](../README.en.md)

The reference environment used Apple Silicon, Python 3.9 and Cage 0.2.6. Results depend on client versions and subscriptions. Account records, live logs and receipts stay outside this repository.

| Area | What was checked and what remains open |
|---|---|
| Cast Meter 1.9 | Checked AppKit quota and handoff views using synthetic data. Tested default, English, both Chinese preferences and an unsupported language, including creation, connection and cancellation. Login migration tests cover the original item and a customized item. No real model calls. |
| Meter 1.8 | A temporary AppKit window exercised all three lead choices for creation and first connection, the Claude default and cancellation. Offline tests simulated unavailable Cage, writer continuity on another Mac and terminal requests. No live model tasks were sent for this change. |
| OneDrive | Synthetic files on a Mac tested real File Provider status, two local state directories, a single-project Cage mount, readback and revocation. Offline simulations used independent paths and directory identities. Sync latency between two physical computers remains untested. |
| Quota interruptions | Synthetic files covered omitted progress updates, edits after an update, abnormal exits and consecutive handoffs. The summary should retain changes that still need checking. |
| Native consultation | During development, Claude Code inside Cage used the computer MCP connection to ask both assistants. The example had three valid observations and a mean of 0.5667. Local receipts also confirmed individual consultations and two standalone runs. |
| Plugin 1.2 routing | With tools disabled, five synthetic tasks tested solo work, a code review, independent design, parallel reviews and a request forbidding delegation. The choices matched expectations in that trial. Future model decisions can vary. |
| Plugin 1.2 live requests | In an authorized empty directory, Claude chose Gemini for design and Codex for code review without explicit names. The first two chats timed out while local receipts showed success. A later zero-filtering example returned the Codex result to Claude after per-call approval and a session-only timeout increase. |
| Plugin 1.2 offline tests | Simulated unavailable checks, permanent approval, sensitive text, per-member deduplication, different briefs, pending retrieval and expiration. Retrieval codes were tested locally. Client, network and model coverage is incomplete. |
| Desktop apps | A temporary project tracked nested files and preserved them across simulated writer changes. Earlier versions tested draft attachments in Claude and Antigravity. Native Codex attachments and automatic folder switching remain unconfirmed. |
| Research example | Standard-library checks cover missing values, zero, duplicate IDs, nonfinite numbers and checksums. Review the underlying research method independently. |

Run `/usr/bin/python3 -I -B tests/run.py` from the repository root for offline tests in temporary directories. The separate `./team.py --demo` command sends real requests and consumes quota.
