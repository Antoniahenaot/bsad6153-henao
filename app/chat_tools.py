"""Five fixed, bounded SQL tools. No model-generated SQL is executed."""
from contextlib import contextmanager
from datetime import datetime, timezone
import os
import re
import math
from decimal import Decimal
from datetime import date
from uuid import UUID
import psycopg
from psycopg.rows import dict_row

ORIGINAL_RUN = "20261109T062536Z-9fp_q80e"


@contextmanager
def reader():
    url = os.environ.get("APP_DATABASE_URL")
    if not url:
        raise PermissionError("Reader unavailable")
    with psycopg.connect(url, connect_timeout=10, autocommit=True, row_factory=dict_row) as conn:
        with conn.transaction():
            conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            conn.execute("SET LOCAL statement_timeout = '5s'")
            conn.execute("SET LOCAL lock_timeout = '2s'")
            conn.execute("SET LOCAL TIME ZONE 'UTC'")
            if conn.execute("SELECT current_user AS role").fetchone()["role"] != "app_reader":
                raise PermissionError("Expected app_reader")
            if not conn.pgconn.ssl_in_use:
                raise PermissionError("Client TLS required")
            yield conn


SNAPSHOT = """SELECT snapshot_id FROM igac.cadastral_snapshots
 WHERE (%s = 'original' AND source_run_id = %s) OR
 (%s = 'latest' AND snapshot_id = (SELECT snapshot_id FROM igac.sync_runs
 WHERE status = 'success' AND snapshot_id IS NOT NULL ORDER BY finished_at DESC, run_id DESC LIMIT 1))"""
SCOPE = "p.snapshot_id = %s AND (%s::text IS NULL OR p.manzana_codigo = %s::text)"


def validate(args):
    if set(args) - {"snapshot", "block", "offset", "days"}:
        raise ValueError("Unknown argument")
    snapshot = args.get("snapshot", "original")
    block = args.get("block")
    offset, days = args.get("offset", 0), args.get("days", 7)
    if not isinstance(snapshot, str) or snapshot not in {"original", "latest"}:
        raise ValueError("Invalid snapshot")
    if block is not None and (not isinstance(block, str) or not re.fullmatch(r"[0-9]{17}", block)):
        raise ValueError("Invalid block")
    if type(offset) is not int or not 0 <= offset <= 10000:
        raise ValueError("Invalid offset")
    if type(days) is not int or not 1 <= days <= 7:
        raise ValueError("Invalid days")
    return snapshot, block, offset, days


def _execute_tool(name, args):
    if not isinstance(name, str) or name not in TOOL_NAMES or not isinstance(args, dict):
        raise ValueError("Unknown tool")
    snapshot, block, offset, days = validate(args)
    allowed = {"get_data_freshness": set(), "get_parcel_coverage": {"snapshot", "block", "offset"},
               "get_construction_categories": {"snapshot", "block"},
               "get_data_quality_summary": {"snapshot", "block"}, "get_sync_history": {"days"}}
    if set(args) - allowed[name]:
        raise ValueError("Unsupported tool argument")
    with reader() as conn:
        if name == "get_data_freshness":
            rows = conn.execute("SELECT r.run_id, r.finished_at, r.snapshot_id, r.trigger_type, s.release_date "
                "FROM igac.sync_runs r JOIN igac.cadastral_snapshots s USING(snapshot_id) "
                "WHERE r.status = %s ORDER BY r.finished_at DESC, r.run_id DESC LIMIT 1", ("success",)).fetchall()
            return {"rows": rows, "measured_at": datetime.now(timezone.utc).isoformat()}
        if name == "get_sync_history":
            window = "started_at >= (date_trunc('day', now() AT TIME ZONE 'UTC') AT TIME ZONE 'UTC') - (%s * interval '1 day') AND started_at <= now()"
            daily = conn.execute("SELECT (started_at AT TIME ZONE 'UTC')::date AS utc_day, status, trigger_type, count(*) AS runs, "
                "round(avg(extract(epoch FROM finished_at-started_at)),2) AS average_seconds, "
                "round(min(extract(epoch FROM finished_at-started_at)),2) AS minimum_seconds, "
                "round(max(extract(epoch FROM finished_at-started_at)),2) AS maximum_seconds "
                "FROM igac.sync_runs WHERE " + window + " AND status IN ('success','failed') GROUP BY 1,2,3 ORDER BY 1,2,3 LIMIT 51", (days-1,)).fetchall()
            failed = conn.execute("SELECT run_id, started_at, finished_at, trigger_type, error_category FROM igac.sync_runs "
                "WHERE status = %s ORDER BY started_at DESC, run_id DESC LIMIT 1", ("failed",)).fetchall()
            return {"rows": daily[:50], "truncated": len(daily)>50, "latest_failure": failed, "days": days}
        selected = conn.execute(SNAPSHOT, (snapshot, ORIGINAL_RUN, snapshot)).fetchone()
        if not selected:
            return {"rows": [], "reason": "Requested snapshot unavailable"}
        sid = selected["snapshot_id"]
        metadata = conn.execute("SELECT snapshot_id, municipality_code, release_date, fetched_at FROM igac.cadastral_snapshots WHERE snapshot_id=%s", (sid,)).fetchone()
        if metadata["municipality_code"] != "52001":
            raise ValueError("Unexpected geography")
        params = (sid, block, block)
        if name == "get_parcel_coverage":
            summary = conn.execute("SELECT count(*) AS parcels, count(*) FILTER (WHERE matched) AS matched, count(*) FILTER (WHERE NOT matched) AS unmatched, coalesce(sum(buildings),0) AS buildings FROM (SELECT p.parcel_id, count(b.building_id) AS buildings, count(b.building_id)>0 AS matched FROM igac.parcels p LEFT JOIN igac.buildings b ON b.snapshot_id=p.snapshot_id AND b.terreno_codigo=p.codigo WHERE " + SCOPE + " GROUP BY p.parcel_id) q", params).fetchone()
            rows = conn.execute("SELECT p.parcel_id, p.object_id, p.codigo, count(b.building_id) AS building_records FROM igac.parcels p LEFT JOIN igac.buildings b ON b.snapshot_id=p.snapshot_id AND b.terreno_codigo=p.codigo WHERE " + SCOPE + " GROUP BY p.parcel_id ORDER BY building_records DESC,p.codigo LIMIT 51 OFFSET %s", (*params, offset)).fetchall()
            return {"snapshot": metadata, "summary": summary, "rows": rows[:50], "truncated": len(rows)>50, "offset": offset}
        if name == "get_construction_categories":
            rows = conn.execute("SELECT b.construction_type, count(*) AS building_records FROM igac.parcels p JOIN igac.buildings b ON b.snapshot_id=p.snapshot_id AND b.terreno_codigo=p.codigo WHERE " + SCOPE + " GROUP BY b.construction_type ORDER BY building_records DESC,b.construction_type LIMIT 51", params).fetchall()
            return {"snapshot": metadata, "rows": rows[:50], "truncated": len(rows)>50}
        # Source IDs are never collapsed merely because cadastral building codes repeat.
        rows = conn.execute("WITH records AS (SELECT 'parcels' AS layer,p.codigo,p.shape_area,p.shape_length FROM igac.parcels p WHERE " + SCOPE + " UNION ALL SELECT 'buildings',b.codigo,b.shape_area,b.shape_length FROM igac.parcels p JOIN igac.buildings b ON b.snapshot_id=p.snapshot_id AND b.terreno_codigo=p.codigo WHERE " + SCOPE + ") SELECT layer,count(*) AS records,count(*)-count(DISTINCT codigo) AS records_omitted_by_code_deduplication,count(*) FILTER (WHERE shape_area IS NULL) AS missing_area,count(*) FILTER (WHERE shape_length IS NULL) AS missing_perimeter FROM records GROUP BY layer ORDER BY layer", (*params,*params)).fetchall()
        return {"snapshot": metadata, "rows": rows}


def json_value(value):
    """Convert known database result types without stringifying unexpected objects."""
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Non-finite result")
        return value
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("Non-finite result")
        return int(value) if value == value.to_integral_value() else json_value(float(value))
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, dict):
        if not all(isinstance(k, str) for k in value):
            raise ValueError("Invalid result keys")
        return {k: json_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_value(v) for v in value]
    raise ValueError("Unsupported result type")


def execute_tool(name, args):
    return json_value(_execute_tool(name, args))


TOOL_NAMES = ("get_data_freshness", "get_parcel_coverage", "get_construction_categories", "get_data_quality_summary", "get_sync_history")
DESCRIPTIONS = (
    "Latest successful sync check and historical source release; not proof of current conditions.",
    "Original/latest Pasto snapshot, coverage summary and at most 50 parcel IDs/counts; offset paginates. Use block for comparisons.",
    "Observed construction category counts for a selected snapshot/block. Not occupancy or safety.",
    "Missing area/perimeter and records lost if codes deduplicated, by layer; selected snapshot/block.",
    "UTC daily sync counts/durations by status and trigger for 1–7 calendar days, plus latest safe failure category. Not cadastral trends."
)
PROPERTIES = {"snapshot": {"type": "string", "enum": ["original", "latest"], "description": "Snapshot selection: original for the saved pilot, latest only for the latest successfully synced snapshot. This is NOT a block code."}, "block": {"type": "string", "pattern": "^[0-9]{17}$", "description": "Optional 17-digit parcel block code, for example 52001010300000150. OMIT this property for all blocks. NEVER put original, latest, all, or a snapshot ID here."}, "offset": {"type": "integer", "minimum": 0, "maximum": 10000}, "days": {"type": "integer", "minimum": 1, "maximum": 7}}
FIELDS = [[], ["snapshot", "block", "offset"], ["snapshot", "block"], ["snapshot", "block"], ["days"]]
TOOLS = [{"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": {k: PROPERTIES[k] for k in keys}, "additionalProperties": False, "required": ["snapshot"] if "snapshot" in keys else []}}} for n,d,keys in zip(TOOL_NAMES, DESCRIPTIONS, FIELDS)]
