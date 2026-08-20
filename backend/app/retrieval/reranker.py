from __future__ import annotations

from typing import Any

from fastembed.rerank.cross_encoder import TextCrossEncoder


class Reranker:
    """
    Cross-encoder reranker for hybrid retrieval results.
    """

    MODEL_NAME = "jinaai/jina-reranker-v1-tiny-en"

    def __init__(
        self,
        *,
        top_k: int = 5,
    ) -> None:
        self.top_k = top_k
        self.model = TextCrossEncoder(
            model_name=self.MODEL_NAME,
        )

    def rerank(
        self,
        question: str,
        candidates: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Rerank candidate chunks against the user question.
        """

        if not candidates:
            return []

        documents = [
            candidate.get("text", "")
            for candidate in candidates
        ]

        scores = list(
            self.model.rerank(
                question,
                documents,
            )
        )

        reranked: list[dict[str, Any]] = []

        for candidate, score in zip(
            candidates,
            scores,
        ):
            result = dict(candidate)

            result["rerank_score"] = float(score)

            reranked.append(result)

        reranked.sort(
            key=lambda item: item["rerank_score"],
            reverse=True,
        )

        return reranked[: self.top_k]