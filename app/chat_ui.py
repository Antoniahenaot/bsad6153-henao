"""Private chat controls; public property views remain public."""
import time
import streamlit as st
from app.auth import authenticate, authorized, enabled
from app.chatbot import chat, MAX_SESSION_QUESTIONS, MAX_QUESTION


def render_chat():
    st.header("Private Pasto chatbot")
    st.caption("Groq processes your question and limited public IGAC results in the US. Do not enter personal, customer, worker, or machinery records. No database writes or maintenance decisions.")
    if not enabled():
        st.info("Private chatbot unavailable: a server password of at least 16 characters must be configured.")
        return
    if not authorized(st.session_state):
        with st.form("chat_login", clear_on_submit=True):
            password = st.text_input("Private pilot password", type="password")
            submitted = st.form_submit_button("Sign in")
        if submitted:
            if authenticate(st.session_state, password):
                st.rerun()
            st.warning("Sign-in unavailable or incorrect. Wait before trying again.")
        return
    if st.button("Sign out"):
        for key in ("signed_in_until", "chat_history", "chat_count", "chat_next"):
            st.session_state.pop(key, None)
        st.rerun()
    history = st.session_state.setdefault("chat_history", [])
    for item in history:
        st.write("Question: " + item["question"])
        st.text(item["answer"])
        with st.expander("Tool trace and usage"):
            st.json(item["details"])
    if st.session_state.get("chat_count", 0) >= MAX_SESSION_QUESTIONS:
        st.info("This session has reached its 20-question limit. No additional API calls will be made.")
        return
    with st.form("pasto_question", clear_on_submit=True):
        question = st.text_area("Ask about Pasto data or sync history", max_chars=MAX_QUESTION)
        ask = st.form_submit_button("Ask")
    if ask:
        if not authorized(st.session_state):
            st.warning("Please sign in again.")
            return
        if time.monotonic() < st.session_state.get("chat_next", 0):
            st.warning("Please wait at least 60 seconds between questions to protect the free quota.")
            return
        st.session_state["chat_count"] = st.session_state.get("chat_count", 0) + 1
        st.session_state["chat_next"] = time.monotonic() + 60
        with st.spinner("Checking bounded read-only evidence…"):
            result = chat(question, authenticated=authorized(st.session_state))
        history.append({"question": question, "answer": result["answer"], "details": {k:v for k,v in result.items() if k != "answer"}})
        st.rerun()
