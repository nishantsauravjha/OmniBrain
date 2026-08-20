from __future__ import annotations

from typing import Any

from app.retrieval.dense_retriever import DenseRetriever
from app.retrieval.keyword_retriever import KeywordRetriever


class HybridRetriever:
    """
    Hybrid retriever combining PostgreSQL keyword retrieval
    and Qdrant dense retrieval using Reciprocal Rank Fusion.

    Multi-document support is implemented here without changing
    the existing KeywordRetriever/DenseRetriever interfaces:
    each selected document is retrieved independently, then all
    candidates are fused into one ranked candidate set.
    """

    def __init__(
        self,
        keyword_retriever: KeywordRetriever,
        dense_retriever: DenseRetriever,
        *,
        keyword_weight: float = 1.0,
        dense_weight: float = 1.0,
        rrf_k: int = 60,
    ) -> None:
        self.keyword_retriever = keyword_retriever
        self.dense_retriever = dense_retriever
        self.keyword_weight = keyword_weight
        self.dense_weight = dense_weight
        self.rrf_k = rrf_k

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

    def search(
        self,
        question: str,
        *,
        user_id: str,
        document_id: str | None = None,
        document_ids: list[str] | None = None,
        limit: int = 5,
        keyword_limit: int = 10,
        dense_limit: int = 10,
        keyword_score_threshold: float = 0.05,
        dense_score_threshold: float = 0.50,
    ) -> list[dict[str, Any]]:

        selected_ids = self._normalize_document_ids(
            document_id,
            document_ids,
        )

        # Preserve existing general/unfiltered behavior when no
        # document was selected. For document chat, search each
        # selected document and fuse the results together.
        retrieval_ids = selected_ids or [None]

        fused: dict[str, dict[str, Any]] = {}

        def add_results(
            results: list[dict[str, Any]],
            weight: float,
            source: str,
        ) -> None:
            for rank, result in enumerate(results, start=1):
                chunk_id = result.get("chunk_id")

                if not chunk_id:
                    continue

                if chunk_id not in fused:
                    fused[chunk_id] = {
                        **result,
                        "keyword_score": None,
                        "dense_score": None,
                        "hybrid_score": 0.0,
                        "retrieval_sources": [],
                    }

                if source == "keyword":
                    fused[chunk_id]["keyword_score"] = result.get(
                        "score"
                    )
                elif source == "dense":
                    fused[chunk_id]["dense_score"] = result.get(
                        "score"
                    )

                fused[chunk_id]["hybrid_score"] += (
                    weight / (self.rrf_k + rank)
                )

                if source not in fused[chunk_id]["retrieval_sources"]:
                    fused[chunk_id]["retrieval_sources"].append(source)

        for selected_document_id in retrieval_ids:
            keyword_results = self.keyword_retriever.search(
                question,
                user_id=user_id,
                document_id=selected_document_id,
                limit=keyword_limit,
                score_threshold=keyword_score_threshold,
            )

            dense_results = self.dense_retriever.search(
                question,
                user_id=user_id,
                document_id=selected_document_id,
                limit=dense_limit,
                score_threshold=dense_score_threshold,
            )

            add_results(
                keyword_results,
                self.keyword_weight,
                "keyword",
            )

            add_results(
                dense_results,
                self.dense_weight,
                "dense",
            )

        return sorted(
            fused.values(),
            key=lambda item: item["hybrid_score"],
            reverse=True,
        )[:limit]
