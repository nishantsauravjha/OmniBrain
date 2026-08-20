from __future__ import annotations

from typing import Any, Callable

import streamlit as st

from api_client import OmniBrainAPIClient


# ============================================================
# AUTHENTICATION STATE
# ============================================================

def set_authenticated(
    result: dict[str, Any],
    name: str | None = None,
) -> None:
    """
    Store authenticated user information in Streamlit session state.

    The backend should return:
        user_id
        full_name
        access_token
        token_type

    `name` is kept as a fallback for registration compatibility.
    """

    st.session_state.access_token = result["access_token"]
    st.session_state.user_id = result["user_id"]

    # Prefer the full name returned by the backend.
    # Fall back to the name supplied during registration.
    full_name = (
        result.get("full_name")
        or name
        or ""
    )

    st.session_state.user_name = str(
        full_name
    ).strip()

    st.session_state.authenticated = True

    # Start with a clean application state.
    st.session_state.messages = []
    st.session_state.chat_titles = []
    st.session_state.active_page = "dashboard"


# ============================================================
# LOGOUT / RESET
# ============================================================

def reset_session() -> None:
    """
    Logout from backend and clear frontend authentication state.
    """

    try:
        client = OmniBrainAPIClient(
            base_url=st.session_state.backend_url,
            access_token=st.session_state.get(
                "access_token"
            ),
        )

        client.logout()

    except Exception:
        # Logout should still work even if the backend
        # is temporarily unavailable.
        pass

    # Authentication
    st.session_state.access_token = None
    st.session_state.user_id = None
    st.session_state.user_name = None
    st.session_state.authenticated = False

    # Document state
    st.session_state.document_id = None
    st.session_state.document_name = None
    st.session_state.upload_result = None

    # Chat state
    st.session_state.messages = []
    st.session_state.chat_titles = []

    # Application page
    st.session_state.active_page = "dashboard"


# ============================================================
# BRAND
# ============================================================

def _render_brand() -> None:
    """
    Render the OmniBrain authentication branding.

    Uses native Streamlit markdown only.
    """

    st.title("🧠 OmniBrain")

    st.subheader(
        "Agentic Multi-Modal AI Workspace"
    )

    st.caption(
        "Research · Analyze · Build · Understand"
    )


# ============================================================
# LOGIN
# ============================================================

def _render_login(
    client: OmniBrainAPIClient,
    on_authenticated: Callable[
        [dict[str, Any], str | None],
        None,
    ],
) -> None:
    """Render the login form."""

    st.subheader("Welcome back")

    st.caption(
        "Sign in to continue to your OmniBrain workspace."
    )

    with st.form(
        "login_form",
        clear_on_submit=False,
    ):

        email = st.text_input(
            "Email",
            placeholder="name@example.com",
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Your password",
        )

        submitted = st.form_submit_button(
            "Sign In",
            type="primary",
            use_container_width=True,
        )

    if not submitted:
        return

    email = email.strip()

    if not email:
        st.error(
            "Please enter your email."
        )
        return

    if not password:
        st.error(
            "Please enter your password."
        )
        return

    try:

        with st.spinner(
            "Signing you in..."
        ):

            result = client.login(
                email=email,
                password=password,
            )

        # IMPORTANT:
        # set_authenticated() now reads full_name
        # directly from the backend response.
        on_authenticated(
            result,
            None,
        )

        st.rerun()

    except Exception as exc:

        st.error(
            f"Login failed: {exc}"
        )


# ============================================================
# REGISTER
# ============================================================

def _render_register(
    client: OmniBrainAPIClient,
    on_authenticated: Callable[
        [dict[str, Any], str | None],
        None,
    ],
) -> None:
    """Render the account registration form."""

    st.subheader("Create your account")

    st.caption(
        "Start researching, analyzing and building with OmniBrain."
    )

    with st.form(
        "register_form",
        clear_on_submit=False,
    ):

        name = st.text_input(
            "Full Name",
            placeholder="Nishant Saurav",
        )

        email = st.text_input(
            "Email",
            placeholder="name@example.com",
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Create a password",
        )

        confirm = st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Repeat your password",
        )

        submitted = st.form_submit_button(
            "Create Account",
            type="primary",
            use_container_width=True,
        )

    if not submitted:
        return

    name = name.strip()
    email = email.strip()

    # --------------------------------------------------------
    # Validation
    # --------------------------------------------------------

    if not name:
        st.error(
            "Full name is required."
        )
        return

    if not email:
        st.error(
            "Email is required."
        )
        return

    if not password:
        st.error(
            "Please enter a password."
        )
        return

    if password != confirm:
        st.error(
            "Passwords do not match."
        )
        return

    # --------------------------------------------------------
    # Create account
    # --------------------------------------------------------

    try:

        with st.spinner(
            "Creating your account..."
        ):

            result = client.register(
                full_name=name,
                email=email,
                password=password,
            )

        # Backend full_name is preferred.
        # `name` is passed as a fallback.
        on_authenticated(
            result,
            name,
        )

        st.rerun()

    except Exception as exc:

        st.error(
            f"Registration failed: {exc}"
        )


# ============================================================
# AUTH SCREEN
# ============================================================

def render_auth(
    client: OmniBrainAPIClient,
    on_authenticated: Callable[
        [dict[str, Any], str | None],
        None,
    ] = set_authenticated,
) -> None:
    """
    Render the complete OmniBrain authentication screen.
    """

    _render_brand()

    st.divider()

    # Two-column layout supported natively by Streamlit.
    left, right = st.columns(
        2,
        gap="large",
    )

    with left:

        _render_login(
            client,
            on_authenticated,
        )

    with right:

        _render_register(
            client,
            on_authenticated,
        )

    st.divider()

    st.caption(
        "© 2026 OmniBrain · Agentic Multi-Modal RAG"
    )