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

In the [example on the home page](../README.en.md#example-paper-revision), a reviewer asks whether gains are stable across seeds and worth the extra training time. Replace the paths below with your own.

### Plan the comparison

Have Claude review existing runs in Cage. Gemini needs only the question, constraints and budget for an independent proposal.

> List the seeds already run for each method and flag comparable pairs. We can afford ten additional runs, counting one method on one seed as one run. Compare your plan with an independent alternative. Prioritize missing pairs, specify controls and define success. Put the proposed plan in PROGRESS.md and wait for approval before training.

**Check** the seed list, metric direction, timing boundaries and treatment of failures. Skip new runs if the existing evidence already answers the question.

### Run and check the experiment

Approve the plan and stop Claude’s edits. Use [Project Handoff](GUIDE.en.md#desktop-handoff-and-files) to let Codex work in the verified folder. A normal consultation cannot run the project’s scripts.

> Follow the approved plan in PROGRESS.md. Check the training scripts, split, hardware and timing. Look for duplicate runs, missing pairs and failures before submitting anything. Run only approved jobs and stop on a budget or environment mismatch. Record method, seed, metric, time, status and log path in results/runs.csv. Include reproduction commands and remaining problems.

**Check** that each comparison maps to two runs. Separate unpaired runs, failures and mismatched timing conditions. Record remote job IDs and status.

### Design the figure

Once Codex saves and stops, return the project to Claude.

> Verify results/runs.csv against the logs. On the left, plot the new method minus baseline by seed with a zero line and label the better direction. On the right, compare training time for the same seeds in the same order, with units. Save the script and figure. Report the pair count and exclusions in the caption. If removing any one seed reverses the conclusion, report that and keep the full results.

**Check** a plotted point by finding its two source rows and recalculating it. Compare units, legend, sign and prose.

### Draft and verify the response

Use the original Claude conversation. Approve only the necessary summary for Gemini.

> Ask Gemini for an independent point-by-point reply based on the reviewer’s concerns, experimental conditions and verified numbers. For each point, state what we did, what the evidence supports and what remains uncertain. Mark unsupported claims. Check every number, unit and figure reference against the table and captions, then save paper/response.md.

**Before submission**, check both stability and training cost. The researcher decides whether a performance gain justifies the extra time.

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
