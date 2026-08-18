"""Chart Auto-Selection Engine.

Given a dataset's schema, decides which charts actually make sense —
trend, category breakdown, distribution, relationship, top-N ranking,
correlation — and scores each candidate on relevance so the dashboard
always shows the *best* available analysis for THIS dataset, never a
hardcoded or empty one.

Every recommendation includes a `reason` (why this chart, in plain
business language) and a `fallback_message` to show if the underlying
computation isn't possible after all (e.g. too few valid rows).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from core.schema_detector import get_columns_by_semantic


@dataclass
class ChartRecommendation:
    slot: str  # "trend" | "breakdown" | "distribution" | "relationship" | "topn" | "correlation"
    chart_type: str
    title: str
    subtitle: str
    x: str | None
    y: str | None
    color: str | None = None
    score: float = 0.0
    reason: str = ""
    top_n: int | None = None


def _priority_numeric(schema: dict[str, dict[str, Any]]) -> list[str]:
    """Numeric columns ranked by business importance: revenue > profit > cost > quantity > other."""
    priority_semantics = ["revenue", "profit", "cost", "quantity", "salary", "age"]
    numeric = [c for c, s in schema.items() if s["kind"] == "numeric"]
    ranked = []
    for sem in priority_semantics:
        for c in numeric:
            if schema[c].get("semantic") == sem and c not in ranked:
                ranked.append(c)
    for c in numeric:
        if c not in ranked:
            ranked.append(c)
    return ranked


def _usable_categorical(df: pd.DataFrame, schema: dict[str, dict[str, Any]], max_card: int = 50) -> list[str]:
    cats = [c for c, s in schema.items() if s["kind"] == "categorical"]
    return [c for c in cats if 1 < df[c].nunique(dropna=True) <= max_card]


_DIMENSION_PRIORITY = ["region", "department", "category", "product"]


def _best_categorical(df: pd.DataFrame, schema: dict[str, dict[str, Any]], candidates: list[str]) -> str | None:
    """Prefer columns with a recognized business-dimension semantic
    (region/department/category/product) over an arbitrary low-cardinality
    column — a 2-value 'Attrition' flag is technically lower cardinality
    than 'Department', but 'Department' is the more useful breakdown.
    """
    if not candidates:
        return None
    for sem in _DIMENSION_PRIORITY:
        for c in candidates:
            if schema.get(c, {}).get("semantic") == sem:
                return c
    return min(candidates, key=lambda c: df[c].nunique())


def recommend_trend(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> ChartRecommendation | None:
    date_cols = get_columns_by_semantic(schema, "date")
    numeric = _priority_numeric(schema)
    if not date_cols or not numeric:
        return None
    date_col, metric = date_cols[0], numeric[0]
    valid = pd.to_datetime(df[date_col], errors="coerce").notna().sum()
    if valid < 3:
        return None
    return ChartRecommendation(
        slot="trend", chart_type="Line", title=f"{metric} Trend",
        subtitle="How is performance changing over time?",
        x=date_col, y=metric, score=95,
        reason=f"'{date_col}' and '{metric}' were detected as the primary time and value dimensions.",
    )


def recommend_breakdown(df: pd.DataFrame, schema: dict[str, dict[str, Any]], exclude: list[str] | None = None) -> ChartRecommendation | None:
    exclude = exclude or []
    numeric = [c for c in _priority_numeric(schema) if c not in exclude]
    cats = [c for c in _usable_categorical(df, schema) if c not in exclude]
    if not numeric or not cats:
        return None
    metric = numeric[0]
    # prefer a region/department/category-like column, then lowest cardinality
    cat = _best_categorical(df, schema, cats)
    return ChartRecommendation(
        slot="breakdown", chart_type="Bar", title=f"{metric} by {cat}",
        subtitle="Where is performance concentrated?",
        x=cat, y=metric, score=88, top_n=10,
        reason=f"'{cat}' is the most business-relevant categorical dimension paired with '{metric}'.",
    )


def recommend_distribution(df: pd.DataFrame, schema: dict[str, dict[str, Any]], exclude: list[str] | None = None) -> ChartRecommendation | None:
    exclude = exclude or []
    numeric = [c for c in _priority_numeric(schema) if c not in exclude]
    cats = [c for c in _usable_categorical(df, schema) if c not in exclude]
    if not numeric or not cats:
        return None
    metric = numeric[0]
    cat = cats[0] if len(cats) == 1 else _best_categorical(df, schema, cats)
    n_unique = df[cat].nunique()
    chart_type = "Donut" if n_unique <= 7 else "Treemap"
    return ChartRecommendation(
        slot="distribution", chart_type=chart_type, title=f"{metric} Distribution by {cat}",
        subtitle="What drives the business, proportionally?",
        x=cat, y=metric, score=78,
        reason=f"'{cat}' has {n_unique} categories — {'a donut works cleanly' if n_unique <= 7 else 'a treemap avoids overcrowding a pie'}.",
    )


def recommend_relationship(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> ChartRecommendation | None:
    numeric = _priority_numeric(schema)
    if len(numeric) >= 2:
        x, y = numeric[0], numeric[1]
        return ChartRecommendation(
            slot="relationship", chart_type="Scatter", title=f"{x} vs {y}",
            subtitle="What factors move together?",
            x=x, y=y, score=70,
            reason=f"'{x}' and '{y}' are the two most business-relevant numeric fields.",
        )
    # fallback: numeric distribution by category as a box plot
    cats = _usable_categorical(df, schema)
    if numeric and cats:
        cat = _best_categorical(df, schema, cats)
        return ChartRecommendation(
            slot="relationship", chart_type="Box", title=f"{numeric[0]} Spread by {cat}",
            subtitle="How much does this metric vary within each group?",
            x=cat, y=numeric[0], score=55,
            reason="No second numeric field was available, so a box plot shows variation instead of a scatter.",
        )
    return None


def recommend_topn(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> ChartRecommendation | None:
    numeric = _priority_numeric(schema)
    id_semantics = ["product", "customer"]
    id_cols = [c for c, s in schema.items() if s.get("semantic") in id_semantics]
    if not id_cols:
        # fall back to any identifier/high-cardinality categorical
        id_cols = [c for c, s in schema.items() if s["kind"] == "identifier"]
    if not numeric or not id_cols:
        return None
    dim, metric = id_cols[0], numeric[0]
    return ChartRecommendation(
        slot="topn", chart_type="Bar", title=f"Top 10 {dim} by {metric}",
        subtitle="What should we prioritize?",
        x=dim, y=metric, score=65, top_n=10,
        reason=f"'{dim}' identifies individual entities that can be ranked by '{metric}'.",
    )


def recommend_correlation(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> ChartRecommendation | None:
    numeric = [c for c, s in schema.items() if s["kind"] == "numeric"]
    if len(numeric) < 3:
        return None
    return ChartRecommendation(
        slot="correlation", chart_type="Correlation Matrix", title="Correlation Matrix",
        subtitle="What factors move together across the whole dataset?",
        x=None, y=None, score=60,
        reason=f"{len(numeric)} numeric columns were detected — enough to compute meaningful correlations.",
    )


def build_dashboard_recommendations(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> dict[str, ChartRecommendation | None]:
    """Returns the best chart for each dashboard slot, or None if genuinely
    not computable — callers must show a clear explanatory fallback, never
    an empty chart, when a slot is None.
    """
    trend = recommend_trend(df, schema)
    used_numeric = [trend.y] if trend else []
    breakdown = recommend_breakdown(df, schema, exclude=[])
    used_cat = [breakdown.x] if breakdown else []
    distribution = recommend_distribution(df, schema, exclude=used_cat)
    relationship = recommend_relationship(df, schema)
    topn = recommend_topn(df, schema)
    correlation = recommend_correlation(df, schema)

    return {
        "trend": trend,
        "breakdown": breakdown,
        "distribution": distribution,
        "relationship": relationship,
        "topn": topn,
        "correlation": correlation,
    }
