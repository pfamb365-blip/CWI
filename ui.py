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

        .st-key-auth-page {
            max-width: 440px;
            margin: 6vh auto 48px;
            text-align: center;
        }

        .st-key-auth-page h1 {
            font-size: 24px;
            font-weight: 400;
        }

        .st-key-auth-brand-mark {
            width: 48px;
            min-height: 48px;
            margin: 0 auto 12px;
            display: grid;
            place-items: center;
            border-radius: 12px;
            background: #005C55;
            color: #ffffff;
        }

        .st-key-auth-brand-mark [data-testid="stMarkdownContainer"] {
            font-size: 26px;
            line-height: 1;
        }

        .st-key-auth-card {
            width: 100%;
            background: #ffffff;
            border: 1px solid #BDC9C6;
            border-radius: 12px;
            padding: 20px 24px;
            text-align: left;
        }

        .st-key-auth-card [data-testid="stForm"] {
            background: transparent;
            border: 0;
            padding: 0;
        }

        .st-key-workspace-header {
            background: #ffffff;
            border-bottom: 1px solid #BDC9C6;
            padding: 8px 0 16px;
            margin-bottom: 24px;
        }

        .st-key-workspace-header h3 {
            margin-bottom: 0;
        }

        .st-key-format-card [data-testid="stRadioGroup"] {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 8px;
        }

        .st-key-format-card [data-testid="stRadio"] label[data-testid="stWidgetLabel"] {
            display: none;
        }

        .st-key-format-card [data-testid="stRadioGroup"] > div {
            min-height: 64px;
            margin: 0;
            padding: 12px;
            border: 1px solid #BDC9C6;
            border-radius: 8px;
            background: #ffffff;
            transition: border-color 120ms ease-out, background-color 120ms ease-out;
        }

        .st-key-format-card [data-testid="stRadioOption"] {
            min-height: 0;
            padding: 0;
            border: 0;
            background: transparent;
        }

        .st-key-format-card [data-testid="stRadioCaption"] {
            padding-top: 4px;
            padding-left: 22px;
        }

        .st-key-format-card [data-testid="stRadioGroup"] > div[data-selected="true"] {
            border: 2px solid #005C55;
            background: #D9E5E2;
        }

        .st-key-format-card [data-testid="stRadioGroup"] > div:hover {
            border-color: #005C55;
        }

        .st-key-format-card [data-testid="stRadioGroup"] > div[data-selected="true"] [data-testid="stRadioOption"] {
            background: transparent;
        }

        .st-key-url-card,
        .st-key-output-card,
        .st-key-output-empty-card,
        .st-key-video-card {
            background: #ffffff;
            border-radius: 12px;
        }

        .st-key-format-card {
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

            .st-key-auth-page {
                margin-top: 24px;
            }

            .st-key-format-card [data-testid="stRadioGroup"] {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
