# Milestone 1 Clean-Start Ingestion Evidence

## Scope and provenance

**Execution date: November 30, 2026.** With Antonia's approval, Codex performed one live, public API ingestion in an isolated temporary clone. Antonia approved the reported results. This document preserves the measured evidence; creating it did not rerun ingestion.

| Item | Verified value |
|---|---|
| Remote repository and branch tested | `Antoniahenaot/bsad6153-henao`, `main` |
| Tested commit | `65f03877008244f0a883b316d63e8cf6317c0c02` |
| Python | 3.12.10, fresh virtual environment |
| Temporary workspace | `/private/tmp/bsad6153-m1-clean-Dbq4SZac` |
| New run ID | `20261130T223453Z-ijek3rt3` |
| Start UTC | 2026-11-30 22:34:53.314517 UTC |
| Finish UTC | 2026-11-30 22:35:21.213024 UTC |
| Colombia time (UTC−05:00) | November 30, 17:34:53.314517–17:35:21.213024 |
| Measured elapsed ingestion time | **27.898 seconds**, measured with `time.perf_counter()` around the child process; excludes cloning, installation, and subsequent validation |
| Script executions / exit code | **One / 0** |

The temporary clone's `ingest/fetch.py` was compared with the reviewed follow-up worktree using `cmp`; the files matched. The five documentation/sample changes approved on `milestone-1-docs-followup` were not yet committed and were not part of the tested remote commit. They do not change the ingestion script.

**Separate historical runs:** the original Milestone 1 download is `20261109T062536Z-9fp_q80e`, started November 9, 2026, at 06:25:36.002791 UTC. This November 30 execution created a different run directory and did not overwrite or relabel that evidence. Both use the August 31, 2026 source release. Matching counts do not prove every feature is unchanged or that property conditions are current. The separately approved small sample remains selected from the original November 9 run, not this new execution. It was subsequently committed with this evidence document on `milestone-1-docs-followup` in commit `7aef845` and included in follow-up PR #7; the PR has not merged into `main`.

## Isolation and setup commands

These commands describe the completed verification, not permission to run another ingestion. The generated temporary path is local evidence; a future run must use a new directory.

```sh
mktemp -d /private/tmp/bsad6153-m1-clean-XXXXXXXX
# Returned /private/tmp/bsad6153-m1-clean-Dbq4SZac
cd /private/tmp/bsad6153-m1-clean-Dbq4SZac
git clone --branch main --single-branch https://github.com/Antoniahenaot/bsad6153-henao.git repo
/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12 -m venv .venv
.venv/bin/python --version
cd repo
../.venv/bin/python -m pip install -r requirements.txt > ../install.log 2>&1
../.venv/bin/python -m pip check
git rev-parse HEAD
cmp ingest/fetch.py /Users/antoniahenao/BSAD6153/bsad6153-milestone-1-docs-followup/ingest/fetch.py
test ! -e .env
```

Requirements installation completed successfully. `pip check` reported **No broken requirements found**. Package-download caching was used; the virtual environment was newly created. No existing `.env` was copied. A nonfatal pip cache-access warning did not prevent the dependency consistency check.

## Single execution, output capture, and timing

The following controller was executed from the temporary clone with `../.venv/bin/python -B -`. It creates evidence outside the clone, replaces the child's environment rather than inheriting credentials, and invokes the script only once. The script's `session.trust_env = False` also avoids automatic `.netrc` credentials. HTTPS certificate verification remains enabled.

```python
import json, subprocess, time
from pathlib import Path
from datetime import datetime, timezone

base = Path('/private/tmp/bsad6153-m1-clean-Dbq4SZac')
repo = base / 'repo'
assert not (repo / '.env').exists()
assert not list((repo / 'data/raw').glob('**/complete.json'))
assert not (base / 'fetch.log').exists()
env = {
    'HOME': str(base), 'PATH': '/usr/bin:/bin',
    'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONUNBUFFERED': '1'
}
command = [str(base / '.venv/bin/python'), '-B', 'ingest/fetch.py']
started = datetime.now(timezone.utc)
timer = time.perf_counter()
with (base / 'fetch.log').open('w') as log:
    log.write('Started UTC: ' + started.isoformat() + '\nCommand: ' + ' '.join(command) + '\n')
    log.flush()
    process = subprocess.Popen(
        command, cwd=repo, env=env, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True
    )
    for line in process.stdout:
        log.write(line)
        log.flush()
        print(line, end='', flush=True)
    status = process.wait()
    elapsed = time.perf_counter() - timer
    finished = datetime.now(timezone.utc)
    evidence = {
        'started_at_utc': started.isoformat(),
        'finished_at_utc': finished.isoformat(),
        'elapsed_seconds': round(elapsed, 3), 'exit_code': status,
        'attempts': 1, 'command': command, 'credentials_inherited': False
    }
    log.write('\nExecution result: ' + json.dumps(evidence) + '\n')
(base / 'execution.json').write_text(json.dumps(evidence, indent=2) + '\n')
print('EXECUTION_RESULT ' + json.dumps(evidence), flush=True)
raise SystemExit(status)
```

The request-level retry code remained enabled, but **no retries were logged**. There was no second script execution. Five land pages and 25 building pages account for **30 successful feature-query requests**. This request count follows from the saved pages and retry-free output, not a separate network packet capture. The script does not request layer metadata as part of this fetch.

## Actual retrieval and local validation

| Check | November 30 result |
|---|---|
| Land pages / building pages | 5 / 25 |
| Parcels / related building records | **500 / 1,218** |
| Parcels with / without returned building matches | **422 / 78** |
| Reported invalid land rows / duplicate land codes / invalid building rows | **0 / 0 / 0** |
| Unique parcel codes | 500 |
| Unique OBJECTIDs | 500 land and 1,218 building IDs; no duplicate IDs within either layer |
| Relationships | Every building's `TERRENO_CODIGO` matched exactly one land `CODIGO` |
| Municipality | `codigo_municipio = 52001` for every saved feature |
| Geometry presence | Every feature had a nonempty polygon `rings` list; not a full geometric-validity test |
| Spatial reference | Every page reported `wkid: 102100`, `latestWkid: 3857` |
| Completion summary | Exactly one `complete.json`; counts matched the saved features and computed relationships |
| Git status | Temporary clone clean; new raw responses were ignored by Git |

Local JSON validation was read-only and made no API or database requests. It checked feature counts, unique IDs/codes, one-parcel membership for every building, municipality, nonempty polygon rings, spatial reference on all pages, and summary consistency. The successful validation report is preserved below. The 78 unmatched parcels cannot be called vacant.

### Sanitized validation report

```json
{
  "run_directory": "<temporary-clone>/data/raw/2026-08-31/20261130T223453Z-ijek3rt3",
  "land_pages": 5,
  "building_pages": 25,
  "successful_query_requests": 30,
  "logged_retries": 0,
  "parcels": 500,
  "buildings": 1218,
  "matched_parcels": 422,
  "unmatched_parcels": 78,
  "unique_objectids": "passed",
  "all_buildings_match_one_parcel": true,
  "municipality": "52001",
  "polygon_presence": "passed; not full geometric validity",
  "spatial_reference": "102100 / latestWkid 3857 on every page",
  "completion_summary_matches_files": true,
  "invalid_rows_and_duplicate_land_codes": 0,
  "runtime_seconds": 27.898,
  "historical_counts_match": true
}
```

## Preserved ingestion output

The following retains the actual script stdout. Only the temporary clone's absolute path has been replaced with `<temporary-clone>`; counts and run ID are unchanged. No credentials or raw feature records are included.

```text
Provisional source: IGAC, Pasto (52001), release 2026-08-31.
land, offset 0: received 100 records.
land, offset 100: received 100 records.
land, offset 200: received 100 records.
land, offset 300: received 100 records.
land, offset 400: received 100 records.
buildings-001, offset 0: received 75 records.
buildings-002, offset 0: received 49 records.
buildings-003, offset 0: received 62 records.
buildings-004, offset 0: received 62 records.
buildings-005, offset 0: received 92 records.
buildings-006, offset 0: received 58 records.
buildings-007, offset 0: received 20 records.
buildings-008, offset 0: received 51 records.
buildings-009, offset 0: received 59 records.
buildings-010, offset 0: received 41 records.
buildings-011, offset 0: received 45 records.
buildings-012, offset 0: received 55 records.
buildings-013, offset 0: received 58 records.
buildings-014, offset 0: received 71 records.
buildings-015, offset 0: received 53 records.
buildings-016, offset 0: received 5 records.
buildings-017, offset 0: received 43 records.
buildings-018, offset 0: received 37 records.
buildings-019, offset 0: received 58 records.
buildings-020, offset 0: received 39 records.
buildings-021, offset 0: received 46 records.
buildings-022, offset 0: received 33 records.
buildings-023, offset 0: received 57 records.
buildings-024, offset 0: received 18 records.
buildings-025, offset 0: received 31 records.
Distinct valid parcels: 500
Related buildings: 1218
Parcels with building matches: 422
Parcels without building matches: 78
Skipped 0 invalid land rows, 0 duplicate land codes, and 0 invalid building rows.
Raw JSON and completion summary saved in <temporary-clone>/data/raw/2026-08-31/20261130T223453Z-ijek3rt3
```

## Evidence retention and limitations

- This Markdown preserves the execution identity, timing, commands, complete sanitized script output, and validation report in version control. It was initially prepared as a local draft, then approved, committed as `7aef845`, and pushed in follow-up PR #7. That PR remains open; no merge is claimed.
- Full temporary evidence remains in `/private/tmp/bsad6153-m1-clean-Dbq4SZac`: `install.log`, `fetch.log`, `execution.json`, `verification.json`, and ignored raw responses under the clone. Temporary storage is not durable; no reliance on its indefinite availability is claimed.
- Large raw downloads and credentials are not copied into this documentation branch. Only the separately approved three-parcel/six-building sample is intended for version control.
- No Supabase connection, database record or permission change, deployment change, or modification to existing raw data was performed. Milestone 4 and the five approved follow-up changes were preserved.
- This verifies one successful clean-start ingestion on this Mac using Python 3.12.10 and the identified commit. It is not empty-database reproduction, a database import test, cross-platform certification, or a guarantee of future API availability.
- No real 429, 5xx, timeout, or retry recovery occurred during this run; the successful execution does not demonstrate those failure paths. A 0.5-second request delay is a project choice, not a confirmed official rate quota.
- Polygon presence and spatial-reference checks do not prove geometric validity, survey accuracy, or measurement units. No complete new-versus-original feature equality test was performed; counts alone match the historical run.
- The source is a dated, limited Pasto pilot. These results do not establish Manizales coverage, current property conditions, machinery-maintenance accuracy, or time savings.
- This execution was performed by Codex with approval, not personally executed or recorded as a screencast by Antonia. The Milestone 1 screencast link and baseline measurement limitations remain separate submission issues.
