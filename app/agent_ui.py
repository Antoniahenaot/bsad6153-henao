"""Authenticated agent and human-review UI. No model access to review controls."""
import os
import time
import streamlit as st
from app.auth import authorized
from app.agent import run_agent
from app import agent_tools


def render_shortlist_context(proposal):
    """Show the explanation saved in this proposal's own run; no new query."""
    step = proposal.get('selection_step')
    context = step.get('result', {}).get('shortlist_coverage') if isinstance(step, dict) else None
    st.write('How the shortlist was selected')
    if not isinstance(context, dict) or not isinstance(context.get('explanation'), list):
        st.caption('This older run did not record a shortlist-coverage explanation. Its original evidence is unchanged.')
        return
    for line in context['explanation']:
        if isinstance(line, str):
            st.write(line)
    evidence = proposal.get('evidence', {})
    items = evidence.get('items') if isinstance(evidence, dict) else None
    count = context.get('candidate_count')
    if isinstance(items, list) and type(count) is int:
        st.caption(f'The final proposal contains {len(items)} of the {count} shortlisted candidates. The shortlist and the final model selection are separate steps.')


def render_agent():
    st.header('Private Pasto data-review agent')
    if not authorized(st.session_state):
        st.info('Sign in through the private chatbot to run the agent or review proposals.')
        return
    if not os.environ.get('AGENT_DATABASE_URL') or not os.environ.get('APP_DATABASE_URL'):
        st.info('Agent unavailable: the restricted agent connection and approved migration must be configured.')
        return
    st.caption('Review flags are suggestions, not proof of vacancy, data errors, site safety or maintenance needs. Accepting a proposal changes only its review status; no source records are changed.')
    try:
        blocks = agent_tools.available_blocks()
        if not blocks:
            st.info('No blocks from the original Pasto snapshot are available.')
            return
        with st.form('agent_run'):
            block = st.selectbox('Block to review', blocks)
            submitted = st.form_submit_button('Run agent')
        if submitted:
            if not authorized(st.session_state):
                st.warning('Please sign in again.')
                return
            if time.monotonic() < st.session_state.get('agent_next', 0):
                st.warning('Please wait 65 seconds between agent runs to protect the Free quota.')
                return
            if st.session_state.get('agent_count', 0) >= 10:
                st.warning('This session has reached its ten-run limit.')
                return
            st.session_state['agent_next'] = time.monotonic() + 65
            st.session_state['agent_count'] = st.session_state.get('agent_count', 0) + 1
            progress = st.empty()
            result = run_agent(block, authenticated=authorized(st.session_state),
                               progress=lambda action: progress.info('Agent step: '+action))
            st.session_state['agent_last'] = result
        if st.session_state.get('agent_last'):
            result = st.session_state['agent_last']
            if result['status'] == 'success':
                st.success('A pending proposal was saved for explicit human review.')
            elif result['status'] == 'declined':
                st.warning('No proposal saved: the scope, freshness or candidate checks require a stop.')
            else:
                st.error('The agent stopped safely. Technical details are withheld; inspect the safe trace.')
            with st.expander('Last agent trace and usage'):
                st.json(result)
        st.subheader('Recent proposals — human decisions only')
        proposals = agent_tools.recent_proposals()
        if not proposals:
            st.info('No saved proposals are available yet.')
        for proposal in proposals:
            pid = proposal['proposal_id']
            with st.expander(f"Proposal {pid} — {proposal['status']}"):
                render_shortlist_context(proposal)
                st.text(proposal['content'])
                st.json(proposal['evidence'])
                if proposal['status'] == 'pending':
                    with st.form('proposal_review_'+str(pid)):
                        note = st.text_area('Your human review note', max_chars=500)
                        confirmed = st.checkbox('I inspected the evidence and am making this decision myself.')
                        accept = st.form_submit_button('Accept proposal')
                        reject = st.form_submit_button('Reject proposal')
                    if accept or reject:
                        if not authorized(st.session_state):
                            st.warning('Please sign in again.')
                        elif not confirmed or not note.strip():
                            st.warning('Inspect the evidence, confirm your decision and enter a note first.')
                        else:
                            changed = agent_tools.review_proposal(pid, 'accepted' if accept else 'rejected',
                                note, authenticated=authorized(st.session_state))
                            if changed:
                                st.rerun()
                            st.warning('The proposal was already reviewed or is unavailable. Refresh to inspect its state.')
                else:
                    st.write('Reviewed at: '+str(proposal['reviewed_at']))
                    st.text(proposal['reviewer_note'] or '')
        with st.expander('Recent persisted run traces'):
            runs = agent_tools.recent_runs()
            if runs:
                st.json(runs)
            else:
                st.info('No persisted agent runs yet.')
    except Exception:
        st.error('Agent data is unavailable. Check the approved migration, limited-role configuration and connection. Details are withheld.')
