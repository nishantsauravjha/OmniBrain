from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.sql import func

from app.database.models.knowledge.chunk import Chunk
from app.database.models.knowledge.document import Document
from app.database.models.knowledge.page import Page
from app.database.repositories.base_repository import BaseRepository


class ChunkRepository(BaseRepository[Chunk]):
    def __init__(self, session: Session) -> None:
        super().__init__(
            session=session,
            model=Chunk,
        )

    def search_by_text(
        self,
        question: str,
        *,
        user_id: str,
        document_id: str | None = None,
        limit: int = 10,
        score_threshold: float = 0.1,
    ) -> list[dict[str, Any]]:
        similarity = func.word_similarity(
             question,
             Chunk.chunk_text,
            )

        statement = (
            select(
                Chunk,
                similarity.label("score"),
                Document.document_id,
                Document.original_filename,
                Page.page_number,
            )
            .join(
                Page,
                Chunk.page_id == Page.page_id,
            )
            .join(
                Document,
                Page.document_id == Document.document_id,
            )
            .where(
                Document.owner_user_id == user_id,
                Document.is_active.is_(True),
                Page.is_active.is_(True),
                Chunk.is_active.is_(True),
                Chunk.chunk_status == "CREATED",
                similarity >= score_threshold,
            )
        )

        if document_id:
            statement = statement.where(
                Document.document_id == document_id,
            )

        statement = (
            statement
            .order_by(similarity.desc())
            .limit(limit)
        )

        rows = self.session.execute(statement).all()

        return [
             {
                 "chunk_id": str(chunk.chunk_id),
                 "document_id": str(document_id),
                 "filename": filename,
                 "page_start": page_number,
                 "page_end": page_number,
                 "text": chunk.chunk_text,
                 "score": float(score),
             }
            for chunk, score, document_id, filename, page_number in rows
       ]
