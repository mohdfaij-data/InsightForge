"""Validates chart configurations before rendering and suggests fixes."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

# Which axis roles each chart type needs, and what kind (numeric/categorical/date) they expect
CHART_REQUIREMENTS: dict[str, dict[str, str]] = {
    "Bar": {"x": "categorical", "y": "numeric"},
    "Column": {"x": "categorical", "y": "numeric"},
    "Line": {"x": "date_or_ordered", "y": "numeric"},
    "Area": {"x": "date_or_ordered", "y": "numeric"},
    "Pie": {"x": "categorical", "y": "numeric"},
    "Donut": {"x": "categorical", "y": "numeric"},
    "Scatter": {"x": "numeric", "y": "numeric"},
    "Histogram": {"x": "numeric"},
    "Box": {"x": "categorical", "y": "numeric"},
    "Heatmap": {"x": "categorical", "y": "categorical"},
    "Treemap": {"x": "categorical", "y": "numeric"},
    "Funnel": {"x": "categorical", "y": "numeric"},
    "Waterfall": {"x": "categorical", "y": "numeric"},
    "Bubble": {"x": "numeric", "y": "numeric"},
    "Violin": {"x": "categorical", "y": "numeric"},
    "Pareto": {"x": "categorical", "y": "numeric"},
    "Correlation Matrix": {},
}


@dataclass
class ChartValidationResult:
    is_valid: bool
    message: str = ""
    suggestion: str = ""
    recommended_configs: list[dict[str, Any]] = field(default_factory=list)


def _kind_of(schema: dict, col: str | None) -> str | None:
    if not col or col not in schema:
        return None
    return schema[col]["kind"]


def validate_chart_config(
    chart_type: str,
    schema: dict[str, dict[str, Any]],
    x: str | None = None,
    y: str | None = None,
) -> ChartValidationResult:
    reqs = CHART_REQUIREMENTS.get(chart_type, {})

    if "x" in reqs:
        x_kind = _kind_of(schema, x)
        expected = reqs["x"]
        if x is None:
            return ChartValidationResult(False, f"{chart_type} requires an X-axis field.")
        if expected == "numeric" and x_kind != "numeric":
            return ChartValidationResult(
                False,
                f"'{x}' is {x_kind}, but {chart_type} needs a numeric X-axis.",
                f"Choose a numeric column for X, e.g. one of: {[c for c,s in schema.items() if s['kind']=='numeric'][:5]}",
            )
        if expected == "categorical" and x_kind not in ("categorical", "identifier"):
            return ChartValidationResult(
                False,
                f"'{x}' is {x_kind}, but {chart_type} needs a categorical X-axis.",
                f"Choose a categorical column for X, e.g. one of: {[c for c,s in schema.items() if s['kind']=='categorical'][:5]}",
            )
        if expected == "date_or_ordered" and x_kind not in ("date", "numeric"):
            return ChartValidationResult(
                False,
                f"'{x}' is {x_kind}, but {chart_type} works best with a date or ordered numeric X-axis.",
                f"Choose a date column for X, e.g. one of: {[c for c,s in schema.items() if s['kind']=='date'][:5]}",
            )

    if "y" in reqs:
        y_kind = _kind_of(schema, y)
        if y is None:
            return ChartValidationResult(False, f"{chart_type} requires a Y-axis (value) field.")
        if reqs["y"] == "numeric" and y_kind != "numeric":
            return ChartValidationResult(
                False,
                f"'{y}' is {y_kind}, but {chart_type} needs a numeric Y-axis (value).",
                f"'{x}' is categorical while '{y}' is {y_kind}.\n\nRecommended:\n{x} → Category\n<numeric column> → Value",
            )

    return ChartValidationResult(True)


def recommend_charts(schema: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Suggest sensible chart configs based on detected semantics."""
    numeric = [c for c, s in schema.items() if s["kind"] == "numeric"]
    categorical = [c for c, s in schema.items() if s["kind"] == "categorical"]
    dates = [c for c, s in schema.items() if s["kind"] == "date"]

    revenue = next((c for c, s in schema.items() if s.get("semantic") == "revenue"), numeric[0] if numeric else None)
    profit = next((c for c, s in schema.items() if s.get("semantic") == "profit"), None)
    region = next((c for c, s in schema.items() if s.get("semantic") == "region"), None)
    category = next((c for c, s in schema.items() if s.get("semantic") == "category"), categorical[0] if categorical else None)
    product = next((c for c, s in schema.items() if s.get("semantic") == "product"), None)

    recs = []
    if dates and revenue:
        recs.append({"icon": "chart_line", "title": f"{revenue} over Time", "chart_type": "Line", "x": dates[0], "y": revenue})
    if region and (profit or revenue):
        metric = profit or revenue
        recs.append({"icon": "chart_bar", "title": f"{metric} by {region}", "chart_type": "Bar", "x": region, "y": metric})
    if category and revenue:
        recs.append({"icon": "chart_pie", "title": f"{revenue} by {category}", "chart_type": "Pie", "x": category, "y": revenue})
    if product and revenue:
        recs.append({"icon": "records", "title": f"Top Products by {revenue}", "chart_type": "Bar", "x": product, "y": revenue})
    if len(numeric) >= 2:
        recs.append({"icon": "chart_scatter", "title": f"{numeric[0]} vs {numeric[1]}", "chart_type": "Scatter", "x": numeric[0], "y": numeric[1]})

    return recs
