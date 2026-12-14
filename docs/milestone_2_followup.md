# Milestone 2 Documentation Follow-up

**Prepared December 2; reconciled after separately approved isolated tests on December 11, 2026 (Colombia).** The final documentation preparation runs no new tests or database operations. Dated entries distinguish historical plans, personal reports, actual new isolated execution and remaining limitations. The branch was based on origin/main when created; it is not claimed to contain all subsequent milestone work. Production and Milestone 6 remain excluded. [Completed isolated verification](milestone_2_verification.md) · [Permanent sanitized evidence](evidence/milestone_2_verification.json).

## Current-status reconciliation — December 11, 2026

This summary supersedes current-tense pending statements in the dated plans below without replacing their original observations or measurements. All dated plans, pending statements and intermediate AI Review Log entries below describe what was known or authorized at that stage; they are not new instructions or overrides of this current summary. Historical observations are preserved, including superseded pending statuses.

| Item | Established evidence / remaining limit |
|---|---|
| Original implementation | c38d6ba and merged PR #3 record the three-table schema, 500-parcel/1,218-building import, unchanged repeat load and five successful queries. Complete raw before/after output and a dated check_db.py transcript are not retained here. |
| Isolated test project | Antonia reported creating bsad6153-m2-isolated-test, Data API OFF and “No schemas can be queried.” Automatic access was unchecked in the creation form; this is not a post-creation recheck of that separate setting. |
| Schema and roles | Antonia manually applied the original scripts and reported successful results on December 5. Table Editor showed all three tables; reported counts were zero at the recorded pre-import check. No current table state is inferred. |
| Metadata/security checks | Preserve the reported keys, UNIQUE/audit counts, effective grants and corrected administrative memberships below. Consolidated check 01 was outside the original screenshot; Antonia subsequently confirmed all requested role attributes on December 11, as recorded below. |
| Local preparation | Antonia reported Python 3.12.10, successful dependency installation and pip check. The earlier temporary checkout and helper directories were absent at the December 11 read-only path check. Their contents cannot be treated as currently available or executed again without reconstruction and review. |
| Later credential/TLS work | The retained conversation records hidden-input failures, a switch to a protected file-based configuration, and approvals for diagnostics/corrections, including use of the driver's client-side TLS indicator. Approval alone does not establish successful execution. Those old temporary files remain unavailable. New protected preparation subsequently verified both restricted logins and completed password configuration in the isolated project only; the new evidence is separate from missing old logs. Client-to-pooler TLS was active; backend TLS was reported inactive. |
| Isolated imports and queries | Two attempts failed before RLS was corrected; their evidence remains preserved. After nine scoped policies were applied, one successful load produced 1 snapshot/500 parcels/1,218 buildings. One subsequent load changed zero rows; all IDs/audit/full-row hashes matched. All five original queries succeeded as app_reader in a read-only rolled-back transaction. New results are separately dated and do not replace historical evidence. |
| Publication and recording | This follow-up remains local and unpublished; PR #3 is merged. Its reviewed description still marks the Milestone 2 screencast pending. Recording, sharing and Canvas submission require actual confirmation. |

No production database, Milestone 6 worktree, application, baseline entries or original source/SQL files were changed for this update. Do not reapply schema/roles simply because a temporary checkout is missing: the isolated database may retain objects and credentials. A new read-only preflight and separate approval are required before any reconnection or import.

## Original evidence and attribution

- [PR #3](https://github.com/Antoniahenaot/bsad6153-henao/pull/3) contains the original review, reported tests, and AI Review Log. Implementation commit `c38d6ba` contains the original schema, loader, queries, setup documentation, and technical brief. Assignment 4.3 later replaced the brief at its original path; [the preserved brief](milestone_2_implementation.md) keeps its technical evidence separately.
- Codex executed the approved schema/permission checks, import, repeat import, five SQL queries, and fresh-environment local validation. Antonia approved the decisions and reviewed reported results and file explanations. Her review is not represented as personal execution of these checks.
- Historical results: one snapshot, 500 parcels, 1,218 buildings; repeat import reported no changed rows and identical record IDs/audit timestamps. These are recorded results, not new measurements in this follow-up. The original committed evidence does not include a complete raw before/after dump or dated check_db.py output.
- Milestone 3's dated Dashboard and authorization tests, and Milestone 4's TLS, browser, and application reproduction evidence, are later checks. They must not be described as original Milestone 2 tests. A new staged isolated Milestone 2 reconstruction subsequently completed as detailed in the verification report; an uninterrupted follow-up checkout and full live-pipeline reproduction remain unperformed.

## Geometry trade-off

The schema preserves ArcGIS polygon rings in `jsonb`, with EPSG:3857 recorded on the snapshot. The loader accepts the saved `wkid` 102100 / `latestWkid` 3857 representation. This avoids adding a spatial extension and preserves the source geometry for the pilot's relational counts and categories.

The cost is that JSON storage does not itself provide PostGIS spatial indexes, spatial joins, distance calculations, or full polygon-validity checks. The loader checks page reference, polygon type, rings, and finite JSON values; those checks do not establish topological validity. PostGIS would be appropriate for future spatial analysis, but would require conversion, spatial validation, and additional implementation/testing. Neither option establishes current site conditions or machinery needs.

## Record identity and repeated codes

Within a snapshot, each source layer's `OBJECTID` is unique; parcel code is also unique. Building code is deliberately not unique: distinct building source IDs can share a code. The building-to-parcel relationship uses `(snapshot_id, terreno_codigo)` → `parcels(snapshot_id, codigo)`.

Original Query 4 found 325 repeated building codes; keeping one row per code would omit 796 records with distinct source IDs. Preserve those records rather than automatically deleting them. This does not prove every source record is semantically distinct; it establishes that repeated codes alone are insufficient grounds for deduplication. Source IDs may recur across historical snapshots without being duplicates within a snapshot.

## AI decision history: established facts and limits

The existing PR log records approval of the three-table design, JSON geometry, repeated-code preservation, a dedicated schema, restricted loader/reader roles, and leaving shared PUBLIC TEMPORARY unchanged. It also records correcting a permission diagnostic that used the wrong privilege function; that correction is not a rejected schema suggestion.

The available log does not establish a specific AI-proposed schema that Antonia rejected or changed. Do not invent one or retroactively present an accepted choice as a rejection. If the rubric requires such an example, disclose this limitation and seek instructor guidance or authentic existing notes. This follow-up adds explanations, not new historical decisions.

## Historical isolated demonstration plan — December 2–5

### Available tools

On December 2, read-only checks found `psql`, `createdb`, `postgres`, `pg_ctl`, `initdb`, and `docker` unavailable on PATH. No Docker/Postgres application or PostgreSQL installation was found in the standard application/Homebrew locations inspected. This is not an exhaustive disk search and does not prove no installation exists anywhere.

Antonia selected a separate free Supabase test project rather than installing PostgreSQL or Docker. Project creation was subsequently reported by Antonia on December 5; see the dated observations below. That was the initial plan; subsequent personal schema/role executions are recorded below. Further execution is not authorized by this documentation update. Do not use the existing Supabase project or the public website’s credentials. Check available free-project capacity first; stop if a paid upgrade would be needed.

### Isolation and preparation

Use a temporary checkout of original commit `c38d6ba`, a fresh environment, and only test credentials. Proposed preparation commands (not executed):

```sh
mktemp -d /private/tmp/bsad6153-m2-demo-XXXXXXXX
# Replace the path below with the directory returned above.
cd /private/tmp/bsad6153-m2-demo-XXXXXXXX
git clone --no-checkout https://github.com/Antoniahenaot/bsad6153-henao.git repo
cd repo
git checkout --detach c38d6baf73f54dd87b9ce74bdf8311eafcef5e77
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Before installing or connecting, approve the exact environment and commands. Never copy an existing `.env`. Use only freshly generated test-role credentials in the temporary checkout, not the follow-up worktree. Privately confirm the new project reference from its Dashboard and match all Session pooler URLs to it; the database name `postgres` alone does not identify the project. The proposed helpers ignore inherited database URLs and never read an existing worktree’s `.env`. Stop if the test destination cannot be confirmed. Antonia has created the named test project, but no actual project reference, host, credential, or password has been supplied to or inspected by Codex.

Review and apply the original `db/schema.sql`, then `db/roles.sql`, only in the new Supabase test project’s SQL Editor after checking its name/reference and unused object names. Each file contains its own transaction. Do not apply Milestone 3 migrations. Configure passwords using the proposed temporary helper only after reviewing and approving it; it changes passwords for test roles and writes a new private test-only `.env`. Inspect effective privileges before imports. Never run these setup scripts in production.

Use the original saved run as read-only input:

```sh
python ingest/load.py --validate-only /Users/antoniahenao/BSAD6153/bsad6153-henao/data/raw/2026-08-31/20261109T062536Z-9fp_q80e
python ingest/load.py /Users/antoniahenao/BSAD6153/bsad6153-henao/data/raw/2026-08-31/20261109T062536Z-9fp_q80e
python ingest/load.py /Users/antoniahenao/BSAD6153/bsad6153-henao/data/raw/2026-08-31/20261109T062536Z-9fp_q80e
```

These are future commands, not permission to run. Verify the saved folder exists and matches its completion summary first. First import prediction: 1 snapshot, 500 parcels, 1,218 buildings. Repeat prediction: zero inserted or updated; all rows unchanged. The original loader combines inserted/updated into one reported count. Capture measured results, IDs, audit timestamps, and relationships before/after the second load; also confirm identity of both roles and matching test target. Stop on any unexpected result, without automatic retries or cleanup.

### Two read-only SQL demonstrations

As the test `app_reader`, execute original Query 3 (matched/unmatched parcels) and Query 4 (repeated-code omissions), copied exactly from `db/queries.sql`, within:

```sql
BEGIN READ ONLY;
SET LOCAL statement_timeout = '10s';
-- Execute original Query 3 and Query 4 here.
ROLLBACK;
```

Expected historical answers are 422 matched/78 unmatched parcels and 325 repeated codes/796 omitted records. Record the new measured answers, UTC timestamp, test target confirmation, and any differences; do not label predictions as results. No original rows or audit timestamps in production should change because production must never be connected. Redact test connection details from all recorded output. Existing check_db.py can print raw errors; do not show unreviewed output in the screencast.

## Personal Supabase Dashboard verification

The later existing evidence records Antonia's November 20 check of project `bsad6153-milestone-2`: Integrations → Data API, Enable Data API OFF, and “No schemas can be queried.” This is not a fresh Dashboard verification.

For a new personal check:

1. Select the intended project without opening connection-string or key panels.
2. Open Integrations → Data API (or the equivalent current settings page).
3. Record the Enable Data API toggle state and the schema-query message, without changing settings.
4. Look for a separate automatic table/schema exposure control. Record its exact label/state if present. If absent or unclear, record that limitation; do not infer its state from the disabled API or app_reader permissions.
5. Date the observations. Crop any screenshot to controls only; exclude credentials, project connection details, and unrelated private information.

A disabled Data API and a separate automatic-exposure setting are not interchangeable evidence. No separate automatic-exposure setting has been independently verified. The test project, if chosen, needs its own settings check; production observations cannot establish its configuration.

## Remaining submission work — reconciled December 11

- The isolated project was created and its schema/roles applied according to Antonia’s reports. Reconstruct/review missing local preparation artifacts and confirm the current test target/state before requesting any further database operation.
- Complete any required Dashboard evidence and honestly retain the AI-schema-decision limitation.
- Record and share a Milestone 2 screencast; PR #3 still records it as pending in the reviewed evidence.
- Review this documentation diff before committing, publishing a follow-up PR, or updating the original PR. No such actions are performed here.


## Historical selected Supabase procedure and screencast — December 5 plan

1. In a Free organization with available capacity, prepare a new project named `bsad6153-m2-isolated-test`. Do not upgrade, pause, or reuse production to make room. Keep both Enable Data API and Automatically expose new tables/functions OFF, checking their actual labels/states in the new project. Do not connect the test project to Render or Actions. This step was subsequently completed by Antonia, as recorded below; it is retained as the planned procedure, not a claim that Codex created it.
2. Prepare the original c38d6ba temporary checkout and Python environment above. In a separate Terminal, run the reviewed helpers with its Python interpreter. Confirm the test project reference independently from the Dashboard. Setup credentials are entered through hidden prompts and not saved. Newly generated role passwords are stored only as test URLs in the new ignored `.env`, with private permissions. No existing `.env` is read or copied.
3. Apply only the original schema and role files in the test SQL Editor, then review/approve the password helper. It requires the schema and roles to exist and all three tables to be empty; it does not create them. Verify grants and reader/loader identity before loading.
4. Use the demonstration helper’s `first` phase to validate the original saved run, execute original load.py once, and save a sanitized local baseline. Use `second` once to rerun the original loader and compare every source row, primary key, relationship key, geometry value, and audit timestamp using binary query results. No automatic rerun/cleanup is provided. Stop on mismatch; failed verification after an import cannot retroactively roll back a committed loader transaction, although only the test project may be affected.
5. Use its `queries` phase to run exact original queries 3 and 4 as app_reader with read-only repeatable-read transactions, short timeouts, and unconditional rollback. Expected counts are predictions until measured. No Milestone 3 golden-query evaluation or sync-history entry is required for this original-stage test.
6. In the new Supabase project’s **Table Editor**, select schema **igac**, and open each populated table: **cadastral_snapshots**, **parcels**, and **buildings**. Show representative rows, the snapshot/parcel relationship fields, and audit columns. Use verified SQL for exact totals rather than relying on a paginated Table Editor row display. Keep Connect, API key, password, and environment panels closed.
7. For the 4–6 minute screencast, show scope/ER diagram; populated Table Editor tables; original loader and two runs with measured comparisons; original SQL questions 3/4; and limitations. Prepare credentials outside recording. Setup/project creation is not part of the timed recording. If imports take too long, show recorded sanitized execution evidence honestly rather than claiming a fresh execution occurred on screen.

### Historical temporary helper drafts — initial preparation stage

Drafts are outside Git at `/private/tmp/bsad6153-m2-helper-review/`:

- `demo_common.py`: confines operation to a temporary c38d6ba checkout, verifies original file hashes, accepts only a manually confirmed test Session pooler reference and TLS, suppresses raw errors, and checks roles/grants.
- `configure_test_credentials.py`: after separate approval, privately accepts the test setup URL, generates test passwords and SCRAM verifiers, changes only the two existing test-role passwords, and creates a new ignored owner-readable `.env` without overwriting one. Password verifiers, not plaintext passwords, are sent in ALTER ROLE statements; these remain sensitive and platform-side logging is outside the helper’s control.
- `demonstrate_test_database.py`: proposed `first`, `second`, and `queries` phases; it uses only the new ignored test configuration and does not create schemas, roles, resources, or migrations. It keeps original loader output private until counts match, excludes inherited database variables from the child process, and prints only approved counts/statuses. Complete source/audit comparisons are stored outside Git in private evidence files.

Example commands for review only, after the temporary repo and helpers are approved and prepared:

```sh
# Run from the original c38d6ba temporary repo; never from a production worktree.
python /private/tmp/bsad6153-m2-helper-review/configure_test_credentials.py
python /private/tmp/bsad6153-m2-helper-review/demonstrate_test_database.py first
python /private/tmp/bsad6153-m2-helper-review/demonstrate_test_database.py second
python /private/tmp/bsad6153-m2-helper-review/demonstrate_test_database.py queries
```

These helper paths are local review artifacts, not committed or portable prerequisites. At this initial stage no operational helper entry point had run or connected to a database. Later conversation approvals/diagnostics do not retroactively change that dated preparation statement; see the current-status reconciliation for missing subsequent runtime evidence. Offline tests are not live runtime verification. The allowlist depends on Antonia correctly confirming the new test reference; a URL alone cannot prove a project’s business purpose. No passwords should be entered until that confirmation and a separate execution approval.

Historical PR status: Milestone 2 PR #3 merged at 3a41dbe; Milestone 3 PR #5 merged at 65f0387. Milestone 4 PR #6 was open at the last verified status on December 2, and the public website remains a separate milestone-4 deployment. No new PR status or deployment check was performed for this edit.


## Test-project creation and personal Dashboard observations — December 5, 2026

**Evidence source:** Antonia reported creating the separate free Supabase project `bsad6153-m2-isolated-test`. She reported that it is Healthy, located in East US (Ohio), and has no GitHub repository connected. These are user-reported observations, not an independent Codex Dashboard inspection or database verification. No project reference, credentials, or connection string were provided or read.

| Stage | Antonia’s observation | What this establishes |
|---|---|---|
| Project creation form | “Grant API access to new tables automatically” was unchecked. | Creation-form evidence of the selected automatic-access option; not a separate post-creation recheck of default privileges or that setting. |
| After creation, Dashboard | Enable Data API was OFF. | Personal post-creation verification of the displayed Data API toggle. |
| After creation, Dashboard | “No schemas can be queried.” | Personal post-creation verification of the displayed Dashboard message; not an executed API/SQL probe. |

Project creation is complete according to Antonia. The schema, roles, passwords, imports, comparisons, and query demonstrations have not been performed by Codex for this new project. Do not relabel historical production results as results from this test project. Production, Render, and the other milestones remain outside the demonstration scope.

**Next step, pending approval:** check the test project name/reference in its SQL Editor; run a read-only name-conflict preflight; if clear and separately authorized, apply exact original `db/schema.sql` and `db/roles.sql` in that order, each in its own transaction. Stop on any conflict or error without dropping objects or automatically retrying. Do not configure passwords or run the helpers until those separate steps are approved.

## Personal isolated-project preflight — December 5, 2026

Antonia reported personally completing the read-only preflight in `bsad6153-m2-isolated-test` at approximately **18:27 Colombia time (23:27 UTC)** on December 5, 2026. Codex records her supplied results; it did not connect to the project or execute the preflight.

| Check | Reported result |
|---|---|
| setup_role | postgres |
| igac_exists | false |
| loader_exists | false |
| reader_exists | false |
| anon platform role | Exists |
| authenticated platform role | Exists |

The reported results establish that the expected schema and custom-role names were unused at that preflight time, and the required platform roles existed. They do not establish successful schema creation, role creation, passwords, or imports. Antonia will manually execute the unchanged original schema next and confirm its result. Schema execution and all subsequent database operations remain unverified at this point. No credentials were provided or read.

## Personal schema execution — December 5, 2026

Antonia reported manually executing the complete original `db/schema.sql` from commit `c38d6ba` in the isolated `bsad6153-m2-isolated-test` Supabase project at approximately **18:35 Colombia time (23:35 UTC)** on December 5, 2026. The SQL Editor displayed **“Success. No rows returned.”**

This is Antonia’s personal execution evidence, recorded by Codex without a database connection or independent SQL execution. It supersedes the earlier pending schema-execution status. The reported success does not replace separate inspection of the created tables, keys, constraints, and permissions. Role-script execution, password configuration, imports, and repeat-load verification remain pending. The original SQL files remain unchanged, and no production credentials were provided or read.

## Personal role execution and Table Editor check — December 5, 2026

Antonia reported manually executing the original `db/roles.sql` in `bsad6153-m2-isolated-test` at approximately **18:37 Colombia time (23:37 UTC)** on December 5, 2026. The SQL Editor displayed **“Success. No rows returned.”** At approximately **18:38 Colombia time (23:38 UTC)**, she personally confirmed that Table Editor displayed **buildings**, **cadastral_snapshots**, and **parcels** under schema **igac**.

These are Antonia’s personal execution and visual observations, documented by Codex without a database connection. They supersede the pending role-script execution status, but do not establish row counts, complete constraint correctness, or effective permissions. Those checks require the separately proposed read-only verification. No populated-table observation is claimed. Password configuration, imports, and idempotency tests remain unperformed in this isolated project.


## Offline helper hardening — December 5, 2026

Codex added a shared hidden-input function to the temporary helpers: it refuses redirected stdin/stderr and converts Python’s GetPassWarning into an exception before the echoed-input fallback. Both the project-reference and setup-URL prompts use it. The operational helper entry points have not run; no test credentials have been configured and no database has been connected.

Codex executed **13 offline safety tests**, all passing (0 failures/errors, 0.004 seconds), with synthetic strings and mocked prompts. They cover redirected input/output, getpass fallback rejection, hidden-value non-disclosure, empty input, mismatched project/role, required TLS and stronger modes, wrong host/port/options, rejection of a production-style working directory, private non-overwriting evidence creation, raw-error suppression, and interruption without retry. The suite blocks socket connect calls; it does not invoke helper main functions, SQL, or the loader. Python AST syntax checks also passed. These tests do not verify actual Supabase authentication, SCRAM/password setup, permission correctness, provider logs, or import/idempotency behavior.

A copyable read-only verification script was prepared outside Git at `/private/tmp/bsad6153-m2-helper-review/verify_test_setup.sql`. It has not been executed. Its transaction rolls back on normal completion; if SQL Editor stops on an error, stop and explicitly roll back before further work. It inspects only the isolated project’s source tables and permission metadata, not password fields. Actual results must be supplied and reviewed before credential setup or imports.

## Additional personal read-only checks — December 5, 2026

Antonia reported personally completing these checks in `bsad6153-m2-isolated-test`. Codex records the supplied results without a database connection or independent execution. Times are approximate observations in Colombia (UTC−5).

| Colombia time, December 5 | UTC | Personally reported result |
|---|---|---|
| 18:50 | December 5, 23:50 | Both roles have schema USAGE and database CONNECT; schema CREATE and database CREATE are denied. |
| 18:53 | December 5, 23:53 | Snapshots 0, parcels 0, buildings 0; 3 primary keys and 2 foreign keys. |
| 20:29 | December 6, 01:29 | 4 UNIQUE constraints and 6 valid audit columns. |
| 20:33 and 20:35 | December 6, 01:33 and 01:35 | Across all three tables, app_reader: SELECT true, INSERT false, UPDATE false, DELETE false. igac_loader: SELECT true, INSERT true, at least one column UPDATE true, DELETE false. |

The two permission observations are recorded together because the supplied evidence does not assign each individual result to one of those two times. Counts of keys and UNIQUE constraints do not alone verify every constraint definition. “At least one column UPDATE” is not confirmation that only the intended columns are writable. Role attributes, memberships, exact column-permission coverage, and shared privileges remain pending unless separately confirmed. No TRUNCATE, REFERENCES, TRIGGER, sequence, unrelated-object, or actual denied-write result is inferred from these observations. The empty counts are not import evidence. No passwords or production configuration were supplied or read.


Remaining checks prepared after Antonia’s 20:35 observation: role attributes, direct memberships, exact effective column UPDATE permissions, table-level UPDATE/TRUNCATE/REFERENCES/TRIGGER, relevant shared schema/database grants, and IGAC sequence permissions. The read-only SQL is a proposal, not executed evidence, and does not inspect every unrelated platform object. The existing helper checks remain scoped: they confirm some column UPDATE access for the loader, not the exact column allowlist; the proposed manual SQL supplies that missing comparison before any password configuration. The complete credential-helper pair is provided for review, including the fail-closed hidden-input correction. No operational helper has run; the previous 13 offline tests are not evidence of live authentication or password setup.

## Consolidated check and administrative memberships — December 5, 2026

Antonia reported executing the consolidated verification at approximately **20:46 Colombia time (December 6, 01:46 UTC)**. Checks 02 and 04–09 passed, including PASS (shared) for PUBLIC grants. Check 03 reported two membership links and FAIL under the original no-memberships rule. Check 01 was outside the visible screenshot and is not recorded as visually verified.

At **20:50 Colombia time (December 6, 01:50 UTC)**, Antonia personally ran the membership diagnostic and reported two rows: member **postgres**, granted roles **app_reader** and **igac_loader**, respectively; **admin_option true** and **inherit_option false** for both. The grantor appeared to be **supabase_admin**, but this is tentative pending a complete result. **set_option was outside the screenshot and remains unverified.**

These links run from the setup administrator to the restricted roles, not from the restricted roles to an administrator role. They therefore do not give app_reader or igac_loader the privileges of postgres. ADMIN permits the member to manage that role’s membership; INHERIT false prevents automatic inheritance through that membership. The observed direction is consistent with administrative management of newly created roles, but this evidence alone does not prove precisely which platform operation created the links. SET behavior must be read from the complete results. Neither membership should be revoked based on the earlier blanket failure.

The initial consolidated rule was overly restrictive: it rejected any membership involving either role, including administrator-held memberships that do not expand the restricted role’s own privileges. The corrected policy requires exactly two scoped links: postgres holds each restricted role with ADMIN true and INHERIT false, with grantor confirmed as supabase_admin. SET is reported separately for review rather than silently assumed. Any membership received by a restricted role, any other member/grantor, unexpected options, missing link, or extra link is flagged for review. The corrected check is proposed, not executed; the apparent grantor and missing SET options are not upgraded to confirmed facts.

No role grants were revoked or changed. No credentials were configured and no import was executed. These observations are Antonia’s reported evidence, not live checks performed by Codex.

## Personal final membership verification

Antonia subsequently reported personally executing the corrected final membership check in `bsad6153-m2-isolated-test`. Both rows returned **“PASS: administrative links.”** The matching rows are postgres holding app_reader and igac_loader, with grantor supabase_admin under the final check’s conditions. Both have **ADMIN true, INHERIT false, and SET false**. These complete results supersede the earlier tentative grantor and unseen SET option. A separate execution timestamp was not supplied for this final check and is not invented.

The initial FAIL came from an overly restrictive rule that rejected every membership involving either restricted role. The corrected check requires exactly the two expected administrative links and flags missing or unexpected links/options. These administrator-held memberships do not give either restricted role postgres privileges; INHERIT false and SET false prevent automatic inheritance and role switching through these links, while ADMIN permits membership administration. Neither membership was revoked. This is scoped membership verification, not a full audit of every platform privilege.

Codex documented Antonia’s supplied results without a database connection. Preparation of an isolated original-code checkout and Python environment is the next approved stage. Credential-helper execution, password configuration, imports, production changes, and Git commit/push remain unapproved.

## Personal isolated-checkout and environment preparation

Antonia reported completing the guided local preparation in `/private/tmp/bsad6153-m2-demo-jT51bQkL/repo`: cloning the repository, checking out original commit `c38d6baf73f54dd87b9ce74bdf8311eafcef5e77` in detached-HEAD mode with a clean working tree, and creating an isolated `.venv` that reported **Python 3.12.10**. Separate completion times for these earlier steps were not supplied.

She reported successful installation of the original project’s requirements at **21:48 Colombia time on December 5, 2026 (December 6, 02:48 UTC)**. `pip check` returned **“No broken requirements found.”** These are Antonia’s reported local results, not commands executed or independently reproduced by Codex. They establish installation and dependency compatibility in that environment, not database connectivity, password configuration, import success, or complete database reproduction. No exact installed-version inventory or installation duration was supplied and none is inferred.

At **21:50 Colombia time on December 5, 2026 (December 6, 02:50 UTC)**, Antonia reported the local safety-check output: **“PASS: .env is absent.”**, followed by `.env` and `.venv/` from `git check-ignore`, and **“## HEAD (no branch)”** with no modified or untracked files. This records absence of a `.env` file or symlink at that check, Git ignore coverage for the planned environment file and virtual environment, and a clean detached checkout. It does not establish database isolation or credentials/connectivity. Codex documented these supplied results without reading credential values or connecting to Supabase.

At **21:52 Colombia time on December 5, 2026 (December 6, 02:52 UTC)**, Antonia reported completing the instructed `unset` commands in the dedicated Terminal session and receiving **“Inherited database settings cleared in this Terminal session.”** This records her reported shell preparation; the confirmation message alone is not an independent inspection of all environment settings. No credential values were displayed or supplied. No saved files, passwords, database settings, or production resources were changed by those shell commands. A local-only preflight is proposed next, with credential-helper execution and imports still awaiting explicit approval.

At **21:55 Colombia time on December 5, 2026 (December 6, 02:55 UTC)**, Antonia reported that Step 8 returned all four PASS messages: isolated checkout/original files verified; interactive Terminal and absent database environment variables; no default PostgreSQL connection files found; and absent `.env` with valid helper syntax. The final message stated **“No credentials requested, helpers executed, or database connections made.”** These are her reported local preflight results, not independent execution by Codex. Syntax parsing does not establish successful helper operation, authentication, password setup, or database imports. Confirmation of the isolated project and private credential preparation are next; password configuration and imports remain subject to explicit approval.

## Personal Step 9 confirmations — December 6, 2026

On December 6, Antonia confirmed the project name **bsad6153-m2-isolated-test**, region **East US (Ohio)**, availability of its Project Reference ID, and Session pooler on port **5432**. She also confirmed that the isolated test project’s database password is available privately and the dedicated Terminal window remains open. No exact confirmation time was supplied. No reference, host, URL, or password value was provided to or accessed by Codex.

Because work resumes on a new day, a fresh local preflight is proposed before credential entry: confirm the original isolated checkout and implementation files, Python version, helper presence/syntax, absent `.env`, cleared connection variables, interactive Terminal, and absence of default PostgreSQL configuration files. Syntax parsing alone does not prove helper contents unchanged or runtime safety. The target project should also be reconfirmed in the Dashboard. These checks do not authorize any credential-helper execution, password change, import, or production access. Previously reported database checks are not automatically repeated or presented as current live verification.

## Personal Step 10 recheck — December 6, 2026

At **11:20 Colombia time (16:20 UTC)** on December 6, 2026, Antonia reported that all four local recheck items returned PASS: original checkout and Python 3.12.10 verified; interactive Terminal and absent connection variables; absent `.env` and default PostgreSQL configuration; helper files present with valid syntax. She reported that no credentials were requested and no database connections were made.

Codex records these as Antonia’s supplied local results, not independently reproduced checks. They do not establish current live database permissions, helper authentication, password configuration, or import success. Step 11 presents credential-configuration instructions for review only; execution and test-role password changes remain subject to Antonia’s explicit approval, and imports remain a separate later stage. No production credentials were supplied or accessed.


## AI decision evidence reviewed — December 11, 2026

The original PR #3 Direct/Read/Verify/Decide log records Antonia accepting the three-table design, JSON geometry, preservation of distinct building source IDs, restricted roles and leaving shared PUBLIC TEMPORARY unchanged. It also records her approval of correcting an invalid permission diagnostic. These are personal approvals and an actual diagnostic correction, not proof of a rejected or changed schema suggestion.

The accessible conversation records her later instruction to explain JSON versus PostGIS and preserve distinct source IDs. She explicitly reported on December 11 that she does not remember an original rejected design suggestion. No specific original AI schema proposal and personal rejection/change could be established from the reviewed evidence; the reviewed commit history also does not establish that missing interaction. This is not a claim that every conversation on every service was searched.

The present-day review is complete: Antonia chose to retain JSON geometry for the current relational-count pilot. Her exact explanation is recorded below. This is a later design reaffirmation, not evidence that she rejected an AI schema suggestion during the original milestone. No schema migration was requested or performed.

## AI Review Log — documentation reconciliation, December 11, 2026

**Direct:** Antonia requested a review of conversation/log evidence for her own design decisions and authorized corrections to the four pending documentation files. She required preservation of historical evidence and no changes to Milestone 6 or production.

**Read:** Codex reviewed the available conversation, original PR #3 AI Review Log retrieved during the audit, historical source/commit records and the four draft documents. Antonia previously approved the documentation approach and reported that she does not remember a specific original rejected schema suggestion. Her response to the new design question was pending at that stage and is recorded below; no final personal approval of the latest six-file documentation/evidence diff is claimed.

**Verify:** Local comparisons checked question provenance, repository-relative links and whitespace. The update distinguishes historical production results, personal isolated-project observations, preparation/approvals and missing execution evidence. No SQL, imports, model calls, credential inspection or helper execution was performed. Later deployment information is recorded as previously reported evidence, not a fresh availability check.

**Decide:** Preserve original tests/counts/notes, Assignment 4.3 and baseline; clarify historical role/deployment scope and current gaps. Retain the missing rejected-schema example explicitly. Await Antonia's own present-day design reasoning and separate approval for any test reconnection, import, recording, staging or publication.


## Personal design decision — subsequent review, December 11, 2026

**Context:** Codex presented the current choice between retaining JSON for relational queries and planning PostGIS for a concrete spatial-analysis need. Antonia supplied the following decision in her own words. This is a subsequent review, not an original Milestone 2 rejection or evidence of a historical schema change.

> Prefiero mantener JSON porque las preguntas que queremos responder actualmente no requieren calcular distancias ni realizar análisis geográficos. Considero que implementar PostGIS en este momento añadiría complejidad innecesaria al proyecto.
>
> Entiendo que esta decisión limita las consultas espaciales que podemos realizar, pero si en el futuro surge una necesidad concreta, podríamos considerar PostGIS.
>
> Por ahora, prefiero mantener una base de datos sencilla que responda a las necesidades actuales del proyecto.

**Outcome:** Retain the existing JSON representation and its documented spatial-query limitations. Reconsider PostGIS only for a defined future requirement. No database objects, records, loader logic or original historical evidence were changed. The absence of evidence for an original rejected AI schema suggestion remains disclosed; this later decision is not presented as proof of that requirement's historical completion.

### AI Review Log — subsequent design decision

**Direct:** Antonia asked Codex to record her decision as a subsequent review and continue preparing pending Milestone 2 evidence without modifying production. **Read:** she considered the explained JSON/PostGIS trade-off and supplied the exact reasoning quoted above. **Verify:** the current five SQL questions use relational filters, joins and counts, not spatial distance/intersection functions; no new SQL was executed. **Decide:** keep JSON for the current scope, accept its spatial-query limits and defer PostGIS until a concrete need arises. This decision is complete; new isolated imports, SQL measurements, screencast and publication remain separate pending work.


## Personal role-attribute verification — December 11, 2026

Antonia reported personally executing the prepared read-only metadata queries in the SQL Editor of bsad6153-m2-isolated-test, after visually confirming the project name. Results: connected_role = postgres; database_name = postgres; igac_schema_exists = true. Both app_reader and igac_loader exist and have can_login = true. For both roles, superuser, database creation, role creation, replication, BYPASSRLS and privilege inheritance were all false. No exact execution time was supplied.

These results close the previously unverified role-attribute item for this isolated project at the reported check. They do not verify passwords, current direct pooler connections, all effective grants or imports. The generic database name postgres does not identify a Supabase project; target identity additionally relies on Antonia's visual Dashboard confirmation. Codex recorded her supplied results without making a connection or executing SQL. Earlier screenshot limitations remain historical evidence, not the current role-attribute status.


## Isolated import failure and proposed RLS correction — December 11, 2026

Two separately authorized loader invocations used the original c38d6ba code and original saved download. The first returned a generic failure; the second used a temporary exception observer without changing the loader. It recorded InsufficientPrivilege / SQLSTATE 42501 at ingest/load.py line 141 in upsert(), on cadastral_snapshots; the exception propagated through load() line 156 and main() line 206. No idempotency rerun or successful first load is claimed.

Subsequent read-only metadata inspection found relrowsecurity = true on all three original tables, relforcerowsecurity = false, owner postgres, and no policies in pg_policies for igac. Table/column GRANT checks alone had missed this separate enforcement layer. With RLS enabled and no applicable policy, restricted-role row access is default-deny; this is the identified blocking condition consistent with the captured 42501. How/when RLS was enabled is not established. Non-executing EXPLAIN and SELECT parameter-adaptation tests had passed but did not prove that an actual INSERT was permitted. [PostgreSQL RLS documentation](https://www.postgresql.org/docs/current/ddl-rowsecurity.html).

Counts were separately checked as the owner using a read-only transaction with rollback, avoiding misleading empty results from restricted-role RLS filtering: cadastral_snapshots 0, parcels 0, buildings 0. The saved owner verification time is 2026-12-12 UTC (December 11 in Colombia). These are new isolated-test observations, not alterations to original Milestone 2 results. Failed inserts may consume identity sequence numbers even when table changes roll back; no sequence reset is proposed and future generated IDs need not begin at 1.

The approved next preparation is a nine-policy SQL proposal, outside Git at /private/tmp/bsad6153-m2-safe-setup/009_isolated_m2_rls.sql. It is NOT APPLIED. It retains RLS and existing grants: one SELECT policy per table for app_reader/igac_loader, one INSERT policy per table for igac_loader, and one UPDATE policy per table for igac_loader. No DELETE or PUBLIC policy, BYPASSRLS, role/grant change or source-data modification is proposed. Existing column UPDATE permissions still apply. The permissive predicates allow the already-authorized roles to operate on all rows of these pilot tables; they are not per-user ownership controls.

Static inspection verified nine policies and compatibility with the loader's INSERT ... ON CONFLICT DO UPDATE, its existing-row comparisons and its SELECT ... FOR UPDATE. This is not database syntax execution, applied-policy verification or a successful import. Separate approval is required before policy application; any later loader attempt and idempotency test also require authorization. Production and Milestone 6 remain excluded.

### Sanitized evidence inventory

The new isolated attempt artifacts are outside Git under the temporary checkout's evidence directory: first_load_failure.json, first_load_before.json, first_load_readonly_diagnostic.json, driver_readonly_diagnostic.json, controlled_retry_exception_metadata.json, security_metadata_after_42501.json and owner_counts_after_failed_retry.json. The exception observer records only allowlisted source locations, exception classes, SQLSTATE and table labels, never exception messages, connection strings or SQL parameters. Earlier evidence remains preserved; private credential files are not publication evidence. These temporary files must be reviewed and explicitly selected/sanitized before any later publication; no new permanent evidence artifact is claimed here.

**AI Review Log addendum:** Antonia authorized each isolated attempt and read-only diagnostic, then approved preparing (not applying) nine RLS policies. Codex identified the missing RLS layer and prepared the SQL without changing original code, grants, source records, production or Milestone 6. Antonia's policy review/application approval and successful import evidence remain pending. No personal result or decision is invented.


## Applied isolated RLS correction — December 11, 2026 (Colombia)

After Antonia's separate approval, Codex applied only the nine reviewed RLS policies to bsad6153-m2-isolated-test. The applied SQL SHA-256 is 0e377313160cbf6997813824f6006df670b34620bca865a137725f6040e0b69d. The SQL file retains its original proposed/NOT APPLIED comment as historical content; this section and rls_application_verified.json record its later applied status without changing that fingerprint.

Before the commit, checks confirmed the expected restricted roles and memberships, exact existing column UPDATE permissions, table grants, three RLS-enabled owner tables, absence of policies and zero source rows. The controlled runner executed the approved SQL body in a transaction and delayed COMMIT until independent checks confirmed exactly nine policies, the expected roles/commands/predicates, unchanged object/column/schema grants, unchanged RLS flags and empty source tables. Commit completed successfully; post-commit metadata checks also passed.

| Table scope | app_reader | igac_loader |
|---|---|---|
| All three original igac tables | SELECT policy; no INSERT/UPDATE/DELETE table privilege or writable-column grant | SELECT/INSERT policies; UPDATE policy constrained by the original column grants; no DELETE privilege/policy |

RLS remains ON for all three tables. No PUBLIC, DELETE or ALL policy was added; no GRANT, REVOKE, role attribute, source schema or source-record change was made. Both restricted direct connections passed role/TLS checks and could execute SELECT; counts remained snapshots 0, parcels 0, buildings 0. INSERT/UPDATE capability is established here from the verified policy/grant configuration, not a new successful write test. Client-to-pooler TLS was active; backend TLS was reported inactive, so no end-to-end encryption claim is made.

The private sanitized record rls_application_verified.json stores the actual UTC start/finish times, nine policy definitions, pre/post counts and confirmed commit. Earlier failed-attempt evidence remains unchanged. The original loader and SQL source hashes remain unchanged. Production and Milestone 6 were not accessed or modified. The loader was not executed during this policy application; a separately authorized new load, successful baseline, idempotency run and five original queries remain pending.

**AI Review Log addendum:** Antonia approved the nine-policy change only in the isolated project and required pre/post verification before commit. Codex executed and verified that scoped change, preserved RLS/GRANT boundaries and recorded the measured outcome. This is a new isolated-environment correction, not a retroactive change to the original Milestone 2 implementation or tests. No personal execution by Antonia, successful import or idempotency result is inferred.


## Successful isolated loads and five original queries — final December 11 update

The [permanent verification report](milestone_2_verification.md) and [machine-readable evidence](evidence/milestone_2_verification.json) now preserve the completed new execution. All execution UTC dates are December 12; the corresponding Colombia dates are December 11. Original November tests and the December 5–6 personal reports remain separately identified.

- **First successful load:** completed December 11 at 20:41:33 Colombia / 2026-12-12T01:41:33.978803+00:00. Counts 1 snapshot, 500 parcels, 1,218 buildings; matched/unmatched 422/78. Snapshot ID 3 reflects possible identity consumption by failed attempts, not duplicate rows.
- **Idempotency run:** verified December 11 at 20:44:19 Colombia / 2026-12-12T01:44:19.249965+00:00. One invocation; loader process 2.580 seconds; zero inserted/updated and 1/500/1,218 unchanged. All saved primary keys, first_seen_at, last_updated_at and full-row hashes matched; baseline files byte-identical, SHA-256 d191ee3ae0618fca8c719d08798437c2987e277bbc7f23fa819be7989b624d5f. No assertion is made that internal sequence counters stayed unchanged.
- **Five queries:** finished 2026-12-12T01:44:21.691038+00:00, December 11 at 20:44:21 Colombia. All original questions succeeded as app_reader with short timeouts, UTC and READ ONLY/REPEATABLE READ plus rollback. Results: Q1 Pasto/August 31 release; Q2 500 rows/1,218 buildings/max 21; Q3 422/78; Q4 325 repeated codes/796 omitted distinct records; Q5 995/223 categories. Complete returned rows and exact SQL are permanent in the JSON, including Q2's 500 rows.

The original source/download files, failures, permission diagnosis and original grades/evidence in other milestones remain unchanged. The sanitized JSON is a derived publication artifact: original temporary files were not edited, and hashes identify their preserved content. Full local per-record audit baselines are not copied into Git; their digests and comparison outcomes are preserved. Licensed query outputs include IGAC attribution, CC BY-SA 4.0 and project-change notices.

### Final requirement review and honest gaps

| Requirement | Status and evidence |
|---|---|
| Session Pooler and restricted connections | Completed new direct role/TLS verification in isolated project; no end-to-end TLS claim. |
| Empty DATABASE_URL template | Original .env.example remains a placeholder; real credentials excluded. |
| scripts/check_db.py | Original script exists; no new exact-script transcript. Direct connection evidence is not relabelled as its execution. |
| Three related source tables, types, keys, constraints, audit columns | Original schema retained; personal metadata reports and new checks recorded. No source schema change. |
| ER and design trade-off | Original docs/schema.md diagram/explanations retained; JSON/PostGIS trade-off and Antonia's subsequent reasoning documented. New diagram rendering was not performed. |
| Loader, 500 main records, parameterization, idempotency | Completed new original-code load and full-row/ID/audit comparison in isolated project. |
| Five SQL questions, JOINs, GROUP BY, time filter, surprising result | Original SQL unchanged; all five new results saved. |
| AI Review Log and personal decisions | Original accepted choices retained, exact later JSON decision and updated logs recorded. No original rejected schema suggestion established. |
| Data API / automatic exposure | Personal OFF/“No schemas can be queried” report; automatic access unchecked in creation form only, not a new post-creation setting verification. |
| Screencast, final personal review, publication and Canvas | Pending; no link, personal approval, new PR or Canvas submission invented. |

### AI Review Log — completed isolated verification and permanent evidence

**Direct:** Antonia separately approved private isolated credentials, each attempted load, read-only diagnostics, nine RLS policies, a new successful load, one idempotency run and the five original queries. She then authorized permanent documentation and publication preparation, but no commit/push yet.

**Read:** Antonia provided her own JSON decision and personally reported the isolated Dashboard, schema/role execution, attributes and preparation observations. Codex performed the automated new verification; her approval to execute does not mean she personally ran those commands. Review of this final documentation/evidence diff and screencast remains pending.

**Verify:** The new evidence records both failures, captured 42501, RLS without policies, owner-confirmed empty counts, transactional policy correction preserving grants, two successful loads and complete original SQL output. Original code/download hashes and failed evidence are preserved. No new database calls, ingestion or model requests were made to write the permanent report. Link, whitespace, credential and history scans are static checks, not new live application tests.

**Decide:** Preserve all historical results and limitations; keep JSON based on Antonia's later review; retain RLS and original column restrictions. Publish only sanitized data-derived evidence with attribution after separate approval. Missing historical rejected-schema evidence, exact-script check_db output and submission items remain disclosed. No production/Milestone 6 change, new human judgment or completed screencast is claimed.
