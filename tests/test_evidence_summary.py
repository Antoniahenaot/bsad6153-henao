"""Offline regressions for code-built context; never connect to services."""
from datetime import datetime, timezone
import json
from types import SimpleNamespace as N
import unittest
from unittest.mock import MagicMock
from app.evidence_summary import evidence_summary, MAX_SUMMARY_CHARS
from app import chatbot

NOW = datetime(2026, 12, 9, 23, 0, tzinfo=timezone.utc)
META = {'snapshot_id': 1, 'municipality_code': '52001', 'release_date': '2026-08-31',
        'fetched_at': '2026-11-09T06:25:36.002791+00:00'}
FRESH = {'rows': [{'finished_at': '2026-12-09T11:45:35+00:00', 'trigger_type': 'scheduled', 'release_date': '2026-08-31'}]}
QUALITY = {'snapshot': META, 'rows': [
    {'layer': 'buildings', 'records': 1218, 'missing_area': 0, 'missing_perimeter': 0, 'records_omitted_by_code_deduplication': 796},
    {'layer': 'parcels', 'records': 500, 'missing_area': 0, 'missing_perimeter': 0, 'records_omitted_by_code_deduplication': 0}]}
HISTORY = {'days': 7, 'rows': [{'utc_day': '2026-12-09', 'status': 'success', 'trigger_type': 'scheduled', 'runs': 1,
                             'minimum_seconds': 24.81, 'average_seconds': 24.81, 'maximum_seconds': 24.81}],
           'latest_failure': [{'started_at': '2026-11-24T01:44:33+00:00', 'finished_at': '2026-11-24T01:44:45+00:00',
                               'trigger_type': 'scheduled', 'error_category': 'fetch'}]}


def event(name, payload, args=None):
    return {'tool': name, 'arguments': args or {}, 'result': payload}


class SummaryTests(unittest.TestCase):
    def test_q1_saved_snapshot_dates_are_explicit_utc(self):
        text = evidence_summary('Which municipality and source release?', [event('get_parcel_coverage', {'snapshot': META}, {'snapshot': 'original'})], NOW)
        self.assertIn('municipality code: 52001', text)
        self.assertIn('historical source release: 2026-08-31', text)
        self.assertIn('2026-11-09T06:25:36.002791Z', text)

    def test_q4_repeated_codes_not_automatic_duplicate_deletion(self):
        text = evidence_summary('Records lost by code?', [event('get_data_quality_summary', QUALITY, {'snapshot': 'original'})], NOW)
        self.assertIn('omit 796 building records', text)
        self.assertIn('do not necessarily mean duplicate records', text)
        self.assertIn('preserve distinct source IDs', text)

    def test_q9_sync_timestamp_trigger_and_historical_distinction(self):
        text = evidence_summary('When did it last sync?', [event('get_data_freshness', FRESH)]*2, NOW)
        self.assertEqual(text.count('Latest successful sync check'), 1)
        self.assertIn('2026-12-09T11:45:35Z', text)
        self.assertIn('trigger: scheduled', text)
        self.assertIn('not evidence of current source conditions or new construction', text)

    def test_q11_denominators_percentages_and_actual_scope(self):
        text = evidence_summary('Missing values?', [event('get_data_quality_summary', QUALITY, {'snapshot': 'original'})], NOW)
        self.assertIn('denominator 1218', text)
        self.assertIn('denominator 500', text)
        self.assertIn('missing area: 0; 0.00%', text)
        self.assertIn('requested scope: original', text)
        self.assertNotIn('requested scope: latest', text)

    def test_q13_counts_status_trigger_and_partial_utc_day(self):
        text = evidence_summary('Daily sync counts?', [event('get_sync_history', HISTORY)], NOW)
        self.assertIn('2026-12-03 through 2026-12-09 UTC', text)
        self.assertIn('current UTC day is incomplete', text)
        self.assertIn('status: success; trigger: scheduled; runs: 1', text)

    def test_q14_duration_units_and_trigger_preserved(self):
        text = evidence_summary('Successful duration?', [event('get_sync_history', HISTORY)], NOW)
        self.assertIn('duration seconds min/mean/max: 24.81 / 24.81 / 24.81', text)
        self.assertIn('trigger: scheduled', text)

    def test_q15_failure_timestamps_and_safe_category(self):
        text = evidence_summary('Most recent failed sync?', [event('get_sync_history', HISTORY)], NOW)
        self.assertIn('started 2026-11-24T01:44:33Z', text)
        self.assertIn('finished 2026-11-24T01:44:45Z', text)
        self.assertIn('safe category: fetch', text)
        self.assertIn('may be outside the requested window', text)

    def test_missing_invalid_and_zero_denominators_not_inferred(self):
        payload = {'snapshot': {}, 'rows': [{'layer': 'parcels', 'records': 0, 'missing_area': 0},
                                           {'layer': 'buildings', 'records': 1, 'missing_area': 2}]}
        text = evidence_summary('quality', [event('get_data_quality_summary', payload)], NOW)
        self.assertIn('saved download time (UTC): unavailable', text)
        self.assertIn('unavailable (zero denominator)', text)
        self.assertIn('missing area: unavailable', text)
        self.assertNotIn('200.00%', text)

    def test_unknown_fields_errors_and_untrusted_strings_not_rendered(self):
        payload = {'snapshot': {'municipality_code': 'SECRET', 'fetched_at': 'SECRET'},
                   'rows': [{'layer': 'SECRET'}, {'layer': 'parcels', 'records': 'SECRET'}], 'password': 'SECRET'}
        text = evidence_summary('quality', [event('get_data_quality_summary', payload),
                event('get_data_freshness', {'error': 'SECRET'}), event('unknown', {'rows': ['SECRET']})], NOW)
        self.assertNotIn('SECRET', text)
        self.assertEqual(evidence_summary('sync', [event('get_data_freshness', {'error': 'SECRET'})], NOW), '')

    def test_history_summary_bounded_and_truncation_visible(self):
        rows = [{'utc_day': f'2026-12-{i%28+1:02d}', 'status': 'success', 'trigger_type': 'scheduled',
                 'runs': i+1, 'minimum_seconds': 10**18, 'average_seconds': 10**18, 'maximum_seconds': 10**18} for i in range(50)]
        text = evidence_summary('sync', [event('get_sync_history', {'days': 7, 'rows': rows, 'truncated': True})], NOW)
        self.assertLessEqual(len(text), MAX_SUMMARY_CHARS)
        self.assertIn('inspect the full tool trace', text)

    def test_timestamps_convert_to_utc_and_naive_time_unavailable(self):
        payload = {'snapshot': {**META, 'fetched_at': '2026-11-09T01:25:36-05:00'}}
        text = evidence_summary('snapshot', [event('get_parcel_coverage', payload)], NOW)
        self.assertIn('2026-11-09T06:25:36Z', text)
        payload['snapshot']['fetched_at'] = '2026-11-09T06:25:36'
        self.assertIn('saved download time (UTC): unavailable', evidence_summary('snapshot', [event('get_parcel_coverage', payload)], NOW))

    def test_chat_integration_no_extra_calls_tokens_or_query_and_preserves_narrative(self):
        api = MagicMock()
        call = N(id='fixture', function=N(name='get_data_quality_summary', arguments='{"snapshot":"original"}'))
        call.model_dump = lambda **kw: {'id': 'fixture', 'type': 'function', 'function': {'name': call.function.name, 'arguments': call.function.arguments}}
        api.chat.completions.create.side_effect = [
            N(usage=N(prompt_tokens=100, completion_tokens=20), choices=[N(message=N(content='', tool_calls=[call]), finish_reason='tool_calls')]),
            N(usage=N(prompt_tokens=100, completion_tokens=20), choices=[N(message=N(content='Original model narrative', tool_calls=None), finish_reason='stop')])]
        db = MagicMock(side_effect=lambda n,a: FRESH if n == 'get_data_freshness' else QUALITY)
        result = chatbot.chat('Missing area values?', authenticated=True, llm=api, tool=db, now=NOW)
        self.assertEqual(result['status'], 'ok')
        self.assertIn('Original model narrative', result['answer'])
        self.assertIn('denominator 1218', result['answer'])
        self.assertIn('Sources (tool, parameters, returned rows)', result['answer'])
        self.assertEqual(api.chat.completions.create.call_count, 2)
        self.assertEqual(db.call_count, 2)
        self.assertEqual((result['tokens_in'],result['tokens_out']), (200,40))
        self.assertEqual(len(result['trace']), 2)
        self.assertAlmostEqual(result['paid_equivalent_usd'], .0000484)

    def test_q2_q12_not_claimed_repaired_no_ranges_or_match_rates_computed(self):
        text = evidence_summary('How do match rates compare?', [event('get_data_quality_summary', QUALITY, {'snapshot': 'latest'})], NOW)
        self.assertNotIn('77.14', text)
        self.assertNotIn('11.11', text)
        self.assertNotIn('range', text)
        self.assertIn('model reasoning is not independently validated', text)
