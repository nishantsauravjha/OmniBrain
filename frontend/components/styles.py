from __future__ import annotations

import streamlit as st


def load_css() -> None:
    """
    Global OmniBrain styling.

    UI structure is handled by native Streamlit components.
    This file only styles Streamlit's existing elements.
    """

    st.markdown(
        """
        <style>

        /* =========================================================
           GLOBAL
        ========================================================= */

        :root {
            --ob-bg: #080a0f;
            --ob-bg-soft: #0d1016;
            --ob-card: #11151d;

            --ob-border: rgba(255,255,255,0.08);
            --ob-border-hover: rgba(139,92,246,0.40);

            --ob-text: #f5f7fa;
            --ob-text-soft: #a7afbd;
            --ob-text-muted: #727b8b;

            --ob-accent: #8b5cf6;
            --ob-accent-light: #a78bfa;

            --ob-green: #34d399;
        }


        /* =========================================================
           APP BACKGROUND
        ========================================================= */

        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(
                    circle at 80% 5%,
                    rgba(139,92,246,0.10),
                    transparent 30%
                ),
                radial-gradient(
                    circle at 5% 80%,
                    rgba(59,130,246,0.05),
                    transparent 25%
                ),
                var(--ob-bg);
        }

        [data-testid="stMain"] {
            background: transparent;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        .block-container {
            max-width: 1400px;
            padding-top: 2rem;
            padding-bottom: 4rem;
            padding-left: 3rem;
            padding-right: 3rem;
        }


        /* =========================================================
           HIDE STREAMLIT BRANDING
        ========================================================= */

        #MainMenu {
            visibility: hidden;
        }

        footer {
            visibility: hidden;
        }

        [data-testid="stDecoration"] {
            display: none;
        }


        /* =========================================================
           TYPOGRAPHY
        ========================================================= */

        html,
        body,
        [data-testid="stAppViewContainer"] {
            color: var(--ob-text);
        }

        h1,
        h2,
        h3,
        h4,
        h5,
        h6 {
            color: var(--ob-text) !important;
            font-family:
                Inter,
                -apple-system,
                BlinkMacSystemFont,
                "Segoe UI",
                sans-serif;
            letter-spacing: -0.4px;
        }

        p,
        label,
        [data-testid="stCaptionContainer"] {
            color: var(--ob-text-soft);
        }


        /* =========================================================
           SIDEBAR
        ========================================================= */

        [data-testid="stSidebar"] {
            background:
                linear-gradient(
                    180deg,
                    #090b10,
                    #07090d
                );

            border-right:
                1px solid var(--ob-border);
        }

        [data-testid="stSidebar"] > div:first-child {
            padding-top: 1rem;
        }

        [data-testid="stSidebar"] .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }

        [data-testid="stSidebar"] h1 {
            font-size: 1.35rem !important;
            margin-bottom: 0.15rem;
        }

        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            font-size: 0.9rem !important;
            margin-top: 1rem;
            margin-bottom: 0.45rem;
        }

        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
            color: var(--ob-text-muted);
        }


        /* =========================================================
           BUTTONS
        ========================================================= */

        [data-testid="stButton"] button {
            width: 100%;

            min-height: 42px;

            border-radius: 11px;

            border:
                1px solid var(--ob-border);

            background:
                rgba(255,255,255,0.025);

            color: var(--ob-text);

            transition:
                background 0.18s ease,
                border-color 0.18s ease,
                transform 0.18s ease;
        }

        [data-testid="stButton"] button:hover {
            background:
                rgba(139,92,246,0.10);

            border-color:
                var(--ob-border-hover);

            color: white;

            transform:
                translateY(-1px);
        }

        [data-testid="stButton"] button p {
            font-size: 0.82rem;
        }


        /* =========================================================
           PRIMARY BUTTON
        ========================================================= */

        [data-testid="stButton"]
        button[kind="primary"] {

            background:
                linear-gradient(
                    135deg,
                    #8b5cf6,
                    #6d28d9
                );

            border-color:
                rgba(167,139,250,0.45);

            color: white;

            font-weight: 650;
        }

        [data-testid="stButton"]
        button[kind="primary"]:hover {

            background:
                linear-gradient(
                    135deg,
                    #9f67ff,
                    #7c3aed
                );

            border-color:
                rgba(196,181,253,0.65);
        }


        /* =========================================================
           TEXT INPUTS
        ========================================================= */

        [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea {

            background:
                rgba(255,255,255,0.035) !important;

            color:
                var(--ob-text) !important;

            border:
                1px solid var(--ob-border) !important;

            border-radius:
                11px !important;
        }

        [data-testid="stTextInput"] input:focus,
        [data-testid="stTextArea"] textarea:focus {

            border-color:
                rgba(139,92,246,0.60) !important;

            box-shadow:
                0 0 0 1px
                rgba(139,92,246,0.18) !important;
        }

        [data-testid="stTextInput"] input::placeholder,
        [data-testid="stTextArea"] textarea::placeholder {
            color: var(--ob-text-muted) !important;
        }


        /* =========================================================
           CHAT INPUT
        ========================================================= */

        [data-testid="stChatInput"] {
            background: transparent;
        }

        [data-testid="stChatInput"] textarea {

            background:
                rgba(15,18,25,0.95) !important;

            border:
                1px solid
                rgba(255,255,255,0.10) !important;

            border-radius:
                16px !important;

            color:
                var(--ob-text) !important;
        }

        [data-testid="stChatInput"] textarea:focus {
            border-color:
                rgba(139,92,246,0.55) !important;
        }


        /* =========================================================
           CHAT MESSAGES
        ========================================================= */

        [data-testid="stChatMessage"] {

            border:
                1px solid
                rgba(255,255,255,0.05);

            border-radius:
                15px;

            padding:
                0.75rem 1rem;

            margin-bottom:
                0.7rem;

            background:
                rgba(255,255,255,0.018);
        }

        [data-testid="stChatMessage"] p {
            color: var(--ob-text-soft);
        }


        /* =========================================================
           EXPANDERS
        ========================================================= */

        [data-testid="stExpander"] {

            border:
                1px solid var(--ob-border);

            border-radius:
                12px;

            background:
                rgba(255,255,255,0.018);
        }

        [data-testid="stExpander"]:hover {
            border-color:
                rgba(139,92,246,0.25);
        }


        /* =========================================================
           CONTAINERS
        ========================================================= */

        [data-testid="stVerticalBlockBorderWrapper"] {

            border:
                1px solid var(--ob-border) !important;

            border-radius:
                16px !important;

            background:
                rgba(255,255,255,0.018);
        }


        /* =========================================================
           FILE UPLOADER
        ========================================================= */

        [data-testid="stFileUploader"] {
            background:
                rgba(255,255,255,0.018);

            border-radius:
                14px;
        }

        [data-testid="stFileUploaderDropzone"] {

            background:
                rgba(255,255,255,0.018);

            border:
                1px dashed
                rgba(139,92,246,0.30);

            border-radius:
                13px;
        }

        [data-testid="stFileUploaderDropzone"]:hover {

            background:
                rgba(139,92,246,0.045);

            border-color:
                rgba(139,92,246,0.60);
        }


        /* =========================================================
           SELECTBOX
        ========================================================= */

        [data-testid="stSelectbox"]
        div[data-baseweb="select"] > div {

            background:
                rgba(255,255,255,0.035);

            border:
                1px solid var(--ob-border);

            border-radius:
                10px;

            color:
                var(--ob-text);
        }


        /* =========================================================
           TABS
        ========================================================= */

        [data-testid="stTabs"] button {

            color:
                var(--ob-text-muted);

            font-weight:
                600;
        }

        [data-testid="stTabs"] button:hover {
            color:
                var(--ob-text);
        }


        /* =========================================================
           ALERTS
        ========================================================= */

        [data-testid="stAlert"] {
            border-radius:
                12px;

            border:
                1px solid var(--ob-border);
        }


        /* =========================================================
           DIVIDERS
        ========================================================= */

        hr {
            border-color:
                var(--ob-border) !important;
        }


        /* =========================================================
           CODE
        ========================================================= */

        code {
            border-radius:
                6px;

            background:
                rgba(139,92,246,0.10);

            color:
                var(--ob-accent-light);
        }


        /* =========================================================
           MOBILE
        ========================================================= */

        @media (max-width: 900px) {

            .block-container {
                padding-left: 1.2rem;
                padding-right: 1.2rem;
            }
        }

        @media (max-width: 600px) {

            .block-container {
                padding-top: 1rem;
            }

            h1 {
                font-size: 2rem !important;
            }

            h2 {
                font-size: 1.4rem !important;
            }
        }

        </style>
        """,
        unsafe_allow_html=True,
    )