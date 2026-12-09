"""Server-side password gate; no credentials in browser output or logs."""
import hmac
import os
import time


def enabled():
    return len(os.environ.get("APP_PASSWORD", "")) >= 16


def authenticate(state, password, now=None):
    now = time.monotonic() if now is None else now
    if not enabled() or now < state.get("login_after", 0):
        return False
    valid = hmac.compare_digest(password.encode(), os.environ["APP_PASSWORD"].encode())
    if valid:
        state["signed_in_until"] = now + 3600
        state["attempts"] = 0
        return True
    state["attempts"] = state.get("attempts", 0) + 1
    state["login_after"] = now + min(60, 2 ** min(state["attempts"], 6))
    return False


def authorized(state, now=None):
    now = time.monotonic() if now is None else now
    return enabled() and now < state.get("signed_in_until", 0)
