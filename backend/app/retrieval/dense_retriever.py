from __future__ import annotations

from typing import Any

from app.services.qdrant_service import QdrantService


class DenseRetriever:
    """
    Dense semantic retriever for document chunks.

    This class owns retrieval behavior while QdrantService
    remains responsible for Qdrant infrastructure.
    """

    def __init__(self, qdrant_service: QdrantService) -> None:
        self.qdrant_service = qdrant_service

    def search(
        self,
        question: str,
        *,
        user_id: str,
        document_id: str | None = None,
        limit: int | None = None,
        score_threshold: float | None = None,
    ) -> list[dict[str, Any]]:
        """
        Perform dense semantic retrieval through Qdrant.

        The initial implementation intentionally preserves
        the existing Qdrant retrieval behavior.
        """
        return self.qdrant_service.search(
            question,
            user_id=user_id,
            document_id=document_id,
            limit=limit,
            score_threshold=score_threshold,
        )