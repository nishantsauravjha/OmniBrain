from __future__ import annotations

from typing import Callable

import streamlit as st


# ============================================================
# USER HELPERS
# ============================================================

def display_name() -> str:
    """Return only the user's first name."""

    name = str(
        st.session_state.get("user_name") or ""
    ).strip()

    if name:
        return name.split()[0]

    return "Guest"


def initials() -> str:
    """
    Generate user initials from the complete name.

    Examples:
        Nishant Saurav -> NS
        Nishant -> N
    """

    name = str(
        st.session_state.get(
            "user_name"
        ) or ""
    ).strip()

    if not name:
        return "G"

    parts = name.split()

    return "".join(
        part[0]
        for part in parts[:2]
    ).upper()


# ============================================================
# LOGOUT
# ============================================================

def _default_logout() -> None:
    """
    Clear authentication and application state.
    """

    keys_to_clear = [
        "access_token",
        "user_id",
        "user_name",
        "authenticated",
        "document_id",
        "document_name",
        "upload_result",
        "messages",
        "chat_titles",
    ]

    for key in keys_to_clear:
        st.session_state.pop(
            key,
            None,
        )

    st.session_state.authenticated = False
    st.session_state.active_page = "chat"


# ============================================================
# SIDEBAR
# ============================================================

def render_sidebar(
    on_logout: Callable[[], None] | None = None,
) -> None:
    """
    Render the OmniBrain sidebar using native Streamlit
    components.

    No custom HTML or JavaScript is required.
    """

    with st.sidebar:

        # ====================================================
        # BRAND
        # ====================================================

        st.title("🧠 OmniBrain")

        st.caption(
            "AI Research Companion"
        )

        st.divider()

        # ====================================================
        # NEW CHAT
        # ====================================================

        if st.button(
            "➕ New Chat",
            use_container_width=True,
            type="primary",
            key="sidebar_new_chat",
        ):

            st.session_state.messages = []
            st.session_state.active_page = "chat"

            st.rerun()

        # ====================================================
        # SEARCH CONVERSATIONS
        # ====================================================

        search = st.text_input(
            "Search conversations",
            placeholder="Search...",
            key="conversation_search",
        )

        # ====================================================
        # PINNED
        # ====================================================

        st.subheader("📌 Pinned")

        chat_titles = list(
            st.session_state.get(
                "chat_titles",
                [],
            )
        )

        if chat_titles:

            # For now, show the latest conversation as pinned.
            # This can later be replaced by real pin/unpin logic.
            pinned_title = chat_titles[-1]

            if st.button(
                f"💬 {pinned_title}",
                use_container_width=True,
                key="sidebar_pinned_chat",
            ):

                st.session_state.active_page = "chat"

                st.rerun()

        else:

            st.caption(
                "No pinned chats yet."
            )

        # ====================================================
        # RECENT
        # ====================================================

        st.subheader("🕘 Recent")

        recent_titles = list(
            reversed(chat_titles)
        )

        search_text = search.strip().lower()

        if search_text:

            recent_titles = [
                title
                for title in recent_titles
                if search_text in title.lower()
            ]

        if recent_titles:

            for index, title in enumerate(
                recent_titles[:8]
            ):

                if st.button(
                    f"💬 {title}",
                    use_container_width=True,
                    key=f"sidebar_recent_{index}",
                ):

                    st.session_state.active_page = "chat"

                    st.rerun()

        else:

            # Default workspace topics shown when
            # no real conversations exist yet.
            workspace_history = [
                "Document Research",
                "RAG & Retrieval",
                "AI Architecture",
                "PostgreSQL & Data",
            ]

            if search_text:

                workspace_history = [
                    title
                    for title in workspace_history
                    if search_text in title.lower()
                ]

            for index, title in enumerate(
                workspace_history
            ):

                if st.button(
                    f"💬 {title}",
                    use_container_width=True,
                    key=f"sidebar_default_{index}",
                ):

                    st.session_state.active_page = "chat"

                    st.rerun()

        # ====================================================
        # WORKSPACE
        # ====================================================

        st.subheader("🛠️ Workspace")

        chat_col, work_col = st.columns(
            2,
            gap="small",
        )

        with chat_col:

            if st.button(
                "💬 Chat",
                use_container_width=True,
                key="sidebar_chat",
            ):

                st.session_state.active_page = "chat"

                st.rerun()

        with work_col:

            if st.button(
                "💼 Work",
                use_container_width=True,
                key="sidebar_work",
            ):

                st.session_state.active_page = "work"

                st.rerun()

        # ====================================================
        # SYSTEM STATUS
        # ====================================================

        st.divider()

        st.success(
            "🟢 OmniBrain Core Ready"
        )

        st.caption(
            "Multi-agent orchestration active"
        )

        st.caption(
            "General • Search • Vision • SQL"
        )

        # ====================================================
        # USER PROFILE
        # ====================================================

        user_name = display_name()

        st.subheader(user_name)

        st.caption("OmniBrain User")


        # ====================================================
        # LOGOUT
        # ====================================================

        if st.button(
            "🚪 Logout",
            use_container_width=True,
            key="sidebar_logout",
        ):

            if on_logout is not None:

                on_logout()

            else:

                _default_logout()

            st.rerun()