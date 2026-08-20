from __future__ import annotations

from typing import Any

import requests
import streamlit as st

from api_client import OmniBrainAPIClient


# ============================================================
# CHAT STYLING
# ============================================================

def _apply_chat_styles() -> None:
    """Apply lightweight styling while keeping Streamlit-native components."""

    st.markdown(
        """
        <style>
        /* Chat messages */
        [data-testid="stChatMessage"] {
            padding-top: 0.7rem;
            padding-bottom: 0.7rem;
        }

        /* Assistant/user message content */
        [data-testid="stChatMessageContent"] {
            line-height: 1.65;
        }

        /* Native Streamlit chat input */
        [data-testid="stChatInput"] {
            border-radius: 18px;
        }

        [data-testid="stChatInput"] textarea {
            min-height: 52px;
            max-height: 140px;
            border-radius: 16px;
            padding: 14px 18px;
            font-size: 1rem;
        }

        /* Input container */
        [data-testid="stChatInputContainer"] {
            padding-top: 0.5rem;
            padding-bottom: 0.5rem;
        }

        /* Source / agent expanders */
        [data-testid="stExpander"] {
            border-radius: 12px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# WELCOME
# ============================================================

def _render_welcome() -> None:
    """Render the initial chat welcome screen."""

    st.title("🧠 Ask. Explore. Understand.")

    st.caption(
        "Your multi-agent AI research companion for "
        "documents, data, code and complex questions."
    )

    st.info(
        "OmniBrain automatically routes your question "
        "to the appropriate specialized agent."
    )


# ============================================================
# SOURCES
# ============================================================

def _render_sources(sources: list) -> None:
    """Render retrieved document sources."""

    if not sources:
        return

    with st.expander(
        f"📚 Sources ({len(sources)})"
    ):
        for index, source in enumerate(sources, start=1):

            filename = source.get(
                "filename",
                "Unknown document",
            )

            page_start = source.get("page_start")
            page_end = source.get("page_end")

            page_text = ""

            if page_start:
                if page_end and page_end != page_start:
                    page_text = (
                        f" · Pages {page_start}-{page_end}"
                    )
                else:
                    page_text = f" · Page {page_start}"

            st.markdown(
                f"**Source {index}:** "
                f"{filename}"
                f"{page_text}"
            )


# ============================================================
# AGENT DETAILS
# ============================================================

def _render_reasoning_details(
    route: str | None,
    route_reason: str | None,
) -> None:
    """Render agent routing information."""

    if not route and not route_reason:
        return

    with st.expander("🔍 Agent details"):

        if route:
            st.markdown(
                f"**Agent:** `{route}`"
            )

        if route_reason:
            st.caption(route_reason)


# ============================================================
# API CLIENT
# ============================================================

def _get_api_client() -> OmniBrainAPIClient:
    """Create the OmniBrain backend API client."""

    access_token = st.session_state.get(
        "access_token"
    )

    backend_url = st.session_state.get(
        "backend_url"
    )

    if backend_url:
        return OmniBrainAPIClient(
            base_url=backend_url,
            access_token=access_token,
        )

    return OmniBrainAPIClient(
        access_token=access_token,
    )


# ============================================================
# DOCUMENT SELECTOR
# ============================================================

def _load_documents(
    *,
    force_refresh: bool = False,
) -> list[dict[str, Any]]:
    """Load the authenticated user's documents from the backend."""

    if (
        not force_refresh
        and isinstance(
            st.session_state.get("documents"),
            list,
        )
        and st.session_state.get("documents_loaded", False)
    ):
        return st.session_state.documents

    backend_url = st.session_state.get(
        "backend_url",
        "http://localhost:8000",
    ).rstrip("/")

    access_token = st.session_state.get(
        "access_token"
    )

    if not access_token:
        return []

    try:
        response = requests.get(
            f"{backend_url}/upload/documents",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/json",
            },
            timeout=30,
        )

        response.raise_for_status()

        payload = response.json()
        documents = payload.get("documents", [])

        if not isinstance(documents, list):
            raise ValueError(
                "Invalid document list received from backend."
            )

        st.session_state.documents = documents
        st.session_state.documents_loaded = True

        return documents

    except requests.RequestException as exc:
        st.session_state.documents_loaded = False
        st.session_state.document_list_error = str(exc)
        return []

    except (ValueError, TypeError) as exc:
        st.session_state.documents_loaded = False
        st.session_state.document_list_error = str(exc)
        return []


def _handle_document_change() -> None:
    """Reset the conversation when the selected document set changes."""

    selected_ids = st.session_state.get("document_selector", [])

    new_document_ids = [
        str(document_id)
        for document_id in selected_ids
        if document_id != "NO_DOCUMENT"
    ]

    previous_ids = st.session_state.get(
        "selected_document_ids",
        [],
    )

    if previous_ids == new_document_ids:
        return

    st.session_state.selected_document_ids = new_document_ids
    st.session_state.selected_document_id = (
        new_document_ids[0] if new_document_ids else None
    )
    st.session_state.document_id = st.session_state.selected_document_id

    document_lookup = {
        str(document.get("document_id")): document
        for document in st.session_state.get("documents", [])
        if document.get("document_id")
    }

    st.session_state.document_names = [
        document_lookup[item].get("filename", "Unknown document")
        for item in new_document_ids
        if item in document_lookup
    ]

    st.session_state.messages = []


def _render_document_selector() -> None:
    """Render the multi-document reference selector."""

    documents = _load_documents()

    if not documents:
        st.session_state.selected_document_ids = []
        st.session_state.selected_document_id = None
        st.session_state.document_id = None

        if st.session_state.get("document_list_error"):
            st.warning(
                "Unable to load your documents. "
                "You can still use General Chat."
            )
        else:
            st.caption(
                "📚 No indexed documents available. "
                "Upload a document from the Knowledge Workspace."
            )
        return

    indexed_documents = [
        document
        for document in documents
        if str(document.get("processing_status", "")).upper() == "INDEXED"
    ]

    if not indexed_documents:
        st.caption(
            "📚 Your documents are still processing. "
            "General Chat is available meanwhile."
        )
        st.session_state.selected_document_ids = []
        st.session_state.selected_document_id = None
        st.session_state.document_id = None
        return

    document_lookup = {
        str(document["document_id"]): document
        for document in indexed_documents
        if document.get("document_id")
    }

    options = ["NO_DOCUMENT", *document_lookup.keys()]

    def _format_document(document_id: str) -> str:
        if document_id == "NO_DOCUMENT":
            return "🧠 No document — General Chat"

        document = document_lookup.get(document_id, {})
        return (
            f"📄 {document.get('filename', 'Unknown document')} "
            f"· {document.get('page_count', 0)} pages "
            f"· {document.get('chunk_count', 0)} chunks"
        )

    current_ids = [
        item
        for item in st.session_state.get("selected_document_ids", [])
        if item in document_lookup
    ]

    st.markdown("#### 📚 Reference documents")

    selected_ids = st.multiselect(
        "Choose one or more documents for this chat",
        options=options,
        default=current_ids or ["NO_DOCUMENT"],
        format_func=_format_document,
        key="document_selector",
        on_change=_handle_document_change,
        label_visibility="collapsed",
    )

    if "NO_DOCUMENT" in selected_ids and len(selected_ids) > 1:
        selected_ids = [
            item for item in selected_ids
            if item != "NO_DOCUMENT"
        ]

    selected_document_ids = [
        item for item in selected_ids if item != "NO_DOCUMENT"
    ]

    st.session_state.selected_document_ids = selected_document_ids
    st.session_state.selected_document_id = (
        selected_document_ids[0] if selected_document_ids else None
    )
    st.session_state.document_id = st.session_state.selected_document_id

    if selected_document_ids:
        names = [
            document_lookup[item].get("filename", "Unknown document")
            for item in selected_document_ids
            if item in document_lookup
        ]
        st.caption(
            f"📌 **{len(names)} document{'s' if len(names) != 1 else ''} selected**"
            + (f" · {', '.join(names)}" if names else "")
        )
    else:
        st.caption("🧠 General Chat — no document context selected.")

    if st.button(
        "↻ Refresh documents",
        key="refresh_documents",
        use_container_width=False,
    ):
        _load_documents(force_refresh=True)
        st.rerun()


# ============================================================
# CHAT RESPONSE
# ============================================================


def _process_question(question: str) -> None:
    """Send a question to the OmniBrain backend and render the response."""

    user_id = st.session_state.get(
        "user_id",
        "",
    )

    document_ids = st.session_state.get(
        "selected_document_ids",
        [],
    )

    client = _get_api_client()

    answer = "I couldn't generate an answer."

    # --------------------------------------------------------
    # USER MESSAGE
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    # --------------------------------------------------------
    # ASSISTANT MESSAGE
    # --------------------------------------------------------

    with st.chat_message("assistant"):

        with st.spinner(
            "🧠 OmniBrain is thinking..."
        ):

            try:

                result = client.chat(
                    question=question,
                    user_id=user_id,
                    document_ids=document_ids or None,
                )

                if not isinstance(result, dict):
                    raise ValueError(
                        "Invalid response received from OmniBrain backend."
                    )

                answer = result.get(
                    "answer",
                    "I couldn't generate an answer.",
                )

                # --------------------------------------------
                # ANSWER
                # --------------------------------------------

                st.markdown(answer)

                # --------------------------------------------
                # AGENT
                # --------------------------------------------

                route = result.get(
                    "route"
                )

                route_reason = result.get(
                    "route_reason"
                )

                _render_reasoning_details(
                    route=route,
                    route_reason=route_reason,
                )

                # --------------------------------------------
                # SOURCES
                # --------------------------------------------

                sources = result.get(
                    "sources",
                    [],
                )

                _render_sources(sources)

            except Exception as exc:

                answer = (
                    "I couldn't connect to the "
                    "OmniBrain backend."
                )

                st.error(answer)

                st.caption(
                    f"Backend error: {exc}"
                )

    # --------------------------------------------------------
    # SAVE ASSISTANT RESPONSE
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
        }
    )


# ============================================================
# MAIN CHAT
# ============================================================

def render_chat() -> None:
    """Render the complete OmniBrain chat interface."""

    # --------------------------------------------------------
    # SESSION STATE
    # --------------------------------------------------------

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # --------------------------------------------------------
    # STYLING
    # --------------------------------------------------------

    _apply_chat_styles()

    # --------------------------------------------------------
    # WELCOME
    # --------------------------------------------------------

    if not st.session_state.messages:
        _render_welcome()

    # --------------------------------------------------------
    # CHAT HISTORY
    # --------------------------------------------------------

    for message in st.session_state.messages:

        role = message.get(
            "role",
            "assistant",
        )

        content = message.get(
            "content",
            "",
        )

        if not content:
            continue

        with st.chat_message(role):
            st.markdown(content)

    # --------------------------------------------------------
    # ACTIVE DOCUMENT
    # --------------------------------------------------------

    _render_document_selector()

    # --------------------------------------------------------
    # NATIVE STREAMLIT CHAT INPUT
    # --------------------------------------------------------

    question = st.chat_input(
        "Message OmniBrain..."
    )

    if question is None:
        return

    question = question.strip()

    if not question:
        return

    # --------------------------------------------------------
    # PROCESS QUESTION
    # --------------------------------------------------------

    _process_question(question)