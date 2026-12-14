# BSAD 6153 Project: Construction Equipment Management System

**Student:** Antonia Henao  
**My decision:** Which construction machines need maintenance this week based on their operating hours?  
**Website:** [Pasto Property-Data Pilot](https://bsad6153-henao.onrender.com/) — the later Milestone 6 deployment was reported and personally checked on December 10, 2026. This main-based Milestone 2 documentation follow-up does not contain the full later application. No current availability check was performed for this update.

This repository is one complete AI system, built over eight weeks: a real API, synced on a schedule into a
PostgreSQL database, shown on a public website, with a chatbot and an agent that answer and act from your
own data. You build it with an AI coding agent, and you read and verify everything it writes.

---

## Setting up your computer (Week 1 Setup)

You need a **Windows 10/11 or macOS computer where you can install software**, Git, Python 3.12, and your AI
coding agent (Claude Code, Codex, Antigravity, or Copilot). Let your agent help with the installs, but read
every command before you approve it, and keep auto-approve off.

1. **Clone this repository** into a short folder path that isn't synced by OneDrive or Dropbox, for example
   `C:\dev\bsad6153` on Windows or `~/dev/bsad6153` on macOS.
2. **Create and activate a virtual environment** from the project folder:

   | | Windows (PowerShell) | macOS (Terminal) |
   |---|---|---|
   | Create | `py -3.12 -m venv .venv` | `python3.12 -m venv .venv` |
   | Activate | `.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |

   You'll see `(.venv)` at the start of your prompt when it's active. Activate it every time you open a new terminal.
3. **Install the packages:** `pip install -r requirements.txt`
4. **Create your secrets file:** copy `.env.example` to `.env`, and put a fake value on the `TEST_SECRET=` line.
5. **Check everything:** `python scripts/check_setup.py` should end with `Setup OK`.
6. **Try the website:** `streamlit run app/streamlit_app.py` opens it in your browser. Press Ctrl+C to stop it.

### Working with your AI agent

- **You approve every command.** Read it first, and if you don't understand it, ask the agent what it does.
- **Ask for a plan before code:** "Before writing anything, tell me your plan."
- **Never paste a real key into the chat,** and never ask the agent to print your `.env` file.
- **Keep administrative credentials outside the coding assistant’s accessible environment.** This is a required safety practice, not an established guarantee: a later local inspection found an accessible administrative connection setting. Its validity was not tested, and that exposure remains unresolved. Never display credentials or use production setup credentials for this demonstration.
- **Record what you directed, read, verified, and decided** in each pull request's AI review log.

---

## Project layout

| Folder | What goes there | When |
|---|---|---|
| `ingest/` | Fetch, load, and sync code | Weeks 1&ndash;3 |
| `db/` | `schema.sql`, `roles.sql`, `queries.sql` | Weeks 2&ndash;6 |
| `docs/` | Data dictionary, logs, reports (see `docs/README.md`) | Every week |
| `evals/` | Golden questions and evaluation runs | Weeks 3&ndash;7 |
| `app/` | Your website (Streamlit) | Weeks 4&ndash;6 |
| `examples/` | A reference tool-using chatbot loop | Week 5 |
| `scripts/` | Setup and database checks | Weeks 0&ndash;2 |
| `data/sample/` | A small sample of raw API data (large downloads go in `data/raw/`, which Git ignores) | Week 1 |

## Secrets: where each one lives

| Secret | On your computer | On Render (website) | In GitHub Actions (sync) |
|---|---|---|---|
| `DATABASE_URL` (setup) | `.env` | **never** | **never** |
| `IGAC_LOADER_DATABASE_URL` (limited loader/sync) | `.env` | no | Actions secret |
| `APP_DATABASE_URL` (read-only) | `.env` | environment setting | if your checks need it |
| `AGENT_DATABASE_URL` | `.env` | environment setting | no |
| LLM key, `APP_PASSWORD` | `.env` | environment setting | no |
| Data API key | `.env` | no | Actions secret |

`.env.example` lists the names only. If a secret ever leaks, revoke or rotate it first, then tell the instructor.

---

## Deploying on Render (Week 4)

1. The instructor’s revised Milestone 4 instructions, reported December 2, accept deployment from any branch and the free Render URL. A custom domain is optional; the GitHub Student Developer Pack is not required.
2. In Render, choose **New &gt; Blueprint**, pick this repository, and enter each secret when asked.
   (`render.yaml` describes the service.) Or create a **Web Service** by hand with:
   - Build command: `pip install -r requirements.txt`
   - Start command: `streamlit run app/streamlit_app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
   - For the historical Milestone 4 dashboard: `PYTHON_VERSION=3.12.10`, `FRESHNESS_HOURS=24`, and private `APP_DATABASE_URL` for `app_reader`. That dashboard did not require an AI key or password feature. The later Milestone 6 service adds authenticated chatbot/agent configuration; these historical settings are not its complete configuration. This main-based checkout does not contain all application/configuration improvements from the separate `milestone-4` branch; use that branch for its implementation.
3. **Optional:** under **Settings &gt; Custom Domains**, add your domain, then add the DNS records Render shows you at your
   registrar. Ask your agent to explain each record before you add it. HTTPS turns on automatically.
4. Free services sleep when idle and take about a minute to wake. Say so on your site.

---

## Troubleshooting

- **`pip install` fails with "No such file or directory" on Windows:** the folder path is too long. Move the
  project to a short path such as `C:\dev\bsad6153` and recreate `.venv`.
- **PowerShell says running scripts is disabled when you activate:** use Command Prompt instead and run
  `.venv\Scripts\activate.bat`, or ask the instructor. Don't change system security settings without asking.
- **`python` opens the Microsoft Store or isn't found:** use `py -3.12` on Windows or `python3.12` on macOS.
- **The database check can't connect:** use Supabase's Session pooler string, check the password, and check
  that your Supabase project isn't paused.

---

## Project proposal (Week 1)

I want to build a website to help my dad manage his construction machinery business in Manizales, Colombia. He has six machines and six operators. The operators send photos of the hour meters or write down the readings. My dad uses a notebook and Excel to track machine hours. He spends about eight hours a week recording and reviewing this information, and sometimes an oil change is missed.

The website would let operators submit readings directly. My dad could see each machine’s operating hours, who is assigned to it, and which machines may need maintenance this week. A future agent would prepare a weekly oil change review list. For each machine on the list, it would show the latest reading and the maintenance record behind the reminder. I would measure success by tracking time spent on recordkeeping and how often oil changes are overdue.

My provisional primary API for the map is [IGAC’s public cadastral service](https://services2.arcgis.com/RVvWzU3lgJISqdke/ArcGIS/rest/services/CATASTRO_PUBLICO_31082026/FeatureServer), using Pasto as a pilot pending instructor approval. The pilot would show how parcel boundaries and existing building footprints could help my dad understand a job site. The business operates in Manizales, and operators would still supply the machine hours. The [Manizales municipal cadastral API](https://sig.manizales.gov.co/wadmzl/rest/services/2022_WEB/2022_consulta_catas_urbano_web_NEW/MapServer) is an unverified backup. Its count requests timed out, so I would test access and confirm reuse terms before relying on it.

Late or incorrect readings could lead to unreliable reminders. The website should flag missing readings and ask before changing records, deleting information, or marking maintenance complete. Map records can also be outdated or incomplete. I would confirm the license before public display and keep worker and job information private. Later, I’d like to add machine availability, expected job completion dates, and job progress.

## How to run this project

After completing the setup steps above, activate your virtual environment
and run this from the repository root to fetch the Milestone 1 data:

```sh
python ingest/fetch.py
```

The script downloads land and related building records for Pasto, Colombia.
It saves the original API responses and a summary in a new run folder under
`data/raw/2026-08-31/`. Git ignores that folder.

To inspect a few records without making an API request, open the local
[Milestone 1 sample](data/sample/README.md).

### Milestone 2 database setup

Historical Milestone 2 evidence is preserved separately from Assignment 4.3: [original technical brief](docs/milestone_2_implementation.md), [design decisions and proposed isolated demonstration](docs/milestone_2_followup.md), and [consolidated business questions](docs/business_questions.md). The original import/idempotency results remain historical. A subsequent isolated reconstruction completed on December 11, 2026 (Colombia): original scripts and saved download, fresh Python environment, a separately approved nine-policy RLS correction, two successful loads with identical row/audit hashes, and all five original queries. See the [new verification report](docs/milestone_2_verification.md) and [complete sanitized results](docs/evidence/milestone_2_verification.json) for actual times, failed attempts and limitations. This is not a fresh API/pipeline or production reproduction.

Complete the Python environment setup above and install `requirements.txt`.
Copy `.env.example` to `.env` only if `.env` does not already exist. Enter
connection strings directly in your local editor, with percent-encoded passwords.
Use Supabase Session pooler connections on port 5432.

| Variable | Database role |
|---|---|
| `DATABASE_URL` | Setup role for schema creation and checks |
| `IGAC_LOADER_DATABASE_URL` | `igac_loader` for the import |
| `APP_DATABASE_URL` | `app_reader` for read-only application access |

In a fresh database, review and run `db/schema.sql` in the Supabase SQL editor
as the setup role, followed by `db/roles.sql`. Each script uses a transaction.
They expect unused schema and role names. If those objects exist, review their
configuration first. Our current database already has these objects.

Set the role passwords separately through a trusted PostgreSQL client's private
password prompts. For example, in an authenticated setup session in the optional
PostgreSQL `psql` client, run:

```text
\password igac_loader
\password app_reader
```

For each custom role's Session pooler URL, replace the database-role portion
of the pooler username while keeping the project reference, and use that role's
own password. Save the connection strings in the ignored local `.env` file.
Review shared `PUBLIC` permissions in a fresh database. Our verified setup
permits temporary tables but restricts permanent object creation and unrelated
application data access. The Supabase Data API is disabled for this project.

### Load the saved IGAC run

From the repository root with the virtual environment activated, replace the
path below with the folder containing `complete.json` and the saved JSON pages:

```sh
python ingest/load.py --validate-only /absolute/path/to/saved-run
python ingest/load.py /absolute/path/to/saved-run
```

The first command checks local files. The second uses `IGAC_LOADER_DATABASE_URL`
and loads all three tables in one transaction. Repeat the second command with
the same folder to check idempotency. Our saved run is in the original checkout
under `data/raw/2026-08-31/20261109T062536Z-9fp_q80e/`. A fresh checkout needs a
completed saved run, or a new download using the fetch command above. Verify
counts separately for any new download.

### Check the reader and execute the SQL questions

```sh
python scripts/check_db.py --app
```

This checks the `APP_DATABASE_URL` connection. It prints the database username
and server version, and may print connection details on failure. Keep its output
private when recording a demonstration.

Open `db/queries.sql` in the Supabase SQL editor and run its five queries inside
`BEGIN READ ONLY;` and `ROLLBACK;`. The editor uses its selected database role.
The queries filter our verified saved run. For a different run, adjust the run ID
and the November 2026 time filter. A separate direct `app_reader` connection was
verified to read all three tables.

The original load produced 1 snapshot, 500 parcels and 1,218 buildings. On
December 11, the separate test project also reached those counts; repeating the
original loader changed zero rows, IDs or audit timestamps. The complete five
original SQL outputs and comparison hashes are preserved in the new evidence.
This staged isolated reconstruction required an RLS-policy correction and
previously applied schema/roles; it is not a single uninterrupted clean checkout
of this follow-up or reproduction of the later live sync pipeline.
[Preserved historical brief](docs/milestone_2_implementation.md) ·
[New isolated verification and limitations](docs/milestone_2_verification.md).
The separate [Assignment 4.3 brief](docs/implementation_brief.md) remains unchanged.

### Milestone 3 clean-checkout guide

**Status:** these instructions have been reviewed against the project files.
A full clean-start reproduction has **not been performed**. Do not mark the
PR's clean-start item complete based on this documentation review.

#### Branch and Python environment

Milestone 3 [PR #5](https://github.com/Antoniahenaot/bsad6153-henao/pull/5)
merged into `main` at `65f0387`; `main` contains Parts A–H. The original
`milestone-3` branch remains historical. For a new macOS checkout:

```sh
git clone --branch main https://github.com/Antoniahenaot/bsad6153-henao.git bsad6153-henao
cd bsad6153-henao
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Milestone 2 PR #3 is also merged; Milestone 4 PR #6 was open at the last
verified status, December 2, and its deployed branch remains separate. Windows
environment commands appear in the setup table above. These are instructions
for a new checkout, not a request to switch or overwrite an existing worktree.

Create `.env` from `.env.example` only if `.env` does not already exist.
Enter authorized connection values privately in your editor. A fresh checkout
intentionally has no usable credentials, raw downloads, or local evaluation
evidence. Use the Session pooler format described above.

| Task | Configuration and role |
|---|---|
| Quality checks, golden references, and freshness display | `APP_DATABASE_URL` for `app_reader` |
| Import/sync and run logging | `IGAC_LOADER_DATABASE_URL` for `igac_loader` |
| Schema, role, and migration setup | Authorized setup role; never the scheduled application connection |

No LLM key or agent connection is needed for Milestone 3 SQL verification.

#### Existing versus completely new database

**Existing course database:** schema, roles, and the migration are already
applied. Configure the authorized reader connection to run read-only checks.
Do not rerun fresh-setup SQL, reset passwords, or import data merely because
you cloned the repository.

**Completely new database:** after review, the setup role runs these files in
order. Each file uses its own transaction:

1. `db/schema.sql` creates `igac` and the source tables.
2. `db/roles.sql` creates the limited loader and reader roles.
3. `db/migrations/003_sync_runs.sql` creates the run log and its permissions.

The scripts expect unused names. Inspect conflicts rather than dropping
existing objects. Set role passwords through private prompts as described
above, review shared/default privileges, and verify Enable Data API is OFF in
the Supabase Dashboard. The scheduled workflow never applies migrations.

Populate a new database only with approval, using the saved-run validation
and import commands above or a separately approved download. Raw files are
not included in a clone. Follow the current source attribution and license
findings below before sharing permitted data-derived outputs; keep large raw
downloads untracked. The live sync command is `python ingest/sync.py`; it makes API
requests and writes source data and operational logs.

#### Read-only quality checks and golden references

With the environment activated and `APP_DATABASE_URL` privately configured,
the following example executes the existing quality SQL as `app_reader`.
It needs only the pinned psycopg and python-dotenv packages. Run it only when
database access is approved; this example has not been executed as part of
the documentation update.

```sh
python - <<'PY'
import logging
import os
import sys
from pathlib import Path
import psycopg
from dotenv import dotenv_values

logging.getLogger("dotenv.main").disabled = True
try:
    url = os.environ.get("APP_DATABASE_URL") or dotenv_values(
        Path(".env"), interpolate=False
    ).get("APP_DATABASE_URL")
    if not url:
        raise RuntimeError("Reader connection missing")
    with psycopg.connect(url, connect_timeout=10, autocommit=True) as connection:
        with connection.transaction():
            connection.execute("SET TRANSACTION READ ONLY")
            connection.execute("SET LOCAL statement_timeout = '10s'")
            if not connection.execute(
                "SELECT current_user = 'app_reader'"
            ).fetchone()[0]:
                raise RuntimeError("Expected app_reader")
        with connection.cursor() as cursor:
            cursor.execute(Path("db/quality_checks.sql").read_text(), prepare=False)
            while True:
                if cursor.description:
                    print([column.name for column in cursor.description])
                    for row in cursor.fetchall():
                        print(row)
                if not cursor.nextset():
                    break
except Exception:
    print("Quality checks failed; connection and error details withheld.")
    sys.exit(1)
PY
```

The SQL file starts a read-only, repeatable-read transaction, sets a statement
timeout, and ends with `ROLLBACK`. Do not substitute an owner connection.
Installing the optional `psql` client is not necessary for this example.

Run the golden reference checker with:

```sh
python evals/check_reference.py --max-rows 10000
```

The checker validates the CSV and `app_reader`, then executes the twelve
answerable references in read-only transactions. Four `should_decline`
questions have empty SQL and are skipped, not tested against an LLM. Empty
results or SQL errors cause a nonzero exit. Check for a preview-truncation
notice before describing saved output as complete.

**Original-snapshot dependency:** Q01–Q05 (CSV IDs 1–5) intentionally select
`source_run_id = '20261109T062536Z-9fp_q80e'`. They answer historical questions
about that original saved pilot, which the existing course database contains.
A completely new database populated by a new download may lack that run;
the reference queries can then return empty results and fail the checker.
Either obtain approved access to the original completed saved run, preserving
its metadata and folder identity, or review and adjust the questions and
reference scope/provenance to an available run. Do not relabel a new download
as the original or copy old answer counts.

Q10–Q12 use the snapshot linked to the latest successful sync; loading raw
data without a successful sync entry does not satisfy that scope. Operational
questions depend on actual history: a new database may have no failed run for
Q15. Do not invent log entries to make references pass.

The freshness display opens with `streamlit run app/streamlit_app.py` and
performs read-only database queries. It separates the successful GitHub check
from the IGAC release. Without a GitHub-backed successful run it correctly
shows no qualifying check; a local replay is not treated as fresh API access.
To reproduce scheduling in another repository, configure its limited loader
repository secret and put the reviewed workflow on its default `main` branch.
Manual/local tests do not substitute for elapsed scheduled-run evidence.

See [data quality](docs/data_quality.md), [test evidence](docs/sync_tests.md),
and [lineage](docs/data_dictionary.md) for verified results and limitations.
Those results do not establish a full new-database reproduction.

## Credits

Cadastral data provided by Instituto Geográfico Agustín Codazzi (IGAC),
August 31, 2026 release. This project uses a subset for Pasto, Colombia,
from `U_TERRENO` (urban land, layer 7) and `U_CONSTRUCCION` (urban buildings,
layer 3). [IGAC service directory](https://services2.arcgis.com/RVvWzU3lgJISqdke/ArcGIS/rest/services/CATASTRO_PUBLICO_31082026/FeatureServer)

Historical Milestone 2 documentation recorded an unresolved difference between
IGAC’s CC BY-SA 4.0 release metadata and a national-portal CC BY 4.0 listing.
Later, on November 25, the Milestone 4 review verified CC BY-SA 4.0 in the
[exact service item’s license information](https://www.arcgis.com/sharing/rest/content/items/a55304e6ce4a47fb97f988ac321f1440?f=pjson).
Antonia approved CC BY-SA 4.0 for the source data and project data-derived
presentations/adaptations. The national-portal discrepancy remains unexplained;
it is not claimed resolved. Preserve IGAC attribution, source and
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) links, and identify
project changes when publishing licensed outputs. This does not relicense
independent application code or dependencies. See the self-contained
[data dictionary evidence](docs/data_dictionary.md#ethical-use-and-attribution)
and [published Milestone 4 license review](https://github.com/Antoniahenaot/bsad6153-henao/blob/milestone-4/docs/data_license.md).
The historical Milestone 4 deployment was followed by the reported Milestone 6
deployment. Neither is a deployment of this main-based follow-up. These later
findings are not historical Milestone 2 tests.
