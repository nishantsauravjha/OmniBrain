from __future__ import annotations

import re

from app.agents.state import AgentRoute


VISION_TERMS = {
    "table",
    "chart",
    "graph",
    "figure",
    "image",
    "picture",
    "diagram",
    "visual",
    "plot",
    "illustration",
    "screenshot",
    "bar chart",
    "line chart",
    "pie chart",
    "scatter plot",
    "flowchart",
}


SEARCH_TERMS = {
    "document",
    "report",
    "pdf",
    "book",
    "paper",
    "article",
    "chapter",
    "section",
    "paragraph",
    "text",
    "summary",
    "summarize",
    "policy",
    "contract",
    "mention",
    "mentioned",
    "according to",
    "find in",
}


SQL_TERMS = {
    "database",
    "sql",
    "historical",
    "history",
    "records",
    "rows",
    "average",
    "avg",
    "total",
    "sum",
    "count",
    "minimum value",
    "maximum value",
    "highest value",
    "lowest value",
    "monthly",
    "quarterly",
    "yearly",
    "annual",
    "year over year",
    "year-over-year",
    "yoy",
    "trend over time",
    "aggregate",
    "aggregation",
    "group by",
    "top 5",
    "top 10",
    "top five",
    "top ten",
    "opening price",
    "closing price",
    "close price",
    "historical price",
    "share price",
    "stock price",
    "trading volume",
}


# These indicate that the user is explicitly asking
# about database/SQL data rather than a selected document.
EXPLICIT_DATABASE_TERMS = {
    "database",
    "sql",
    "records",
    "rows",
    "group by",
    "historical data",
    "stock price",
    "trading volume",
}


def contains_any(
    question: str,
    terms: set[str],
) -> bool:
    normalized = question.lower()

    return any(
        re.search(
            rf"\b{re.escape(term.lower())}\b",
            normalized,
        )
        for term in terms
    )


def contains_page_reference(
    question: str,
) -> bool:
    return bool(
        re.search(
            r"\bpage\s+\d+\b",
            question,
            flags=re.IGNORECASE,
        )
    )


def contains_year(
    question: str,
) -> bool:
    return bool(
        re.search(
            r"\b(?:19|20)\d{2}\b",
            question,
        )
    )


def is_vision_question(
    question: str,
) -> bool:
    return contains_any(
        question,
        VISION_TERMS,
    )


def is_search_question(
    question: str,
) -> bool:
    return contains_any(
        question,
        SEARCH_TERMS,
    )


def is_explicit_database_question(
    question: str,
) -> bool:
    """
    Detect questions that clearly refer to database/SQL data.

    This is intentionally stricter than is_sql_question().
    Words such as 'average', 'total', 'minimum', etc.
    are NOT enough by themselves when a document is selected.
    """

    normalized = question.lower()

    if contains_any(
        question,
        EXPLICIT_DATABASE_TERMS,
    ):
        return True

    return False


def is_sql_question(
    question: str,
) -> bool:
    normalized = question.lower()

    if contains_any(
        question,
        SQL_TERMS,
    ):
        return True

    if contains_year(question):
        analytical_terms = (
            "average",
            "total",
            "sum",
            "count",
            "compare",
            "trend",
            "highest",
            "lowest",
            "increase",
            "decrease",
            "growth",
        )

        if any(
            term in normalized
            for term in analytical_terms
        ):
            return True

    # Preserve old market/ticker behavior.
    has_ticker = bool(
        re.search(
            r"\b[A-Z]{1,5}\b",
            question,
        )
    )

    has_market_metric = any(
        term in normalized
        for term in (
            "open",
            "close",
            "high",
            "low",
            "price",
            "volume",
        )
    )

    return (
        has_ticker
        and has_market_metric
    )


def deterministic_route(
    question: str,
    document_id: str | None,
) -> AgentRoute | None:
    question = question.strip()

    if not question:
        return "end"

    normalized = question.lower()

    # ---------- Vision ----------
    if (
        document_id
        and is_vision_question(question)
    ):
        return "vision_agent"

    if (
        document_id
        and contains_page_reference(question)
        and any(
            term in normalized
            for term in (
                "show",
                "describe",
                "explain",
                "visual",
                "what is shown",
            )
        )
    ):
        return "vision_agent"

    # ---------- SQL ----------
    if is_sql_question(question):
        return "sql_agent"

    # ---------- Strict document mode ----------
    strict_document_phrases = (
        "according to this",
        "according to the document",
        "according to the book",
        "according to the pdf",
        "from this document",
        "from this book",
        "from the uploaded document",
        "what does the document say",
        "what does the book say",
    )

    if (
        document_id
        and any(
            phrase in normalized
            for phrase in strict_document_phrases
        )
    ):
        return "search_agent"

    # ---------- Explicit document lookup ----------
    if (
        document_id
        and (
            is_search_question(question)
            or contains_page_reference(question)
        )
    ):
        return "search_agent"

    # ---------- Default behavior ----------
    # A selected document is preferred context, not an exclusive source.
    return "general_agent"