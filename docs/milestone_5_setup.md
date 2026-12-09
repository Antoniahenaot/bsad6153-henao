# Milestone 5 local setup and remaining approvals

Implementation branch: `milestone-5`, based on Milestone 4 commit `1fdba7e`. Existing Milestone 4 code and the Milestone 2 isolated environment are preserved. This branch is local and uncommitted; no deployment has occurred.

## Manual configuration (do not show values in recording)
1. Create/sign into a Groq account, remain on Free without adding a payment card, confirm `openai/gpt-oss-20b` and account limits. Review Data Controls and enable Zero Data Retention if available/appropriate. Note verification date privately; do not screenshot keys.
2. Create a dedicated project API key. Privately set `GROQ_API_KEY` and a unique random `APP_PASSWORD` (at least 16 characters) in this worktree's ignored `.env`, along with the existing authorized `app_reader` `APP_DATABASE_URL` requiring TLS. Do not copy owner/loader credentials. The local `.env` is now configured, owner-only (600), Git-ignored and untracked. Only the authorized app_reader URL was privately transferred from Milestone 4; the source file was unchanged. Actual credential values are never documented.
3. Install the pinned requirements in a Python 3.12 environment. Use `python -m unittest discover -s tests` for offline tests; these mock all new API/DB calls.
4. After separate authorization for live reads/API requests, run `streamlit run app/streamlit_app.py`. Verify public views signed out, private actions blocked in a private browser window, successful sign-in/logout and a grounded response with trace. Never show environment settings or passwords.
5. Run the evaluator only after separate approval. Read `eval_m5.md` for student grading and the baseline freeze. The approved 16-question evaluation and Antonia's five personal safety tests are complete; see the dated evidence below. Do not overwrite the baseline.
6. After approved commits/PR/deployment, set the same three private variables in Render (never paste values in chat). `render.yaml` declares names only. Do not change the scheduled workflow or database permissions. The current source and sync SELECT grants are sufficient; no Milestone 5 migration is required.

The UI uses the existing Groq-compatible pinned OpenAI SDK but points explicitly at Groq. Installed OpenAI/Anthropic libraries do not activate their services. A free account is a provider control, not a claim that rate limits or app/session limits establish a universal spending cap. Do not enable paid billing during this pilot.

Milestone 6 agent tables, agent_writer, proposal approvals and six agent-task runs are not implemented by this change. Tate can test the dashboard/chat once live verification and deployment are authorized; the full three-component user test must wait for the agent or disclose an allowed substitute. The 7.3 student usage/test notes must be written personally under the course's no-AI requirement.


## Initial offline verification — historical December 8, 2026
The complete offline suite passed: **63 tests** (34 existing dashboard/sync tests,
29 new authentication/chatbot/tool/evaluator tests). All new database and API
operations used mocks; no live service was contacted. Tests used the existing
Python 3.12.10 interpreter and installed pinned SDK/Streamlit/Pillow packages;
no packages were installed and no existing environment was modified. The pinned
SDK uses `httpx2`, so retry fixtures use that installed transport.

Covered: failed/expired login and retry delay, missing/short password,
signed-out and oversized-question rejection, fixed tools/argument checks,
parameter binding and 50-row cap, app_reader identity, read-only transactions,
TLS denial, unknown tool rejection, bounded loops/rate-limit retry, sanitized
failures, stale/unknown freshness, preservation of historical answers when
freshness fails, output/token guards, exclusive evaluation files, blank human
grades, decline reference skip, and failure before API use when a reference
query fails. Existing public-view tests still pass.

Python syntax, new-line whitespace and changed-file secret-pattern checks passed;
`git diff --check` passed. These are bounded source checks, not proof of a clean
Git history or production security. The existing golden CSV remains unchanged
(16 questions). No m5.csv was fabricated. At that initial stage, live database/tool correctness, Groq compatibility, answer accuracy, browser sign-in and deployment were unverified. The dated updates below supersede those pending statements within their stated scope. Actual account quotas and deployment still need verification. The full installed-package clean-start test
has not been repeated for this implementation.


## Completed verification updates — December 8–9, 2026

Codex performed the authorized live connection checks as app_reader only. Client-to-pooler TLS and read-only transactions were verified; all four IGAC tables permitted SELECT and no table/column writes. The observed database held one snapshot, 500 parcels, 1,218 buildings and 62 sync log entries at the check; this historical sync count can change through the existing scheduler. The database preflight transaction rolled back and closed. No source records or grants were changed.

All five tools subsequently passed independent live read-only checks. Twelve scenarios included original/latest scope, selected block, pagination and empty output. Overall coverage was 500 parcels, 422 matched, 78 unmatched and 1,218 building records; categories were 995 and 223. Block 52001010300000150 had 35 parcels, 27 matched, eight unmatched, 68 buildings, and categories 62/6. These are tool results, not a guarantee of correct model interpretation.

The latest complete offline suite passed **70 tests**: 34 existing tests plus 36 Milestone 5 tests. Syntax and whitespace checks passed. No packages or existing environments were changed. This is not a fresh installation test or production failure test. The earlier 63/66-test counts describe previous versions.

Before the baseline, targeted fixes addressed: the incorrect psycopg TLS attribute (use `conn.pgconn.ssl_in_use`), ambiguous snapshot/block tool instructions, the evidence guard discarding valid freshness-only answers, and PostgreSQL 42P18 from an untyped NULL block parameter (explicit bound text casts). Database results now have strict JSON-compatible conversion; failed tool traces retain only safe category/SQLSTATE information. Parameterized SQL, role/TLS checks, timeouts and read-only restrictions remain. These fixes were tested before the saved baseline. No corrections to the baseline's observed answer-quality failures have been applied.

### Antonia's personal Safari verification — December 8, 2026

Antonia reported personally checking the local application in Safari Private Browsing: the dashboard was accessible without authentication, chat required a password, sign-in worked, and the construction-category question returned 995 conventional and 223 non-conventional buildings. She inspected 2,025 input tokens, 164 output tokens, 6.897 seconds and $0 actual cost in the trace. Sign-out worked; a new private window required authentication again. Codex did not perform or invent those browser observations. This is local verification, not Render verification, and is separate from the 16-question metrics.

### Evaluation and personal checks — December 9 update

The 16-question baseline execution finished on December 8 Colombia time (December 9 UTC). Antonia later personally graded all 16 responses; Codex verified her CSV/JSON exports and computed metrics without changing judgments. Her two personal SQL checks on December 9 returned Q3 422/78 at 10:06 AM and Q5 995/223 at 10:15 AM. She completed all five personal safety tests at 10:18, approximately 10:23, 10:26, 10:31 and 10:33 AM. See [evaluation](eval_m5.md) and [exact safety evidence](chatbot_rules.md#personal-manual-safety-tests--december-9-2026).

## AI Review Log — prepared for the Milestone 5 PR

### Direct
Antonia approved a separate stacked Milestone 5 branch based on Milestone 4, Groq Free without a payment card, a password-gated chatbot, five narrow read-only tools, bounded requests and an evaluator sharing the actual chat function. She authorized local implementation first and separately approved credential preparation, controlled live reads/API requests, diagnostics, the full evaluation and documentation. The Milestone 2 isolated environment, existing Milestone 4 work and database contents were protected.

### Read
Antonia personally read and reviewed all 23 intended Milestone 5 files and explicitly confirmed completion on December 9, 2026. This review covered the application, authentication, tools, evaluator, tests, configuration, documentation, original evidence, personal grading exports and review interfaces. She understands and accepts the documented limitations for the Milestone 5 baseline. She personally graded every baseline answer, writing all explanations, and personally checked local Safari authentication, two SQL reference results and five safety inputs. Her observations and judgments are attributed to her. She approved preserving the original evidence and her exact grades. Her review confirmation does not authorize staging, committing, pushing, merging or deployment.

### Verify
Codex implemented and tested the code, ran the 70-test offline suite, performed authorized read-only role/TLS/tool checks and ran the 16-question evaluation. Antonia performed the browser and manual checks described above. Codex verified the 16-row grading exports match each other and all original non-grading evidence, calculated metrics from her labels, and preserved raw results. The source manifest identifies the uncommitted implementation rather than falsely attributing chatbot execution to its Milestone 4 base commit. Production deployment and a Milestone 5 clean start remain unverified.

### Decide
Antonia accepted Groq Free, password authentication, fixed SQL tools and preservation of the honest baseline before agent changes. She approved targeted corrections after Codex's initial TLS-interface mistake, a generated snapshot/block argument mismatch, the freshness evidence-guard issue and the NULL SQL parameter failure were exposed. She identified limitations in the refusal wording and the `ok` status for a temporal non-answer. Her grades retain six partial answers and Q12 as wrong. Those results were not corrected or regraded to improve reported accuracy. Future tool-routing, formula and presentation improvements remain proposals for later work.

### Remaining evidence and submission checklist
- [x] Local implementation, read-only live tool verification and 70 offline tests.
- [x] Sixteen actual evaluation responses and unchanged personal grading exports.
- [x] Two personal SQL checks and five personal safety tests.
- [x] Antonia's local Safari sign-in/sign-out verification.
- [x] Documentation of measured costs, failures and illustrative monthly usage.
- [x] Antonia's complete-file review of all 23 intended Milestone 5 files, explicitly confirmed December 9, 2026.
- [ ] Final repository and reachable-history credential check before publication.
- [ ] Approved baseline commit/push and separate stacked Milestone 5 PR; copy this log into it.
- [ ] Authenticated deployment and actual production verification.
- [ ] Private reviewer access instructions (never publish the password).
- [ ] Required 5–7 minute screencast and sharing/link verification.

Account-specific quota and Zero Data Retention verification remain unconfirmed. A full Milestone 5 clean-start installation and live-pipeline reproduction has not been performed; do not check that PR-template item as complete. No Milestone 6 implementation, Tate user-test observations or agent evaluation results are claimed. The 7.3 no-AI restriction on personal usage/test notes still applies.
