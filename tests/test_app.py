"""Offline app tests: all connection attempts blocked or replaced with mocks."""
import importlib.util
import os
from io import BytesIO

from PIL import Image
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch

import psycopg
from streamlit.testing.v1 import AppTest
from streamlit.runtime.caching import cache_utils

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('pilot', ROOT / 'app/streamlit_app.py')
app = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(app)
NOW = datetime(2026, 11, 23, tzinfo=timezone.utc)
SNAPSHOT = (1, '52001', date(2026, 8, 31), NOW)
LATEST = (NOW, 1, date(2026, 8, 31))


def connection(rows=None, role=True):
    conn = MagicMock()
    def execute(sql, params=None):
        result = MagicMock()
        if 'current_user' in sql:
            result.fetchone.return_value = (role,)
        elif 'source_run_id = %s' in sql:
            result.fetchone.return_value = SNAPSHOT
        elif 'SELECT DISTINCT' in sql:
            result.fetchall.return_value = [('block-a',), ('block-b',), (None,)]
        elif 'r.finished_at' in sql:
            result.fetchone.return_value = LATEST
        elif 'GROUP BY p.parcel_id' in sql:
            result.fetchall.return_value = (rows or {}).get('parcels', [('parcel-a', 2), ('parcel-b', 0)])
        elif 'GROUP BY b.construction_type' in sql:
            result.fetchall.return_value = (rows or {}).get('categories', [('Conventional', 2)])
        return result
    conn.execute.side_effect = execute
    return conn


class AppTests(unittest.TestCase):
    def setUp(self):
        app.st.cache_data.clear()
        self.env = patch.dict(os.environ, {'APP_DATABASE_URL': 'offline-test-only', 'FRESHNESS_HOURS': '24'})
        self.env.start()
        self.guard = patch.object(psycopg, 'connect', side_effect=AssertionError('Unexpected connection'))
        self.guard.start()

    def tearDown(self):
        self.guard.stop()
        self.env.stop()

    def test_reader_security_and_close(self):
        conn = connection()
        with patch.object(app.psycopg, 'connect') as connect:
            connect.return_value.__enter__.return_value = conn
            with app.reader() as actual:
                self.assertIs(actual, conn)
            self.assertEqual(connect.call_args.kwargs['connect_timeout'], 10)
            sql = [call.args[0] for call in conn.execute.call_args_list]
            self.assertIn('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY', sql)
            self.assertIn("SET LOCAL statement_timeout = '10s'", sql)
            self.assertTrue(connect.return_value.__exit__.called)

    def test_wrong_role_rejected_before_source_queries(self):
        conn = connection(role=False)
        with patch.object(app.psycopg, 'connect') as connect:
            connect.return_value.__enter__.return_value = conn
            with self.assertRaises(PermissionError):
                with app.reader():
                    self.fail('wrong role accepted')
        self.assertEqual(len(conn.execute.call_args_list), 4)

    def test_missing_reader_never_uses_owner(self):
        with patch.dict(os.environ, {'APP_DATABASE_URL': '', 'DATABASE_URL': 'not-used'}):
            with self.assertRaises(PermissionError):
                with app.reader():
                    self.fail('missing reader accepted')

    def test_filter_parameters_and_shared_scope(self):
        conn = connection()
        malicious = "block' OR true --"
        with patch.object(app, 'reader') as reader:
            reader.return_value.__enter__.return_value = conn
            parcels, categories = app.view_data(1, 'code', malicious)
        for call in conn.execute.call_args_list:
            self.assertNotIn(malicious, call.args[0])
            self.assertEqual(call.args[1], (1, 'code', 'code', 'code', malicious))
        self.assertEqual(sum(n for _, n in parcels), sum(n for _, n in categories))

    def test_cache_separates_snapshot_and_block(self):
        conn = connection()
        with patch.object(app, 'reader') as reader:
            reader.return_value.__enter__.return_value = conn
            app.view_data(1, 'all', None)
            app.view_data(1, 'all', None)
            app.view_data(1, 'code', 'block-a')
            app.view_data(2, 'all', None)
            self.assertEqual(reader.call_count, 3)
        self.assertEqual(app.CACHE_SECONDS, 600)

    def test_invalid_filter_and_inconsistent_totals_rejected(self):
        with self.assertRaises(ValueError):
            app.view_data(1, 'bad', None)
        conn = connection({'categories': [('Conventional', 99)]})
        with patch.object(app, 'reader') as reader:
            reader.return_value.__enter__.return_value = conn
            with self.assertRaises(ValueError):
                app.view_data(1, 'all', None)

    def test_cache_expiration_refetches_changed_data(self):
        # Patch Streamlit's TTL clock: exercise real cache expiry without sleeping.
        for function, args in [(app.context_data, ()), (app.freshness_data, ()), (app.view_data, (1, 'all', None))]:
            with self.subTest(function=function.__name__), patch.object(cache_utils, 'TTLCACHE_TIMER', return_value=1000.0) as clock:
                app.st.cache_data.clear()
                conn = connection()
                with patch.object(app, 'reader') as reader:
                    reader.return_value.__enter__.return_value = conn
                    first = function(*args)
                    original = conn.execute.side_effect

                    def changed_execute(sql, params=None):
                        result = original(sql, params)
                        if 'SELECT DISTINCT' in sql:
                            result.fetchall.return_value = [('new-block',)]
                        elif 'r.finished_at' in sql:
                            result.fetchone.return_value = (NOW + timedelta(hours=6), 1, date(2026, 8, 31))
                        elif 'GROUP BY p.parcel_id' in sql:
                            result.fetchall.return_value = [('parcel-a', 3)]
                        elif 'GROUP BY b.construction_type' in sql:
                            result.fetchall.return_value = [('Conventional', 3)]
                        return result

                    conn.execute.side_effect = changed_execute
                    clock.return_value = 1599.0
                    self.assertEqual(function(*args), first)
                    self.assertEqual(reader.call_count, 1)
                    clock.return_value = 1600.001
                    self.assertNotEqual(function(*args), first)
                    self.assertEqual(reader.call_count, 2)
                app.st.cache_data.clear()

    def test_query_failure_then_success_recovers_and_caches(self):
        for function, args in [(app.context_data, ()), (app.freshness_data, ()), (app.view_data, (1, 'all', None))]:
            with self.subTest(function=function.__name__):
                app.st.cache_data.clear()
                conn = connection()
                original = conn.execute.side_effect
                conn.execute.side_effect = psycopg.OperationalError('PRIVATE-QUERY-ERROR')
                with patch.object(app, 'reader') as reader:
                    reader.return_value.__enter__.return_value = conn
                    with self.assertRaises(psycopg.OperationalError):
                        function(*args)
                    conn.execute.side_effect = original
                    recovered = function(*args)
                    self.assertIsNotNone(recovered)
                    self.assertEqual(function(*args), recovered)
                    self.assertEqual(reader.call_count, 2)

    def test_original_run_and_geography(self):
        conn = connection()
        with patch.object(app, 'reader') as reader:
            reader.return_value.__enter__.return_value = conn
            app.context_data()
            self.assertFalse(any('sync_runs' in call.args[0] for call in conn.execute.call_args_list))
            app.freshness_data()
        self.assertEqual(conn.execute.call_args_list[0].args[1], (app.ORIGINAL_RUN,))
        latest_sql = conn.execute.call_args_list[-1].args[0]
        self.assertIn('github_run_id IS NOT NULL', latest_sql)
        self.assertIn("('manual', 'scheduled')", latest_sql)

    def test_geography_mismatch_rejected(self):
        conn = connection()
        original = conn.execute.side_effect
        def execute(sql, params=None):
            result = original(sql, params)
            if 'source_run_id = %s' in sql:
                result.fetchone.return_value = (1, '17001', date(2026, 8, 31), NOW)
            return result
        conn.execute.side_effect = execute
        with patch.object(app, 'reader') as reader:
            reader.return_value.__enter__.return_value = conn
            with self.assertRaises(ValueError):
                app.context_data()

    def test_failed_queries_are_not_cached(self):
        with patch.object(app, 'reader', side_effect=psycopg.OperationalError('offline')) as reader:
            for _ in range(2):
                with self.assertRaises(psycopg.OperationalError):
                    app.view_data(1, 'all', None)
            self.assertEqual(reader.call_count, 2)

    def test_freshness_boundary_mismatch_future_and_missing(self):
        with patch.object(app.st, 'success') as success, patch.object(app.st, 'warning') as warning, patch.object(app.st, 'caption'):
            app.freshness_banner((NOW - timedelta(hours=24), 1, date(2026, 8, 31)), 1, NOW)
            success.assert_called_once()
            warning.assert_not_called()
            app.freshness_banner((NOW - timedelta(hours=24, seconds=1), 2, date(2026, 8, 31)), 1, NOW)
            self.assertEqual(warning.call_count, 2)
            app.freshness_banner(None, 1, NOW)
            app.freshness_banner((NOW + timedelta(hours=1), 1, date(2026, 8, 31)), 1, NOW)
            self.assertEqual(warning.call_count, 4)

    def test_configured_freshness_threshold_controls_banner(self):
        with patch.dict(os.environ, {'FRESHNESS_HOURS': '6'}), patch.object(app.st, 'success') as success, patch.object(app.st, 'warning') as warning, patch.object(app.st, 'caption'):
            app.freshness_banner((NOW - timedelta(hours=6), 1, date(2026, 8, 31)), 1, NOW)
            success.assert_called_once()
            warning.assert_not_called()
            app.freshness_banner((NOW - timedelta(hours=6, seconds=1), 1, date(2026, 8, 31)), 1, NOW)
            warning.assert_called_once()
            self.assertIn('6-hour operational threshold', warning.call_args.args[0])

    def test_freshness_config_defaults_and_rejects_invalid_values(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(app.freshness_hours(), 24)
        for value in ['', 'invalid', '0', '-1', 'NaN', 'Infinity', '-Infinity']:
            with self.subTest(value=value), patch.dict(os.environ, {'FRESHNESS_HOURS': value}):
                self.assertEqual(app.freshness_hours(), 24)
        with patch.dict(os.environ, {'FRESHNESS_HOURS': '2.5'}):
            self.assertEqual(app.freshness_hours(), 2.5)

    def run_ui(self, conn=None, failure=None, configured=True):
        app.st.cache_data.clear()
        with patch('dotenv.load_dotenv', return_value=False), patch.dict(os.environ, {'APP_DATABASE_URL': 'offline-test-only' if configured else ''}), patch.object(psycopg, 'connect') as connect:
            if failure:
                connect.side_effect = failure
            else:
                connect.return_value.__enter__.return_value = conn or connection()
            at = AppTest.from_file(str(ROOT / 'app/streamlit_app.py'), default_timeout=10).run()
            return at

    def test_ui_views_block_filter_and_no_chatbot(self):
        conn = connection()
        with patch('dotenv.load_dotenv', return_value=False), patch.object(psycopg, 'connect') as connect:
            connect.return_value.__enter__.return_value = conn
            at = AppTest.from_file(str(ROOT / 'app/streamlit_app.py'), default_timeout=10).run()
            self.assertFalse(at.exception)
            self.assertEqual(len(at.metric), 4)
            self.assertEqual(len(at.dataframe), 2)
            self.assertEqual(at.metric[0].value, '2')
            self.assertEqual(len(at.text_input), 0)
            at.selectbox[0].select(('code', 'block-a')).run()
            self.assertFalse(at.exception)
            calls = [c for c in conn.execute.call_args_list if 'GROUP BY' in c.args[0]]
            self.assertTrue(any(c.args[1][1:] == ('code', 'code', 'code', 'block-a') for c in calls))
            at.selectbox[0].select(('missing', None)).run()
            self.assertFalse(at.exception)

    def test_category_table_and_chart_follow_block_and_return(self):
        # Filter-aware fixtures: these are test inputs, not a live database check.
        block = '52001010300000150'
        conn = connection()
        original_execute = conn.execute.side_effect

        def execute(sql, params=None):
            result = original_execute(sql, params)
            filtered = params is not None and len(params) == 5 and params[1] == 'code'
            if 'SELECT DISTINCT' in sql:
                result.fetchall.return_value = [(block,)]
            elif 'GROUP BY p.parcel_id' in sql:
                result.fetchall.return_value = [('test-parcel', 68 if filtered else 1218)]
            elif 'GROUP BY b.construction_type' in sql:
                result.fetchall.return_value = [('Conventional', 62 if filtered else 995), ('Non-conventional', 6 if filtered else 223)]
            return result

        conn.execute.side_effect = execute
        with patch('dotenv.load_dotenv', return_value=False), patch.object(psycopg, 'connect') as connect, patch.object(app.st, 'image', wraps=app.st.image) as chart:
            connect.return_value.__enter__.return_value = conn
            at = AppTest.from_file(str(ROOT / 'app/streamlit_app.py'), default_timeout=10).run()
            images = []
            for selection, counts in [(('all', None), (995, 223)), (('code', block), (62, 6)), (('all', None), (995, 223))]:
                if images:
                    at.selectbox[0].select(selection).run()
                self.assertFalse(at.exception)
                expected = [{'Category': name, 'Building records': count} for name, count in zip(('Conventional', 'Non-conventional'), counts)]
                table_rows = at.dataframe[1].value.to_dict('records')
                self.assertEqual(table_rows, expected)
                png = chart.call_args.args[0]
                self.assertEqual(png, app.category_chart_png(table_rows))
                with Image.open(BytesIO(png)) as rendered:
                    self.assertEqual(rendered.format, 'PNG')
                    rendered.verify()
                images.append(png)
            self.assertNotEqual(images[0], images[1])
            self.assertEqual(images[0], images[2])
            grouped_calls = [c for c in conn.execute.call_args_list if 'GROUP BY' in c.args[0]]
            self.assertEqual(len(grouped_calls), 4)  # Returning to All blocks reuses its cache.
            self.assertTrue(any(c.args[1][1:] == ('code', 'code', 'code', block) for c in grouped_calls))

    def test_chart_zero_baseline_and_short_metric(self):
        with patch.object(app.st, 'image', wraps=app.st.image) as chart:
            at = self.run_ui(connection())
            self.assertFalse(at.exception)
            self.assertTrue(chart.call_args.args[0].startswith(b'\x89PNG\r\n\x1a\n'))
            self.assertEqual(at.metric[3].label, 'No building match')
            self.assertIn('vacancy is unknown', at.metric[3].help)
            self.assertFalse(any('Public deployment still requires separate approval' in item.value for item in at.caption))

    def test_static_chart_draws_counts_labels_and_zero_baseline(self):
        rows = [{'Category': 'Conventional', 'Building records': 62}, {'Category': 'Non-conventional', 'Building records': 6}]
        real_draw = app.ImageDraw.Draw
        with patch.object(app.ImageDraw, 'Draw', wraps=real_draw) as factory:
            # Keep actual PNG rendering while recording the drawing operations.
            drawing = real_draw(Image.new('RGB', (900, 440)))
            with patch.object(drawing, 'text', wraps=drawing.text) as text, patch.object(drawing, 'rectangle', wraps=drawing.rectangle) as bars, patch.object(drawing, 'line', wraps=drawing.line) as lines:
                factory.return_value = drawing
                app.category_chart_png(rows)
                labels = [call.args[1] for call in text.call_args_list]
                for label in ('0', '62', '6', 'Conventional', 'Non-conventional'):
                    self.assertIn(label, labels)
                rectangles = [call.args[0] for call in bars.call_args_list]
                self.assertEqual(len(rectangles), 2)
                for rectangle, count in zip(rectangles, (62, 6)):
                    self.assertEqual(rectangle[3], 350)
                    self.assertAlmostEqual(350 - rectangle[1], 295 * count / 72)
                self.assertTrue(any(call.args[0] == (100, 55, 100, 350, 870, 350) for call in lines.call_args_list))

    def test_ui_connection_error_hides_details(self):
        at = self.run_ui(failure=psycopg.OperationalError('PRIVATE-CONNECTION-DETAIL'))
        self.assertFalse(at.exception)
        self.assertNotIn('PRIVATE-CONNECTION-DETAIL', str(at.error))
        self.assertTrue(at.error)

    def test_freshness_failure_keeps_views_and_recovers_on_rerun(self):
        conn = connection()
        original = conn.execute.side_effect
        failed = [False]

        def execute(sql, params=None):
            if 'r.finished_at' in sql and not failed[0]:
                failed[0] = True
                raise psycopg.OperationalError('PRIVATE-FRESHNESS-ERROR')
            result = original(sql, params)
            if 'r.finished_at' in sql:
                result.fetchone.return_value = (datetime.now(timezone.utc), 1, date(2026, 8, 31))
            return result

        conn.execute.side_effect = execute
        with patch('dotenv.load_dotenv', return_value=False), patch.object(psycopg, 'connect') as connect:
            connect.return_value.__enter__.return_value = conn
            at = AppTest.from_file(str(ROOT / 'app/streamlit_app.py'), default_timeout=10).run()
            self.assertFalse(at.exception)
            self.assertFalse(at.error)
            self.assertFalse(at.success)
            self.assertTrue(any('Freshness cannot be verified' in item.value for item in at.warning))
            self.assertNotIn('PRIVATE-FRESHNESS-ERROR', str(at.warning))
            self.assertEqual(len(at.metric), 4)
            self.assertEqual(len(at.dataframe), 2)
            self.assertEqual(at.dataframe[1].value.to_dict('records'), [{'Category': 'Conventional', 'Building records': 2}])
            at.run()
            self.assertFalse(at.exception)
            self.assertFalse(any('Freshness cannot be verified' in item.value for item in at.warning))
            self.assertTrue(at.success)
            self.assertEqual(len(at.dataframe), 2)

    def test_ui_wrong_role(self):
        at = self.run_ui(connection(role=False))
        self.assertFalse(at.exception)
        self.assertIn('app_reader', at.error[0].value)

    def test_ui_missing_configuration(self):
        at = self.run_ui(configured=False)
        self.assertFalse(at.exception)
        self.assertTrue(any('not configured' in item.value for item in at.info))

    def test_ui_empty_filter_and_zero_buildings(self):
        for rows, expected in [({'parcels': [], 'categories': []}, 'No parcel'), ({'parcels': [('p', 0)], 'categories': []}, 'no returned building')]:
            at = self.run_ui(connection(rows))
            self.assertFalse(at.exception)
            self.assertTrue(any(expected in item.value for item in at.info))

    def test_ui_missing_snapshot(self):
        conn = connection()
        original = conn.execute.side_effect
        def execute(sql, params=None):
            result = original(sql, params)
            if 'source_run_id = %s' in sql:
                result.fetchone.return_value = None
            return result
        conn.execute.side_effect = execute
        at = self.run_ui(conn)
        self.assertFalse(at.exception)
        self.assertTrue(any('original saved Pasto snapshot is unavailable' in item.value for item in at.info))


if __name__ == '__main__':
    unittest.main()
