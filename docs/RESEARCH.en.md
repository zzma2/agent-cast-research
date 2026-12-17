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

Continue with the [practice project from the README](../README.en.md#your-first-edit-in-a-copy). A reviewer asks “Does the new method still help with the original preprocessing pipeline?” If the table already answers the question, the current assistant can cite it directly. Bring in the other two models when the scripts, results and text all need checking.

**Check the evidence first.** Open the project in Claude Code inside Cage. Substitute your own filenames below.

> Give GPT and Gemini separate [read-only copies](GUIDE.en.md#independent-project-copies). Have GPT check `compare.py` against `results.md` and identify the two comparisons where only the method changes. Ask Gemini to read `methods.md` as a reviewer and flag places where the text confuses the method with preprocessing. Tell me which questions we can answer and what evidence is missing.

**Revise the paper.** If a comparison is missing, decide whether to run it. Once you have the four scores, continue in the same chat.

> Give each model its own copy. Ask GPT to add a test that flags any missing score. Have Gemini revise the results paragraph and reviewer response, stating what stayed fixed for each comparison. Check the numbers in the script, figure caption and response, then show me the proposed merge.

Here’s a possible reply using the fictional scores in the README.

> With the original preprocessing pipeline, the new method scored 71 and the original method scored 70. With the new pipeline, the scores were 76 and 75, respectively. We have added all four combinations to the results table and now compare methods within each preprocessing pipeline.

Use the last sentence only once the edits are in place. After applying changes, you can ask the original reviewer to [recheck the changes](GUIDE.en.md#follow-ups-and-reviews).

## Switching assistants or running out of quota

When possible, click **Copy wrap-up** and send the prompt to update `PROGRESS.md`. Leave a line per open task with **the verified finding, relative evidence path, open question and next step**. Include the job ID for remote runs.

If quota runs out first, save your files, stop edits, end the desktop handoff or exit the managed terminal, and refresh the panel. Select the next assistant, copy the handoff prompt, open the same folder and send it. You can add this request.

> Read the progress note and recent changes. Identify what is complete and what still needs checking. Inspect existing outputs and active jobs before submitting any more experiments.

The panel identifies changed files. Check the logs and outputs to establish whether a run succeeded. For [VS Code Remote-SSH](https://code.visualstudio.com/docs/remote/ssh), reconnect to the same server and working directory. The local handoff does not transfer remote files or job status.
