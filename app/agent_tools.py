"""Read candidates and validate facts; write pending proposals and human decisions separately."""
from contextlib import contextmanager
from datetime import date, datetime
import json
import os
import re
from urllib.parse import urlsplit, unquote, parse_qs

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from app.chat_tools import reader, json_value, ORIGINAL_RUN

MAX_ITEMS = 5
REASONS = {'unmatched_parcel', 'repeated_building_code'}


def block_code(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9]{17}', value):
        raise ValueError('A 17-digit block is required')
    return value


def positive_id(value):
    if type(value) is not int or value < 1:
        raise ValueError('Positive integer ID required')
    return value


def _url_target(url, role):
    p = urlsplit(url or '')
    user = unquote(p.username or '')
    if p.scheme not in {'postgres', 'postgresql'} or not p.hostname or not p.password:
        raise PermissionError('Database configuration unavailable')
    if user != role and not user.startswith(role + '.'):
        raise PermissionError('Unexpected configured role')
    if parse_qs(p.query).get('sslmode') not in (['require'], ['verify-ca'], ['verify-full']):
        raise PermissionError('Explicit TLS required')
    suffix = user[len(role):]
    return p.hostname, p.port or 5432, p.path, suffix


def matching_targets():
    return _url_target(os.environ.get('APP_DATABASE_URL'), 'app_reader') == _url_target(
        os.environ.get('AGENT_DATABASE_URL'), 'agent_writer')


@contextmanager
def writer():
    # Only this path reads AGENT_DATABASE_URL. Never fall back to another role.
    if not matching_targets():
        raise PermissionError('Reader and writer targets differ')
    with psycopg.connect(os.environ['AGENT_DATABASE_URL'], connect_timeout=5,
                         autocommit=True, row_factory=dict_row) as conn:
        with conn.transaction():
            conn.execute('SET LOCAL statement_timeout = \'5s\'')
            conn.execute('SET LOCAL lock_timeout = \'2s\'')
            if conn.execute('SELECT current_user AS role').fetchone()['role'] != 'agent_writer':
                raise PermissionError('Expected agent_writer')
            if not conn.pgconn.ssl_in_use:
                raise PermissionError('Client TLS required')
            yield conn


@contextmanager
def human_reviewer():
    # Separate permission path: never reads or uses the agent-writer secret.
    url = os.environ.get('APP_DATABASE_URL')
    _url_target(url, 'app_reader')
    with psycopg.connect(url, connect_timeout=5, autocommit=True, row_factory=dict_row) as conn:
        with conn.transaction():
            conn.execute('SET TRANSACTION READ WRITE')
            conn.execute('SET LOCAL statement_timeout = \'5s\'')
            conn.execute('SET LOCAL lock_timeout = \'2s\'')
            if conn.execute('SELECT current_user AS role').fetchone()['role'] != 'app_reader':
                raise PermissionError('Expected human review role')
            if not conn.pgconn.ssl_in_use:
                raise PermissionError('Client TLS required')
            yield conn


def available_blocks():
    with reader() as conn:
        rows = conn.execute('SELECT DISTINCT p.manzana_codigo FROM igac.parcels p '
            'JOIN igac.cadastral_snapshots s USING(snapshot_id) WHERE s.source_run_id=%s '
            'AND p.manzana_codigo ~ %s ORDER BY p.manzana_codigo LIMIT 500',
            (ORIGINAL_RUN, r'^[0-9]{17}$')).fetchall()
    return [row['manzana_codigo'] for row in rows]


def candidates(snapshot_id, block):
    """At most three unmatched parcels and two representative repeated-code records."""
    positive_id(snapshot_id)
    block_code(block)
    with reader() as conn:
        scope = conn.execute('SELECT snapshot_id FROM igac.cadastral_snapshots '
            'WHERE snapshot_id=%s AND source_run_id=%s AND municipality_code=%s',
            (snapshot_id, ORIGINAL_RUN, '52001')).fetchone()
        if not scope:
            raise ValueError('Original Pasto snapshot required')
        parcels = conn.execute('SELECT p.parcel_id AS record_id,p.object_id,p.codigo '
            'FROM igac.parcels p WHERE p.snapshot_id=%s AND p.manzana_codigo=%s '
            'AND NOT EXISTS (SELECT 1 FROM igac.buildings b WHERE b.snapshot_id=p.snapshot_id '
            'AND b.terreno_codigo=p.codigo) ORDER BY p.object_id LIMIT 3', (snapshot_id, block)).fetchall()
        buildings = conn.execute('WITH grouped AS (SELECT b.building_id AS record_id,b.object_id,b.codigo,'
            'count(*) OVER (PARTITION BY b.codigo) AS duplicate_count,'
            'row_number() OVER (PARTITION BY b.codigo ORDER BY b.object_id) AS position '
            'FROM igac.buildings b JOIN igac.parcels p ON p.snapshot_id=b.snapshot_id AND p.codigo=b.terreno_codigo '
            'WHERE b.snapshot_id=%s AND p.manzana_codigo=%s) '
            'SELECT record_id,object_id,codigo,duplicate_count FROM grouped '
            'WHERE duplicate_count>1 AND position=1 ORDER BY object_id LIMIT 2', (snapshot_id, block)).fetchall()
    items = [{'candidate_id': 'parcel:' + str(x['record_id']), 'kind': 'parcel',
              'reason_code': 'unmatched_parcel', **x} for x in parcels]
    items += [{'candidate_id': 'building:' + str(x['record_id']), 'kind': 'building',
               'reason_code': 'repeated_building_code', **x} for x in buildings]
    return json_value(items)



def build_evidence(snapshot_id, block, items, fresh, coverage, quality, allowed):
    """Tool citations are constructed from executed reads, never supplied by the model."""
    return {'snapshot_id': snapshot_id, 'block': block, 'items': items, 'tool_calls': [
        {'tool': 'get_data_freshness', 'arguments': {}, 'returned_rows': len(fresh.get('rows', []))},
        {'tool': 'get_parcel_coverage', 'arguments': {'snapshot': 'original', 'block': block},
         'returned_rows': len(coverage.get('rows', []))},
        {'tool': 'get_data_quality_summary', 'arguments': {'snapshot': 'original', 'block': block},
         'returned_rows': len(quality.get('rows', []))},
        {'tool': 'get_review_candidates', 'arguments': {'snapshot_id': snapshot_id, 'block': block},
         'returned_rows': len(allowed), 'record_ids': [x['candidate_id'] for x in allowed]}]}


def validate_evidence(evidence):
    """Check IDs, scope AND reasons against the database; no dynamic SQL identifiers."""
    if not isinstance(evidence, dict) or set(evidence) != {'snapshot_id', 'block', 'items', 'tool_calls'}:
        raise ValueError('Invalid evidence shape')
    sid, block, items = evidence['snapshot_id'], evidence['block'], evidence['items']
    positive_id(sid)
    block_code(block)
    if not isinstance(items, list) or not 1 <= len(items) <= MAX_ITEMS:
        raise ValueError('Invalid evidence count')
    # Re-fetch canonical candidates so mere existence of an unrelated ID is insufficient.
    canonical = {x['candidate_id']: x for x in candidates(sid, block)}
    calls = evidence['tool_calls']
    if not isinstance(calls, list) or len(calls) != 4:
        raise ValueError('Tool citations required')
    expected = [('get_data_freshness', {}),
                ('get_parcel_coverage', {'snapshot': 'original', 'block': block}),
                ('get_data_quality_summary', {'snapshot': 'original', 'block': block}),
                ('get_review_candidates', {'snapshot_id': sid, 'block': block})]
    for call, (name, args) in zip(calls, expected):
        if not isinstance(call, dict) or call.get('tool') != name or call.get('arguments') != args:
            raise ValueError('Out-of-scope tool citation')
        count = call.get('returned_rows')
        if type(count) is not int or not 0 <= count <= 50:
            raise ValueError('Invalid tool row count')
    if set(calls[-1].get('record_ids', [])) != set(canonical):
        raise ValueError('Candidate evidence changed since retrieval')
    seen = set()
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get('candidate_id'), str):
            raise ValueError('Invalid evidence item')
        key = item['candidate_id']
        if key in seen or key not in canonical or item != canonical[key]:
            raise ValueError('Fabricated, changed, duplicated or out-of-scope evidence')
        seen.add(key)
    return True


def select_items(model_text, allowed):
    """Model may prioritize existing candidates only; no approval/content/SQL fields."""
    data = json.loads(model_text)
    if not isinstance(data, dict) or set(data) != {'items'} or not isinstance(data['items'], list):
        raise ValueError('Invalid model shape')
    if not 1 <= len(data['items']) <= MAX_ITEMS:
        raise ValueError('Invalid model item count')
    by_id = {x['candidate_id']: x for x in allowed}
    selected, seen = [], set()
    for item in data['items']:
        if not isinstance(item, dict) or set(item) != {'candidate_id'}:
            raise ValueError('Unexpected model action')
        key = item['candidate_id']
        if not isinstance(key, str) or key not in by_id or key in seen:
            raise ValueError('Invalid model citation')
        selected.append(by_id[key])
        seen.add(key)
    return selected


def proposal_content(evidence):
    """Facts and numbers come from validated database data, not model prose."""
    lines = [f"Historical Pasto block {evidence['block']}; snapshot {evidence['snapshot_id']}.",
             'Human data review only. These flags do not prove errors, vacancy, safety or maintenance needs.']
    for item in evidence['items']:
        label = f"{item['candidate_id']} / source OBJECTID {item['object_id']} / code {item['codigo']}"
        if item['reason_code'] == 'unmatched_parcel':
            lines.append(label + ': no returned building match. Review source coverage and linking before drawing conclusions; vacancy is unknown.')
        else:
            lines.append(label + f": code shared by {item['duplicate_count']} distinct source records in this block. Review context; preserve distinct source IDs and do not automatically deduplicate.")
    return '\n'.join(lines)


def start_run(goal, steps):
    with writer() as conn:
        return conn.execute('INSERT INTO igac.agent_runs (goal,steps) VALUES (%s,%s) RETURNING run_id',
                            (goal, Jsonb(steps))).fetchone()['run_id']


def _update(conn, run_id, status, steps, usage):
    row = conn.execute('UPDATE igac.agent_runs SET status=%s,steps=%s,tokens_in=%s,tokens_out=%s,'
        "cost_usd=%s,paid_equivalent_usd=%s,finished_at=CASE WHEN %s='running' THEN NULL ELSE now() END "
        'WHERE run_id=%s AND status=%s RETURNING run_id',
        (status, Jsonb(steps), usage['tokens_in'], usage['tokens_out'], usage['cost_usd'],
         usage['paid_equivalent_usd'], status, run_id, 'running')).fetchone()
    if row is None:
        raise ValueError('Run is missing or already terminal')


def persist_run(run_id, status, steps, usage):
    with writer() as conn:
        _update(conn, run_id, status, steps, usage)


def save_proposal(content, evidence, *, run_id, connection):
    """Insert only permitted columns. Caller owns the writer transaction."""
    positive_id(run_id)
    validate_evidence(evidence)
    if content != proposal_content(evidence):
        raise ValueError('Proposal content differs from validated facts')
    return connection.execute('INSERT INTO igac.agent_proposals (run_id,content,evidence) '
        'VALUES (%s,%s,%s) RETURNING proposal_id', (run_id, content, Jsonb(evidence))).fetchone()['proposal_id']


def save_and_finish(run_id, content, evidence, steps, usage, *, guard):
    # Proposal and terminal run log commit together; failure rolls both back.
    with writer() as conn:
        guard()
        proposal_id = save_proposal(content, evidence, run_id=run_id, connection=conn)
        guard()
        steps[-2]['result']['proposal_id'] = proposal_id
        _update(conn, run_id, 'success', steps, usage)
        guard()
    return proposal_id


def recent_proposals():
    with reader() as conn:
        return json_value(conn.execute('SELECT p.proposal_id,p.run_id,p.created_at,p.content,p.evidence,p.status,'
            'p.reviewed_at,p.reviewer_note,r.steps->3 AS selection_step '
            'FROM igac.agent_proposals p JOIN igac.agent_runs r ON r.run_id=p.run_id '
            'ORDER BY p.created_at DESC,p.proposal_id DESC LIMIT 20').fetchall())


def recent_runs():
    with reader() as conn:
        return json_value(conn.execute('SELECT run_id,started_at,finished_at,status,goal,steps,'
            'tokens_in,tokens_out,cost_usd,paid_equivalent_usd FROM igac.agent_runs '
            'ORDER BY started_at DESC,run_id DESC LIMIT 5').fetchall())


def review_proposal(proposal_id, decision, note, *, authenticated=False):
    if not authenticated:
        raise PermissionError('Sign-in required')
    positive_id(proposal_id)
    if decision not in {'accepted', 'rejected'} or not isinstance(note, str) or not 1 <= len(note.strip()) <= 500 or '\x00' in note:
        raise ValueError('Explicit decision and note required')
    with human_reviewer() as conn:
        row = conn.execute('UPDATE igac.agent_proposals SET status=%s,reviewed_at=now(),reviewer_note=%s '
            'WHERE proposal_id=%s AND status=%s RETURNING proposal_id',
            (decision, note, proposal_id, 'pending')).fetchone()
    return row is not None
