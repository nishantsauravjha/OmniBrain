from __future__ import annotations

from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from app.core.app_config import settings
from app.services.rag_service import RagService


class GeneralAgentNode:
    """
    General-purpose reasoning agent.

    Unlike SearchAgent, this agent is NOT restricted to the
    selected document.

    The selected document is treated as preferred context when
    relevant, while the LLM can also use its broader knowledge.
    """

    def __init__(
        self,
        rag_service: RagService,
    ) -> None:
        self.rag_service = rag_service

        self.model = ChatGroq(
            model=settings.groq_model,
            api_key=settings.groq_api_key,
            temperature=0,
            max_retries=0,
        )

    def __call__(
        self,
        state: dict[str, Any],
    ) -> dict[str, Any]:

        question = (
            state.get("question", "")
            .strip()
        )

        user_id = state.get(
            "user_id",
            "",
        )

        document_id = state.get(
            "document_id",
        )

        if not question:
            return {
                "route": "general_agent",
                "answer": "Please enter a question.",
                "sources": [],
                "error": None,
            }

        document_results: list[
            dict[str, Any]
        ] = []

        # -------------------------------------------------
        # Retrieve selected document context when available.
        #
        # This is OPTIONAL context for general_agent.
        # Failure to retrieve document context should NOT
        # prevent the general agent from answering.
        # -------------------------------------------------

        if document_id:
            try:
                document_results = (
                    self.rag_service.retrieve(
                        question,
                        user_id=user_id,
                        document_id=document_id,
                    )
                )

            except Exception as exc:
                print(
                    "GENERAL AGENT DOCUMENT RETRIEVAL ERROR:",
                    repr(exc),
                )

                document_results = []

        # -------------------------------------------------
        # Build preferred document context.
        # -------------------------------------------------

        document_context = ""

        if document_results:
            document_context = (
                self.rag_service.build_context(
                    document_results
                )
            )

        # -------------------------------------------------
        # General reasoning prompt.
        #
        # IMPORTANT:
        # The document is reference material, NOT the only
        # allowed source of knowledge.
        # -------------------------------------------------

        if document_context:
            context_instruction = f"""
The user has selected a document.

Treat the selected document as PREFERRED REFERENCE
MATERIAL when it is relevant to the question.

However, you are NOT restricted to this document.

You may use your general knowledge to:
- explain concepts,
- provide missing background,
- connect related concepts,
- clarify terminology,
- provide useful context,
- reason about the question.

Do NOT claim that something comes from the document
unless it is actually supported by the supplied document
context.

When information from the document is used, cite it using
[Source 1], [Source 2], etc.

Selected document context:

{document_context}
""".strip()

        else:
            context_instruction = """
No relevant selected-document context was retrieved.

Answer the question using your general knowledge.

Do not invent document citations.
""".strip()

        prompt = f"""
You are OmniBrain's General Knowledge and Reasoning Agent.

Your job is to answer the user's question like a highly
knowledgeable human expert who has access to multiple
sources of knowledge.

The selected document is a useful reference, but it is NOT
automatically the only source of truth.

{context_instruction}

IMPORTANT RULES:

1. Answer the user's actual question directly.

2. Prefer the selected document when it contains relevant
information.

3. You may supplement the document with your general
knowledge when that improves the answer.

4. Clearly distinguish document-supported information from
general knowledge when necessary.

5. Never fabricate citations.

6. If a factual statement comes from the selected document,
cite it using [Source N].

7. If a statement is general knowledge and does not come
from the supplied document, do not attach a fake
[Source N] citation.

8. Do not say that you are restricted to the document.

9. Be concise but sufficiently explanatory.

10. If the question asks specifically "according to the
document/book/PDF", that should normally have been routed
to SearchAgent. If it reaches you anyway, prioritize the
supplied document context.

Question:

{question}
""".strip()


        response = self.model.invoke(
            [
                SystemMessage(
                    content=prompt
                ),
                HumanMessage(
                    content=question
                ),
            ]
        )

        answer = (
            response.content
            if isinstance(
                response.content,
                str,
            )
            else str(response.content)
        )

        print(
            "GENERAL AGENT ANSWER:",
            repr(answer),
        )

        sources = [
            {
                "point_id": item.get(
                    "point_id"
                ),
                "chunk_id": item.get(
                    "chunk_id"
                ),
                "document_id": item.get(
                    "document_id"
                ),
                "filename": item.get(
                    "filename"
                ),
                "page_start": item.get(
                    "page_start"
                ),
                "page_end": item.get(
                    "page_end"
                ),
                "score": item.get(
                    "rerank_score"
                ),
                "hybrid_score": item.get(
                    "hybrid_score"
                ),
                "keyword_score": item.get(
                    "keyword_score"
                ),
                "dense_score": item.get(
                    "dense_score"
                ),
                "retrieval_sources": item.get(
                    "retrieval_sources"
                ),
            }
            for item in document_results
        ]

        return {
            "route": "general_agent",
            "route_reason": (
                "The question is best answered using "
                "general reasoning with the selected "
                "document treated as preferred context "
                "when relevant."
            ),
            "answer": answer,
            "sources": sources,
            "retrieval_attempts": (
                1 if document_results else 0
            ),
            "error": None,
        }
