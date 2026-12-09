# Milestone 6: bounded Pasto data-review workflow

**Task:** Review one selected block in the original historical Pasto sample and propose up to five evidence-backed records for human inspection.

**Trigger and output:** A signed-in person clicks Run agent, sees progress and the saved trace, then reviews a pending proposal and explicitly accepts or rejects it with a note. Acceptance changes only proposal metadata, never source records. Unmatched parcels do not prove vacancy; repeated codes do not prove erroneous records. No machinery-maintenance decisions are supported.

**Why a fixed workflow:** The task has known checks and a small scope. A fixed sequence with one LLM ranking call is simpler to audit than an open-ended loop, and is explicitly permitted by the assignment. The model prioritizes existing candidates; code constructs factual statements. It cannot supply SQL, approvals, new IDs or arbitrary proposal fields.

**Eight-step sequence:** (1) authenticated scope and run log; (2) freshness; (3) coverage; (4) quality and bounded candidates; (5) one Groq ranking response; (6) database-backed evidence validation; (7) pending proposal insertion; (8) terminal run log. Every completed step is recorded. Final proposal and success log commit in one transaction. Failures stop without source changes; unavailable terminal logging is reported rather than silently treated as success.

**Limits:** Eight steps, one Groq Free `openai/gpt-oss-20b` request with SDK retries disabled, 700 output tokens, 16,000 serialized context bytes, five items and a 60-second cooperative deadline. Before the request, reserve paid-equivalent input bytes plus 2,048 overhead tokens and maximum output at the documented rates; reject a reservation above $0.01 and reject reported usage above the reservation. This is a conservative application estimate, not a provider billing reservation. Free cost assumes the confirmed Free account. DB/request timeouts bound operations; logging cleanup may finish beyond the cooperative deadline.

**Evidence:** Reuse the M5 read tools. Candidate SQL returns at most three unmatched parcels and two representative building records with repeated codes. Before saving, re-query canonical candidates and require exact ID, source OBJECTID, code, reason, snapshot and block agreement. A made-up, changed, duplicated or out-of-scope ID is rejected and logged. Proposal evidence includes code-built tool citations. Review is limited to this shortlist, not every record in the block.

| Role | Allowed writes |
|---|---|
| agent_writer | Own run logs; insert proposal run_id/content/evidence only. Status defaults pending. |
| app_reader | Human path updates proposal status/reviewed_at/reviewer_note only. Source access and model tool transactions remain read-only. |

The writer cannot accept proposals. Human review uses APP_DATABASE_URL, never the writer secret, and requires authentication, confirmation, a note and a pending-status comparison. Shared-password sign-in does not establish independent named-user identity.

**Actual permission proof — December 9, 2026:** the approved diagnostic used verified identities and client TLS, writable transactions (not read-only-error substitutes), savepoints and unconditional rollback. All four checks returned SQLSTATE **42501**: writer source DELETE; writer proposal-status UPDATE; writer accepted-status INSERT; reader proposal-content UPDATE. Exact column grants and restricted role attributes passed. Before/after fingerprints of all source, proposal and agent-run records matched; both outer transactions rolled back. The denial SQL is in `scripts/check_agent_permissions.py`; no source or proposal changes were made by those tests.

Migration 006 and private credential setup were separately approved and completed. One subsequent controlled run saved a pending proposal; Antonia then accepted Proposal 1 through local authenticated Safari, with read-only persistence and unchanged-source verification by Codex. See [actual trace and human decision](agent_traces.md), [setup and deployment gates](agent_setup.md) and [evaluation still pending](eval_report.md). Full evaluations, further traces and red-team tests are deferred until after the peer test, not waived. The implementation is local/uncommitted and is not yet deployed.
