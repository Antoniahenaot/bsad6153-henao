"""Bounded, code-built context from successful tool results. No I/O or model calls."""
from datetime import date, datetime, timedelta, timezone
import math
import re

MAX_SUMMARY_CHARS = 6000
TRIGGERS = {'local', 'manual', 'scheduled'}


def _count(value):
    return value if type(value) is int and value >= 0 else None


def _stamp(value):
    try:
        stamp = datetime.fromisoformat(value) if isinstance(value, str) else value
        if not isinstance(stamp, datetime) or stamp.tzinfo is None:
            return 'unavailable'
        return stamp.astimezone(timezone.utc).isoformat().replace('+00:00', 'Z')
    except (ValueError, TypeError, OverflowError):
        return 'unavailable'


def _release(value):
    try:
        return date.fromisoformat(value).isoformat() if isinstance(value, str) else 'unavailable'
    except ValueError:
        return 'unavailable'


def _trigger(value):
    return value if isinstance(value, str) and value in TRIGGERS else 'unavailable'


def _number(value):
    return str(value) if type(value) in (int, float) and math.isfinite(value) and value >= 0 else 'unavailable'


def _missing(value, denominator):
    count = _count(value)
    if count is None or denominator is None or count > denominator:
        return 'unavailable'
    percent = f'{100 * count / denominator:.2f}%' if denominator else 'unavailable (zero denominator)'
    return f'{count}; {percent}'


def evidence_summary(question, trace, now):
    """Add context, not a new answer or a claim that model reasoning is validated."""
    if not isinstance(trace, list):
        return ''
    lines, seen = [], set()

    def add(line):
        if line not in seen:
            seen.add(line)
            lines.append(line)

    for event in trace[:6]:
        if not isinstance(event, dict):
            continue
        payload, args = event.get('result'), event.get('arguments')
        if not isinstance(payload, dict) or 'error' in payload or not isinstance(args, dict):
            continue
        name = event.get('tool')
        if name not in {'get_data_freshness', 'get_parcel_coverage', 'get_construction_categories',
                        'get_data_quality_summary', 'get_sync_history'}:
            continue
        scope = args.get('snapshot') if args.get('snapshot') in ('original', 'latest') else 'unavailable'
        block = args.get('block')
        block = block if isinstance(block, str) and re.fullmatch(r'[0-9]{17}', block) else 'all blocks'
        metadata = payload.get('snapshot')
        if isinstance(metadata, dict):
            sid = _count(metadata.get('snapshot_id'))
            municipality = metadata.get('municipality_code')
            municipality = municipality if isinstance(municipality, str) and re.fullmatch(r'[0-9]{5}', municipality) else 'unavailable'
            add(f'Snapshot {sid if sid is not None else "unavailable"}; requested scope: {scope}; {block}; '
                f'municipality code: {municipality}; historical source release: {_release(metadata.get("release_date"))}; '
                f'saved download time (UTC): {_stamp(metadata.get("fetched_at"))}.')
        rows = payload.get('rows')
        rows = rows[:50] if isinstance(rows, list) else []
        if name == 'get_data_freshness' and re.search(r'\b(sync|freshness|refresh)\b|source release', question, re.I):
            row = rows[0] if rows and isinstance(rows[0], dict) else {}
            add(f'Latest successful sync check (UTC): {_stamp(row.get("finished_at"))}; '
                f'trigger: {_trigger(row.get("trigger_type"))}; historical source release: {_release(row.get("release_date"))}. '
                'A successful check is not evidence of current source conditions or new construction.')
        if name == 'get_data_quality_summary':
            for row in rows:
                if not isinstance(row, dict) or row.get('layer') not in ('parcels', 'buildings'):
                    continue
                n = _count(row.get('records'))
                add(f'{row["layer"]} ({scope}; {block}): denominator {n if n is not None else "unavailable"}; '
                    f'missing area: {_missing(row.get("missing_area"), n)}; '
                    f'missing perimeter: {_missing(row.get("missing_perimeter"), n)}.')
                omitted = _count(row.get('records_omitted_by_code_deduplication'))
                if row['layer'] == 'buildings' and omitted is not None:
                    add(f'Code-only deduplication would omit {omitted} building records in this scope. '
                        'Repeated building codes do not necessarily mean duplicate records; preserve distinct source IDs and do not automatically delete records.')
        if name == 'get_sync_history':
            days = _count(payload.get('days'))
            if days is not None and 1 <= days <= 7 and isinstance(now, datetime) and now.tzinfo is not None:
                today = now.astimezone(timezone.utc).date()
                add(f'Request-time UTC window: {(today-timedelta(days=days-1)).isoformat()} through {today.isoformat()} UTC, '
                    'based on request start; database queries occur afterward. The current UTC day is incomplete; these are operational checks, not source-change trends.')
            for row in rows:
                if not isinstance(row, dict) or row.get('status') not in ('success', 'failed'):
                    continue
                day = _release(row.get('utc_day'))
                add(f'{day} UTC; status: {row["status"]}; trigger: {_trigger(row.get("trigger_type"))}; '
                    f'runs: {_number(row.get("runs"))}; duration seconds min/mean/max: '
                    f'{_number(row.get("minimum_seconds"))} / {_number(row.get("average_seconds"))} / {_number(row.get("maximum_seconds"))}.')
            failures = payload.get('latest_failure')
            if isinstance(failures, list) and failures and isinstance(failures[0], dict):
                row = failures[0]
                category = row.get('error_category')
                category = category if category in ('fetch', 'validation', 'database') else 'unavailable'
                add(f'Latest recorded failed sync (may be outside the requested window): '
                    f'started {_stamp(row.get("started_at"))}; finished {_stamp(row.get("finished_at"))}; '
                    f'trigger: {_trigger(row.get("trigger_type"))}; safe category: {category}.')
            if payload.get('truncated') is True:
                add('Sync-history rows are truncated; this summary is not a complete history.')
    if not lines:
        return ''
    text = 'Verified tool context (code-built; model reasoning is not independently validated):\n' + '\n'.join('- '+line for line in lines)
    if len(text) > MAX_SUMMARY_CHARS:
        suffix = '\n[Context summary shortened; inspect the full tool trace.]'
        text = text[:MAX_SUMMARY_CHARS-len(suffix)] + suffix
    return text
