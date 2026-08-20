from __future__ import annotations

import os

import streamlit as st

from api_client import OmniBrainAPIClient

from components.styles import load_css
from components.auth import render_auth, reset_session
from components.sidebar import render_sidebar
from components.dashboard import render_dashboard
from components.chat import render_chat
from components.workspace import render_workspace


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="OmniBrain",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# SESSION STATE
# ============================================================

def initialize_session_state() -> None:
    defaults = {
        "authenticated": False,
        "access_token": None,
        "user_id": None,
        "user_name": None,

        "active_page": "chat",

        "backend_url": os.getenv("OMNIBRAIN_API_URL", "http://localhost:8000"),

        "document_id": None,
        "document_name": None,
        "selected_document_id": None,

        "messages": [],
        "chat_titles": [],

        "documents": [],

        "upload_result": None,

        "suggested_prompt": None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# ============================================================
# API CLIENT
# ============================================================

def get_api_client() -> OmniBrainAPIClient:
    return OmniBrainAPIClient(
        base_url=st.session_state.backend_url,
        access_token=st.session_state.access_token,
    )


# ============================================================
# MAIN
# ============================================================

def main() -> None:

    initialize_session_state()

    # --------------------------------------------------------
    # Global CSS
    # --------------------------------------------------------

    load_css()

    # --------------------------------------------------------
    # Authentication
    # --------------------------------------------------------

    if not st.session_state.authenticated:

        client = get_api_client()

        render_auth(
            client=client,
        )

        return

    # --------------------------------------------------------
    # Sidebar
    # --------------------------------------------------------

    render_sidebar(
        on_logout=reset_session,
    )

    # --------------------------------------------------------
    # Main application
    # --------------------------------------------------------

    active_page = st.session_state.get(
        "active_page",
        "chat",
    )

    # ========================================================
    # CHAT / HOME
    # ========================================================

    if active_page == "chat":

        render_dashboard()

        render_chat()

    # ========================================================
    # WORKSPACE
    # ========================================================

    elif active_page == "work":

        render_workspace()

    # ========================================================
    # FALLBACK
    # ========================================================

    else:

        st.session_state.active_page = "chat"

        st.rerun()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()