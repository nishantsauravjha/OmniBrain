from __future__ import annotations

from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from app.core.app_config import settings
from app.retrieval.hybrid_retriever import HybridRetriever
from app.retrieval.reranker import Reranker
from app.services.guardrail_service import RetrievalGuardrail


class RagService:
    """
    RAG orchestration layer.

    HybridRetriever performs keyword + dense retrieval and Reranker
    performs cross-encoder reranking. Multiple selected document IDs
    are passed through the retrieval layer without replacing the
    existing retrieval architecture.
    """

    def __init__(
        self,
        *,
        hybrid_retriever: HybridRetriever,
        reranker: Reranker,
    ) -> None:
        self.hybrid_retriever = hybrid_retriever
        self.reranker = reranker

        self.model = ChatGroq(
            model=settings.groq_model,
            api_key=settings.groq_api_key,
            temperature=0,
            max_retries=0,
        )

    @staticmethod
    def _normalize_document_ids(
        document_id: str | None,
        document_ids: list[str] | None,
    ) -> list[str]:
        selected = [
            str(item).strip()
            for item in (document_ids or [])
            if str(item).strip()
        ]

        if document_id and document_id.strip():
            selected.append(document_id.strip())

        return list(dict.fromkeys(selected))

    @staticmethod
    def build_context(results: list[dict[str, Any]]) -> str:
        sections: list[str] = []

        for index, result in enumerate(results, start=1):
            filename = result.get("filename", "Unknown document")
            page_start = result.get("page_start")
            page_end = result.get("page_end")

            sections.append(
                f"[Source {index}: {filename}, "
                f"pages {page_start}-{page_end}]\n"
                f"{result.get('text', '')}"
            )

        return "\n\n".join(sections)

    def _retrieve(
        self,
        question: str,
        *,
        user_id: str,
        document_ids: list[str],
    ) -> list[dict[str, Any]]:
        candidates = self.hybrid_retriever.search(
            question,
            user_id=user_id,
            document_ids=document_ids or None,
            limit=10,
        )

        return self.reranker.rerank(
            question,
            candidates,
        )

    def answer(
        self,
        *,
        question: str,
        user_id: str,
        document_id: str | None = None,
        document_ids: list[str] | None = None,
    ) -> dict[str, Any]:
        selected_ids = self._normalize_document_ids(
            document_id,
            document_ids,
        )

        results = self._retrieve(
            question,
            user_id=user_id,
            document_ids=selected_ids,
        )
        retrieval_attempts = 1

        if not RetrievalGuardrail.is_relevant(results):
            rewritten_query = RetrievalGuardrail.rewrite_query(question)

            results = self._retrieve(
                rewritten_query,
                user_id=user_id,
                document_ids=selected_ids,
            )
            retrieval_attempts = 2

        if not RetrievalGuardrail.is_relevant(results):
            return {
                "answer": RetrievalGuardrail.refusal(),
                "sources": [],
                "retrieval_attempts": retrieval_attempts,
                "error": (
                    "Guardrail blocked an ungrounded "
                    "document response."
                ),
            }

        context = self.build_context(results)

        response = self.model.invoke(
            [
                SystemMessage(
                    content=(
                        "Answer only from the supplied document context. "
                        "The context may contain multiple selected documents. "
                        "Cite sources exactly as [Source 1], [Source 2], and so on. "
                        "When comparing documents, clearly distinguish which "
                        "document supports each claim."
                    )
                ),
                HumanMessage(
                    content=(
                        f"Document context:\n{context}\n\n"
                        f"Question:\n{question}"
                    )
                ),
            ]
        )

        answer = (
            response.content
            if isinstance(response.content, str)
            else str(response.content)
        )

        answer = RetrievalGuardrail.validate_answer(
            answer,
            len(results),
        )

        return {
            "answer": answer,
            "retrieval_attempts": retrieval_attempts,
            "error": None,
            "sources": [
                {
                    "point_id": item.get("point_id"),
                    "chunk_id": item.get("chunk_id"),
                    "document_id": item.get("document_id"),
                    "filename": item.get("filename"),
                    "page_start": item.get("page_start"),
                    "page_end": item.get("page_end"),
                    "score": item.get("score"),
                    "rerank_score": item.get("rerank_score"),
                }
                for item in results
            ],
        }
