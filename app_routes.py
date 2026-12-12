"""Shared Streamlit page definitions for app navigation and in-page switches."""
import streamlit as st

WELCOME_PAGE = st.Page(
    "app_pages/welcome.py",
    title="Sign in or sign up",
    icon=":material/login:",
    help="Sign in or create a free account, or continue as a guest.",
    url_path="welcome",
)

WORKSPACE_PAGE = st.Page(
    "app_pages/workspace.py",
    title="Workspace",
    icon=":material/edit_note:",
    help="Create copy, build videos, and revisit your saved history.",
    url_path="workspace",
)
