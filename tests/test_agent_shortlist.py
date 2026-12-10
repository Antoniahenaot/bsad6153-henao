"""Offline shortlist transparency regressions; no live services."""
import unittest
from unittest.mock import MagicMock, patch
from app import agent, agent_tools, agent_ui
from app.agent_shortlist import shortlist_coverage
from test_agent import provider, fixture_repo, tools, NOW, BLOCK, EVIDENCE


def payload():
    ids = [108,360,387,396,401,402,408,448]
    rows = [{'parcel_id': x, 'building_records': 0} for x in ids]
    rows += [{'parcel_id': 1000+x, 'building_records': 1} for x in range(27)]
    coverage = {'summary': {'parcels': 35, 'unmatched': 8}, 'rows': rows, 'truncated': False}
    allowed = [{'record_id': x, 'reason_code': 'unmatched_parcel'} for x in ids[:3]]
    allowed += [{'record_id': x, 'reason_code': 'repeated_building_code'} for x in (419,399)]
    return coverage, allowed


class ShortlistTests(unittest.TestCase):
    def test_three_of_eight_five_exclusions_and_ordering_explained(self):
        coverage, allowed=payload();info=shortlist_coverage(coverage,allowed)
        self.assertEqual((info['unmatched_parcels_in_block'],info['shortlisted_unmatched_parcels'],info['unmatched_parcels_outside_shortlist']), (8,3,5))
        self.assertEqual(info['excluded_parcel_ids_if_complete'],[396,401,402,408,448])
        self.assertEqual(info['shortlisted_building_ids'],[419,399])
        text=' '.join(info['explanation'])
        for phrase in ('lowest source OBJECTID','not a ranking of severity','final proposal may contain fewer','total number of other repeated-code groups is not provided'):
            self.assertIn(phrase,text)

    def test_truncated_incomplete_or_inconsistent_page_withholds_excluded_ids(self):
        for change in ('truncated','missing','duplicate','wrong_total'):
            coverage, allowed=payload()
            if change=='truncated':coverage['truncated']=True
            elif change=='missing':coverage['rows'].pop()
            elif change=='duplicate':coverage['rows'][0]=coverage['rows'][1]
            else:coverage['summary']['unmatched']=9
            self.assertIsNone(shortlist_coverage(coverage,allowed)['excluded_parcel_ids_if_complete'])

    def test_unknown_and_zero_totals_are_honest(self):
        self.assertIsNone(shortlist_coverage({'summary':{}},[])['unmatched_parcels_outside_shortlist'])
        info=shortlist_coverage({'summary':{'parcels':0,'unmatched':0},'rows':[],'truncated':False},[])
        self.assertEqual(info['excluded_parcel_ids_if_complete'],[])

    def test_invalid_or_over_limit_candidate_ids_rejected(self):
        coverage, allowed=payload()
        with self.assertRaises(ValueError):shortlist_coverage(coverage,allowed+allowed[:1])
        with self.assertRaises(ValueError):shortlist_coverage(coverage,[{'record_id':True,'reason_code':'unmatched_parcel'}])
        coverage['summary']['unmatched']=2
        with self.assertRaises(ValueError):shortlist_coverage(coverage,allowed)

    def test_workflow_records_explanation_without_extra_requests_or_evidence_fields(self):
        api=provider();repo=fixture_repo();calls=MagicMock(side_effect=tools)
        result=agent.run_agent(BLOCK,authenticated=True,llm=api,repo=repo,tools=calls,now=NOW)
        self.assertEqual(result['status'],'success');self.assertEqual(len(result['steps']),8)
        self.assertEqual(result['steps'][3]['result']['shortlist_coverage']['shortlisted_parcel_ids'],[12])
        self.assertEqual(calls.call_count,3);repo.candidates.assert_called_once();api.chat.completions.create.assert_called_once()
        self.assertEqual(repo.save_and_finish.call_args.args[2],EVIDENCE)
        self.assertEqual((result['tokens_in'],result['tokens_out']),(100,30))

    def test_reviewer_sees_saved_explanation_separate_from_final_selection(self):
        coverage, allowed=payload()
        proposal={'selection_step':{'result':{'shortlist_coverage':shortlist_coverage(coverage,allowed)}},'evidence':{'items':[{}]}}
        with patch('app.agent_ui.st') as ui,patch('app.agent_tools.reader') as read:
            agent_ui.render_shortlist_context(proposal)
        read.assert_not_called()
        self.assertTrue(any('includes 3 of them; 5' in str(c) for c in ui.write.call_args_list))
        self.assertTrue(any('contains 1 of the 5' in str(c) for c in ui.caption.call_args_list))

    def test_older_run_has_honest_fallback_not_retroactive_context(self):
        with patch('app.agent_ui.st') as ui:
            agent_ui.render_shortlist_context({'evidence':{'items':[]}})
        self.assertIn('older run',ui.caption.call_args.args[0])

    def test_saved_explanation_fetched_in_existing_single_read_only_query(self):
        conn=MagicMock();conn.execute.return_value.fetchall.return_value=[]
        with patch('app.agent_tools.reader') as read:
            read.return_value.__enter__.return_value=conn
            self.assertEqual(agent_tools.recent_proposals(),[])
        conn.execute.assert_called_once();statement=conn.execute.call_args.args[0]
        self.assertTrue(statement.startswith('SELECT '))
        self.assertIn('JOIN igac.agent_runs',statement)
        self.assertIn('r.steps->3 AS selection_step',statement)
