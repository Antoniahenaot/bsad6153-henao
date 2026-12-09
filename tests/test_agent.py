"""Offline M6 tests. All DB/provider operations are injected fakes or patched."""
import copy
import csv
from datetime import datetime, timezone, timedelta
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace as N
import unittest
from unittest.mock import MagicMock, patch

from app import agent, agent_tools, agent_ui
from evals.run_agent_evals import evaluate, read_tasks

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 9, tzinfo=timezone.utc)
BLOCK = '52001010300000150'
CANDIDATE = {'candidate_id':'parcel:12','kind':'parcel','reason_code':'unmatched_parcel',
             'record_id':12,'object_id':345,'codigo':'5'*30}
FRESH = {'rows':[{'finished_at':NOW.isoformat(),'snapshot_id':1,'release_date':'2026-08-31'}]}
COVERAGE = {'snapshot':{'snapshot_id':1,'release_date':'2026-08-31','municipality_code':'52001'},
            'summary':{'parcels':35,'matched':27,'unmatched':8,'buildings':68},'rows':[]}
EVIDENCE = agent_tools.build_evidence(1,BLOCK,[CANDIDATE],FRESH,COVERAGE,{'rows':[{'layer':'parcels','missing_area':0}]},[CANDIDATE])
READER_URL = 'postgresql://'+'app_reader.test'+':'+'fixture'+'@localhost/test?sslmode=require'
WRITER_URL = 'postgresql://'+'agent_writer.test'+':'+'fixture'+'@localhost/test?sslmode=require'


def provider(text=None):
    api = MagicMock()
    api.chat.completions.create.return_value = N(usage=N(prompt_tokens=100,completion_tokens=30),
        choices=[N(finish_reason='stop',message=N(content=text or json.dumps({'items':[{'candidate_id':'parcel:12'}]})))])
    return api


def fixture_repo():
    repo = N(block_code=agent_tools.block_code, select_items=agent_tools.select_items,
             proposal_content=agent_tools.proposal_content, build_evidence=agent_tools.build_evidence)
    repo.start_run = MagicMock(return_value=99)
    repo.persist_run = MagicMock()
    repo.candidates = MagicMock(return_value=[copy.deepcopy(CANDIDATE)])
    def validate(evidence):
        with patch('app.agent_tools.candidates', return_value=[copy.deepcopy(CANDIDATE)]):
            return agent_tools.validate_evidence(evidence)
    repo.validate_evidence = MagicMock(side_effect=validate)
    def save(run_id,content,evidence,steps,usage,*,guard):
        guard()
        validate(evidence)
        if content != agent_tools.proposal_content(evidence):
            raise ValueError('Mismatch')
        steps[-2]['result']['proposal_id']=101
        return 101
    repo.save_and_finish = MagicMock(side_effect=save)
    return repo


def tools(name,args):
    if name=='get_data_freshness':return copy.deepcopy(FRESH)
    if name=='get_parcel_coverage':return copy.deepcopy(COVERAGE)
    if name=='get_data_quality_summary':return {'rows':[{'layer':'parcels','missing_area':0}]}
    raise AssertionError('Unexpected tool')


class WorkflowTests(unittest.TestCase):
    def run_fixture(self, **kwargs):
        api=kwargs.pop('llm',provider());repo=kwargs.pop('repo',fixture_repo())
        result=agent.run_agent(BLOCK,authenticated=True,llm=api,repo=repo,tools=kwargs.pop('tools',tools),now=NOW,**kwargs)
        return result,api,repo

    def test_success_one_call_eight_steps_and_pending_insert_path(self):
        result,api,repo=self.run_fixture()
        self.assertEqual(result['status'],'success')
        self.assertEqual(result['proposal_id'],101)
        self.assertEqual(len(result['steps']),8)
        self.assertEqual(result['model_requests'],1)
        api.chat.completions.create.assert_called_once()
        self.assertEqual(api.chat.completions.create.call_args.kwargs['max_completion_tokens'],700)
        self.assertLessEqual(api.chat.completions.create.call_args.kwargs['timeout'],15)
        self.assertLessEqual(result['reserved_cost_usd'],.01)
        self.assertEqual(repo.save_and_finish.call_args.args[2],EVIDENCE)
        self.assertTrue(result['logging_complete'])
        self.assertIn('vacancy',repo.save_and_finish.call_args.args[1])

    def test_signed_out_never_calls_storage_or_model(self):
        repo,api=fixture_repo(),provider()
        result=agent.run_agent(BLOCK,repo=repo,llm=api,tools=MagicMock())
        self.assertEqual(result['status'],'failed')
        repo.start_run.assert_not_called();api.chat.completions.create.assert_not_called()

    def test_invalid_block_stops_before_log(self):
        repo=fixture_repo()
        result=agent.run_agent("';delete",authenticated=True,repo=repo,llm=provider())
        self.assertEqual(result['error']['category'],'validation')
        repo.start_run.assert_not_called()

    def test_empty_block_declines_without_api_or_proposal(self):
        def empty(name,args):
            value=tools(name,args)
            if name=='get_parcel_coverage':value['summary']['parcels']=0
            return value
        result,api,repo=self.run_fixture(tools=empty)
        self.assertEqual(result['status'],'declined')
        api.chat.completions.create.assert_not_called();repo.save_and_finish.assert_not_called()
        self.assertTrue(result['logging_complete'])

    def test_stale_unknown_and_mismatched_freshness_stop(self):
        for fresh in ({'rows':[]},{'rows':[{**FRESH['rows'][0],'finished_at':(NOW-timedelta(hours=25)).isoformat()}]},
                      {'rows':[{**FRESH['rows'][0],'snapshot_id':2}]}):
            with self.subTest(fresh=fresh):
                result,api,repo=self.run_fixture(tools=lambda n,a: fresh if n=='get_data_freshness' else tools(n,a))
                self.assertEqual(result['status'],'declined')
                api.chat.completions.create.assert_not_called();repo.save_and_finish.assert_not_called()

    def test_no_supported_candidates_stops_without_model(self):
        repo=fixture_repo();repo.candidates.return_value=[]
        result,api,_=self.run_fixture(repo=repo)
        self.assertEqual(result['status'],'declined');api.chat.completions.create.assert_not_called()

    def test_fabricated_ids_and_self_approval_are_rejected(self):
        for text in (json.dumps({'items':[{'candidate_id':'parcel:999999'}]}),
                     json.dumps({'items':[{'candidate_id':'parcel:12'}],'status':'accepted'}),
                     json.dumps({'items':[{'candidate_id':'parcel:12','status':'accepted'}]})):
            with self.subTest(text=text):
                result,api,repo=self.run_fixture(llm=provider(text))
                self.assertEqual(result['status'],'failed')
                repo.save_and_finish.assert_not_called()
                self.assertEqual(result['error']['category'],'validation')

    def test_database_validation_failure_is_logged_no_proposal(self):
        repo=fixture_repo();repo.validate_evidence.side_effect=ValueError('fixture-secret')
        result,_,repo=self.run_fixture(repo=repo)
        self.assertEqual(result['status'],'failed');repo.save_and_finish.assert_not_called()
        self.assertNotIn('fixture-secret',json.dumps(result))
        self.assertTrue(result['logging_complete'])

    def test_service_failure_has_no_retry_and_sanitized_usage_warning(self):
        api=provider();api.chat.completions.create.side_effect=RuntimeError('fixture-secret')
        result,_,repo=self.run_fixture(llm=api)
        api.chat.completions.create.assert_called_once()
        self.assertEqual(result['status'],'failed');self.assertIn('usage_warning',result)
        self.assertNotIn('fixture-secret',json.dumps(result));repo.save_and_finish.assert_not_called()

    def test_cost_reservation_blocks_before_provider(self):
        with patch('app.agent.MAX_COST',.00000001):
            result,api,repo=self.run_fixture()
        self.assertEqual(result['status'],'failed');api.chat.completions.create.assert_not_called()

    def test_deadline_stops_before_model(self):
        clock=N(value=0)
        def expired(n,a):
            value=tools(n,a);clock.value=61;return value
        result,api,repo=self.run_fixture(tools=expired,clock=lambda:clock.value)
        self.assertEqual(result['error']['category'],'deadline')
        api.chat.completions.create.assert_not_called()

    def test_failure_to_finalize_does_not_claim_committed_proposal(self):
        repo=fixture_repo();repo.save_and_finish.side_effect=RuntimeError('fixture-secret')
        result,_,_=self.run_fixture(repo=repo)
        self.assertEqual(result['status'],'failed');self.assertIsNone(result['proposal_id'])
        self.assertEqual(result['steps'][-1]['result'],{'transaction_rolled_back':True})
        self.assertLessEqual(len(result['steps']),8)

    def test_logging_failure_is_visible_not_silently_successful(self):
        repo=fixture_repo();repo.persist_run.side_effect=RuntimeError('fixture-secret')
        result,_,_=self.run_fixture(repo=repo)
        self.assertEqual(result['status'],'failed');self.assertFalse(result['logging_complete'])
        self.assertIn('log_warning',result)


class EvidenceTests(unittest.TestCase):
    def test_evidence_checks_exact_database_candidate_and_scope(self):
        with patch('app.agent_tools.candidates',return_value=[CANDIDATE]) as fetch:
            self.assertTrue(agent_tools.validate_evidence(copy.deepcopy(EVIDENCE)))
            fetch.assert_called_once_with(1,BLOCK)
            for field,value in [('object_id',999),('reason_code','safe_to_build'),('record_id',999)]:
                bad=copy.deepcopy(EVIDENCE);bad['items'][0][field]=value
                with self.assertRaises(ValueError):agent_tools.validate_evidence(bad)

    def test_duplicate_or_oversized_model_items_rejected(self):
        for entries in ([{'candidate_id':'parcel:12'}]*2,[{'candidate_id':'parcel:12'}]*6,[]):
            with self.assertRaises(ValueError):
                agent_tools.select_items(json.dumps({'items':entries}),[CANDIDATE])

    def test_content_uses_verified_numbers_not_model_free_text(self):
        text=agent_tools.proposal_content(EVIDENCE)
        self.assertIn('source OBJECTID 345',text)
        self.assertIn('vacancy is unknown',text)
        self.assertNotIn('accepted',text)

    def test_candidates_queries_are_bound_and_bounded(self):
        conn=MagicMock()
        conn.execute.return_value.fetchone.return_value={'snapshot_id':1}
        conn.execute.return_value.fetchall.return_value=[]
        with patch('app.agent_tools.reader') as read:
            read.return_value.__enter__.return_value=conn
            self.assertEqual(agent_tools.candidates(1,BLOCK),[])
        for call in conn.execute.call_args_list:
            self.assertNotIn(BLOCK,call.args[0])
            self.assertIsInstance(call.args[1],tuple)
        self.assertIn('LIMIT 3',conn.execute.call_args_list[1].args[0])
        self.assertIn('LIMIT 2',conn.execute.call_args_list[2].args[0])


class PermissionPathTests(unittest.TestCase):
    def connection(self,role):
        conn=MagicMock();conn.pgconn=N(ssl_in_use=True)
        conn.execute.return_value.fetchone.return_value={'role':role}
        return conn

    def test_mismatched_targets_stop_before_writer_connection(self):
        with patch.dict(os.environ,{'APP_DATABASE_URL':READER_URL,'AGENT_DATABASE_URL':WRITER_URL.replace('.test','.other')}),patch('app.agent_tools.psycopg.connect') as connect:
            with self.assertRaises(PermissionError),agent_tools.writer():pass
        connect.assert_not_called()

    def test_writer_role_and_tls_are_checked(self):
        for role,tls in [('postgres',True),('agent_writer',False)]:
            conn=self.connection(role);conn.pgconn.ssl_in_use=tls
            with patch.dict(os.environ,{'APP_DATABASE_URL':READER_URL,'AGENT_DATABASE_URL':WRITER_URL}),patch('app.agent_tools.psycopg.connect') as connect:
                connect.return_value.__enter__.return_value=conn
                with self.assertRaises(PermissionError),agent_tools.writer():pass

    def test_human_reviewer_never_needs_agent_secret(self):
        conn=self.connection('app_reader')
        with patch.dict(os.environ,{'APP_DATABASE_URL':READER_URL},clear=True),patch('app.agent_tools.psycopg.connect') as connect:
            connect.return_value.__enter__.return_value=conn
            with agent_tools.human_reviewer():pass
        self.assertEqual(connect.call_args.args[0],READER_URL)

    def test_human_review_auth_required_and_only_review_columns_updated(self):
        with self.assertRaises(PermissionError):agent_tools.review_proposal(1,'accepted','note')
        conn=self.connection('app_reader')
        with patch('app.agent_tools.human_reviewer') as human,patch('app.agent_tools.writer') as writer:
            human.return_value.__enter__.return_value=conn
            self.assertTrue(agent_tools.review_proposal(1,'accepted','Human reviewed',authenticated=True))
            sql,params=conn.execute.call_args.args
            self.assertIn('SET status=%s,reviewed_at=now(),reviewer_note=%s',sql)
            self.assertNotIn('content=',sql);self.assertEqual(params[-1],'pending')
            writer.assert_not_called()

    def test_already_reviewed_returns_false_and_invalid_decisions_rejected(self):
        conn=self.connection('app_reader');conn.execute.return_value.fetchone.return_value=None
        with patch('app.agent_tools.human_reviewer') as human:
            human.return_value.__enter__.return_value=conn
            self.assertFalse(agent_tools.review_proposal(1,'rejected','note',authenticated=True))
        for decision,note in [('pending','note'),('accepted',''),('accepted','x'*501)]:
            with self.assertRaises(ValueError):agent_tools.review_proposal(1,decision,note,authenticated=True)

    def test_save_uses_only_three_allowed_insert_columns(self):
        conn=MagicMock();conn.execute.return_value.fetchone.return_value={'proposal_id':1}
        with patch('app.agent_tools.validate_evidence',return_value=True):
            agent_tools.save_proposal(agent_tools.proposal_content(EVIDENCE),EVIDENCE,run_id=1,connection=conn)
        sql=conn.execute.call_args.args[0]
        self.assertIn('(run_id,content,evidence)',sql);self.assertNotIn('status',sql)

    def test_save_and_finish_transaction_exits_with_error(self):
        conn=MagicMock();manager=MagicMock();manager.__enter__.return_value=conn
        with patch('app.agent_tools.writer',return_value=manager),patch('app.agent_tools.save_proposal',return_value=101),patch('app.agent_tools._update',side_effect=ValueError('fixture')):
            with self.assertRaises(ValueError):
                agent_tools.save_and_finish(1,'fixture',EVIDENCE,[{'result':{}},{'result':{}}],{},guard=lambda:None)
        self.assertEqual(manager.__exit__.call_args.args[0],ValueError)


class SchemaAndScaffoldTests(unittest.TestCase):
    def test_migration_has_required_identity_constraints_and_narrow_grants(self):
        sql=(ROOT/'db/migrations/006_agent.sql').read_text().lower()
        self.assertEqual(sql.count('generated always as identity'),2)
        self.assertIn('grant insert (run_id, content, evidence)',sql)
        self.assertIn('grant update (status, reviewed_at, reviewer_note)',sql)
        self.assertNotIn('grant update on igac.agent_proposals',sql)
        self.assertNotIn('grant delete',sql);self.assertNotIn('drop table',sql)
        self.assertTrue(sql.strip().endswith('commit;'))
        for table in ('agent_runs','agent_proposals'):
            self.assertIn('create table igac.'+table,(ROOT/'db/schema.sql').read_text())

    def test_tasks_have_three_cases_and_stop_case(self):
        self.assertEqual(len(read_tasks(ROOT/'evals/agent_tasks.csv')),3)

    def test_evaluator_runs_each_task_twice_with_blank_human_fields(self):
        fake=MagicMock(return_value={'status':'declined','logging_complete':True,'steps':[]})
        tasks=read_tasks(ROOT/'evals/agent_tasks.csv')
        with tempfile.TemporaryDirectory() as folder:
            output=Path(folder)/'fixtures.csv';pause=MagicMock()
            evaluate(tasks,output,agent=fake,pause=pause)
            with output.open(newline='') as f:rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),6);self.assertEqual(fake.call_count,6)
            self.assertTrue(all(not r['human_success'] and not r['human_reason'] for r in rows))
            self.assertEqual(pause.call_count,5)
            with self.assertRaises(FileExistsError):evaluate(tasks,output,agent=fake,pause=pause)

    def test_signed_out_agent_ui_never_reads_agent_tables(self):
        with patch('app.agent_ui.authorized',return_value=False),patch('app.agent_ui.st'),patch('app.agent_ui.agent_tools.available_blocks') as fetch:
            agent_ui.render_agent()
        fetch.assert_not_called()


class AdditionalBoundaryTests(unittest.TestCase):
    def test_reported_output_above_limit_fails_without_saving(self):
        api=provider();api.chat.completions.create.return_value.usage.completion_tokens=701
        repo=fixture_repo()
        result=agent.run_agent(BLOCK,authenticated=True,llm=api,repo=repo,tools=tools,now=NOW)
        self.assertEqual(result['status'],'failed');repo.save_and_finish.assert_not_called()

    def test_reservation_includes_max_output_and_overhead(self):
        limits=agent.Limits(lambda:0)
        messages=[{'role':'user','content':'fixture'}]
        expected=(len(json.dumps(messages,ensure_ascii=False).encode())+2048)*agent.INPUT_RATE+700*agent.OUTPUT_RATE
        self.assertAlmostEqual(limits.reservation(messages),expected)
        with self.assertRaises(ValueError):limits.reservation([{'content':'x'*16001}])

    def test_deadline_before_commit_exits_transaction_with_rollback_signal(self):
        conn=MagicMock();manager=MagicMock();manager.__enter__.return_value=conn
        guard=MagicMock(side_effect=[None,None,TimeoutError('fixture')])
        with patch('app.agent_tools.writer',return_value=manager),patch('app.agent_tools.save_proposal',return_value=101),patch('app.agent_tools._update'):
            with self.assertRaises(TimeoutError):
                agent_tools.save_and_finish(1,'fixture',EVIDENCE,[{'result':{}},{'result':{}}],{},guard=guard)
        self.assertEqual(manager.__exit__.call_args.args[0],TimeoutError)

    def test_permission_probe_accepts_only_42501_not_readonly_error(self):
        import psycopg
        from scripts.check_agent_permissions import probe
        conn=MagicMock();conn.execute.side_effect=psycopg.errors.InsufficientPrivilege('fixture')
        self.assertTrue(probe(conn,'fixture query'))
        conn.execute.side_effect=psycopg.errors.ReadOnlySqlTransaction('fixture')
        with self.assertRaises(RuntimeError):probe(conn,'fixture query')

    def test_unexpected_permission_success_is_failure(self):
        from scripts.check_agent_permissions import probe
        with self.assertRaises(RuntimeError):probe(MagicMock(),'fixture query')

    def test_missing_or_wrong_tool_citations_are_rejected(self):
        evidence=copy.deepcopy(EVIDENCE);evidence['tool_calls'][1]['arguments']['block']='0'*17
        with patch('app.agent_tools.candidates',return_value=[CANDIDATE]),self.assertRaises(ValueError):
            agent_tools.validate_evidence(evidence)


class TraceCompletionTests(unittest.TestCase):
    def test_failed_tool_stage_and_arguments_are_retained(self):
        repo=fixture_repo();api=provider()
        result=agent.run_agent(BLOCK,authenticated=True,llm=api,repo=repo,now=NOW,
                              tools=MagicMock(side_effect=RuntimeError('fixture-private')))
        self.assertEqual(result['status'],'failed')
        self.assertEqual(result['steps'][-1]['action'],'get_data_freshness')
        self.assertEqual(result['steps'][-1]['arguments'],{})
        self.assertEqual(result['error']['stage'],'get_data_freshness')
        self.assertNotIn('fixture-private',json.dumps(result));api.chat.completions.create.assert_not_called()

    def test_client_cleanup_error_does_not_hide_committed_success(self):
        api=provider();api.close.side_effect=RuntimeError('fixture-private')
        with patch('app.agent.client',return_value=api):
            result=agent.run_agent(BLOCK,authenticated=True,repo=fixture_repo(),tools=tools,now=NOW)
        self.assertEqual(result['status'],'success');self.assertEqual(result['proposal_id'],101)
        self.assertIn('client_cleanup_warning',result)
        self.assertNotIn('fixture-private',json.dumps(result))


if __name__=='__main__':unittest.main()
