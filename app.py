"""Content Writer AI entrypoint and page router."""
from __future__ import annotations

import hmac

import streamlit as st

from app_config import get_setting, load_dotenv
from app_routes import WELCOME_PAGE, WORKSPACE_PAGE
from ui import inject_stitch_styles

load_dotenv()
st.set_page_config(page_title="Content Writer AI", page_icon=":material/edit_note:", layout="wide")
inject_stitch_styles()


def password_gate() -> None:
    password = get_setting("APP_PASSWORD")
    if not password or st.session_state.get("authed"):
        return
    st.title("Content Writer AI")
    entered = st.text_input("Password", type="password")
    if entered:
        if hmac.compare_digest(entered, password):
            st.session_state["authed"] = True
            st.rerun()
        else:
            st.error("Wrong password.")
    st.stop()


password_gate()

has_workspace_access = (
    bool(st.session_state.get("auth_user"))
    or st.session_state.get("workspace_mode") == "guest"
)
pages = [WORKSPACE_PAGE, WELCOME_PAGE] if has_workspace_access else [WELCOME_PAGE, WORKSPACE_PAGE]
st.navigation(pages, position="hidden").run()
