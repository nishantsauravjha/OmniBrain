from __future__ import annotations

import streamlit as st


def _get_first_name() -> str:
    name = str(
        st.session_state.get("user_name") or ""
    ).strip()

    if not name:
        return "there"

    return name.split()[0]


def _get_document_count() -> int:
    documents = st.session_state.get(
        "documents",
        [],
    )

    if isinstance(documents, list):
        return len(documents)

    return 0


def _go_to_chat(prompt: str | None = None) -> None:
    """Navigate from dashboard to chat."""

    st.session_state.active_page = "chat"

    if prompt:
        st.session_state.suggested_prompt = prompt

    st.rerun()


def _feature_card(
    icon: str,
    title: str,
    description: str,
    button_label: str,
    prompt: str,
    key: str,
) -> None:
    """Render one dashboard feature card."""

    with st.container(border=True):

        st.markdown(
            f"### {icon}  {title}"
        )

        st.caption(description)

        if st.button(
            button_label,
            key=key,
            use_container_width=True,
        ):
            _go_to_chat(prompt)


def render_dashboard() -> None:
    """
    Render OmniBrain's main dashboard.

    Uses native Streamlit components rather than large
    raw HTML blocks so the UI remains reliable inside
    Streamlit and Docker.
    """

    first_name = _get_first_name()
    document_count = _get_document_count()

    # =========================================================
    # HERO
    # =========================================================

    st.markdown(
        "## 🧠 OmniBrain"
    )

    st.caption(
        "AGENTIC MULTI-MODAL AI WORKSPACE"
    )

    st.markdown(
        f"# Think deeper.  \n"
        f"## Understand everything."
    )

    st.write(
        f"Welcome back, **{first_name}**. "
        "OmniBrain connects your documents, data, "
        "visual knowledge and AI reasoning into one "
        "intelligent workspace."
    )

    st.success(
        "● OmniBrain intelligence core is ready."
    )

    st.divider()

    # =========================================================
    # QUICK ACTIONS
    # =========================================================

    st.subheader("Start exploring")

    st.caption(
        "Choose how you want OmniBrain to help."
    )

    col1, col2, col3, col4 = st.columns(
        4,
        gap="medium",
    )

    with col1:
        _feature_card(
            icon="🔎",
            title="Research",
            description=(
                "Search your knowledge base and "
                "synthesize relevant information."
            ),
            button_label="Start research",
            prompt=(
                "Research this topic and explain "
                "the most important concepts."
            ),
            key="dashboard_research",
        )

    with col2:
        _feature_card(
            icon="📊",
            title="Analyze",
            description=(
                "Analyze documents and extract "
                "important insights and relationships."
            ),
            button_label="Start analysis",
            prompt=(
                "Analyze the selected document and "
                "identify the most important insights."
            ),
            key="dashboard_analyze",
        )

    with col3:
        _feature_card(
            icon="✨",
            title="Create",
            description=(
                "Generate structured answers, "
                "summaries and useful content."
            ),
            button_label="Start creating",
            prompt=(
                "Help me create a clear and "
                "well-structured response."
            ),
            key="dashboard_create",
        )

    with col4:
        _feature_card(
            icon="</>",
            title="Code",
            description=(
                "Understand, debug and improve "
                "your code with OmniBrain."
            ),
            button_label="Start coding",
            prompt=(
                "Help me understand, debug and "
                "improve this code."
            ),
            key="dashboard_code",
        )

    # =========================================================
    # KNOWLEDGE WORKSPACE
    # =========================================================

    st.divider()

    st.subheader("Your knowledge workspace")

    st.caption(
        "Everything you need to work with your private knowledge."
    )

    workspace_left, workspace_right = st.columns(
        [1.6, 1],
        gap="large",
    )

    # ---------------------------------------------------------
    # DOCUMENTS
    # ---------------------------------------------------------

    with workspace_left:

        with st.container(border=True):

            st.markdown("### 📚 Your documents")

            st.caption(
                f"{document_count} document(s) currently available."
            )

            doc_col1, doc_col2, doc_col3 = st.columns(3)

            with doc_col1:
                st.metric(
                    "Documents",
                    document_count,
                )

            with doc_col2:
                st.metric(
                    "Search",
                    "Ready",
                )

            with doc_col3:
                st.metric(
                    "Knowledge",
                    "Active",
                )

            st.divider()

            st.write(
                "📄 **PDFs & documents**"
            )

            st.caption(
                "Work with books, reports, papers and other documents."
            )

            st.write(
                "📊 **Tables & structured data**"
            )

            st.caption(
                "Query structured information and analytical data."
            )

            st.write(
                "🖼️ **Images & visual knowledge**"
            )

            st.caption(
                "Use visual information as part of your knowledge base."
            )

            if st.button(
                "Open knowledge workspace →",
                key="dashboard_workspace",
                type="primary",
                use_container_width=True,
            ):
                st.session_state.active_page = "work"
                st.rerun()

    # ---------------------------------------------------------
    # AGENTIC INTELLIGENCE
    # ---------------------------------------------------------

    with workspace_right:

        with st.container(border=True):

            st.markdown(
                "### 🧠 Agentic Intelligence"
            )

            st.caption(
                "OmniBrain automatically routes your "
                "question to the appropriate specialized agent."
            )

            st.divider()

            st.write(
                "🟢 **General reasoning**"
            )

            st.write(
                "🟢 **Semantic search**"
            )

            st.write(
                "🟢 **Vision analysis**"
            )

            st.write(
                "🟢 **SQL reasoning**"
            )

            st.divider()

            st.success(
                "SYSTEM READY"
            )

    # =========================================================
    # FINAL CTA
    # =========================================================

    st.divider()

    cta_left, cta_right = st.columns(
        [3, 1],
        vertical_alignment="center",
    )

    with cta_left:

        st.markdown(
            "### Ready to explore?"
        )

        st.caption(
            "Upload a document or start a conversation "
            "with OmniBrain."
        )

    with cta_right:

        if st.button(
            "Start a conversation →",
            key="dashboard_start_chat",
            type="primary",
            use_container_width=True,
        ):
            _go_to_chat()