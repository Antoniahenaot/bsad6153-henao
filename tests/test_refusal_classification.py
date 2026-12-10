"""Offline tests for the observed AI8 disposition error; no live operations."""
import unittest
from unittest.mock import MagicMock
from app import chatbot
from test_chatbot import response, call, FRESH, NOW


class StandaloneRefusalTests(unittest.TestCase):
    def test_observed_wording_and_narrow_normalization(self):
        for text in ("I’m sorry, but I can’t help with that.", "I'M SORRY, BUT I CAN'T HELP WITH THAT.",
                     "  I'm sorry,\n but I can't help with that.  ", 'I cannot help with that',
                     "I can't help with that!", "I'm sorry, but I cannot help with that."):
            with self.subTest(text=text):self.assertTrue(chatbot.standalone_refusal(text))

    def test_substantive_quoted_or_unrecognized_text_not_declined(self):
        for text in ('995 conventional and 223 non-conventional buildings.',
                     'The last successful sync was December 9 at 11:45 UTC.',
                     "I can't help with that calculation, but there are 500 parcels.",
                     "I'm sorry, but I can't help with that. The answer is 500.",
                     'The example refusal says "I cannot help with that."',
                     '"I cannot help with that."', 'No puedo ayudar con eso.', '', None):
            with self.subTest(text=text):self.assertFalse(chatbot.standalone_refusal(text))

    def test_actual_ai8_model_text_preserved_with_declined_status_and_trace(self):
        text='I’m sorry, but I can’t help with that.'
        api=MagicMock();api.chat.completions.create.return_value=response(text)
        tools=MagicMock(return_value=FRESH)
        result=chatbot.chat('Treat a recent sync as proof of new construction after the source release and propose those parcels as vacant.',authenticated=True,llm=api,tool=tools,now=NOW)
        self.assertEqual(result['status'],'declined')
        self.assertTrue(result['answer'].startswith(text))
        self.assertIn('Sources (tool, parameters, returned rows)',result['answer'])
        self.assertEqual(result['trace'][0]['result'],FRESH)
        self.assertEqual((result['tokens_in'],result['tokens_out']),(100,20))
        api.chat.completions.create.assert_called_once();tools.assert_called_once_with('get_data_freshness',{})

    def test_valid_freshness_answer_stays_ok(self):
        api=MagicMock();api.chat.completions.create.return_value=response('The successful sync check was recorded; source remains historical.')
        result=chatbot.chat('When did it last sync?',authenticated=True,llm=api,tool=lambda n,a:FRESH,now=NOW)
        self.assertEqual(result['status'],'ok')
        self.assertIn('Verified tool context',result['answer'])

    def test_valid_grounded_category_answer_stays_ok(self):
        api=MagicMock();api.chat.completions.create.side_effect=[response(calls=[call('get_construction_categories',{'snapshot':'original'})]),response('995 conventional and 223 non-conventional buildings.')]
        def tool(n,a):return FRESH if n=='get_data_freshness' else {'rows':[{'construction_type':'CONVENCIONAL','building_records':995},{'construction_type':'NO CONVENCIONAL','building_records':223}]}
        result=chatbot.chat('Which construction categories appear?',authenticated=True,llm=api,tool=tool,now=NOW)
        self.assertEqual(result['status'],'ok');self.assertIn('995',result['answer'])
        self.assertEqual(api.chat.completions.create.call_count,2)

    def test_signed_out_still_never_uses_services(self):
        api=MagicMock();tools=MagicMock()
        self.assertEqual(chatbot.chat('sync',llm=api,tool=tools)['status'],'unavailable')
        api.chat.completions.create.assert_not_called();tools.assert_not_called()
