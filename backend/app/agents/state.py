from __future__ import annotations

from typing import Any, Literal, TypedDict


AgentRoute = Literal[
    "search_agent",
    "vision_agent",
    "sql_agent",
    "end",
]


class AgentState(TypedDict, total=False):
    question: str
    user_id: str
    document_id: str | None
    document_ids: list[str]

    route: AgentRoute
    route_reason: str

    answer: str
    sources: list[dict[str, Any]]
    error: str | None

    retrieval_attempts: int

    visual_context: list[dict[str, Any]]
    visual_type: str | None
    page_number: int | None

    generated_sql: str | None
    sql_rows: list[dict[str, Any]]