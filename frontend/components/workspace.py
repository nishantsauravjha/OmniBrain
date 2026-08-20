from __future__ import annotations

import os
from typing import Any

import streamlit as st

from api_client import OmniBrainAPIClient


def _get_api_client() -> OmniBrainAPIClient:
    """Create the backend client using the current authenticated session."""
    return OmniBrainAPIClient(
        base_url=os.getenv(
            "OMNIBRAIN_API_URL",
            "http://127.0.0.1:8000",
        ),
        access_token=st.session_state.get("access_token"),
        timeout=1200,
    )


def _set_upload_result(result: dict[str, Any], filename: str) -> None:
    """Keep the uploaded document available to chat and the rest of the UI."""
    document_id = result.get("document_id")

    st.session_state.upload_result = result
    st.session_state.document_id = document_id
    st.session_state.selected_document_id = document_id
    st.session_state.document_name = result.get(
        "filename",
        result.get("original_filename", filename),
    )

    # A new document should start a fresh conversation.
    st.session_state.messages = []


def _metric_value(result: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if result.get(key) is not None:
            return result[key]
    return 0


def render_workspace() -> None:
    """
    Render OmniBrain's native Streamlit knowledge workspace.

    The upload flow is intentionally connected to the real FastAPI backend:
        Streamlit -> POST /upload -> parsing/chunking/embedding/indexing
        -> PostgreSQL/MinIO/Qdrant -> document becomes available to chat.
    """

    st.header("📚 Your Knowledge Workspace")
    st.caption(
        "Upload a document and let OmniBrain parse, chunk, embed and index it "
        "for grounded retrieval."
    )

    st.divider()

    left, right = st.columns([1.35, 0.85], gap="large")

    # ============================================================
    # KNOWLEDGE / UPLOAD
    # ============================================================

    with left:
        st.subheader("📚 Documents")
        st.caption("Build and interact with your private knowledge base.")

        with st.container(border=True):
            st.markdown("### 📄 Document Knowledge")
            st.write(
                "Upload a PDF. OmniBrain sends it to the FastAPI ingestion "
                "pipeline for parsing, chunking, embedding and Qdrant indexing."
            )

            feature_cols = st.columns(3)

            with feature_cols[0]:
                st.markdown("🔎 **Semantic Search**")
                st.caption("Retrieve relevant chunks by meaning.")

            with feature_cols[1]:
                st.markdown("🧩 **RAG Context**")
                st.caption("Use indexed content as grounded context.")

            with feature_cols[2]:
                st.markdown("📌 **Citations**")
                st.caption("Keep document and page metadata with retrieval.")

        st.subheader("⬆️ Add Knowledge")

        # The current backend contract accepts PDF uploads.
        uploaded = st.file_uploader(
            "Upload PDF",
            type=["pdf"],
            accept_multiple_files=False,
            key="workspace_file_uploader",
            help="PDF is the currently supported document type for /upload.",
        )

        if uploaded is not None:
            size_mb = len(uploaded.getvalue()) / (1024 * 1024)

            st.info(
                f"**{uploaded.name}**  ·  {size_mb:.2f} MB"
            )

            if st.button(
                "🚀 Upload & Index Document",
                type="primary",
                use_container_width=True,
            ):
                client = _get_api_client()

                try:
                    with st.status(
                        "Processing document...",
                        expanded=True,
                    ) as status:
                        st.write("Uploading document to OmniBrain...")
                        st.write("Parsing document and extracting content...")
                        st.write("Chunking extracted text...")
                        st.write("Generating embeddings and updating Qdrant...")

                        result = client.upload_document(
                            file_name=uploaded.name,
                            file_bytes=uploaded.getvalue(),
                            content_type=(
                                uploaded.type
                                or "application/pdf"
                            ),
                        )

                        _set_upload_result(
                            result,
                            uploaded.name,
                        )

                        status.update(
                            label="Document indexed successfully",
                            state="complete",
                            expanded=False,
                        )

                    st.success(
                        f"✅ {st.session_state.document_name} is now available "
                        "to OmniBrain retrieval."
                    )

                    st.rerun()

                except Exception as exc:
                    st.error(
                        "Document ingestion failed."
                    )
                    st.caption(str(exc))

        # ========================================================
        # ACTIVE DOCUMENT / INGESTION RESULT
        # ========================================================

        result = st.session_state.get("upload_result")

        if result:
            st.divider()
            st.subheader("📊 Ingestion Result")

            document_name = st.session_state.get(
                "document_name",
                "Unknown document",
            )
            document_id = st.session_state.get(
                "selected_document_id",
            )

            st.markdown(
                f"**📄 {document_name}**"
            )

            if document_id:
                st.caption(
                    f"Document ID: `{document_id}`"
                )

            metrics = st.columns(4)

            metrics[0].metric(
                "Pages",
                _metric_value(
                    result,
                    "page_count",
                    "pages",
                ),
            )

            metrics[1].metric(
                "Chunks",
                _metric_value(
                    result,
                    "chunk_count",
                    "chunks",
                ),
            )

            metrics[2].metric(
                "Images",
                _metric_value(
                    result,
                    "image_count",
                    "images",
                ),
            )

            metrics[3].metric(
                "Indexed",
                _metric_value(
                    result,
                    "indexed_points",
                    "indexed_count",
                    "vector_count",
                ),
            )

            processing_status = (
                result.get("processing_status")
                or result.get("status")
            )

            if processing_status:
                if str(processing_status).upper() == "INDEXED":
                    st.success(
                        "🟢 Processing status: INDEXED"
                    )
                elif str(processing_status).upper() == "FAILED":
                    st.error(
                        "🔴 Processing status: FAILED"
                    )
                else:
                    st.info(
                        f"🟡 Processing status: {processing_status}"
                    )

            st.caption(
                "This document is linked to the current chat through "
                "`selected_document_id`."
            )

            if st.button(
                "Clear active document",
                use_container_width=True,
            ):
                st.session_state.document_id = None
                st.session_state.selected_document_id = None
                st.session_state.document_name = None
                st.session_state.upload_result = None
                st.session_state.workspace_uploaded_files = []
                st.session_state.messages = []
                st.rerun()

    # ============================================================
    # AGENTIC INTELLIGENCE
    # ============================================================

    with right:
        st.subheader("🧠 OmniBrain Agents")
        st.caption(
            "The backend routes questions to the appropriate capability."
        )

        agents = [
            (
                "🟢",
                "General",
                "General reasoning and question answering.",
            ),
            (
                "🟢",
                "Search",
                "Semantic retrieval from indexed knowledge.",
            ),
            (
                "🟢",
                "Vision",
                "Analysis of images and visual information.",
            ),
            (
                "🟢",
                "SQL",
                "Reasoning over structured data.",
            ),
        ]

        for status, name, description in agents:
            with st.container(border=True):
                st.markdown(f"### {status} {name}")
                st.caption(description)

        st.divider()

        # --------------------------------------------------------
        # BACKEND / QDRANT STATUS
        # --------------------------------------------------------

        if st.button(
            "🔄 Check system status",
            use_container_width=True,
        ):
            try:
                health = _get_api_client().health()

                st.success("🟢 OmniBrain backend is healthy.")

                qdrant = health.get("qdrant", {})

                if isinstance(qdrant, dict):
                    st.metric(
                        "Qdrant",
                        qdrant.get("status", "unknown"),
                    )
                    st.caption(
                        f"Collection: "
                        f"{qdrant.get('collection_name', 'unknown')}"
                    )

            except Exception as exc:
                st.error("Backend is unavailable.")
                st.caption(str(exc))

        else:
            st.success("🟢 OmniBrain intelligence core ready.")

        # --------------------------------------------------------
        # ACTIVE DOCUMENT CONNECTION
        # --------------------------------------------------------

        if st.session_state.get("selected_document_id"):
            st.info(
                "📌 Active document is connected to chat."
            )
        else:
            st.caption(
                "Upload and index a document to enable document-grounded chat."
            )