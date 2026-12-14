# Milestone 2 — Subsequent Isolated Verification

**Executed December 11, 2026, Colombia time (December 12 UTC).** This is new evidence, not a replacement for the original November results. [Permanent machine-readable results](evidence/milestone_2_verification.json) · [Historical brief](milestone_2_implementation.md) · [Follow-up chronology and AI Review Log](milestone_2_followup.md).

## Scope, implementation and attribution

- Tested original implementation: [`c38d6baf73f54dd87b9ce74bdf8311eafcef5e77`](https://github.com/Antoniahenaot/bsad6153-henao/commit/c38d6baf73f54dd87b9ce74bdf8311eafcef5e77). Original schema, roles, loader, query and dependency files were checked by SHA-256 and were not edited.
- Target: separate Supabase project **bsad6153-m2-isolated-test**, visually confirmed by Antonia. Connection references were pinned locally and reader/loader destinations matched. Database name `postgres` alone is not project identification. Production, Render and Milestone 6 were excluded.
- Codex executed the approved new connections, diagnostics, policy transaction, loads and five queries. Antonia personally reported the project/settings, original schema/role executions, Table Editor checks, role attributes and the later JSON decision. Her approvals are not represented as personal execution of the automated tests.
- Original saved run: `20261109T062536Z-9fp_q80e`, release August 31, 2026. Existing raw pages were reused read-only; no new API download occurred. All 31 JSON input files were fingerprinted. The small published sample is not sufficient to reproduce a 500-parcel load.

## Environment and connection evidence

A new temporary local clone checked out c38d6ba detached, used Python **3.12.10** and a fresh virtual environment, installed the original pinned requirements and passed `pip check` with “No broken requirements found.” Original loader validation returned **500 parcels, 1,218 buildings, 422 matched parcels and 78 without returned matches** in EPSG:3857. The sandboxed package installation first encountered DNS restrictions; the permitted network-enabled install succeeded. No runtime is invented for installation or the first loader itself.

Both restricted Session Pooler logins passed expected-role verification on port **5432**, using explicit TLS configuration. Client-to-pooler TLS was active; PostgreSQL reported backend TLS inactive. This is not end-to-end encryption evidence. Local configuration files used mode **600** and were Git ignored; they are excluded from this follow-up. The setup password was not copied into the restricted-role `.env`.

The original `scripts/check_db.py` exists and its logic was reviewed, but a new invocation of that exact script was not performed: direct driver checks supplied the role/TLS evidence instead. No original dated script transcript is claimed. Its raw failure output should not be shown unreviewed in a recording.

## Failure, diagnosis and bounded correction

| Event | Actual evidence |
|---|---|
| Initial load attempt | One invocation failed; its generic handler hid the exception. Saved failure timestamp: `2026-12-12T01:26:55.924744+00:00`. |
| Separately approved diagnostic attempt | Failed at `upsert()`, `ingest/load.py:141`, table `cadastral_snapshots`: **InsufficientPrivilege, SQLSTATE 42501**. |
| Read-only diagnosis | RLS ON on all three tables; no policies; expected table/column grants. Non-executing EXPLAIN and SELECT adaptation tests passed but did not establish successful writes. |
| Actual empty-state confirmation | Owner SELECT counts confirmed **0/0/0**, independently of restricted-role RLS filtering. |
| Correction | Nine policies applied only in the test project, with RLS retained, original grants unchanged and pre/post verification before commit. Completed `2026-12-11 20:39:55` Colombia / `2026-12-12T01:39:55.326225+00:00` UTC. |

When RLS is enabled without applicable policies, row access is default-deny even if GRANT permits the operation. The initial preflight checked grants but omitted this separate layer. How/when RLS was enabled is unknown. [PostgreSQL explanation](https://www.postgresql.org/docs/current/ddl-rowsecurity.html).

Applied SQL fingerprint: `0e377313160cbf6997813824f6006df670b34620bca865a137725f6040e0b69d`. The original temporary script's proposed/NOT APPLIED comment was preserved; the later committed application is recorded separately. RLS correction does not retroactively change the original Milestone 2 schema.

### Applied policy statements — reference only, not instructions to reapply

The complete temporary script also required the expected setup role, role attributes, three owned RLS-enabled tables, no existing policies, existing grants and empty source tables. Its runner independently checked exact policy definitions and unchanged ACLs before commit. These are the nine CREATE POLICY statements from that reviewed script:

```sql
CREATE POLICY m2_select ON igac.cadastral_snapshots
    AS PERMISSIVE FOR SELECT TO app_reader, igac_loader
    USING (true);

CREATE POLICY m2_insert ON igac.cadastral_snapshots
    AS PERMISSIVE FOR INSERT TO igac_loader
    WITH CHECK (true);

CREATE POLICY m2_update ON igac.cadastral_snapshots
    AS PERMISSIVE FOR UPDATE TO igac_loader
    USING (true) WITH CHECK (true);

CREATE POLICY m2_select ON igac.parcels
    AS PERMISSIVE FOR SELECT TO app_reader, igac_loader
    USING (true);

CREATE POLICY m2_insert ON igac.parcels
    AS PERMISSIVE FOR INSERT TO igac_loader
    WITH CHECK (true);

CREATE POLICY m2_update ON igac.parcels
    AS PERMISSIVE FOR UPDATE TO igac_loader
    USING (true) WITH CHECK (true);

CREATE POLICY m2_select ON igac.buildings
    AS PERMISSIVE FOR SELECT TO app_reader, igac_loader
    USING (true);

CREATE POLICY m2_insert ON igac.buildings
    AS PERMISSIVE FOR INSERT TO igac_loader
    WITH CHECK (true);

CREATE POLICY m2_update ON igac.buildings
    AS PERMISSIVE FOR UPDATE TO igac_loader
    USING (true) WITH CHECK (true);
```

SELECT policies apply only to app_reader and igac_loader; INSERT/UPDATE only to igac_loader. Existing column UPDATE grants remain the limiting boundary. No DELETE/PUBLIC/ALL policy, BYPASSRLS, GRANT or role change was added. `USING (true)` is access to all rows for the stated roles, not per-user ownership isolation. No new denied-DELETE execution is claimed; denial is established from the verified grant/policy configuration.

## First successful load and idempotency comparison

| Table | First successful load: inserted or updated | Second successful load: inserted or updated | Unchanged on second load | Final count |
|---|---:|---:|---:|---:|
| cadastral_snapshots | 1 | 0 | 1 | 1 |
| parcels | 500 | 0 | 500 | 500 |
| buildings | 1,218 | 0 | 1,218 | 1,218 |

First successful attempt completed **2026-12-11 20:41:33 Colombia**, `2026-12-12T01:41:33.978803+00:00` UTC. The recorded interval includes wrapper preflight and verification, not just loader execution. Snapshot ID was **3**; failed inserts can consume identity numbers despite rollback. No sequence was reset.

Idempotency was confirmed **2026-12-11 20:44:19 Colombia**, `2026-12-12T01:44:19.249965+00:00` UTC. The second loader process took **2.58 seconds**. The wrapper first confirmed the database still matched the first-load baseline, then invoked the original loader exactly once. Every saved primary key, first_seen_at, last_updated_at, per-row full-content hash and ordered table hash remained identical; **no differences or duplicate rows** were detected. This comparison does not claim that internal identity sequence counters stayed unchanged.

The before/after baseline files are byte-identical, SHA-256 `d191ee3ae0618fca8c719d08798437c2987e277bbc7f23fa819be7989b624d5f`. They remain protected local artifacts; their digests and comparison outcomes are permanent in the JSON record. The original generic `controlled_retry_after.json` filename belongs to the successful post-RLS attempt, not the earlier failed diagnostic. A clearly named byte-identical copy was preserved; no earlier evidence was overwritten.

## Five original SQL queries — actual read-only results

Executed as **app_reader** in a **REPEATABLE READ READ ONLY** transaction, with UTC, 10-second statement timeout, 2-second lock timeout and unconditional rollback. Source SHA-256: `474541953b2637c6d928e0bf2a4585ad90439aa341485b14f7de1967b1786581`. All five returned nonempty results. Their exact SQL, complete returned rows, columns and UTC measurement times are in the [JSON evidence](evidence/milestone_2_verification.json).

| Query | Actual result |
|---|---|
| Q1: municipality/release and time filter | Pasto `52001`; release `2026-08-31`; fetched `2026-11-09T06:25:36.002791+00:00`. |
| Q2: buildings per parcel | 500 rows; 1,218 building records total; maximum 21 per parcel. All 500 rows are preserved in the JSON. |
| Q3: parcel-building matching | 422 matched; 78 without returned matches. Vacancy remains unknown. |
| Q4: repeated building codes | 325 repeated codes; keeping one row/code would omit 796 distinct source records. This is the documented surprising finding, not proof those records are errors. |
| Q5: categories | 995 CONVENCIONAL; 223 NO CONVENCIONAL. Categories do not establish occupancy or safety. |

Query phase: `2026-12-12T01:44:19.251468+00:00` to `2026-12-12T01:44:21.691038+00:00` UTC (**2026-12-11 20:44:21 Colombia** at completion). Final source-data capture still matched the original successful baseline. Original source/download hashes and previous failure evidence remained unchanged.

## Reproduction scope and commands

These are commands for a separately approved, correctly configured isolated checkout, not an instruction to run again on the populated project:

```sh
git clone --no-checkout https://github.com/Antoniahenaot/bsad6153-henao.git repo
cd repo
git checkout --detach c38d6baf73f54dd87b9ce74bdf8311eafcef5e77
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -B ingest/load.py --validate-only /absolute/path/to/original-saved-run
# After target/role/TLS/permissions/RLS checks and separate write approval:
python -B ingest/load.py /absolute/path/to/original-saved-run
# After saving full before/after evidence and separate repeat approval:
python -B ingest/load.py /absolute/path/to/original-saved-run
```

Antonia had manually applied the exact original schema and role files in the isolated project earlier. Those files expect unused names and must not be reapplied over existing objects. Private role configuration and nine RLS policies were then separately reviewed and approved. A missing temporary folder does not mean the database is empty. The temporary wrappers supplied safeguards and comparisons; they are not committed application requirements or automatically available in a new clone.

This completes the described **staged isolated Milestone 2 reconstruction**: original scripts manually applied earlier, fresh local environment, connection/permission checks, an environment-specific RLS correction, original download validation, two successful loads and five queries. It is not an uninterrupted fresh deployment from this follow-up commit, a fresh API ingestion, reproduction of the later scheduled pipeline, or a production/deployment test.

## Data attribution and publication boundaries

Query outputs derive from IGAC's Base Catastral Pública, August 31, 2026 release, U_TERRENO (layer 7) and U_CONSTRUCCION (layer 3), limited Pasto sample. Antonia Henao selected/linked records and produced these counts/tables. Data-derived outputs are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); this does not license independent application code. IGAC does not endorse the project. The national-portal license discrepancy remains unexplained. [Source and license evidence](data_dictionary.md#ethical-use-and-attribution).

No connection URLs, passwords, setup file, project reference, private hostnames, raw API downloads, virtual environments or temporary operational helpers are included. Source/result hashes support integrity, not independent proof that a remote operation occurred. The underlying local audit captures remain unchanged.

## Final static publication review — December 11, 2026

The six intended documentation/evidence files passed credential-pattern and repository-relative link checks. A static scan of 42 locally reachable commits and 221 unique Git blobs found no actual credentials in the tested patterns; its two database-URL matches were synthetic localhost fixtures in tests/test_agent.py. No non-example .env history path or tracked virtual environment was found. This does not cover unreachable/deleted objects, every remote ref or every secret format, and does not resolve broader local administrative-credential access.

All 43 existing Milestone 6 result artifacts and all 114 tracked files fingerprinted in that worktree remained unchanged. All 24 temporary isolated evidence files present before documentation preparation remained byte-identical. Original schema, roles, loader, five-query SQL and check_db.py also matched c38d6ba. Whitespace checks passed; no files were staged. This is a publication review, not new ingestion, database, browser or model testing. A new follow-up PR, final personal review and recording still require their respective next steps.

## Remaining personal review and submission items

- Review this new evidence report, JSON and updated documentation before publication; no final personal approval of these revisions is presumed.
- Record/share the Milestone 2 screencast and add its actual link to PR #3 and the future follow-up PR; show populated tables in Table Editor after personally opening them. No populated-table visual verification is invented here.
- Preserve the missing original rejected-schema example. Antonia's December 11 JSON decision is a documented subsequent review, not retroactive historical evidence.
- Preserve limits on the check_db.py transcript, automatic exposure (creation-form evidence only), backend TLS and multi-stage reconstruction scope.
- Publish only after separate authorization; submit the original PR, follow-up PR and screencast as required by Canvas. No Canvas submission is verified.
