"""Stitch-inspired styling shared by the Streamlit app."""
import streamlit as st


def inject_stitch_styles() -> None:
    st.markdown(
        """
        <style>
        [data-testid="stMainBlockContainer"] {
            max-width: 1360px;
            padding-left: 24px;
            padding-right: 24px;
        }

        h1, h2, h3, h4 {
            letter-spacing: -0.02em;
        }

        .st-key-auth-card {
            max-width: 440px;
            margin: 24px auto;
            background: #ffffff;
        }

        .st-key-format-card,
        .st-key-url-card,
        .st-key-output-card,
        .st-key-output-empty-card,
        .st-key-video-card {
            background: #ffffff;
            border-radius: 12px;
        }

        .st-key-brief div[data-testid="stForm"] {
            background: #ffffff;
            border: 1px solid #BDC9C6;
            border-radius: 12px;
            padding: 20px;
        }

        [data-testid="stSidebar"] {
            border-right: 1px solid #BDC9C6;
        }

        button[kind="primary"] {
            font-weight: 600;
            transition: filter 120ms ease-out, transform 120ms ease-out;
        }

        button[kind="primary"]:hover {
            filter: brightness(1.08);
            transform: translateY(-1px);
        }

        @media (max-width: 640px) {
            [data-testid="stMainBlockContainer"] {
                padding-left: 16px;
                padding-right: 16px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
