# Agent trace reading and actual live evidence

Phase 1 used offline fake traces only. The separately authorized December 9 live run and human review below supersede the earlier pending state within their stated scope.

After separate approval, run at least three different inputs. The agent-task set provides two real block scopes and a conditional empty-scope stop case. Save actual run IDs, UTC times, version/commit, outcome, tool parameters, returned record IDs, model ranking, validation, proposal ID, usage/reservation and elapsed time. A stop case must be verified against actual source data, not assumed from its proposed block code.

Choose one actual persisted trace and annotate each step personally: what happened, whether it was sensible, whether a step was wasted, whether the result was misread, and which evidence supports that judgment. A successful run should have scope, freshness, coverage, quality/candidates, ranking, validation, pending save and completion. Failures must retain their actual status and safe category; missing terminal logging is not success.

Then implement one separately approved improvement based on that real trace and show an actual before/after run with commits. Do not relabel Phase 1 static refinements or the old M5 TLS fix as the required M6 live trace improvement.

| Evidence | Status |
|---|---|
| Three actual different-input runs | Pending |
| One actual step-by-step annotation | Pending |
| Improvement justified by the trace | Pending |
| Before/after traces and versions | Pending |
| Actual human acceptance and rejection | Acceptance verified for Proposal 1; rejection pending |

Antonia’s actual acceptance is recorded below. No rejection or Tate user-test observations are claimed.

## First controlled live run — December 9, 2026

Codex executed exactly one authorized run for block `52001010300000150` using the uncommitted Milestone 6 implementation based on frozen Milestone 5 commit `0a91d65809ccae44334dd112b468c8e03e642566`. This execution must not be attributed to code committed at that parent. Run **1** succeeded; Proposal **1** was initially saved **pending**, with null review fields. Database start: **19:53:05.872074 UTC**; finish: **19:53:36.901816 UTC**. End-to-end application duration: **36.614 seconds**; the database timestamps cover a narrower interval.

| Step | Action | Elapsed seconds at recorded event |
|---|---|---:|
| 1 | Authenticated scope: original Pasto block | 0.000 |
| 2 | Latest successful sync check | 5.192 |
| 3 | Parcel–building coverage | 10.268 |
| 4 | Quality summary and bounded candidate selection | 19.024 |
| 5 | One Groq ranking response | 23.040 |
| 6 | Database-backed evidence validation | 28.661 |
| 7 | Save pending proposal | 31.082 |
| 8 | Complete; human decision required | 31.082 |

Steps 7–8 were prepared before the atomic save transaction; their event times are not separate commit timestamps. The saved run and proposal were independently read back and checked.

Evidence: snapshot **1**, source release **August 31, 2026**. The block contained **35 parcels, 68 building records, 27 matched parcels and 8 unmatched parcels**. The freshness tool returned the successful scheduled check at **11:45:35.929469 UTC on December 9**; this operational check does not make the historical source current. Quality returned two summary rows; all **68** building records would lose **41** records under code-only deduplication, while the **35** parcels had no such omissions. Missing area/perimeter values were **0** in both layers for this block. These measurements belong to this run, not a new comprehensive quality audit.

| Selected record | Source OBJECTID | Code | Supported flag |
|---|---:|---|---|
| parcel:108 | 3282255 | 520010103000001500144000000000 | No returned building match |
| parcel:360 | 3282507 | 520010103000001500801800000000 | No returned building match |
| parcel:387 | 3282534 | 520010103000001500137000000000 | No returned building match |
| building:419 | 5376114 | 520010103000001500801800000091 | Code shared by 3 distinct building records in the block |
| building:399 | 5376125 | 520010103000001500150000000000 | Code shared by 4 distinct building records in the block |

The model ranked exactly these five existing candidates. Code re-queried the database to validate IDs, source IDs, codes, scope and reasons before saving. Tool citations recorded freshness (1 row), coverage (35 rows), quality (2 rows) and candidates (5 rows), including their parameters. Unmatched does not establish vacancy; repeated codes do not establish errors and do not justify automatic deletion. The final proposal recommends human checking while preserving source records.

Exactly **1** `openai/gpt-oss-20b` request, **722 input tokens**, **474 output tokens**, **$0 actual Free-plan cost**, **$0.00029338 paid-equivalent estimate**; pre-request reservation **$0.00099796**. All observed limits passed: eight steps, five items, 700 output-token cap, 60-second cooperative deadline and $0.01 paid-equivalent ceiling. No retry occurred. This is one successful run, not the required six-run evaluation or a trace-based improvement experiment.

Original sanitized evidence is preserved locally at `/private/tmp/m6-first-controlled-run-evidence.json`, including the complete trace, model output, persisted initial pending proposal and successful run. This temporary evidence file is not a tracked deliverable and should be retained/exported before temporary-directory cleanup.

## Actual human acceptance and independent read-back

Antonia reported personally signing in through Safari, inspecting Proposal 1 and its evidence, and explicitly accepting it. Codex then used the read-only app_reader path to verify persistence at **21:38:00.952425 UTC on December 9, 2026**. The database contains **status accepted**, **reviewed_at 21:33:00.307858 UTC (4:33:00.307858 PM Colombia time)**, and this exact human note:

> After reviewing the five records, I think more information is needed before making any changes. Three parcels do not have matching building records, and two building codes are repeated. I would keep the original records and verify the information before making a final decision.

Acceptance records Antonia’s decision about the review proposal; it does not authorize or perform source-record changes. Codex did not accept, reject or rewrite the note. Proposal content, evidence, creation time and original successful run remained identical to the first-run evidence. Full source fingerprints, including IDs, geometry and audit timestamps, matched the pre-test baseline: **1 snapshot, 500 parcels and 1,218 buildings**. The original pending-state evidence remains intact rather than being overwritten with the later accepted state.

The separate sanitized read-back is preserved locally at `/private/tmp/m6-human-review-verification.json`. Shared-password authentication does not independently prove named-user identity in the database; attribution to Antonia also relies on her explicit report. Rejection, mobile behavior, production authentication/failure handling, additional traces, full evaluations and red-team exercises remain unverified. Tate’s test has not yet occurred; no peer observations are invented.
