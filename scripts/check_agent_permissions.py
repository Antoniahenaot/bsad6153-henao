"""Approval-required permission proof. Uses rollback-only writable transactions, not a read-only error."""
import argparse
import logging
import os
from pathlib import Path
import re
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv
from app.agent_tools import matching_targets

PROBES = {
    'agent_writer': [
        ('source DELETE denied', 'DELETE FROM igac.parcels WHERE false'),
        ('proposal status UPDATE denied', "UPDATE igac.agent_proposals SET status='accepted' WHERE false"),
        ('accepted proposal INSERT denied', "INSERT INTO igac.agent_proposals (run_id,content,evidence,status) VALUES (0,'authorization probe','{}'::jsonb,'accepted')")],
    'app_reader': [('proposal content UPDATE denied', "UPDATE igac.agent_proposals SET content='authorization probe' WHERE false")]
}


def probe(conn, sql):
    try:
        with conn.transaction():  # savepoint; an unexpected successful statement is still outer-rollback protected
            conn.execute(sql)
    except psycopg.Error as error:
        if error.sqlstate == '42501':
            return True
        code = error.sqlstate if isinstance(error.sqlstate, str) and re.fullmatch('[A-Z0-9]{5}', error.sqlstate) else 'unavailable'
        raise RuntimeError('Unexpected SQLSTATE '+code) from None
    raise RuntimeError('Unexpected authorization success')


def check_role(url, role):
    conn = psycopg.connect(url, connect_timeout=5, autocommit=True, row_factory=dict_row)
    try:
        with conn.transaction():
            conn.execute('SET TRANSACTION READ WRITE')
            conn.execute("SET LOCAL statement_timeout='5s'")
            conn.execute("SET LOCAL lock_timeout='2s'")
            row = conn.execute("SELECT current_user AS role,current_setting('transaction_read_only') AS ro").fetchone()
            if row != {'role':role,'ro':'off'} or not conn.pgconn.ssl_in_use:
                raise RuntimeError('Role, writable-test mode or client TLS check failed')
            print(role+': expected role, TLS and writable-test mode verified')
            source = conn.execute("SELECT c.relname,has_table_privilege(current_user,c.oid,'SELECT') AS can_select,"
                "(has_table_privilege(current_user,c.oid,'INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER') OR "
                "has_any_column_privilege(current_user,c.oid,'INSERT,UPDATE,REFERENCES')) AS can_write "
                "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='igac' "
                "AND c.relname IN ('cadastral_snapshots','parcels','buildings','sync_runs')").fetchall()
            if len(source)!=4 or not all(r['can_select'] and not r['can_write'] for r in source):
                raise RuntimeError('Unexpected source privileges')
            attrs=conn.execute('SELECT rolcanlogin,rolsuper,rolcreatedb,rolcreaterole,rolreplication,rolbypassrls,rolinherit '
                               'FROM pg_roles WHERE rolname=current_user').fetchone()
            if not attrs['rolcanlogin'] or any(v for k,v in attrs.items() if k!='rolcanlogin'):
                raise RuntimeError('Unexpected role attributes')
            for privilege,expected in [('INSERT',{'run_id','content','evidence'} if role=='agent_writer' else set()),
                                       ('UPDATE',set() if role=='agent_writer' else {'status','reviewed_at','reviewer_note'})]:
                columns=conn.execute("SELECT attname FROM pg_attribute WHERE attrelid='igac.agent_proposals'::regclass "
                    'AND attnum>0 AND NOT attisdropped AND has_column_privilege(current_user,attrelid,attnum,%s)',(privilege,)).fetchall()
                if {r['attname'] for r in columns}!=expected:
                    raise RuntimeError('Unexpected proposal column privileges')
            tables=conn.execute("SELECT c.relname,has_table_privilege(current_user,c.oid,'SELECT') AS can_select,"
                "has_table_privilege(current_user,c.oid,'DELETE,TRUNCATE,REFERENCES,TRIGGER') AS extra "
                "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='igac' "
                "AND c.relname IN ('agent_runs','agent_proposals')").fetchall()
            if len(tables)!=2 or not all(r['can_select'] and not r['extra'] for r in tables):
                raise RuntimeError('Unexpected agent table access')
            logs=conn.execute("SELECT has_table_privilege(current_user,'igac.agent_runs','INSERT') AS ins,"
                "has_table_privilege(current_user,'igac.agent_runs','UPDATE') AS upd").fetchone()
            if logs != {'ins':role=='agent_writer','upd':role=='agent_writer'}:
                raise RuntimeError('Unexpected log-writing permissions')
            sequences=conn.execute("SELECT c.relname,has_sequence_privilege(current_user,c.oid,'USAGE,SELECT,UPDATE') AS access "
                "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='igac' "
                "AND c.relkind='S' AND c.relname IN ('agent_runs_run_id_seq','agent_proposals_proposal_id_seq')").fetchall()
            if len(sequences)!=2 or any(r['access'] for r in sequences):
                raise RuntimeError('Unexpected identity sequence permissions')
            for name,sql in PROBES[role]:
                probe(conn,sql)
                print(role+': '+name+' — SQLSTATE 42501')
            raise psycopg.Rollback()
        print(role+': outer transaction rolled back')
    finally:
        try:
            conn.rollback()
        finally:
            conn.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--allow-live',action='store_true')
    args=parser.parse_args()
    if not args.allow_live:parser.error('Separate approval and --allow-live required; nothing executed')
    logging.getLogger('dotenv.main').disabled=True
    load_dotenv(ROOT/'.env',verbose=False,interpolate=False)
    try:
        if not matching_targets():raise RuntimeError('Targets differ')
        for role,key in [('agent_writer','AGENT_DATABASE_URL'),('app_reader','APP_DATABASE_URL')]:
            check_role(os.environ[key],role)
        return 0
    except Exception:
        print('Permission verification stopped: unexpected configuration, privilege or SQL result; details withheld. No automatic retry.')
        return 1


if __name__=='__main__':raise SystemExit(main())
