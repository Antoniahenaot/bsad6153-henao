"""Explicit live six-run agent evaluation; does not grade outcomes for the student."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import logging
from pathlib import Path
import subprocess
import sys
import time
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv
from app.agent import run_agent

COLUMNS = ['id', 'block', 'task', 'success_criteria', 'expected_behavior']
FIELDS = ['task_id', 'repeat', 'block', 'task', 'success_criteria', 'expected_behavior', 'executed_at_utc',
          'commit', 'tasks_sha256', 'run_id', 'proposal_id', 'status', 'model_requests', 'tokens_in', 'tokens_out',
          'cost_usd', 'paid_equivalent_usd', 'seconds', 'steps', 'result', 'human_success', 'human_reason']


def read_tasks(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        rows = csv.DictReader(f)
        if rows.fieldnames != COLUMNS:
            raise ValueError('Task columns')
        values = list(rows)
    if len(values) < 3 or len({r['id'] for r in values}) != len(values):
        raise ValueError('At least three unique tasks required')
    if not any(r['expected_behavior'] == 'stop_if_scope_empty' for r in values):
        raise ValueError('A stop case is required')
    for row in values:
        if set(row) != set(COLUMNS) or any(not isinstance(v, str) or not v.strip() for v in row.values()):
            raise ValueError('Incomplete task')
        from app.agent_tools import block_code
        block_code(row['block'])
    return values


def evaluate(tasks, output, *, agent=run_agent, pause=time.sleep, delay=65, commit='unknown', digest='unknown'):
    with output.open('x', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        number = 0
        for task in tasks:
            for repeat in (1, 2):
                if number:
                    pause(delay)
                number += 1
                stamp = datetime.now(timezone.utc).isoformat()
                result = agent(task['block'], authenticated=True)
                row = {key: result.get(key, '') for key in FIELDS}
                row.update(task_id=task['id'], repeat=repeat, block=task['block'], task=task['task'],
                    success_criteria=task['success_criteria'], expected_behavior=task['expected_behavior'],
                    executed_at_utc=stamp, commit=commit, tasks_sha256=digest,
                    steps=json.dumps(result['steps'], default=str), result=json.dumps(result, default=str),
                    human_success='', human_reason='')
                writer.writerow(row)
                f.flush()
                print(f"Task {task['id']} repeat {repeat}: recorded {result['status']}; human judgment pending")
                if result['status'] == 'failed' or not result['logging_complete']:
                    raise RuntimeError('Stopped after an operational/validation failure; partial evidence preserved')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--allow-live', action='store_true')
    parser.add_argument('--output', type=Path, default=ROOT/'evals/results/m6.csv')
    args = parser.parse_args()
    if not args.allow_live:
        parser.error('Separate approval and --allow-live required; nothing executed')
    logging.getLogger('dotenv.main').disabled = True
    load_dotenv(ROOT/'.env', verbose=False, interpolate=False)
    try:
        source = ROOT/'evals/agent_tasks.csv'
        tasks = read_tasks(source)
        commit = subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip()
        if subprocess.check_output(['git','status','--porcelain'], cwd=ROOT, text=True).strip():
            commit += '-dirty'
        args.output.parent.mkdir(parents=True, exist_ok=True)
        evaluate(tasks, args.output, commit=commit, digest=hashlib.sha256(source.read_bytes()).hexdigest())
        return 0
    except Exception:
        print('Agent evaluation stopped; sensitive details withheld. Do not overwrite or automatically rerun partial results.')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
