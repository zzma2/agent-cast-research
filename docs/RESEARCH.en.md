# Research examples

[简体中文](RESEARCH.md) · **English** · [Home](../README.en.md) · [User guide](GUIDE.en.md)

## Start with the task at hand

Pick any useful step. You can combine tasks and change assignments in the conversation.

> Read both papers and compare their metrics. Ask Codex to verify only the calculations. Wait for that check before drafting the results section. Meanwhile, ask Gemini for a different control design. Write the lab meeting announcement yourself.

If the numbers cannot be verified, flag the missing evidence and continue with the design and announcement. At handoff, record what is done, what is blocked and the next action for each item.

| Stage | One way to divide the work | What to retain |
|---|---|---|
| Close reading | Claude summarizes contributions and limits. Codex checks algorithms as needed. | Notes, page or figure references and gaps between claims and evidence |
| Search and organize | Have a search-capable assistant find originals. Ask for a second check as needed. | Queries, dates, sources, inclusion decisions, versions and an evidence table |
| Ideas and design | Claude integrates proposals, Gemini suggests alternatives and Codex tests feasibility. | Closest prior work, a falsifiable hypothesis, a low-cost test and stopping criteria |
| Development and experiments | Agree on budget and acceptance criteria, then let Codex implement. | Scripts, data versions, settings, seeds, job IDs, failures and successes |
| Verification and figures | Codex checks leakage and anomalies. Claude verifies and plots. | Reproducible tables, uncertainty, error analysis and plot scripts |
| Writing and revision | Gemini can draft, Claude reviews and Codex checks numbers if needed. | Evidence for each claim, citations, replies and unresolved questions |

### Optional example using public medical literature

Could a world model that predicts the next evidence gap improve an assistant’s evidence coverage under a fixed search budget? Start with published papers and synthetic queries. Keep patient records out of the shared folder.

1. Ask a search-capable assistant to find prior work on medical literature agents and world-model planning. Record queries, sources, dates and links. Mark unavailable full texts. If search is unavailable, request search strings only. Check the original pages.
2. Identify contradictions and untested failure cases. Request two falsifiable hypotheses, the closest papers and objections. Mark novelty as unverified until checked.
3. Separate LLM attribution and abstention, agent tool use and error recovery, and world-model transition prediction and multistep error. Compare no planning, rule-based planning and predictive planning at the same budget. Freeze the corpus, questions and scoring rules. Define what would refute the hypothesis.
4. Hand off to Codex for small synthetic tests of repeated queries, contradictory evidence, empty results and exhausted budgets. Check relevant train/test overlap by subject, time, source and paper. Confirm permission and resources before remote or large jobs.
5. Compare evidence coverage, incorrect citations, cost and failure traces under equal budgets. Verify examples and scores before plotting. Simulation alone cannot establish clinical performance.

Record verified findings, relative paths, uncertainties and next steps. An evidence table might include paper ID, version, task, split, baseline, metric, finding, limitation, source location and verification status. A run table might include run ID, data version, method, parameters, seed, budget, metric, duration, status and log path. Check both before repeating work.

## Sharing a research project

Choose the first lead when creating a project. Claude is the default. Codex and Gemini can start without registering with Cage. Add files in Finder. Keep restricted data in its approved environment.

| Optional folder | Contents | Checks |
|---|---|---|
| `raw/` | Permitted input copies | Record origin, version and checksum. Keep originals separately. |
| `analysis/` | Preprocessing and statistics | Commands, dependencies, seeds and exclusions |
| `results/` | Tables and figures | Trace outputs to inputs and mark unchecked results. |
| `paper/` | Drafts and references | Check sources, pages and DOIs. Mark missing citations. |
| `资料/` | Documents, spreadsheets or images | Check location tags, author metadata and hidden sheets. |

Folder names confer no write protection. Review generated code and reproduce results under controlled conditions. Agreement among assistants cannot substitute for original evidence.

## Revising a paper

In this example, a reviewer of a paper about a literature search assistant wants to isolate the effect of reranking. The release team needs to choose a version. Send these prompts one stage at a time. All figures in the example are fictional. Use your logs for real decisions.

### Plan the comparison

Paste both paragraphs into Claude Code inside Cage. No files are required. For your own project, include only the scoring logic and conditions you are authorized to share.

> The old search assistant retrieved 20 papers without reranking. It answered 82 of 100 questions correctly with no timeouts. The new version retrieves 40 papers and reranks them. On the same questions, it got 72 right, 8 wrong and timed out on 20. The script drops timeouts before calculating accuracy. Our release metric is the fraction of all questions answered correctly within 30 seconds.
>
> Use Agent Cast to ask Codex to check what happens when the scorer drops timeouts and propose a regression test for the denominator. Ask Gemini for two controls that separate candidate count from reranking. Check whether we can reuse the two existing runs. Give me the plan first. Don’t edit files or run the experiment.

**Check the plan.** Use one question ID as the unit of analysis. Decide in advance how to count late and missing responses. Use the same questions, corpus version, model, hardware and timing rules in all four conditions. If the original runs differ on any of these, flag the mismatch and revisit the budget.

### Run and check the experiment

To run the experiment, start with a project that contains the code and data. Ask Claude to record the approved plan in `PROGRESS.md`, save and stop editing. Use [Project Handoff](GUIDE.en.md#desktop-handoff-and-files) to let Codex open the same folder. Verify the folder, paste the handoff and add the following request.

> Start with the full question list. Join the evaluation logs by question ID and check for duplicates, missing records and timeouts. Add a regression test where 72 correct, 8 wrong and 20 timeouts out of 100 questions give 72% correct within the deadline. Once it passes, run only the two controls, 20 papers with reranking and 40 without it. Save per-question status, timing and configuration in results/runs.csv. Record the reproduction command and any anomalies.

**Check the results.** Every configuration should cover the same questions. Count each question once under a predefined rule. A missing log entry could indicate a logging failure. Investigate ambiguous cases before reporting results. Record remote job IDs to avoid duplicate submissions after a handoff.

### Design the figure

Once Codex saves and stops, return the project to Claude.

> Check results/runs.csv against the logs. On the horizontal axis, label the two positions “Without reranking” and “With reranking”. Plot the fraction of all questions answered correctly within 30 seconds on the vertical axis. Draw separate lines for 20 and 40 candidates. Show counts of correct answers, incorrect answers and timeouts for each configuration alongside the plot. Save the plotting script. Flag missing data.

**Check the figure.** Suppose the two extra runs yield 86 correct answers with 20 candidates and reranking, and 80 with 40 candidates and no reranking. Reranking then changes the score by 86 − 82 = +4 percentage points with 20 candidates and 72 − 80 = −8 points with 40 candidates. The direction reverses. Aggregate scores alone cannot show individual response times or locate the bottleneck.

### Draft and verify the response

Give Gemini a verified summary. Have Claude check the draft against the original records.

> Ask Gemini to draft a reviewer response explaining the excluded timeouts, the corrected metric and the results by candidate count. Verify each number and figure reference, then save the response in paper/response.md. Write a separate merge recommendation for the developers, including outstanding latency checks and the conditions for a fresh evaluation.

**Before submission**, limit the paper’s claims to the evidence from this test set. Set release criteria, including a separate evaluation set, a timeout threshold and a resource budget, before retesting.

## Offline rehearsal

From the repository root, compare the output with [expected.json](../examples/research/expected.json), including the input SHA-256.

```sh
/usr/bin/python3 -I -B examples/research/analyze.py
```

In the [input](../examples/research/scores.csv), B is blank and D is zero. The valid values are 0.80, 0.90 and 0. The mean is 1.70 ÷ 3 = **0.5667**. This checks missing and zero handling only. The script rejects duplicate IDs, no usable observations and nonfinite values. Plan the missing-data strategy separately for real research.

For a handoff rehearsal, put the example CSV in an empty project and have another assistant check the calculation.

## If quota runs out

Stop edits, end the desktop handoff or refresh an unclaimed project. Compare the last written note with the change list and add a missing goal if needed. Pick Codex or Gemini, copy the prompt, click Hand to… and send it in a fresh conversation in the correct folder.

If an analysis script changed and new results appeared, check completeness and sample size before rerunning. Timestamps alone say little about correctness. Chat-only instructions, unsaved changes and remote files do not transfer automatically.

## More prompts

| Task | Request |
|---|---|
| Literature check | For each claim, give the source, page or figure, design and limitations. List unavailable full texts separately. |
| Methods | Ask only Gemini to review eligibility, confounding, missingness and multiple comparisons. Identify one sensitivity analysis most likely to change the conclusion. |
| Code | Ask only Codex to check leakage, units, denominators and seeds. Show a minimal reproduction before editing data. |
| Writing | Revise the results against the reproduced table, checking values and confidence intervals. Keep associations distinct from causal claims. |

For remote work, reconnect to the same server and directory with [VS Code Remote-SSH](https://code.visualstudio.com/docs/remote/ssh). Record relative paths, job IDs and checked outputs. Check running jobs before resubmitting. Limit what desktop-control can see and keep Claude’s network activity inside Cage.
