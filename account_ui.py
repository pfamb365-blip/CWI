"""Account, guest-mode, and workspace access screens."""
from __future__ import annotations

import streamlit as st

import auth
from app_routes import WELCOME_PAGE, WORKSPACE_PAGE
from auth import SupabaseConfig, SupabaseError


def supabase_config() -> tuple[SupabaseConfig | None, str]:
    try:
        return auth.config_from_secrets(st.secrets), ""
    except SupabaseError as error:
        return None, str(error)


def clear_account_session() -> None:
    for key in ("auth_user", "workspace_mode", "history", "history_loaded_for", "saved_reviews",
                "account_data_error", "history_persistence_error", "result", "video_result",
                "signup_password", "login_password", "signup_error", "login_error"):
        st.session_state.pop(key, None)
    private_fields = {
        "product", "audience", "qualities", "offer", "pain_points", "cta", "avoid", "extra",
        "keywords", "tones", "language", "natural_mode", "target_market", "product_url",
        "buyer_awareness", "page_context", "page_context_url", "copy_type_label",
    }
    for key in list(st.session_state.keys()):
        if (key in private_fields
                or key.startswith(("script_", "caption_", "ad_", "product_", "campaign_",
                                   "carousel_", "video_"))):
            st.session_state.pop(key, None)


def submit_signup(config: SupabaseConfig) -> None:
    try:
        user_session = auth.sign_up(
            config,
            st.session_state.get("signup_email", ""),
            st.session_state.get("signup_password", ""),
        )
    except SupabaseError as error:
        st.session_state["signup_error"] = str(error)
        st.session_state.pop("auth_notice", None)
    else:
        st.session_state.pop("signup_error", None)
        if user_session:
            st.session_state["auth_user"] = user_session
            st.session_state["workspace_mode"] = "account"
            st.switch_page(WORKSPACE_PAGE)
        else:
            st.session_state["auth_notice"] = (
                "Check your email to confirm your account, then log in."
            )
    finally:
        st.session_state["signup_password"] = ""


def submit_login(config: SupabaseConfig) -> None:
    try:
        user_session = auth.sign_in(
            config,
            st.session_state.get("login_email", ""),
            st.session_state.get("login_password", ""),
        )
    except SupabaseError as error:
        st.session_state["login_error"] = str(error)
    else:
        st.session_state["auth_user"] = user_session
        st.session_state["workspace_mode"] = "account"
        st.session_state.pop("login_error", None)
        st.switch_page(WORKSPACE_PAGE)
    finally:
        st.session_state["login_password"] = ""


def render_welcome() -> None:
    config, config_error = supabase_config()
    if st.session_state.get("auth_user") or st.session_state.get("workspace_mode") == "guest":
        st.switch_page(WORKSPACE_PAGE)

    st.title("Content Writer AI", icon=":material/edit_note:")
    st.caption("Create ready-to-use content from one product brief.")
    if st.session_state.get("auth_notice"):
        st.info(st.session_state.pop("auth_notice"))

    with st.container(horizontal_alignment="center"):
        _, auth_column, _ = st.columns([1, 1.1, 1])
        with auth_column.container(border=True, key="auth-card"):
            st.subheader("Welcome")
            st.caption("Sign in to restore your saved work, or create a free account.")
            if config:
                signup_tab, login_tab = st.tabs(["Sign Up", "Log In"])
                with signup_tab:
                    with st.form("signup_form"):
                        st.text_input("Email", key="signup_email")
                        st.text_input(
                            "Password", type="password", key="signup_password",
                            help="Supabase Auth securely hashes and verifies your password.",
                        )
                        st.form_submit_button(
                            "Create free account", key="signup_submit",
                            on_click=submit_signup, args=(config,),
                        )
                    if st.session_state.get("signup_error"):
                        st.error(st.session_state["signup_error"])
                with login_tab:
                    with st.form("login_form"):
                        st.text_input("Email", key="login_email")
                        st.text_input("Password", type="password", key="login_password")
                        st.form_submit_button(
                            "Log In", key="login_submit",
                            on_click=submit_login, args=(config,),
                        )
                    if st.session_state.get("login_error"):
                        st.error(st.session_state["login_error"])
            elif config_error:
                st.error(f"Account sign-in is unavailable: {config_error}")
            else:
                st.caption(
                    "Account sign-in is not configured. Guests can still use the app. "
                    "To enable accounts, configure Supabase secrets and run supabase/schema.sql."
                )

            st.divider()
            if st.button("Continue as guest", key="guest_mode", width="stretch"):
                st.session_state["workspace_mode"] = "guest"
                st.switch_page(WORKSPACE_PAGE)
            st.caption("Guest history is temporary to this app session and is not saved to an account.")


def render_workspace_access() -> SupabaseConfig | None:
    config, config_error = supabase_config()
    user = st.session_state.get("auth_user")
    mode = "account" if user else st.session_state.get("workspace_mode")
    if mode not in ("account", "guest"):
        st.switch_page(WELCOME_PAGE)

    if user:
        st.sidebar.caption(f"Signed in as {user.get('email') or user['user_id']}")
        if st.sidebar.button("Log Out", key="logout"):
            logout_error = ""
            if config:
                try:
                    auth.sign_out(config, user)
                except SupabaseError as error:
                    logout_error = str(error)
            clear_account_session()
            if logout_error:
                st.session_state["auth_notice"] = logout_error
            st.switch_page(WELCOME_PAGE)
    else:
        st.sidebar.caption("Using Content Writer AI as a guest")
        if st.sidebar.button("Sign in or create account", key="open_auth"):
            st.session_state.pop("workspace_mode", None)
            st.switch_page(WELCOME_PAGE)

    if config_error:
        st.sidebar.error(f"Account sign-in is unavailable: {config_error}")
    return config
