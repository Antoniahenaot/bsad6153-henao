# Milestone 6 setup, verified status and consolidated AI Review Log

## Current verified status — December 10, 2026

The branch milestone-6 is stacked on frozen Milestone 5 commit `0a91d65809ccae44334dd112b468c8e03e642566`. The initial 19-file implementation was committed/pushed as `fe9e7124b6a15683a1f5b46a100d36a38418ad93` in Draft PR #9 into milestone-5. Antonia reported deploying fe9e712 to the existing Render service and personally checked Safari sign-in/sign-out, private restrictions, chat evidence and Proposal 2 creation. Those are normal-use smoke checks, not production failure tests or independent verification of every Render setting.

Subsequent summary, shortlist and refusal-status improvements and their evidence were published in `2d3c148` and `5abdf85`. Antonia reported manually deploying `5abdf852ff8dfc6f6468000c2328b8d1e8a85191` on December 10 at 1:52:43 PM Colombia time, with successful deployment in 1 minute and 21 seconds. Her personal Safari Private Browsing smoke checks confirmed public access, authenticated private features, the new context/shortlist displays and sign-out restrictions; see the dated section in agent_traces.md. No independent new Render or database inspection is claimed. The latest complete offline suite passed **133 tests** (106 initial, then 119, 127 and 133 as regressions were added). These counts record the earlier implementation-stage offline runs. A separate completed fresh-environment verification also passed all 133 tests; its installation, startup evidence and limitations are documented below. No credentials belong in tracked files. The local .env is owner-only (600), ignored and untracked. No owner/loader URL is used by the app. The isolated Milestone 2 environment remains separate and unchanged.

| Work | Verified evidence / status |
|---|---|
| Database | Approved migration 006 applied; restricted identities/TLS, constraints/indexes/grants and unchanged sources verified; four real 42501 denials rolled back |
| Original evaluation | Six agent executions and 16 golden answers preserved; Antonia personally graded all; original M5 evidence/grades unchanged |
| Summary correction | 119 offline tests at that stage; ten actual reruns personally graded 3/10 to 8/10 full credit on the same subset, not all 16 |
| Trace improvement | Antonia's Run 3 observations; bounded shortlist explanation; one actual Run 9; her local Safari clarity assessment |
| Human decisions | Accepted Proposals 1 and 7; rejected Proposal 2; exact notes/timestamps independently read back |
| Red team | Ten cases (eight live chat, two isolated fixtures), including two exact student-authored Spanish inputs; observed AI8 status mismatch corrected with 133 offline tests and one actual AI8 rerun |
| Still pending | Publication of these deployment-documentation updates, screencast/link and Canvas submission; Tate's separate test/observations. The nine-file code review, six-document review, five evidence-group review and isolated snapshot verification are complete. |

See [trace and human-review evidence](agent_traces.md), [actual evaluation report](eval_report.md), [red-team results](red_team.md), and [recovery manifest](../evals/results/m6_recovery_manifest.json). Original temporary execution logs/manifests and the early /private/tmp controlled-run files are no longer available. Their historical references identify where evidence originally existed, not retrievable files. Saved CSV/HTML results, documented earlier observations, later preserved verification artifacts and the clearly labeled recovery manifest remain. Do not fabricate the missing originals or call the recovery manifest an original execution log.

## Actual permission and connection boundaries

- M5 tools and candidate/evidence queries use APP_DATABASE_URL, verify app_reader and client TLS, and open read-only transactions with statement/lock timeouts.
- AGENT_DATABASE_URL must target the same privately checked session-pooler database/project using agent_writer and sslmode=require or stronger. The actual client-to-pooler TLS indicator was verified; it does not establish backend-link encryption or certificate verification under require.
- agent_writer has table-wide INSERT/UPDATE on run logs, not row ownership. Proposal INSERT is limited to run_id/content/evidence; status defaults pending. It cannot approve proposals or write source records.
- Human review uses the separate APP_DATABASE_URL credential in a writable transaction and UPDATE permission only on proposal status/reviewed_at/reviewer_note. UI authentication, confirmation, a note and pending-state comparison guard this path. No review tool is exposed to the model. Shared password is not independent named-user identity; both credentials exist in the same trusted application process.
- Existing PUBLIC platform privileges were not changed. No credentials, raw connection strings or passwords appear in the evidence. Per-session cooldowns are not a provider-wide abuse cap.

## Applied database procedure — historical, do not repeat

Approved read-only preflight identified the existing course project, source tables, roles, default/shared grants and unused agent object names. Only migration 006 was applied in a controlled transaction after checks; tables, constraints, indexes, grants and unchanged source fingerprints passed before commit. The restricted writer password was configured separately, and protected local credentials were then verified. Setup TLS was required in memory only; the original setup file was unchanged.

The exact applied migration retains its historical DRAFT comment and SHA-256:
`5291fff2dde2687290e2369ffcfe589aecbbfd7f296f0339a71ce2b5a2f800d9`.
Do not edit or reapply it. Do not run fresh-setup schema/roles scripts on the existing database.

Four actual tests used writable transactions, savepoints and unconditional rollback: writer source DELETE, writer proposal-status UPDATE, writer accepted-status INSERT and reader proposal-content UPDATE. Each returned **42501**, not a read-only 25006 substitute. Existing source/proposal/run fingerprints were unchanged. The diagnostic is `scripts/check_agent_permissions.py`; rerunning it is unnecessary for documentation reconciliation. The isolated AI5 fabricated-response fixture later tested code validation, not a live destructive database operation.

### Separate fresh-database procedure — not performed

For a separately approved empty database: schema.sql, roles.sql, then migration 003_sync_runs.sql. If roles.sql ran before sync_runs existed, the setup role must explicitly grant SELECT on igac.sync_runs to agent_writer afterward. Do not apply migration 006 after fresh setup already created its objects. This is a documented sequence, not completed empty-database/live-pipeline reproduction. Never use the isolated M2 project for M6 without explicit approval.

## Consolidated AI Review Log

### Direct — Antonia's instructions and approvals

Antonia chose the Pasto block-review task, Groq Free without a payment card, password authentication and separate stacked branches. She approved local implementation first, then separately approved migration/preflight, private role credentials, four permission tests, controlled runs, evaluation execution and documentation. She authorized ten targeted golden reruns, Option 1 shortlist transparency and one after-run, ten red-team cases and one refusal-classification verification. She approved the original commit/push/draft PR; later publication and deployment of improvements remain pending. She requested preservation of all original grades/evidence and honest missing-data disclosures.

### Read — Antonia's actual personal review

Antonia explicitly confirmed complete review of all five groups covering the original **19 M6 files** on December 9. This does not automatically cover later code and artifacts. She supplied her own Run 3 workflow/model-contribution observations, chose shortlist transparency, visually inspected Proposal 7 in local Safari, and reported understanding why three of eight parcels were selected and why this is not a severity ranking. She still wants the unknown count of other repeated-code groups. She personally reviewed/accepted Proposals 1 and 7 and reviewed/rejected Proposal 2, writing the exact notes. She personally graded 16 original M6 golden answers, six agent runs and ten post-change answers. On December 10, Antonia explicitly confirmed personal review and approval of all nine incremental code/test files: app/agent_shortlist.py, app/agent.py, app/agent_tools.py, app/agent_ui.py, tests/test_agent_shortlist.py, app/evidence_summary.py, app/chatbot.py, tests/test_evidence_summary.py and tests/test_refusal_classification.py. She acknowledged the shortlist-selection assumptions, mocked-test limitations, remaining Q2/Q12 failures and narrow English refusal rule. Final six-document and five-group evidence reviews are now complete; those approvals do not establish unperformed browser, mobile, clean-start or peer observations.

### Verify — Codex work versus human evidence

Codex implemented code/SQL/test scaffolding and ran the staged offline suites, latest **133 passing tests**. Codex performed approved database checks/migration, Groq executions, actual reference queries, fingerprint checks and read-only persistence verification. Antonia's CSV and JSON judgments were checked for complete rows, unchanged nongrading evidence and exact cross-format agreement; Codex calculated metrics without assigning or changing personal grades. Original M5/M6 evidence and the two uncertain agent judgments remain intact.

The original M6 full-credit golden result is **4/16 (25%)**, compared with M5 **9/16 (56.25%)**. The selected ten-question before/after result is **3/10 to 8/10**, not 80% across all 16. Agent judgments remain **four success/two uncertain**. Q7's correct label is preserved in its should_decline category; technical refusals and complete explanations are distinguished. Q2/Q12 remain wrong; targeted Q13/Q14 remain partial. Dynamic history windows and repeated model variability limit causal comparisons.

Codex preserved Run 3 and verified Run 9's new trace/reviewer context, pending-only save and unchanged records; Antonia supplied the actual clarity assessment and acceptance. Red-team evidence distinguishes eight live chatbot requests from two isolated fixture cases; Antonia independently authored the exact Spanish inputs. An observed AI8 refusal/ok mismatch was corrected locally; one live request independently returned the same refusal with declined status. This verifies the supported wording, not general semantic/multilingual refusal detection. Missing original temporary logs/manifests are disclosed; recovered evidence is not represented as original telemetry.

### Decide — actual choices and retained limitations

Antonia selected the fixed limits, source-data immutability and explicit human decisions. She chose code-built summaries after reviewing omission failures, retained the original wrong/partial results, selected shortlist coverage based on her own review, and approved the narrow status fix after actual AI8 evidence. She did not approve inventing grades, unknown counts, test outcomes or maintenance gains. Her two uncertain judgments were never converted to success. No decision claims the pilot improves the machinery workflow. The original records remain preserved regardless of proposal acceptance/rejection.

## Final pending checklist

- [x] Antonia personally reviewed and approved all nine incremental code/test files on December 10.
- [x] Antonia personally reviewed all six documentation files, subject to the approved factual clarifications.
- [x] Antonia explicitly reviewed and approved all five evidence groups on December 10; no grades or evidence were changed.
- [x] Isolated uncommitted-snapshot Python 3.12.10 install, pip check, 133 offline tests and credential-free startup verified; see actual evidence below. Published-checkout/empty-database/live-pipeline reproduction remains unperformed.
- [x] Final local current-file/reachable-history audit and exact proposed file list reviewed; credential-pattern scan found no matches, evidence integrity and frozen M5 preservation passed.
- [x] Final implementation staged checks, approved local commits, push and Draft PR #9 description update completed. These new deployment-documentation changes remain unstaged/uncommitted.
- [x] Separate provenance manifest associates preserved experiment hashes with final implementation commit 2d3c148; original dirty execution labels remain unchanged. The experiments occurred before that commit existed.
- [x] Antonia reported manual deployment of 5abdf85 and personally verified Safari authentication, public/private access, chatbot context and Proposal 7 explanation. This is normal-use smoke evidence, not production failure testing.
- [ ] Required 5–7 minute screencast, verified view sharing, PR links and personal Canvas submission.
- [ ] Tate's separate user test; Antonia writes AIAS-1 observations herself, shares temporary access privately and rotates the password afterward.

Full empty-database/live-pipeline reproduction, mobile/accessibility, production failure behavior, account-specific quotas and Zero Data Retention remain unverified. No assertion is made that every optional robustness check is a separate rubric mandate. The design is rendered separately for one-page layout QA; Markdown viewers can paginate differently.

## Historical isolated clean-start plan — subsequently approved and executed

1. Because the improvements are uncommitted, create a new temporary snapshot from the tracked checkout plus an explicit allowlist of current new application/test/document/evaluation-support files. Exclude .env/.env.*, credentials, virtual environments, raw data, caches and temporary helpers. Include the public .env.example only. Do not call a clone of remote fe9e712 a reproduction of these improvements. Record exact source hashes and label the snapshot uncommitted.
2. Verify Python 3.12.10, create a fresh venv only in that temporary directory, install requirements.txt there and run pip check. Package downloads require separate execution approval; no provider keys or database URLs are copied. Existing worktrees/environments remain unchanged.
3. Run the complete offline suite (currently 133 tests expected, actual count to be recorded), syntax/config checks and evidence-integrity checks in the snapshot. Do not invoke ingestion, live evaluators, migration or permission-test scripts. Capture sanitized results exclusively in a new evidence directory.
4. Start the snapshot app on a new loopback port with all database/provider/password variables absent and without a .env. Verify startup, health and friendly missing-configuration/private-access messages. Make no database or model calls; stop only the dedicated temporary server after verification.
5. Record commands, package versions, source hashes, actual outcomes and limitations. This proves fresh installation/offline tests/credential-free local startup only, not database recreation, pipeline reproduction, provider accuracy or production behavior. After later approved publication, a remote-clone check can separately verify the exact published commit if needed; do not automatically repeat live work.

No execution, installation, new branch, commit, push or deployment is authorized by this plan alone.

## One-page design layout verification — December 10

Codex rendered the complete 460-word agent_design.md to a single US Letter PDF using Helvetica 10.5 pt, 13.2 pt leading, 43.2-point side margins and 40-point top/bottom margins. PDF parsing confirmed **one page**. A PNG rendering was visually inspected: all sections were readable, with no clipping, overlap or missing ending text. This verifies that explicit print layout, not every Markdown viewer or browser print default. Design source SHA-256: `fdd6b11a0b36bef52326b471fb16d6cdb14d33a8642b38c3da2900b7f56b829c`. Local QA preview: `/private/tmp/m6-design-layout/agent_design.pdf` and PNG at the same stem. These are temporary layout artifacts, not missing historical execution evidence or automatically published deliverables; retain/export the preview before temporary cleanup if needed. No runtime packages were installed; bundled dependencies were used.

## Actual isolated uncommitted-snapshot verification — December 10, 2026

Antonia approved the isolated plan. Codex created **/private/tmp/bsad6153-m6-cleanstart-u1agti0d/snapshot**, copying tracked files plus the explicit approved new helpers/tests and public M6 evidence files, excluding private .env files (the public .env.example template was retained), Git metadata, virtual environments, raw data, caches and temporary helpers. Every copied file matched its recorded SHA-256. The snapshot has no .git and is **not a clean checkout of remote milestone-6**: remote fe9e712 lacks the local improvements. This distinction remains mandatory in the PR/screencast.

A fresh sibling venv used **Python 3.12.10**. Installation from requirements.txt exited 0; **pip check: No broken requirements found**. The complete offline suite passed **133 tests in 7.306 seconds**. No package was installed into an existing project environment. Actual installed direct/transitive versions, installation output, test output, startup output and source hashes are preserved in [permanent evidence](../evals/results/m6_cleanstart_evidence/manifest.json), [pip installation log](../evals/results/m6_cleanstart_evidence/pip-install.log), [pip check](../evals/results/m6_cleanstart_evidence/pip-check.log), [offline tests](../evals/results/m6_cleanstart_evidence/offline-tests.log), and [installed versions](../evals/results/m6_cleanstart_evidence/installed-packages.log). No real credential file was read or copied for the reproduction. Offline fixtures use fake credentials as test data.

Actual reproduction commands executed, with the temporary snapshot prepared and fingerprinted first:

```bash
/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12 --version
/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12 -m venv /private/tmp/bsad6153-m6-cleanstart-u1agti0d/venv
cd /private/tmp/bsad6153-m6-cleanstart-u1agti0d/snapshot
/private/tmp/bsad6153-m6-cleanstart-u1agti0d/venv/bin/python -m pip install -r requirements.txt
/private/tmp/bsad6153-m6-cleanstart-u1agti0d/venv/bin/python -m pip check
/private/tmp/bsad6153-m6-cleanstart-u1agti0d/venv/bin/python -B -m unittest discover -s tests
/private/tmp/bsad6153-m6-cleanstart-u1agti0d/venv/bin/python -m pip freeze
/private/tmp/bsad6153-m6-cleanstart-u1agti0d/venv/bin/python -B -m streamlit run app/streamlit_app.py --server.address 127.0.0.1 --server.port 50700 --server.headless true --browser.gatherUsageStats false
```

These commands describe the completed execution; use a **new** temporary directory for an approved repeat rather than overwriting evidence. The snapshot input allowlist and hashes are in the manifest; copying a working directory indiscriminately would not reproduce its exclusions. During checks, database URLs, provider API keys, APP_PASSWORD and PostgreSQL connection variables were removed from the child environment. No .env existed in the snapshot or its parent search path. A dedicated verification process rendered the actual app with Streamlit AppTest while psycopg.connect and provider-client creation were blocked by assertions; neither was called.

The app rendered these actual friendly messages:
- Private chatbot unavailable: a server password of at least 16 characters must be configured.
- Sign in through the private chatbot to run the agent or review proposals.
- Data is unavailable: the read-only database connection is not configured.

There were **zero app exceptions, zero database connection calls and zero provider-client calls** in that rendering check. [Actual render log](../evals/results/m6_cleanstart_evidence/credential-free-render.log). This is automated rendering verification, not a new personal Safari observation. The separately started loopback-only Streamlit server returned **HTTP 200 / ok** at /_stcore/health; the dedicated process was then terminated. It did not replace or stop the existing local reviewer service. [Startup log](../evals/results/m6_cleanstart_evidence/startup.log). Snapshot source hashes remained unchanged.

**Limits:** no Supabase/model request, ingestion, migration, credential configuration, database reconstruction or live-pipeline reproduction occurred. Transitive versions were recorded but are not a fully pinned lockfile. No production/mobile/accessibility/error-injection behavior is established. Temporary snapshot paths may disappear; permanent evidence remains in the repository. The documentation written after testing is not falsely claimed part of the earlier tested snapshot. After publication, a separately approved clone of the exact final commit can verify published-checkout reproducibility; it has not been performed.

### Consolidated AI Review Log — clean-start addendum

**Direct:** Antonia separately approved the snapshot/fresh-env/offline/credential-free plan and asked for incremental review afterward. **Read:** her original 19-file review remains complete; she subsequently confirmed all nine incremental code/test files on December 10. Final documentation/evidence review was pending at that stage and is now complete, as recorded below. **Verify:** Codex performed the installation, 133-test suite, guarded AppTest rendering and isolated server health check, preserved actual logs/hashes and stopped only the dedicated server. Antonia is not claimed to have run these tests or personally inspected this temporary app. **Decide:** keep this evidence distinct from a published checkout and full database/pipeline reproduction; do not enable credentials, live calls or publication under this verification approval. No judgments were invented or changed.

### Consolidated AI Review Log — incremental personal review completed December 10

**Direct:** Antonia approved recording her explicit nine-file review confirmation and requested the remaining documentation/evidence for final review. **Read:** all nine incremental code/test files listed above were individually reviewed and approved by Antonia; this is separate from her original 19-file review. **Verify:** this entry records her confirmations, not new test execution or live verification. Original evidence, grades, review notes and source files were not changed by this documentation update. **Decide:** at that stage, keep final documentation/evidence review pending; its later completion is recorded below. Publication, deployment and submission remain pending. No staging, commit, push, merge, deployment or live operation is authorized by this approval.

### Updated one-page design verification — December 10

After Antonia approved the design status correction, Codex rendered the updated agent_design.md to a new one-page US Letter PDF using the same Helvetica 10.5 pt font, 13.2 pt leading and margins as the earlier layout check. PDF parsing confirmed one page, and visual inspection confirmed readable text with no clipping, overlap or missing ending. The update records the completed nine-file review and isolated snapshot verification while retaining unperformed published-checkout/full database reproduction. Updated design SHA-256: `d16ca9db7b9f1a858a8012cdd1c71c2ee32dbc863e03b5a67e0326792c0090ac`. Temporary preview: /private/tmp/m6-design-layout/agent_design-reviewed.pdf. This adds current verification without replacing the historical 460-word layout evidence above; Markdown viewers may paginate differently.

### Consolidated AI Review Log — six-document personal review completed December 10

**Direct:** Antonia approved the identified historical-status clarifications while requiring preservation of original results, grades, observations, notes and limitations. **Read:** she explicitly confirmed complete review of README.md, docs/agent_design.md, docs/agent_setup.md, docs/agent_traces.md, docs/eval_report.md and docs/red_team.md, subject to the approved factual clarifications. This is separate from her original 19-file and subsequent nine-file code/test reviews. **Verify:** Codex applied the approved documentation-only clarifications; this entry does not claim new tests, live operations, independent human execution of technical checks or final evidence-group approval. **Decide:** all six document reviews are complete; evidence groups were then pending individual confirmation; all five were subsequently confirmed, as recorded below. No staging, commit, push, merge or deployment is authorized.

### Consolidated AI Review Log — five evidence groups reviewed December 10

**Direct:** Antonia required one-at-a-time review and preservation of every original result, grade, explanation, observation, decision and limitation. **Read:** she explicitly confirmed all five evidence groups: original evaluations/personal exports; summary before-and-after results; shortlist/human-review evidence; red-team/correction evidence; and isolated clean-start evidence. Her approval preserves both uncertain agent judgments, original AI8 ok versus separate declined verification, and the distinction between subset accuracy and the original 16-question score. **Verify:** Codex checked saved files, cross-format judgments and preservation hashes locally; this review did not rerun tests/evaluations or inspect live services. Antonia approved the recorded isolated verification, not a claim that she executed it herself or that published-checkout/database reproduction occurred. **Decide:** personal review of the original implementation, nine incremental code/test files, six documents and five evidence groups is complete. Final pre-publication audit and separate staging/commit/push/deployment approvals remain required; no publication is authorized by this review confirmation.

### Pre-publication reconciliation and scoped formatting exception — December 10

Antonia approved reconciliation of current review statuses after confirming the nine incremental code/test files, six documents and all five evidence groups. Historical results and judgments remain unchanged. She approved preserving the following seven evidence files byte for byte despite their captured CRLF line endings and/or trailing whitespace:

- `evals/results/m6.csv`
- `evals/results/m6_agent_graded_2026-12-09T23-43-55-677Z.csv`
- `evals/results/m6_golden.csv`
- `evals/results/m6_graded_2026-12-10T01-15-01-992Z.csv`
- `evals/results/m6_summary_rerun.csv`
- `evals/results/m6_summary_graded_2026-12-10T02-37-47-130Z.csv`
- `evals/results/m6_cleanstart_evidence/startup.log`

The exception applies only to those exact paths and their preserved bytes/hashes. It does not permit new formatting changes or disable whitespace checks globally. Code, documentation and every other proposed file remain subject to strict whitespace checks. Local read-only integrity/security checks do not establish complete security or a fresh live database inspection. No evaluation was rerun. Staging, commit, push, PR update and deployment remain separately approval-gated.

### AI Review Log — reported production deployment and Safari verification, December 10

**Direct:** Antonia reported manually deploying 5abdf85 and approved documentation/PR-description updates only. **Read:** she personally inspected the public dashboard, authenticated chatbot/agent, Verified tool context, Proposal 7 shortlist explanation and existing review metadata in Safari Private Browsing. **Verify:** her chatbot trace showed status ok, two model calls, 2,025 input/159 output tokens, $0 actual cost and $0.00040149 paid-equivalent. Sign-out removed private controls while preserving public dashboard access. Codex documented her observations; it did not perform a new production/database inspection, model request, formal evaluation or proposal decision. **Decide:** retain the historical milestone-4 caption and literal Markdown asterisks as two uncorrected presentation issues; preserve all evaluation/provenance limitations. Screencast, Canvas submission and Tate’s test remain pending. New documentation publication requires separate approval; no code change or redeployment is authorized.


### AI Review Log — Assignment 8.1 business case approval, December 11, 2026

**Direct:** Antonia approved the revised Final Business Case and KEEP PILOTING recommendation. She requested approximate individual paid-equivalent costs beside the per-1,000 estimates, clarification that partial answers receive no full credit under the strict accuracy metric, exactly five executive-summary sentences, and a readable maximum-three-page layout. She authorized saving the case and this log only, without application changes, live operations or publication.

**Read:** Antonia personally reviewed and approved the proposed revised case, subject to those final corrections. This records approval of the document; it does not claim independent verification of billing statements, unrecorded development hours, missing peer-test results or evidence she has not reviewed. Her original evaluation grades, observations and human-review decisions remain unchanged.

**Verify:** Codex checked the local evidence references, exact cost calculations, unchanged 7.3/final scorecard ratings, five-sentence executive summary and a three-page print layout. The case separates original full-set results from the selected ten-question comparison, measured Free-plan records from paid-equivalent projections, and six sessions from verified business decisions. The duration median is 38 seconds; confidence medians before and after the two December 11 tests are both 3.5/5. All 43 existing result artifacts and the Assignment 7.3/usage documents were preserved byte for byte. No tests, evaluations, database operations or model requests were run for this update.

**Decide:** Keep piloting; prioritize structured machinery data, SQL, dashboards and deterministic maintenance alerts. Individual costs are rounded for display and calculations retain exact recorded values. Monitoring thresholds and value targets remain proposed policies, not achieved outcomes. Maintenance savings, overall confidence improvement, billing verification and peer-test evidence remain unestablished; administrative credential exposure remains unresolved. Saving these documents does not authorize staging, committing, pushing or deployment.
