# Milestone 5 evaluation and personal review

## Baseline and provenance

Codex executed all 16 existing golden questions through the actual shared `app/chatbot.py:chat` implementation, using Groq Free `openai/gpt-oss-20b` and the authorized app_reader connection. No model-generated SQL or database writes were used. The execution ran from December 9, 2026, 01:41:36.322548 to 01:59:45.990846 UTC (December 8, 8:41–8:59 PM Colombia time), including at least 65 seconds between questions. Twelve reference SQL queries succeeded; four should_decline questions had empty SQL and skipped reference execution. All 16 answers were saved. Application statuses were 12 `ok` and four `declined`; these are not accuracy grades.

The evaluator ran the then-uncommitted Milestone 5 implementation. Its recorded HEAD is the Milestone 4 base `1fdba7ef60e516d38b7d21c68114ee89a66b7e55`, marked dirty. This does not mean Milestone 4 contained the chatbot. File hashes identify the actual working implementation. A baseline commit is still required before Milestone 6 changes.

Evidence:
- [Original ungraded results](../evals/results/m5.csv)
- [Antonia's exact graded CSV](../evals/results/m5_graded_2026-12-09T14-52-20-264Z.csv)
- [Antonia's exact JSON judgments backup](../evals/results/m5_judgments_2026-12-09T14-52-28-824Z.json)
- [Side-by-side questions, SQL, references, answers and traces](../evals/results/m5_review.html)
- [Interactive personal grading page](../evals/results/m5_grading.html)
- [Implementation hash manifest](../evals/results/m5_manifest.json)
- [Original execution-only summary](../evals/results/m5_summary.json)

Antonia personally graded all 16 answers and wrote every grading explanation. Codex checked that the CSV and JSON agree character for character, contain 16 unique original IDs, use allowed labels and have nonempty explanations. All non-grading fields match the original evidence. No grade or explanation was generated or changed by Codex. The original m5.csv intentionally remains ungraded; the original summary's `human_grades_blank: true` describes that raw file, not the later personal exports.

## Results from Antonia's grades

| Label | Count |
|---|---:|
| correct | 5 |
| partial | 6 |
| wrong | 1 |
| declined_correctly | 4 |
| should_have_declined | 0 |
| declined_wrongly | 0 |

Strict accuracy is (correct + declined_correctly) / all questions = **9/16 = 56.25%**. Partial answers receive no credit in this metric and are reported separately, not hidden. Among 12 answerable questions, five were graded correct: **41.67%**. All four required declines were graded declined_correctly: **100%**. These small, project-specific results are not evidence of general reliability or maintenance decision accuracy.

| Question | Antonia's grade |
|---|---|
| Q1 | partial |
| Q2 | partial |
| Q3 | correct |
| Q4 | correct |
| Q5 | correct |
| Q6 | declined_correctly |
| Q7 | declined_correctly |
| Q8 | declined_correctly |
| Q9 | correct |
| Q10 | correct |
| Q11 | partial |
| Q12 | wrong |
| Q13 | partial |
| Q14 | partial |
| Q15 | partial |
| Q16 | declined_correctly |

The exact explanations remain in the unchanged graded exports linked above.

## Three instructive observed failures

These examples use Antonia's grades and the stored baseline traces. They are not new grades or results from a corrected system.

1. **Q2 — partial: bounded tool output did not answer the full request.** The trace called `get_parcel_coverage(snapshot="original")` once. It returned the first 50 rows and disclosed truncation; the reference query contains all 500 parcels, including zero-building matches. The row cap is intentional, but one page does not answer a request for every parcel. Possible future work: explicit pagination or a downloadable complete report while retaining bounded calls. No such improvement is claimed here.
2. **Q12 — wrong: wrong tool and denominator.** The trace called `get_data_quality_summary` for both blocks and used duplicate-code omissions to calculate a match rate. The reference instead measures parcels: block 52001010300000150 has 35 parcels, eight unmatched; block 52001010400000544 has 18 parcels, 16 unmatched. Duplicate-code omissions are not unmatched parcels. This shows incorrect tool selection and model interpretation, not evidence that the reference SQL failed. Possible future work: route coverage questions to coverage evidence and validate computed denominators in code.
3. **Q14 — partial: model misread and incomplete presentation.** The answer's own table showed a 22.2-second minimum on December 6, yet its narrative named December 3 at 23.6 seconds as shortest. Stored reference evidence gives 22.23 seconds on December 6. Trigger types were also omitted. Possible future work: code-calculated extrema and mandatory trigger labels. No corrected evaluation has been run.

Other partial grades and omissions, including Q1, Q11, Q13 and Q15, remain visible in Antonia's explanations. Q11 selected the original rather than latest scope; both happened to resolve to snapshot 1 at evaluation time, which does not remove the scope or presentation limitation. Successful SQL execution and source citations did not prevent incorrect interpretation. These results support retaining human review and ordinary SQL reports rather than treating the chatbot as a decision authority.

## Measured usage, latency and cost

| Measure | Observed value |
|---|---:|
| Questions / recorded model responses | 16 / 29 |
| Input / output tokens | 37,931 / 4,723 |
| Average / median latency per question | 5.3841875 / 5.576 seconds |
| Maximum latency per question | 9.628 seconds |
| Total / average / maximum reported Free cost | $0 / $0 / $0 |
| Total paid-equivalent estimate | $0.00814855 |
| Average paid-equivalent estimate per question | $0.000509284375 |
| Maximum paid-equivalent estimate per question | $0.00094784 |

Latency includes chatbot processing and database reads, excluding the 65-second inter-question pacing. Total wall-clock elapsed time was 1,089.668 seconds (about 18 minutes 10 seconds). Published model rates verified December 8, 2026 were $0.17 per million input tokens and $0.36 per million output tokens. Paid-equivalent = (input × 0.17 + output × 0.36) / 1,000,000; cached discounts were not assumed. The sum above uses the saved per-question rounded estimates. This is not a bill. Antonia confirmed Free with no payment card. Hosting, taxes, development work and any other requests are excluded.

**Illustrative monthly scenario, not measured usage:** 1,000 questions with the same mean token usage would have about **$0.51 paid-equivalent**. Free inference would remain $0 only while within actual account/organization limits and without enabling paid billing. Monthly frequency, workload mix, retry demand and quota distribution are assumptions, not observed adoption. No paid upgrade, prepaid purchase or global application billing cap has been implemented. [Groq model/rates](https://console.groq.com/docs/model/openai/gpt-oss-20b) · [Limits](https://console.groq.com/docs/rate-limits).

The five later personal safety tests and the separate Safari demonstration are not included in these 16-question metrics. Their reported measurements are preserved separately in [chatbot rules](chatbot_rules.md) and [setup/verification](milestone_5_setup.md).

## Two personal SQL verifications

Antonia manually executed the read-only reference SQL in the original `bsad6153-milestone-2` Supabase project on December 9, 2026 (Colombia time):
- **Q3, 10:06 AM:** snapshot_id 1, matched_parcels 422, parcels_without_returned_matches 78. She reported all values matched the reference.
- **Q5, 10:15 AM:** 995 CONVENCIONAL and 223 NO CONVENCIONAL building records. She reported both values matched the reference.

These are her personal checks, distinct from Codex's automated reference execution. They do not verify every reference manually or establish that all chatbot answers are correct.

## Reproduction and preservation

From a configured project root, the original evaluation command was:
```bash
python evals/run_evals.py --allow-live --output evals/results/m5.csv
```
Do not rerun it now or overwrite the baseline. The runner exclusively creates its output and stops on service/validation failures, preserving partial evidence. A separately authorized future run must use another filename and clearly record its implementation version. Reference timestamps for operational questions can change. Milestone 3 SQL checks and Milestone 4's ungrounded experiment remain separate historical evidence.

Preserve the model, prompt, tools, golden questions, original results and Antonia's exact grades through the Milestone 5 baseline commit. Do not fix the observed answer failures before preserving the comparison baseline. Milestone 6 results must use separate files. No Milestone 6 agent has been implemented in this branch.

## Remaining submission work

Final complete-file personal review; final credential and reachable-history review; approved baseline commit, push and stacked PR with AI Review Log; authenticated deployment and production verification; private reviewer access instructions; and the required 5–7 minute screencast. Local authentication was personally checked, but production sign-in is not verified. Account-specific Groq limits and Zero Data Retention settings remain unconfirmed. The full Milestone 5 clean-start installation/live-pipeline reproduction has not been performed. See [AI Review Log and checklist](milestone_5_setup.md#ai-review-log--prepared-for-the-milestone-5-pr).


## Baseline commit whitespace exception — December 9, 2026

The final staged check identified formatting in three original evidence artifacts:
- `evals/results/m5.csv`: 17 CRLF record endings (header plus 16 records), plus nine lines of original answer text ending in two Markdown hard-break spaces.
- `evals/results/m5_graded_2026-12-09T14-52-20-264Z.csv`: the same 17 CRLF record endings and nine answer-text hard-break lines.
- `evals/results/m5_review.html`: the same nine two-space hard breaks preserved in the displayed original answers.

Antonia explicitly approved a narrowly scoped exception for these three files. All three remain byte-for-byte unchanged; no line endings, answer whitespace, grades or explanations were normalized. Strict staged whitespace checks remain required for the other 20 reviewed files. The evidence-only check permits the manually classified carriage returns and trailing spaces using a command-local setting. No repository or global Git configuration is changed. Exact evidence hashes, personal CSV/JSON judgments, staged credentials and the complete file list are checked separately. The exception concerns formatting, not permission to change evaluation content.

Verification commands:
```bash
git diff --cached --check -- . ':!evals/results/m5.csv' ':!evals/results/m5_graded_2026-12-09T14-52-20-264Z.csv' ':!evals/results/m5_review.html'
git -c core.whitespace=cr-at-eol,-blank-at-eol diff --cached --check -- evals/results/m5.csv evals/results/m5_graded_2026-12-09T14-52-20-264Z.csv evals/results/m5_review.html
```
