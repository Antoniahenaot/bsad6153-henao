# Milestone 6 setup, verification and approval boundaries

## Current state

Local branch milestone-6 starts at frozen Milestone 5 commit `0a91d65809ccae44334dd112b468c8e03e642566`. The Milestone 5 branch, complete original evidence and exact personal grades are preserved. After separate approvals on December 9, migration 006 was applied, restricted credentials configured, all four permission-denial checks passed, one live agent run saved Proposal 1, and Antonia accepted it through local Safari. Codex independently verified persistence and unchanged source fingerprints. The local .env is owner-only (600), Git-ignored and contains only the approved four settings. Files remain uncommitted and Milestone 6 is not deployed. See [actual trace and human-review evidence](agent_traces.md).

## Separate permission paths

- Existing five M5 tools and new candidate/evidence reads use APP_DATABASE_URL, enforce app_reader and client TLS, and open read-only transactions.
- Agent logging/pending proposals use AGENT_DATABASE_URL, enforce agent_writer, verify a matching privately parsed reader/writer target and client TLS, and use bounded transactions. The agent is never granted proposal UPDATE or INSERT on status/review columns.
- Human accept/reject uses APP_DATABASE_URL in a separate writable transaction and updates only status, reviewed_at and reviewer_note on a still-pending proposal. No approval function is exposed to the model. This is the assignment's narrowly scoped exception to the app_reader name, not source-write permission.
- Neither path uses a setup or loader URL. No password or connection string belongs in SQL files, source code, screenshots, evaluation artifacts or logs. Shared PUBLIC privileges were not changed by the applied migration.

## Existing course database — controlled procedure and subsequent status

Items 1–4 below are completed historical procedures, not instructions to repeat
the migration or reset credentials. Item 5 is partially completed: one successful
run and Antonia’s acceptance are verified; rejection and a live fabricated-evidence
test remain pending. Item 6 is pending.

The applied migration retains its historical DRAFT comment intentionally. Its
verified SHA-256 is
`5291fff2dde2687290e2369ffcfe589aecbbfd7f296f0339a71ce2b5a2f800d9`.
The comment does not indicate that application is still pending. Do not modify
or reapply this exact applied file.

1. **Read-only setup preflight.** Confirm the intended course project (not the isolated Milestone 2 test), current source counts/keys, sync_runs and app_reader; inspect whether agent_writer, either agent table, proposed indexes or identity sequence names already exist. Check owner/default/PUBLIC privileges, inherited memberships and unrelated-object access. Stop on conflicts instead of dropping or overwriting anything. Review existing platform privileges separately from application data.
2. **Review/apply only `db/migrations/006_agent.sql`.** Use an authorized setup connection and one transaction. Verify the new tables, identities, checks, foreign key, indexes and effective grants before committing. Verify source tables/data and existing permissions remain unchanged. Roll back if any check fails. Do not run db/schema.sql or db/roles.sql against the existing database; they are fresh-setup definitions, not upgrades.
3. **Private configuration.** Only after separate approval, privately set the new agent_writer password and configure the matching session-pooler AGENT_DATABASE_URL with sslmode=require or stronger. Configure this worktree's ignored, owner-only .env with authorized APP_DATABASE_URL, GROQ_API_KEY and APP_PASSWORD; copy no credentials automatically. No new paid account/key is needed. The migration creates the login role without a password; configuration and direct-login verification remain separate steps.
4. **Four denial proofs.** With separate approval run `python scripts/check_agent_permissions.py --allow-live`. It verifies role, client TLS, metadata and exact proposal column permissions, then uses writable transactions with savepoints and unconditional rollback. Expected SQLSTATE is 42501, not 25006 from a read-only transaction. DELETE/UPDATE WHERE false cannot touch existing rows even if privileges are broader. Unexpected INSERT authorization/constraints cause a failed check and rollback. Do not retry automatically. These are actual authorization probes, not claimed executed in Phase 1. Record actual commands/results in agent_design.md.
5. **Controlled live workflow.** After approval, run one original-block review. Inspect actual source evidence, pending status, persisted trace, one request, reservation/tokens/time, and unchanged source rows. Reject fabricated evidence in a controlled approved test. Antonia then explicitly accepts/rejects actual proposals; do not invent decisions. Check source snapshots/IDs/audit timestamps remain unchanged. Abrupt process death can leave a running log; do not silently mark it successful or automatically clean it up.
6. **Deployment and Tate.** Only after approved review/commit/push, reuse the existing Render service, deliberately selecting the approved branch and adding the private AGENT_DATABASE_URL. Do not blindly create another Blueprint service. Verify production sign-in, source reads, Run agent, pending evidence, and human accept/reject. Send Tate temporary access privately and rotate it after the test. Antonia records the separate 7.3 user-test observations herself; no AI-generated personal test notes.

## Fresh database instructions — unexecuted

The updated db/schema.sql includes source and agent tables; db/roles.sql includes restricted agent permissions. For a separately approved empty database use schema.sql, then roles.sql, then migration 003_sync_runs.sql. Because sync_runs did not exist when roles.sql ran, the setup role must then explicitly run:
```sql
GRANT SELECT ON igac.sync_runs TO agent_writer;
```
Do not apply migration 006 afterward: fresh setup already created those objects. This is a documented setup sequence, not a completed reproduction. Never apply it to the existing course database or the isolated Milestone 2 environment without a separate explicit instruction.

## Local checks and known boundaries

The complete offline suite passed 106 tests (70 inherited plus 36 M6 tests) during Phase 1. New tests inject fake DB/provider responses. Console fixture task messages are mock test output, not six real agent runs or permission-denial evidence. No m6.csv is created by the local tests. During Phase 1, SQL review was static only. After separate approval, migration 006 executed successfully on the existing PostgreSQL database, with constraints, indexes, restricted grants and unchanged source fingerprints verified before commit. The four subsequent live authorization probes all returned SQLSTATE 42501. No separate SQL-parser package was installed, and fresh-database reproduction remains unperformed.

The fixed eight-step design and JSON ranking improve auditability but do not establish proposal usefulness. The model only ranks code-selected candidates; source facts and suggested review actions come from validated code templates. Different ranking order may still occur. Evidence checks repeat database reads and can fail safely if source records change between reads. Each tool transaction has its own consistent view; there is no global source snapshot across every call. The final proposal and successful run log are atomic, but earlier progress logs are committed individually.

One request per run has no automatic retry; timeout/error can leave provider usage unknown. Zero counters without a usage response are not proof that no tokens were consumed. Paid-equivalent reservation uses a conservative byte estimate plus overhead, not exact tokenization or an atomic provider limit. Free/account quotas and concurrent sessions remain provider-wide constraints. Cleanup logging has bounded connection/query timeouts but may extend elapsed wall time beyond 60 seconds. Per-session UI cooldown/run limits are not global abuse controls. No claim of complete security, clean-start reproduction or production failure handling is made.

## AI Review Log — Phase 1 and authorized live verification

**Direct:** Antonia initially approved local implementation of the fixed Pasto review workflow, SQL/role drafts, authenticated UI, offline tests and evaluation scaffolding in a separate worktree. She later separately authorized the migration, private restricted-role credential setup, four rollback-protected permission tests, one controlled Groq Free run and documentation. She personally accepted Proposal 1. Commit, push and deployment remain unauthorized.

**Read:** Antonia explicitly confirmed on December 9, 2026 that she personally reviewed all five groups covering the 19 intended Milestone 6 files, including the corrected documentation. This completes the focused M6 personal file review. She understands the permission separation, evidence validation, bounded workflow, actual run and human acceptance, baseline preservation, and remaining limitations. This confirmation is separate from unperformed production checks, full evaluations, red-team testing and peer-test observations.

**Verify:** Codex implemented the local files and ran 106 mocked offline tests, then performed the separately authorized migration, TLS/role checks, four actual SQLSTATE 42501 denial tests, one live run and read-only persistence/fingerprint checks. Antonia personally inspected and accepted Proposal 1 in authenticated local Safari. Her exact note and timestamp are preserved in agent_traces.md. No Tate observations, rejection, production behavior or full M6 evaluation is claimed verified.

**Decide:** Antonia chose one Free Groq call, eight steps, five items, 60 seconds, a $0.01 conservative paid-equivalent ceiling, source-data immutability and explicit human decisions. No evaluation scores or improvements have been invented. Actual trace-based changes and subsequent grading must be recorded after genuine runs.


### Historical Phase 1 local validation — December 9, 2026

This subsection records the earlier offline-only stage. The completed live
verification described above and in agent_traces.md supersedes its pending
statements about migration, credentials and human acceptance. Other unperformed
checks remain pending.

All 106 offline tests passed, with zero failures/errors. Python source syntax,
CSV task structure, local documentation links and changed/new-file credential
patterns were checked. The existing M5 evidence directory, golden questions,
model/prompt/tool/evaluator modules and personal grading exports match the frozen
parent. The only existing application integration change imports/calls the new
agent UI. Milestone 5, 4 and 2 worktrees are unchanged. No .env was created or
copied. No live database or API operation occurred during Phase 1.

The SQL drafts received static consistency review only. A PostgreSQL SQL parser
is not installed in the reused local test environment; no parser was installed
and no live syntax/ACL proof is claimed. Agent evaluations, trace annotations,
red-team outcomes, human decisions, production behavior and page-rendered design
length remain unverified. The design is a compact one-page-oriented draft.

Failed tool/provider stages retain safe stage names and arguments in the trace. Client-close errors do not hide an already committed successful proposal; a cleanup warning is returned without an automatic rerun. Render YAML parsing also passed using the existing Ruby YAML library.

## Fast path to a limited peer-test deployment

The earlier numbered procedure records the approval boundaries: steps 1–4 are complete; step 5 has one successful pending proposal and one actual human acceptance verified, while its rejection and live fabricated-evidence checks remain pending. No rejection or fabricated-evidence live test has occurred. Setup TLS was required only in memory; the original setup credential file was not changed. The writer password was set only for agent_writer. Both restricted connections verified client-to-pooler TLS; backend TLS is a different link and is not established by the client indicator.

Antonia has completed the focused M6 personal review and approved the commit/push and draft stacked PR (milestone-6 into milestone-5). Before publication, recheck security, the intended file list and unchanged frozen M5 evidence. Do not merge either baseline merely to deploy. After separate deployment approval, reuse the existing Render service: change its source branch to milestone-6 and privately configure APP_DATABASE_URL, AGENT_DATABASE_URL, GROQ_API_KEY and a strong temporary APP_PASSWORD. The blueprint declares these names but does not prove the existing service has them. Use Python 3.12.10 and existing build/start commands; retain FRESHNESS_HOURS=24. Never upload .env or configure owner/loader credentials. Render’s present settings and production deployment are not verified by local success.

Before Tate starts, verify the exact deployed commit, public dashboard, signed-out private restrictions, Safari sign-in/sign-out/new-session gating, pending-proposal evidence and explicit human review controls, with approved bounds for any production model request. A rejection check can use a separately approved pending test proposal; do not change accepted Proposal 1. Privately share temporary access, keep credentials out of recordings/notes, agree the tasks and arrange password rotation after the session. Existing per-session controls are not a global abuse limit; share access only with the assigned tester.

Per Antonia’s prioritization, full evaluations, extra trace experiments and red-team testing are deferred until after Tate’s session. They remain required for Milestone 6 completion; this limited deployment is not a claim of assignment completion. Antonia must personally write the AIAS-1 peer-test observations without AI-generated usage notes. No usage log was changed.
