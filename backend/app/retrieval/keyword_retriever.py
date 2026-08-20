from __future__ import annotations

from typing import Any

from app.database.repositories.knowledge.chunk_repository import ChunkRepository
from app.database.session import SessionLocal


class KeywordRetriever:
    """
    PostgreSQL lexical retriever using pg_trgm similarity.

    Database access is handled through ChunkRepository.
    """

    def __init__(
        self,
        limit: int = 10,
        score_threshold: float = 0.1,
    ) -> None:
        self.limit = limit
        self.score_threshold = score_threshold

    def search(
        self,
        question: str,
        *,
        user_id: str,
        document_id: str | None = None,
        limit: int | None = None,
        score_threshold: float | None = None,
    ) -> list[dict[str, Any]]:
        session = SessionLocal()

        try:
            repository = ChunkRepository(session)

            return repository.search_by_text(
                question,
                user_id=user_id,
                document_id=document_id,
                limit=limit or self.limit,
                score_threshold=(
                    self.score_threshold
                    if score_threshold is None
                    else score_threshold
                ),
            )
        finally:
            session.close()
