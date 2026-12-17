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

**Check what each assistant can see.** Open PDFs, CSVs and run logs in a client with permission to read them. Search in a client that can access the relevant databases. A text consultation sends a brief. Project copies filter files and exclude PDFs and CSVs. To have both assistants check numbers, ask Claude to save an approved summary table, units and denominators in `results.md`. Checking that summary cannot establish that the raw observations reproduce the results.

## Revising a paper

A reviewer asks “Does your accuracy calculation include unanswered questions?” If the definition just needs a sentence, the current assistant can handle it. If the method, script and table may disagree, try two steps.

**Review first.** In Claude Code inside Cage, open the project with the evaluation script, methods and results table. Substitute your filenames below.

> Give each assistant a [read-only copy](GUIDE.en.md#independent-project-copies). Have Codex trace the numerator, denominator and treatment of unanswered items through `metrics.py` and `results.md`. Ask Gemini to look for ambiguity in `methods.md` and the table headings. Show me where the evidence conflicts. Leave files untouched.

**Decide what to change.** If you decide to report both coverage and accuracy on answered questions, continue in the same chat.

> Give both assistants independent copies. Have Codex implement both metrics and test the case where every question is skipped. Have Gemini update the methods and table headings. Check the code, text and tests and show me the proposed merge first. If raw data is unavailable, keep the original values and flag them for recomputation.

After applying changes, invite the original reviewer to [recheck the changes](GUIDE.en.md#follow-ups-and-reviews) if needed. Before submission, ask Claude to match each reviewer response to a saved revision and verification result. List unfinished experiments separately.

## Switching assistants or running out of quota

When possible, click **Copy wrap-up** and send the prompt to update `PROGRESS.md`. Leave a line per open task with **the verified finding, relative evidence path, open question and next step**. Include the job ID for remote runs.

If quota runs out first, save your files, stop edits, end the desktop handoff or exit the managed terminal, and refresh the panel. Select the next assistant, copy the handoff prompt, open the same folder and send it. You can add this request.

> Read the progress note and recent changes. Identify what is complete and what still needs checking. Inspect existing outputs and active jobs before submitting any more experiments.

The panel identifies changed files. Check the logs and outputs to establish whether a run succeeded. For [VS Code Remote-SSH](https://code.visualstudio.com/docs/remote/ssh), reconnect to the same server and working directory. The local handoff does not transfer remote files or job status.
