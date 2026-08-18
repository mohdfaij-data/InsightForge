"""Natural-language analytics pipeline for 'Chat with Data'.

Safety model: the user's question is NEVER turned into arbitrary
executable code. Instead we run a restricted intent-detection step
that maps the question onto a small, fixed set of safe pandas
operations (rank, trend, total, average, compare, filter-count).
Nothing outside this fixed operation set can be executed, so there is
no code-injection surface even if an LLM is used to help pick the
intent.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from core.schema_detector import get_columns_by_semantic


@dataclass
class QueryResult:
    intent: str
    answer: str
    evidence: list[str]
    chart_suggestion: dict[str, Any] | None = None
    table: pd.DataFrame | None = None
    error: str | None = None


def _find_column_mentions(question: str, columns: list[str]) -> list[str]:
    q_lower = question.lower()
    return [c for c in columns if c.lower() in q_lower]


def _contains_keyword(text: str, keywords: list[str]) -> bool:
    """Word-boundary keyword match so 'meaning' doesn't match 'mean', etc."""
    for kw in keywords:
        if " " in kw:
            if kw in text:
                return True
        elif re.search(rf"\b{re.escape(kw)}\b", text):
            return True
    return False


def _best_metric(schema: dict, mentioned: list[str]) -> str | None:
    numeric = [c for c, s in schema.items() if s["kind"] == "numeric"]
    for m in mentioned:
        if m in numeric:
            return m
    revenue = get_columns_by_semantic(schema, "revenue")
    profit = get_columns_by_semantic(schema, "profit")
    return (revenue or profit or numeric or [None])[0]


def _best_dimension(schema: dict, mentioned: list[str]) -> str | None:
    categorical = [c for c, s in schema.items() if s["kind"] == "categorical"]
    for m in mentioned:
        if m in categorical:
            return m
    return categorical[0] if categorical else None


def answer_question(question: str, df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> QueryResult:
    q = question.strip().lower()
    if not q:
        return QueryResult("unknown", "Please ask a question about your data.", [], error="empty_question")

    mentioned = _find_column_mentions(question, list(df.columns))
    date_cols = get_columns_by_semantic(schema, "date")
    numeric_cols = [c for c, s in schema.items() if s["kind"] == "numeric"]

    # --- Intent: ranking / "which X has the highest/most/best Y" ----------
    ranking_kw = ["highest", "most", "best", "top", "lowest", "least", "worst"]
    if _contains_keyword(q, ranking_kw):
        metric = _best_metric(schema, mentioned)
        dimension = _best_dimension(schema, mentioned)
        if not metric or not dimension:
            return QueryResult(
                "ranking",
                "I can't determine this from the available dataset.",
                [],
                error="missing_columns",
            )
        ascending = _contains_keyword(q, ["lowest", "least", "worst"])
        grouped = df.groupby(dimension)[metric].sum().sort_values(ascending=ascending)
        if grouped.empty:
            return QueryResult("ranking", "I can't determine this from the available dataset.", [], error="no_data")
        winner, value = grouped.index[0], grouped.iloc[0]
        total = grouped.sum()
        share = (value / total * 100) if total else 0
        answer = f"**{winner}** {'has the lowest' if ascending else 'generated the highest'} {metric} at {value:,.2f}, representing {share:.1f}% of the total."
        return QueryResult(
            "ranking",
            answer,
            [f"{dimension}={winner}: {value:,.2f}", f"Total {metric}: {total:,.2f}", f"Share: {share:.1f}%"],
            chart_suggestion={"chart_type": "Bar", "x": dimension, "y": metric},
            table=grouped.reset_index().head(10),
        )

    # --- Intent: trend / growth over time -----------------------------------
    trend_kw = ["trend", "growth", "over time", "by month", "monthly", "grew", "decline", "why did"]
    if _contains_keyword(q, trend_kw) and date_cols:
        metric = _best_metric(schema, mentioned)
        date_col = date_cols[0]
        if not metric:
            return QueryResult("trend", "I can't determine this from the available dataset.", [], error="missing_columns")
        dts = pd.to_datetime(df[date_col], errors="coerce")
        tmp = df.assign(_d=dts).dropna(subset=["_d"])
        if len(tmp) < 2:
            return QueryResult("trend", "There isn't enough valid date data to compute a trend.", [], error="insufficient_data")
        monthly = tmp.set_index("_d")[metric].resample("ME").sum()
        if len(monthly) < 2:
            return QueryResult("trend", "I can't determine this from the available dataset.", [], error="insufficient_periods")
        first, last = monthly.iloc[0], monthly.iloc[-1]
        change = ((last - first) / abs(first) * 100) if first else 0
        direction = "increased" if change > 0 else "decreased"
        answer = f"{metric} {direction} {abs(change):.1f}% from {monthly.index[0].strftime('%b %Y')} ({first:,.0f}) to {monthly.index[-1].strftime('%b %Y')} ({last:,.0f})."
        return QueryResult(
            "trend",
            answer,
            [f"First period: {first:,.2f}", f"Last period: {last:,.2f}", f"Change: {change:+.1f}%", f"Periods: {len(monthly)}"],
            chart_suggestion={"chart_type": "Line", "x": date_col, "y": metric},
            table=monthly.reset_index().rename(columns={"_d": date_col}),
        )

    # --- Intent: total / sum -------------------------------------------------
    total_kw = ["total", "sum", "how much", "how many"]
    if _contains_keyword(q, total_kw):
        metric = _best_metric(schema, mentioned)
        if not metric:
            return QueryResult("total", "I can't determine this from the available dataset.", [], error="missing_columns")
        total = df[metric].sum()
        return QueryResult(
            "total",
            f"The total {metric} is {total:,.2f} across {len(df):,} records.",
            [f"Sum of {metric}: {total:,.2f}", f"Row count: {len(df):,}"],
        )

    # --- Intent: average / mean ----------------------------------------------
    avg_kw = ["average", "mean", "typical"]
    if _contains_keyword(q, avg_kw):
        metric = _best_metric(schema, mentioned)
        if not metric:
            return QueryResult("average", "I can't determine this from the available dataset.", [], error="missing_columns")
        avg = df[metric].mean()
        return QueryResult(
            "average",
            f"The average {metric} is {avg:,.2f}.",
            [f"Mean of {metric}: {avg:,.2f}", f"Based on {df[metric].count():,} non-null values"],
        )

    # --- Intent: customer value (valuable customers) --------------------------
    if _contains_keyword(q, ["valuable", "best customer"]):
        customer_cols = get_columns_by_semantic(schema, "customer")
        metric = _best_metric(schema, mentioned)
        if not customer_cols or not metric:
            return QueryResult("customer_value", "I can't determine this from the available dataset — no customer or value column detected.", [], error="missing_columns")
        cust_col = customer_cols[0]
        grouped = df.groupby(cust_col)[metric].sum().sort_values(ascending=False).head(10)
        top = grouped.index[0]
        return QueryResult(
            "customer_value",
            f"**{top}** is the most valuable customer by {metric}, contributing {grouped.iloc[0]:,.2f}.",
            [f"{cust_col}={top}: {grouped.iloc[0]:,.2f}"],
            chart_suggestion={"chart_type": "Bar", "x": cust_col, "y": metric},
            table=grouped.reset_index(),
        )

    return QueryResult(
        "unknown",
        "I can't determine this from the available dataset for that specific question. Try asking about totals, averages, rankings ('which X has the highest Y'), or trends over time.",
        [],
        error="unrecognized_intent",
    )
