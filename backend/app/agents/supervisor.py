from __future__ import annotations

from typing import Literal

from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

from app.agents.routing import deterministic_route
from app.agents.state import AgentRoute, AgentState
from app.core.app_config import settings


class SupervisorDecision(BaseModel):
    route: Literal[
        "search_agent",
        "vision_agent",
        "sql_agent",
        "general_agent",
    ] = Field(
        description=(
            "The specialized OmniBrain agent "
            "that should process the request."
        )
    )

    reason: str = Field(
        description=(
            "A brief explanation of the "
            "routing decision."
        )
    )


class SupervisorNode:
    def __init__(self) -> None:
        if not settings.groq_api_key:
            raise RuntimeError(
                "GROQ_API_KEY is required "
                "for the supervisor."
            )

        model_name = (
            settings.groq_supervisior_model
            or settings.groq_model
        )

        model = ChatGroq(
            model=model_name,
            api_key=settings.groq_api_key,
            temperature=0,
            max_retries=0,
        )

        self.router = (
            model.with_structured_output(
                SupervisorDecision
            )
        )

    def __call__(
        self,
        state: AgentState,
    ) -> dict:
        question = (
            state
            .get("question", "")
            .strip()
        )

        document_id = state.get(
            "document_id"
        )

        if not question:
            return {
                "route": "end",
                "route_reason": (
                    "No question was provided."
                ),
                "answer": (
                    "Please enter a question."
                ),
                "sources": [],
                "error": None,
            }

        route = deterministic_route(
            question,
            document_id,
        )

        if route == "end":
            return {
                "route": "end",
                "route_reason": (
                    "The question is empty."
                ),
                "answer": (
                    "Please enter a question."
                ),
                "sources": [],
                "error": None,
            }

        if route:
            reasons = {
                "search_agent": (
                    "The request requires textual "
                    "information from a document."
                ),
                "vision_agent": (
                    "The request requires interpreting "
                    "a table, chart, graph, figure, "
                    "diagram, or image."
                ),
                "sql_agent": (
                    "The request requires structured "
                    "or historical data analysis."
                ),
                "general_agent": (
                     "The question is best answered using general reasoning while treating the selected document as preferred context rather than the only source."
                ),
            }

            return {
                "route": route,
                "route_reason": reasons[route],
            }

        normalized = question.lower()

        document_terms = (
            "document",
            "pdf",
            "report",
            "page",
            "chapter",
            "table",
            "chart",
            "graph",
            "figure",
            "image",
            "diagram",
        )

        if (
            not document_id
            and any(
                term in normalized
                for term in document_terms
            )
        ):
            return {
                "route": "end",
                "route_reason": (
                    "The request refers to a document "
                    "but no document is selected."
                ),
                "answer": (
                    "Please upload or select a document "
                    "before asking this question."
                ),
                "sources": [],
                "error": None,
            }

        prompt = f"""
You are the routing supervisor for OmniBrain.

You do NOT answer the user's question.

You only select ONE of these agents:

1. GENERAL_AGENT

Use general_agent when the user asks a normal knowledge,
conceptual, explanatory, educational, or reasoning question.

IMPORTANT:
A selected document is NOT automatically the only source of truth.

When a document is selected, general_agent should treat it
as PREFERRED CONTEXT when relevant, while still being allowed
to use its broader knowledge and other relevant knowledge
sources.

Examples:
- What is machine learning?
- What is data science?
- Explain overfitting.
- Why is gradient descent useful?
- What is the difference between AI and ML?
- Explain this concept in simple terms.
- Why does this happen?
- How does this technology work?

Use general_agent when the question can reasonably be answered
using general knowledge and does not explicitly require
information ONLY from the selected document.

2. SEARCH_AGENT

Use search_agent when the user explicitly wants information
from the selected document or asks what the document/book/PDF
says.

Examples:
- According to this book, what is data science?
- What does this document say about CRISP-DM?
- Summarize this chapter.
- What does the PDF say about data-driven decision making?
- Find where the book discusses predictive analytics.
- According to page 50, what does the author say?

SEARCH_AGENT performs document retrieval.

3. VISION_AGENT

Use vision_agent when understanding visual document content
is required.

Examples:
- Explain this table.
- Explain the chart on page 10.
- Describe the graph.
- Interpret figure 4.
- Explain this diagram.
- What is shown in the image?
- Identify a trend in the chart.

Visual content includes:
- tables
- charts
- graphs
- images
- diagrams
- figures
- plots

4. SQL_AGENT

Use sql_agent when the user needs structured or historical
data analysis.

Examples:
- What is the average revenue?
- Total sales by year.
- Average sales by month.
- Top 10 customers.
- Count records.
- Compare yearly values.
- Historical stock prices.
- Aggregate structured datasets.

IMPORTANT ROUTING PRINCIPLES:

1. Explicit document-reference questions -> search_agent.
2. Visual interpretation -> vision_agent.
3. Structured/historical/aggregate data -> sql_agent.
4. Normal conceptual/general knowledge questions -> general_agent.
5. Having a selected document does NOT automatically mean
   search_agent must be used.
6. If the user provides a document as reference but asks a
   broader conceptual question, prefer general_agent.
7. general_agent may use the selected document as preferred
   context when relevant, but should not be restricted to it.
8. Do not answer the question.
9. Select exactly one route.

Selected document:
{document_id or "NONE"}

Question:
{question}
""".strip()

        decision = self.router.invoke(
            prompt
        )

        return {
            "route": decision.route,
            "route_reason": decision.reason,
        }


def supervisor_router(
    state: AgentState,
) -> AgentRoute:
    return state.get(
        "route",
        "end",
    )