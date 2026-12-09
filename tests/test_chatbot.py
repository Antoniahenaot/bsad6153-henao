"""Offline M5 regression tests. No live API/database access permitted."""
import csv
from datetime import datetime, timezone, timedelta
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace as N
import unittest
from unittest.mock import MagicMock, patch
import httpx2 as httpx
from openai import RateLimitError
from app import auth, chatbot, chat_tools
from evals.run_evals import evaluate

NOW = datetime(2026, 12, 8, tzinfo=timezone.utc)
FRESH = {"rows": [{"run_id": "fixture", "finished_at": NOW, "snapshot_id": 1, "release_date": "2026-08-31"}]}


def response(content="Fixture explanation", calls=None):
    return N(usage=N(prompt_tokens=100, completion_tokens=20), choices=[N(message=N(content=content, tool_calls=calls))])


def call(name="get_parcel_coverage", args=None):
    raw = {"id": "fixture-call", "type": "function", "function": {"name": name, "arguments": json.dumps(args or {})}}
    obj = N(id=raw['id'], function=N(**raw['function']))
    obj.model_dump = lambda **kw: raw
    return obj


def tool(name, args):
    return FRESH if name == 'get_data_freshness' else {"rows": [{"parcel_id": 1}], "summary": {"matched": 422, "unmatched": 78}}


class AuthTests(unittest.TestCase):
    @patch.dict(os.environ, {'APP_PASSWORD': 'fixture-only-password'})
    def test_login_expiry_logout_and_delay(self):
        state = {}
        self.assertFalse(auth.authenticate(state, 'wrong', now=0))
        self.assertFalse(auth.authenticate(state, 'fixture-only-password', now=1))
        self.assertTrue(auth.authenticate(state, 'fixture-only-password', now=3))
        self.assertTrue(auth.authorized(state, now=4))
        self.assertFalse(auth.authorized(state, now=4000))
        state.clear()
        self.assertFalse(auth.authorized(state, now=4))

    @patch.dict(os.environ, {'APP_PASSWORD': 'short'})
    def test_unconfigured_closed(self):
        self.assertFalse(auth.enabled())
        self.assertFalse(auth.authenticate({}, 'short'))


class ChatTests(unittest.TestCase):
    def run_chat(self, responses, **kw):
        api = MagicMock()
        api.chat.completions.create.side_effect = responses
        result = chatbot.chat('Fixture Pasto question', authenticated=True, llm=api, tool=kw.pop('tool', tool), now=NOW, **kw)
        return result, api

    def test_grounded_trace_cost_and_parameters(self):
        result, api = self.run_chat([response(calls=[call(args={'block': '52001010300000150'})]), response('422 matched')])
        self.assertEqual(result['status'], 'ok')
        self.assertEqual(result['tokens_in'], 200)
        self.assertEqual(result['cost_usd'], 0)
        self.assertAlmostEqual(result['paid_equivalent_usd'], .0000484)
        self.assertEqual(result['trace'][1]['arguments']['block'], '52001010300000150')
        self.assertIn('Sources', result['answer'])
        self.assertEqual(api.chat.completions.create.call_count, 2)

    def test_signed_out_never_calls_api_or_db(self):
        api, db = MagicMock(), MagicMock()
        result = chatbot.chat('question', llm=api, tool=db)
        self.assertEqual(result['status'], 'unavailable')
        api.chat.completions.create.assert_not_called()
        db.assert_not_called()

    def test_question_length(self):
        api = MagicMock()
        self.assertEqual(chatbot.chat('x'*1001, authenticated=True, llm=api)['status'], 'invalid')
        api.chat.completions.create.assert_not_called()

    def test_no_evidence_forces_decline(self):
        result, _ = self.run_chat([response('Invented maintenance answer')])
        self.assertEqual(result['status'], 'declined')
        self.assertNotIn('Invented', result['answer'])

    def test_unknown_tool_rejected(self):
        result, _ = self.run_chat([response(calls=[call('execute_sql')])])
        self.assertEqual(result['status'], 'invalid')

    def test_stale_warning_first(self):
        stale = {'rows': [{**FRESH['rows'][0], 'finished_at': NOW-timedelta(hours=25)}]}
        result, _ = self.run_chat([response()], tool=lambda n,a: stale)
        self.assertTrue(result['answer'].startswith('Warning: last successful'))

    def test_freshness_failure_does_not_hide_historical_answer(self):
        def fail_fresh(n,a):
            if n == 'get_data_freshness':
                raise RuntimeError('SECRET must not print')
            return tool(n,a)
        result, _ = self.run_chat([response(calls=[call()]), response('Historical fixture')], tool=fail_fresh)
        self.assertTrue(result['answer'].startswith('Warning: freshness cannot'))
        self.assertIn('Historical fixture', result['answer'])
        self.assertNotIn('SECRET', str(result))

    def test_query_failure_sanitized(self):
        def fail_query(n,a):
            if n != 'get_data_freshness':
                raise RuntimeError('SECRET')
            return FRESH
        result, _ = self.run_chat([response(calls=[call()])], tool=fail_query)
        self.assertEqual(result['status'], 'unavailable')
        self.assertNotIn('SECRET', str(result))

    def test_loop_limit(self):
        result, api = self.run_chat([response(calls=[call()])]*10)
        self.assertEqual(result['status'], 'unavailable')
        self.assertLessEqual(api.chat.completions.create.call_count, 4)
        self.assertLessEqual(len(result['trace']), 6)

    def test_rate_limit_one_retry(self):
        error = RateLimitError('fixture', response=httpx.Response(429, request=httpx.Request('POST', 'https://example.invalid')), body=None)
        pause = MagicMock()
        result, api = self.run_chat([error, response()], sleep=pause)
        self.assertEqual(result['status'], 'declined')
        pause.assert_called_once_with(2)
        self.assertEqual(api.chat.completions.create.call_count, 2)

    def test_rate_limit_stops_after_retry(self):
        error = RateLimitError('SECRET', response=httpx.Response(429, request=httpx.Request('POST', 'https://example.invalid')), body=None)
        result, api = self.run_chat([error, error], sleep=lambda n:None)
        self.assertEqual(result['status'], 'unavailable')
        self.assertEqual(api.chat.completions.create.call_count, 2)
        self.assertNotIn('SECRET', str(result))

    def test_token_guard(self):
        value = response()
        value.usage.prompt_tokens = 6001
        result, _ = self.run_chat([value])
        self.assertEqual(result['status'], 'unavailable')


class ToolTests(unittest.TestCase):
    def test_argument_validation(self):
        for args in ({'block': "';DROP TABLE x"}, {'offset': True}, {'days': 8}, {'snapshot': 'new'}, {'sql': 'select 1'}):
            with self.subTest(args=args), self.assertRaises(ValueError):
                chat_tools.validate(args)

    def test_fixed_five_tools(self):
        self.assertEqual(len(chat_tools.TOOLS), 5)
        with self.assertRaises(ValueError):
            chat_tools.execute_tool('sql', {})

    def test_role_and_readonly(self):
        conn = MagicMock()
        conn.pgconn = N(ssl_in_use=True)
        # Match the real driver's interface; an invalid info attribute must fail.
        conn.info = N()
        conn.execute.return_value.fetchone.return_value = {'role': 'app_reader'}
        with patch.dict(os.environ, {'APP_DATABASE_URL': 'fixture-not-a-url'}), patch('app.chat_tools.psycopg.connect') as connect:
            connect.return_value.__enter__.return_value = conn
            with chat_tools.reader():
                pass
        statements = [c.args[0] for c in conn.execute.call_args_list]
        self.assertTrue(any('READ ONLY' in s for s in statements))
        self.assertTrue(any('statement_timeout' in s for s in statements))
        self.assertTrue(any('current_user' in s for s in statements))

    def test_wrong_role_stops(self):
        conn = MagicMock()
        conn.execute.return_value.fetchone.return_value = {'role': 'postgres'}
        with patch.dict(os.environ, {'APP_DATABASE_URL': 'fixture'}), patch('app.chat_tools.psycopg.connect') as connect:
            connect.return_value.__enter__.return_value = conn
            with self.assertRaises(PermissionError), chat_tools.reader():
                self.fail('Wrong role yielded')

    def test_parameterized_scope_cap(self):
        conn = MagicMock()
        def execute(sql, params=None):
            cursor = MagicMock()
            if sql == chat_tools.SNAPSHOT:
                cursor.fetchone.return_value = {'snapshot_id':1}
            elif 'municipality_code' in sql:
                cursor.fetchone.return_value = {'snapshot_id':1, 'municipality_code':'52001'}
            elif 'AS parcels' in sql:
                cursor.fetchone.return_value = {'parcels':500}
            else:
                cursor.fetchall.return_value = [{'parcel_id':i} for i in range(51)]
            return cursor
        conn.execute.side_effect = execute
        with patch('app.chat_tools.reader') as read:
            read.return_value.__enter__.return_value = conn
            result = chat_tools.execute_tool('get_parcel_coverage', {'block':'52001010300000150'})
        self.assertEqual(len(result['rows']), 50)
        self.assertTrue(result['truncated'])
        last = conn.execute.call_args
        self.assertNotIn('52001010300000150', last.args[0])
        self.assertIn('52001010300000150', last.args[1])


class EvalTests(unittest.TestCase):
    def test_evidence_exclusive_blank_grades_and_decline_skip(self):
        questions = [{'id':'6','question':'Fixture maintenance','category':'should_decline','reference_sql':''}]
        fake = lambda *a,**k: {'answer':'Decline fixture','status':'declined','trace':[], 'tokens_in':1,'tokens_out':2}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'fixture.csv'
            connect = MagicMock()
            evaluate(questions, path, chatbot=fake, connect=connect)
            connect.assert_not_called()
            with path.open() as handle:
                row = next(csv.DictReader(handle))
            self.assertEqual(row['grade'], '')
            self.assertEqual(row['reference_status'], 'skipped_decline')
            with self.assertRaises(FileExistsError):
                evaluate(questions, path, chatbot=fake, connect=connect)

    def test_reference_failure_stops_before_api(self):
        questions = [{'id':'1','question':'Fixture','category':'lookup','reference_sql':'select 1'}]
        with tempfile.TemporaryDirectory() as folder:
            fake = MagicMock()
            with self.assertRaises(RuntimeError):
                evaluate(questions, Path(folder)/'x.csv', chatbot=fake, connect=MagicMock(side_effect=RuntimeError('SECRET')))
            fake.assert_not_called()

class AdditionalSafetyTests(unittest.TestCase):
    def test_sdk_configuration_is_groq_no_automatic_retries(self):
        with patch.dict(os.environ, {'GROQ_API_KEY': 'fixture-not-a-real-key'}), patch('app.chatbot.OpenAI') as factory:
            chatbot.client()
        self.assertEqual(factory.call_args.kwargs['base_url'], 'https://api.groq.com/openai/v1')
        self.assertEqual(factory.call_args.kwargs['max_retries'], 0)

    def test_missing_reader_configuration_never_connects(self):
        with patch.dict(os.environ, {}, clear=True), patch('app.chat_tools.psycopg.connect') as connect:
            with self.assertRaises(PermissionError), chat_tools.reader():
                pass
        connect.assert_not_called()

    def test_tools_reject_cross_function_arguments_before_connection(self):
        with patch('app.chat_tools.reader') as read:
            with self.assertRaises(ValueError):
                chat_tools.execute_tool('get_data_freshness', {'days': 1})
        read.assert_not_called()

    def test_secret_bearing_tool_exception_is_not_exposed(self):
        api = MagicMock()
        api.chat.completions.create.side_effect = [response(calls=[call()])]
        def fail(n,a):
            if n == 'get_data_freshness':
                return FRESH
            raise RuntimeError('fixture-private-url')
        result = chatbot.chat('Fixture', authenticated=True, llm=api, tool=fail, now=NOW)
        self.assertNotIn('fixture-private-url', json.dumps(result, default=str))

    def test_future_sync_is_unknown(self):
        future = {'rows': [{**FRESH['rows'][0], 'finished_at': NOW+timedelta(days=1)}]}
        self.assertIn('cannot be verified', chatbot.warning(future, NOW))

    def test_eval_reference_and_chat_share_question_and_blank_grades(self):
        conn = MagicMock()
        conn.cursor.return_value.__enter__.return_value.fetchall.return_value = [(1,)]
        connection = MagicMock()
        connection.return_value.__enter__.return_value = conn
        fake = MagicMock(return_value={'answer':'Fixture', 'status':'ok', 'trace':[]})
        questions = [{'id':'1','question':'Fixture question','category':'lookup','reference_sql':'select 1'}]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'baseline.csv'
            evaluate(questions, path, chatbot=fake, connect=connection)
            with path.open() as handle:
                row = next(csv.DictReader(handle))
        fake.assert_called_once_with('Fixture question', authenticated=True)
        self.assertEqual(row['grade'], '')
        self.assertEqual(row['reference_status'], 'passed')
        conn.cursor.return_value.__enter__.return_value.execute.assert_called_once_with('select 1', prepare=True)


class TLSAndCompletionTests(unittest.TestCase):
    def test_unencrypted_reader_is_blocked(self):
        conn = MagicMock()
        conn.execute.return_value.fetchone.return_value = {'role':'app_reader'}
        conn.pgconn = N(ssl_in_use=False)
        conn.info = N()
        with patch.dict(os.environ, {'APP_DATABASE_URL':'fixture'}), patch('app.chat_tools.psycopg.connect') as connect:
            connect.return_value.__enter__.return_value = conn
            with self.assertRaises(PermissionError), chat_tools.reader():
                self.fail('Unencrypted connection yielded')

    def test_incomplete_model_response_is_not_presented_as_an_answer(self):
        api = MagicMock()
        value = response('Unfinished fixture')
        value.choices[0].finish_reason = 'length'
        api.chat.completions.create.return_value = value
        result = chatbot.chat('Fixture', authenticated=True, llm=api, tool=tool, now=NOW)
        self.assertEqual(result['status'], 'invalid')
        self.assertNotIn('Unfinished fixture', result['answer'])


class GroqCompatibilityTests(unittest.TestCase):
    def test_snapshot_and_block_schema_are_unambiguous(self):
        for definition in chat_tools.TOOLS:
            parameters = definition['function']['parameters']
            if 'snapshot' in parameters['properties']:
                self.assertIn('snapshot', parameters['required'])
                self.assertEqual(parameters['properties']['snapshot']['enum'], ['original','latest'])
                self.assertIn('OMIT', parameters['properties']['block']['description'])
        with self.assertRaises(ValueError):
            chat_tools.validate({'snapshot':'original','block':'original'})

    def test_freshness_evidence_is_inside_initial_system_message(self):
        api = MagicMock()
        api.chat.completions.create.return_value = response('Fixture sync timestamp')
        result = chatbot.chat('When was the last successful sync?', authenticated=True, llm=api, tool=tool, now=NOW)
        self.assertEqual(result['status'], 'ok')
        self.assertIn('Fixture sync timestamp', result['answer'])
        messages = api.chat.completions.create.call_args.kwargs['messages']
        self.assertEqual([m['role'] for m in messages], ['system','user'])
        self.assertIn('Server freshness evidence', messages[0]['content'])
        self.assertIn('get_data_freshness', result['answer'])

    def test_missing_freshness_evidence_does_not_allow_factual_answer(self):
        api = MagicMock()
        api.chat.completions.create.return_value = response('Invented timestamp')
        result = chatbot.chat('When was the last sync?', authenticated=True, llm=api, tool=lambda n,a:{'rows':[]}, now=NOW)
        self.assertEqual(result['status'], 'declined')
        self.assertNotIn('Invented timestamp', result['answer'])


class ToolCompatibilityRegressionTests(unittest.TestCase):
    def test_null_block_binding_has_explicit_sql_type(self):
        self.assertIn('%s::text IS NULL', chat_tools.SCOPE)
        self.assertIn('p.manzana_codigo = %s::text', chat_tools.SCOPE)

    def test_database_payload_is_strict_json_and_preserves_numeric_counts(self):
        from decimal import Decimal
        from uuid import UUID
        value = chat_tools.json_value({'count':Decimal('1218'), 'seconds':Decimal('2.35'), 'time':NOW, 'id':UUID(int=1), 'missing':None})
        self.assertEqual(value['count'],1218)
        self.assertIsInstance(value['count'],int)
        self.assertEqual(value['seconds'],2.35)
        self.assertEqual(value['time'],NOW.isoformat())
        json.dumps(value,allow_nan=False)
        for unsupported in (float('nan'),Decimal('Infinity'),object()):
            with self.assertRaises(ValueError):
                chat_tools.json_value(unsupported)

    def test_malformed_snapshot_is_rejected_before_connecting(self):
        with patch('app.chat_tools.reader') as read:
            for args in ({'snapshot':[]},{'snapshot':False}):
                with self.assertRaises(ValueError):
                    chat_tools.execute_tool('get_parcel_coverage',args)
        read.assert_not_called()

    def test_safe_failed_tool_trace_preserves_sqlstate_without_raw_error(self):
        import psycopg
        api=MagicMock()
        api.chat.completions.create.return_value=response(calls=[call('get_construction_categories',{'snapshot':'original'})])
        def failure(n,a):
            if n=='get_data_freshness':return FRESH
            raise psycopg.errors.IndeterminateDatatype('fixture-private-url')
        result=chatbot.chat('Fixture',authenticated=True,llm=api,tool=failure,now=NOW)
        self.assertEqual(result['status'],'unavailable')
        self.assertEqual(result['trace'][-1]['result'],{'error':'database','sqlstate':'42P18'})
        self.assertNotIn('fixture-private-url',json.dumps(result,default=str))


if __name__ == '__main__':
    unittest.main()
