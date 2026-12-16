# Research guide

[简体中文](RESEARCH.md) · **English** · [Installation and first consultation](../README.en.md#install-on-macos) · [Project handoff](../README.en.md#hand-off-a-project)

## Start with the task at hand

Put the papers, drafts or experiment records you need in the project folder and open that project. Pick or combine the requests below in your current client. To collaborate, ask Claude Code inside Cage to involve others. Assign roles yourself or let Claude divide the work.

| Task | Try asking |
|---|---|
| Decide whether to read a paper closely | I want to know if this method fits my problem. Pick the figure or table I should read first, explain how it supports the main claim and identify the assumptions I would need to meet. |
| Find and organize papers | Start with the papers I marked. Find work that supports or challenges the same claim. Record search queries, sources and verifiable links. Flag abstracts you couldn’t check against the full text. Group by research question and merge versions of the same work. |
| Find a research question | Where do these papers seem to disagree? Check the terminology, data and evaluation methods first. If a disagreement remains, propose a feasible experiment that would distinguish the two explanations. |
| Choose the next experiment | What explanations have our results already ruled out? Recommend the most informative control within my time and compute budget. Which outcome should change my mind? |
| Reproduce a result | Reconstruct the command from the saved configuration and logs. Find the first divergence and reproduce it with a minimal input. Preserve the original outputs and tell me what’s missing before we decide to rerun. |
| Prepare a figure or talk | What comparison should the reader see? State it in one sentence, choose a chart and label the units and uncertainty. Trace each series to its results file and leave instructions for regenerating the figure. |
| Revise a paper | Find the weakest claim in the Results section. Point to the relevant figure and source record, suggest wording the evidence supports and tell me what would justify the original wording. |

Run literature searches in a client with access to the web or the relevant databases. When full text is unavailable, keep the search query and flag the source for follow-up. A routine Agent Cast consultation sends a brief. When Claude is the current writer, you can ask it to read the full paper, consult the other assistants and save the checked revisions to the draft in the same conversation.

## Revising a paper

A reviewer may question the design, implementation and wording in the same comment. Give Claude the comment and relevant passages, then set the scope.

> Match each comment to a claim in the paper. Where existing evidence answers the concern, cite the passage and suggest a revision. Where evidence is missing, explain the gap and wait for my approval before running experiments.

Add a request in the same conversation when you need it.

- **Study design**　Ask Gemini to review a brief description of the question and existing controls. Which alternative explanation remains? Recommend one change that would best distinguish the explanations.
- **Implementation**　Ask Codex to compare the method description with relevant pseudocode. Identify discrepancies that could affect the conclusion and suggest a test to expose them. For edits, ask Codex to find the relevant code, revise a function and run regression tests in an [independent copy](GUIDE.en.md#independent-project-copies) while Gemini revises the methods section in another copy. Claude can compare the code with the text and rerun key tests inside Cage before applying changes. Flag checks blocked by missing dependencies or data. Use Project Handoff when Codex needs to take over the repository and run experiments directly.
- **Submission**　Ask Claude to check the saved results against the text and captions and map each response to the change in the manuscript. If Gemini polishes the prose, preserve every qualification. Keep unfinished experiments on the to-do list.

The current assistant can handle wording changes alone. Share just the excerpt needed for a second opinion and reuse findings you already have.

## Switching assistants or running out of quota

When possible, click **Copy wrap-up** and send the prompt to update `PROGRESS.md`. Leave a line per open task with **the verified finding, relative evidence path, open question and next step**. Include the job ID for remote runs.

If quota runs out first, save your files, stop edits, end the desktop handoff or exit the managed terminal, and refresh the panel. Select the next assistant, copy the handoff prompt, open the same folder and send it. You can add this request.

> Read the progress note and recent changes. Identify what is complete and what still needs checking. Inspect existing outputs and active jobs before submitting any more experiments.

The panel identifies changed files. Check the logs and outputs to establish whether a run succeeded. For [VS Code Remote-SSH](https://code.visualstudio.com/docs/remote/ssh), reconnect to the same server and working directory. The local handoff does not transfer remote files or job status.
