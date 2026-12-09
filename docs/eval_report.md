# Milestone 6 whole-system evaluation — scaffolding only

## Frozen comparison baseline

Milestone 5 is frozen at commit `0a91d65809ccae44334dd112b468c8e03e642566`. Original results, exact personal graded CSV/JSON and the source manifest remain unchanged. [M5 analysis](eval_m5.md). Antonia supplied every M5 grade and explanation; Codex computed metrics without regrading.

| Measure | Milestone 5 actual | Milestone 6 |
|---|---|---|
| Strict golden accuracy (partials receive no credit) | 9/16 = 56.25% | Pending personal grading |
| Required-decline correctness | 4/4 = 100% | Pending |
| Agent task success | Not applicable: no agent | Pending |
| Agent consistency across two repeats | Not applicable | Pending |
| Mean reported cost per question | $0 on confirmed Free | Pending |
| Mean paid-equivalent cost per question | $0.000509284375 | Pending |
| Mean cost/paid-equivalent per agent run | Not applicable | Pending |
| Median/maximum question latency | 5.576 / 9.628 seconds | Pending |
| Median/maximum agent latency | Not applicable | Pending |

No new accuracy, agent success, consistency, paid usage or improvement is claimed from offline tests.

## Agent task execution — not performed

`evals/agent_tasks.csv` defines three checkable tasks, including a conditional empty-block stop. After approved migration/configuration and controlled testing:
```bash
python evals/run_agent_evals.py --allow-live --output evals/results/m6.csv
```
The runner invokes the real agent twice per task (six runs), paces by 65 seconds, records actual results/full traces and leaves human_success/human_reason blank. It creates output exclusively and preserves partial results if an operational/validation failure stops the run. Do not overwrite evidence or create fake success rows. Compare outcome and evidence validity across repeats; different ranking order alone is not automatically failure if both satisfy the criteria. Antonia must make the human judgments.

## Golden questions — not rerun

Reuse the same shared M5 evaluator after approval, with a different output:
```bash
python evals/run_evals.py --allow-live --output evals/results/m6_golden.csv
```
Antonia grades all answers personally. Preserve the original question set and compare equivalent scopes; operational answers can legitimately change with new sync history. Verify the raw evidence and version hashes rather than copying old answer counts. Do not overwrite m5.csv or either personal grading export.

Classify actual failures using: missing data, stale data, wrong tool, bad parameters, tool/SQL bug, model misreading a correct result, should have declined, or answered beyond the data. Report numerators/denominators and partial-credit policy. Fix the most common observed cause, obtain approval for affected reruns, and retain before/after evidence tied to commits. Do not claim that new M6 evaluations prove an improvement before they occur. Any regression must remain visible.

The six agent runs may also supply the different-input trace-reading evidence, but a trace-based change needs a genuine subsequent before/after comparison. No live M6 results files exist yet.
