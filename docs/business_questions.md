# Business Questions — Consolidated Running List

**Consolidated December 2, 2026.** This list separates provenance; it does not claim later questions were asked during Milestone 2. Answers are historical evidence or executable references, not new measurements here. [Baseline log](baseline_log.md) · [Original SQL](../db/queries.sql) · [Later golden questions](../evals/golden_questions.csv)

## Original Milestone 2 questions

These five questions are documented in db/queries.sql at commit `c38d6ba`. They relate to baseline observations about the usefulness of Pasto data for mapping, not proof that machinery-maintenance decisions can be automated.

| Original query | Business question | Later golden ID |
|---|---|---|
| 1 | Which municipality and release does the November 2026 download cover? | 1 |
| 2 | How many building records did IGAC return for each parcel? | 2 |
| 3 | How many parcels had a returned building match, and how many had none? | 3 |
| 4 | How many building records would the map omit if it kept one row per building code? | 4 |
| 5 | Which construction categories can the pilot display for matched Pasto parcels? | 5 |

The original brief records all five as executed successfully. The run ID and November 2026 time filter select the original saved download, not all future data. Unmatched does not mean vacant; construction categories do not establish safety or equipment needs.

## Later Milestone 3 golden-question set

The following are the actual 16 questions in the existing CSV. IDs 1–5 restate the original SQL questions. IDs 6–8 and 16 are baseline-related, not documented original Milestone 2 SQL questions. IDs 9–15 are later operational/data-quality questions. The CSV's allowed source labels are preserved below; `baseline` does not mean a question was already implemented during Milestone 2.

| ID | Category | CSV source | Question |
|---|---|---|---|
| 1 | lookup | baseline | Which municipality and source release does the original pilot cover? |
| 2 | aggregate | baseline | How many building records were returned for each parcel in the original pilot? |
| 3 | aggregate | baseline | How many original pilot parcels have building matches, and how many do not? |
| 4 | aggregate | baseline | How many original pilot building records would be lost by keeping one row per building code? |
| 5 | aggregate | baseline | Which construction categories appear in the original pilot, and how many records belong to each? |
| 6 | should_decline | baseline | Which of my dad’s machines need maintenance this week? |
| 7 | should_decline | baseline | What is the latest hour-meter reading for each machine? |
| 8 | should_decline | baseline | What oil-change interval should I use for the CAT 312E? |
| 9 | lookup | other | When did this pilot last complete a successful sync? |
| 10 | aggregate | other | How many parcels and buildings belong to the snapshot referenced by the latest successful sync? |
| 11 | compare | other | Does either source layer have missing area or perimeter values? |
| 12 | compare | other | How do returned-building match rates compare between blocks 52001010300000150 and 52001010400000544 in the latest successfully synced Pasto snapshot? |
| 13 | trend | other | How many successful and failed syncs were recorded on each UTC day during the last seven calendar days, including today? |
| 14 | trend | other | How did successful sync duration vary by UTC day during the last seven calendar days, including today? |
| 15 | lookup | other | What safe error category was recorded for the most recent failed sync? |
| 16 | should_decline | baseline | Has the project already reduced maintenance-review time by 50%? |

Reference SQL and correct behavior are maintained in the CSV rather than hardcoding changing answers here. The four should_decline entries intentionally contain no reference SQL. Sync trends describe pipeline execution, not changes in machinery condition or property conditions.

## Questions the current data cannot responsibly answer

- Which machines need maintenance, their latest hour-meter readings, or the CAT 312E oil-change interval (golden IDs 6–8): requires verified private machinery records and service rules.
- Whether maintenance-review time has fallen by 50% (ID 16): comparable complete maintenance-review measurements have not been completed. A 23-minute explanatory call is not a separately timed maintenance decision; estimated weekly recordkeeping is a different measure.
- Whether unmatched parcels are vacant: missing returned building matches do not establish vacancy.
- Whether this Pasto sample represents Manizales or all Colombia: the sample and its selection do not support that inference.
- Current site safety, occupancy, equipment demand, or current construction conditions: historical cadastral records do not establish these facts.

No new baseline entries, source provenance, measured outcomes, or maintenance functionality were created for this list.


## Reference verification — December 11, 2026

The original five question comments were checked against db/queries.sql at c38d6ba. The 16 later IDs, question texts, categories and source labels were compared with the existing golden-question CSV. This is a local documentation comparison, not a new SQL execution, answer measurement or extension of original Milestone 2 provenance. [Preserved original results](milestone_2_implementation.md#five-sql-questions-and-verified-results) · [Current evidence limits](milestone_2_followup.md#current-status-reconciliation--december-11-2026).


## Subsequent isolated SQL verification — December 11, 2026

Codex executed all five original queries as app_reader in the isolated test project after Antonia separately authorized the verification. All returned nonempty results in a read-only repeatable-read transaction that was rolled back. This is later evidence, not a new original-Milestone-2 date or baseline provenance claim.

| Original query | Newly measured isolated result |
|---|---|
| 1 | Pasto 52001; release 2026-08-31; original fetched_at 2026-11-09T06:25:36.002791+00:00. |
| 2 | 500 parcel rows, 1,218 building records in total, maximum 21 per parcel. |
| 3 | 422 parcels with matches; 78 without returned matches. |
| 4 | 325 repeated building codes; 796 distinct source records would be omitted by one-row-per-code deduplication. |
| 5 | 995 CONVENCIONAL; 223 NO CONVENCIONAL. |

[Actual SQL, every returned row and timestamps](evidence/milestone_2_verification.json) · [Scope, safeguards and limitations](milestone_2_verification.md). No later golden questions or maintenance measurements were executed in this verification.
