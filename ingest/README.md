# ingest/

Code that moves data from your API into your database. You build it with your AI agent, one piece per week:

| Week | File | What it does |
|---|---|---|
| 1 | `fetch.py` | Calls your API: authentication, pagination, rate limits, retries. Saves raw JSON to `data/raw/`. |
| 2 | `load.py` | Turns the raw JSON into rows in your tables, using parameterized queries. Running it twice must not create duplicates. |
| 3 | `sync.py` | Combines bounded fetching, content comparison, and idempotent loading on a schedule, recording executions in `sync_runs`. |

The loader and implemented sync use the limited `igac_loader` login through
`IGAC_LOADER_DATABASE_URL`. Schema setup and migrations require the setup role;
the scheduled job must not run migrations or use owner credentials.

## Milestone 1 API documentation verification

**Verified November 30, 2026:** this is a later documentation check, not a
claim that these sources were verified before the original November 9 download.
During that documentation check, only public documentation and service/layer
metadata were inspected; no feature records were queried and ingestion was not
rerun as part of that check. A separate, subsequently approved November 30
clean-start ingestion is documented in
[the execution evidence](../docs/milestone_1_clean_start.md).

### Authentication and exact source

The [IGAC service item](https://www.arcgis.com/sharing/rest/content/items/a55304e6ce4a47fb97f988ac321f1440?f=pjson)
is marked `access: public` and links to the exact `CATASTRO_PUBLICO_31082026`
endpoint used by `fetch.py`. Metadata for urban land `U_TERRENO` (layer 7) and
urban buildings `U_CONSTRUCCION` (layer 3) was retrieved without an API key,
token, or sign-in, with HTTPS certificate verification enabled. Both advertise
`Query,Extract` capabilities. Together with the saved credential-free fetch,
this supports anonymous reads for these layers, not for every ArcGIS service.
Esri distinguishes public services from secured services requiring
[authentication](https://enterprise.arcgis.com/en/server/12.0/install/linux/services-in-arcgis-enterprise.htm).

### Pagination and response limits

Both [land metadata](https://services2.arcgis.com/RVvWzU3lgJISqdke/ArcGIS/rest/services/CATASTRO_PUBLICO_31082026/FeatureServer/7?f=pjson)
and [building metadata](https://services2.arcgis.com/RVvWzU3lgJISqdke/ArcGIS/rest/services/CATASTRO_PUBLICO_31082026/FeatureServer/3?f=pjson)
report `supportsPagination: true`, `supportsOrderBy: true`, and
`maxRecordCount: 2000`. The 2,000 limit concerns records per response, not
requests per second or a daily quota.

The [official ArcGIS query reference](https://developers.arcgis.com/rest/services-reference/enterprise/query-feature-service-layer/)
documents `resultOffset` as the number of records skipped and
`resultRecordCount` as the requested page size, bounded by the layer's record
limit. Our script requests 100 records per page, orders by `OBJECTID ASC`,
advances the offset by 100, and checks `exceededTransferLimit`. It stops the
land selection after reaching the 500-parcel target; related-building queries
are paginated separately for batches of validated parcel codes.

### Request pacing and retry policy

**No official numerical request-rate quota was confirmed for this IGAC endpoint.**
The inspected publisher metadata and official documentation do not establish a
requests-per-second, per-minute, or daily allowance for this service. This does
not mean requests are unlimited. Esri's
[feature-query guidance](https://developers.arcgis.com/documentation/portal-and-data-services/data-services/feature-services/query-features/)
identifies HTTP 429 as server rate limiting.

The following are **project choices in `fetch.py`**, not published IGAC limits:

- A 0.5-second delay before each request attempt; network time and retries add
  further time. This is a pacing safeguard, not a guaranteed permitted rate.
- A 20-second request timeout and at most four attempts for temporary failures,
  including HTTP 429/5xx and retryable ArcGIS error payloads.
- `Retry-After` handling for seconds or an HTTP date when usable; otherwise
  exponential backoff of 1, 2, then 4 seconds between attempts.
- Stop rather than shorten a requested retry wait exceeding 120 seconds.

These checks document API behavior and implemented safeguards; they do not
claim that a live 429 response occurred in the original successful run.

## Milestone 3 sync (GitHub execution and 48-hour evidence verified)

After separately reviewing and applying `db/migrations/003_sync_runs.sql` to the
existing Milestone 2 database, run from the project root:

```sh
python ingest/sync.py
```

This command makes public API requests and writes to the database. It requires
explicit approval during development. It reads `IGAC_LOADER_DATABASE_URL` from
the environment or this worktree's ignored `.env`; it does not automatically
read secrets from another worktree. No existing credentials were copied.

### Source and comparison policy

Public metadata inspection on November 19, 2026 found no per-record edit-date
fields or advertised change tracking on either layer. The service reports
`syncEnabled: false` and editor tracking disabled. Layer-level edit timestamps
cannot identify individual inserts, changes, or deletions. Consequently this is
a bounded re-fetch with content comparison, not record-level incremental fetching.
[Land metadata](https://services2.arcgis.com/RVvWzU3lgJISqdke/ArcGIS/rest/services/CATASTRO_PUBLICO_31082026/FeatureServer/7?f=pjson)
· [Building metadata](https://services2.arcgis.com/RVvWzU3lgJISqdke/ArcGIS/rest/services/CATASTRO_PUBLICO_31082026/FeatureServer/3?f=pjson)
· [Service metadata](https://services2.arcgis.com/RVvWzU3lgJISqdke/ArcGIS/rest/services/CATASTRO_PUBLICO_31082026/FeatureServer?f=pjson)

The sync uses the existing selection: the first 500 valid Pasto parcels in
OBJECTID order and their returned related buildings. Membership can change;
this is not full-city coverage. A successful run must validate exactly 500
parcels, but building counts may change. Incomplete requests or invalid records
fail the run instead of being interpreted as source deletions.

Both layers' metadata is compared before and after downloading. Reported
changes cause failure. This is a useful safeguard, not a guarantee of an atomic
source snapshot. Retrieval has a 250-request budget, a 20-minute deadline
checked before each request, per-request timeouts, and bounded retry waits.
The final request or wait can extend beyond that deadline, so Actions also
needs an overall job timeout. Temporary raw files are removed after processing.

A SHA-256 comparison includes release, source URLs, municipality, SRID, and
all attributes and geometry that the existing loader stores. Other API fields
are outside this comparison. Record order and download timestamps are excluded;
integral float/int representations are normalized. Geometry coordinate ordering
is preserved, so reordered rings can create a distinct content version.

The sync compares against compatible existing snapshots, including the original
Milestone 2 snapshot. Matching content reuses its snapshot without touching its
rows or audit timestamps. Distinct content creates a new historical snapshot
with a deterministic content-version run ID. No historical rows are deleted.
An unexpected mismatch under an existing content-version ID fails for review.

The existing parameterized UPSERT helper loads new versions. Normal sync does
not overwrite historical versions: changed source records are stored in a new
snapshot, so run counts report inserted rows, zero in-place updates, and
unchanged rows for reused snapshots. These are database write counts, not counts
of source edits between versions. Snapshot creation is recorded separately.
The Milestone 2 loader's changed-row UPDATE behavior remains unchanged.

### Transactions, logging, and automation

`igac.sync_runs` starts with a committed `running` entry. A transaction-level
advisory lock serializes this sync's comparison and import. The import, final
content/relationship verification, and success log commit together. Failures
roll back the import, then attempt to log only a fixed error category in a
separate transaction. No raw errors, credentials, or records are printed.
If the database is unavailable, logging may fail; a killed job can leave a
`running` entry. Reconcile these cases before retrying, especially after an
uncertain commit acknowledgement. Other writers must respect this sync's
immutability policy; the advisory lock does not lock out unrelated tools.

`records_fetched` counts validated parcel and building records on successful
runs. Failed runs currently leave record counters at zero, meaning no committed
source-row writes; they do not measure partial downloads. Trigger types are
`local`, `manual` (`workflow_dispatch`), and `scheduled` (`schedule`). GitHub run
ID and attempt are recorded when provided. Success exits 0; failures exit 1.

The migration grants SELECT on the run table to `app_reader`, and SELECT,
INSERT, and limited status/count UPDATE permissions to `igac_loader`. It adds
no DELETE, TRUNCATE, schema-creation, or sequence grants. Apply it once after
the Milestone 2 roles exist; do not rerun the fresh-setup schema or role scripts.
The runtime does not apply migrations.

The GitHub Actions workflow is on `main` in `.github/workflows/sync.yml`.
It schedules a run every six hours, supports a manual trigger, and includes
Python 3.12, pinned dependencies, concurrency control, and a 35-minute job
timeout. It uses only the `IGAC_LOADER_DATABASE_URL` Actions secret, configured
by Antonia, and runs only on `main`.

GitHub manual execution passed. Eleven successful scheduled runs were verified
between November 20 and November 22, 2026. Their actual UTC start times span
59 hours, 33 minutes, 31 seconds, completing the 48-hour requirement. This is
evidence for that window, not a promise about future runs or source currency.
See [run links and exact timestamps](../docs/sync_tests.md#completed-scheduled-evidence-spanning-at-least-48-hours).

For branch selection, environment setup, database setup, quality checks, and
reference evaluation, follow the [Milestone 3 clean-checkout guide](../README.md#milestone-3-clean-checkout-guide).
A full clean-start reproduction has **not been performed**. Verified execution
against the existing database and the earlier fresh Python environment checks
are separate from a complete empty-database setup test.

### Verified live manual test

An initial live test failed with the safe category `validation`. Read-only
investigation reproduced numeric precision loss when PostgreSQL returned
area and perimeter values in text format with `extra_float_digits = 0`.
Binary reads exactly matched the saved originals. The storage transaction now
uses `connection.cursor(binary=True)` to preserve numeric precision without
rounding values or changing database settings. A regression test checks this
cursor configuration; all ten offline tests passed.

The corrected live sync then succeeded in one approved manual attempt. The
`sync_runs` entry recorded **1,718 fetched, 0 inserted, 0 updated, and 1,718
unchanged**. Existing snapshot 1 was reused, and the database still contained
1 snapshot, 500 parcels, and 1,218 buildings. Before-and-after comparisons
confirmed that all existing source records and audit timestamps were unchanged.
The data/success-log transaction committed, and the read-only verification
transactions rolled back safely. This local manual test does not count toward
the scheduled GitHub Actions evidence.

The source release remains August 31, 2026. A successful scheduled run means
"checked successfully," not "source data is current." New release endpoints
require separate validation. Manizales coverage remains unverified. The later
exact-source licensing finding and remaining national-portal discrepancy are
documented in the [data dictionary](../docs/data_dictionary.md#ethical-use-and-attribution).
Raw data must not be published as Actions artifacts.
