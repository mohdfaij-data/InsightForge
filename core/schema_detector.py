"""Smart schema detection: classifies each column by data kind
(numeric / categorical / date / identifier / email) and, where possible,
by semantic business meaning (revenue, profit, region, customer, etc.).

This semantic layer powers AI insights, KPI detection, and chart
recommendations elsewhere in the app.
"""
from __future__ import annotations

import re
from typing import Any

import pandas as pd

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

SEMANTIC_KEYWORDS: dict[str, list[str]] = {
    "revenue": ["revenue", "sales", "amount", "total_sales", "sales_amount", "turnover", "income"],
    "profit": ["profit", "margin_value", "net_income", "earnings"],
    "cost": ["cost", "expense", "cogs", "expenditure"],
    "quantity": ["quantity", "qty", "units", "count", "volume"],
    "customer": ["customer", "client", "buyer"],
    "product": ["product", "item", "sku"],
    "region": ["region", "territory", "zone"],
    "department": ["department", "dept", "division", "team", "channel"],
    "country": ["country", "nation"],
    "date": ["date", "order_date", "timestamp", "created_at", "time"],
    "order_id": ["order_id", "order_no", "invoice", "transaction_id"],
    "employee": ["employee", "staff", "emp_id"],
    "salary": ["salary", "wage", "compensation", "pay"],
    "category": ["category", "segment", "type", "class"],
    "email": ["email", "mail"],
    "age": ["age"],
    "id": ["id", "_id", "identifier"],
}


def _semantic_match(col_name: str) -> str | None:
    lower = col_name.lower().strip().replace(" ", "_")
    for semantic, keywords in SEMANTIC_KEYWORDS.items():
        for kw in keywords:
            if kw in lower:
                return semantic
    return None


def _looks_like_identifier(series: pd.Series, col_name: str) -> bool:
    lower = col_name.lower()
    if lower.endswith("id") or lower.endswith("_id") or lower == "id":
        return True
    n = len(series)
    if n == 0:
        return False
    uniqueness = series.nunique(dropna=True) / n
    return uniqueness > 0.95 and series.dtype == object


def _looks_like_email(series: pd.Series) -> bool:
    sample = series.dropna().astype(str).head(50)
    if len(sample) == 0:
        return False
    matches = sample.apply(lambda x: bool(EMAIL_RE.match(x.strip())))
    return matches.mean() > 0.8


def _try_parse_dates(series: pd.Series) -> bool:
    if pd.api.types.is_datetime64_any_dtype(series):
        return True
    sample = series.dropna().astype(str).head(50)
    if len(sample) == 0:
        return False
    try:
        parsed = pd.to_datetime(sample, errors="coerce", format="mixed")
    except Exception:
        try:
            parsed = pd.to_datetime(sample, errors="coerce")
        except Exception:
            return False
    return parsed.notna().mean() > 0.8


def detect_schema(df: pd.DataFrame) -> dict[str, dict[str, Any]]:
    """Return a per-column schema dict describing kind + semantic meaning."""
    schema: dict[str, dict[str, Any]] = {}

    for col in df.columns:
        series = df[col]
        info: dict[str, Any] = {
            "dtype": str(series.dtype),
            "null_count": int(series.isna().sum()),
            "null_pct": round(float(series.isna().mean()) * 100, 2),
            "unique_count": int(series.nunique(dropna=True)),
        }

        semantic = _semantic_match(col)

        if pd.api.types.is_numeric_dtype(series):
            if semantic == "date":
                semantic = None
            info["kind"] = "numeric"
            info["semantic"] = semantic
            info["is_currency"] = semantic in ("revenue", "profit", "cost", "salary")
        elif pd.api.types.is_datetime64_any_dtype(series) or _try_parse_dates(series):
            info["kind"] = "date"
            info["semantic"] = "date"
        elif _looks_like_email(series):
            info["kind"] = "email"
            info["semantic"] = "email"
        elif _looks_like_identifier(series, col):
            info["kind"] = "identifier"
            info["semantic"] = semantic or "id"
        else:
            info["kind"] = "categorical"
            info["semantic"] = semantic

        schema[col] = info

    return schema


SEMANTIC_REQUIRED_KIND: dict[str, str] = {
    "revenue": "numeric",
    "profit": "numeric",
    "cost": "numeric",
    "salary": "numeric",
    "quantity": "numeric",
    "age": "numeric",
    "date": "date",
    "email": "email",
}


def get_columns_by_semantic(schema: dict[str, dict[str, Any]], semantic: str) -> list[str]:
    """Return columns matching a semantic label.

    For semantics that only make sense on a specific data kind (revenue,
    profit, cost, salary, quantity, age -> numeric; date -> date), a column
    is only returned if its detected `kind` actually matches — a text
    column merely *named* "Profit Notes" must never be treated as a
    numeric profit metric downstream (that mismatch previously caused
    TypeErrors when KPIs tried to sum() text values).
    """
    required_kind = SEMANTIC_REQUIRED_KIND.get(semantic)
    return [
        c for c, s in schema.items()
        if s.get("semantic") == semantic and (required_kind is None or s.get("kind") == required_kind)
    ]


def coerce_date_columns(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> pd.DataFrame:
    """Return a copy of df with detected date columns actually parsed to datetime."""
    df = df.copy()
    for col, info in schema.items():
        if info.get("kind") == "date" and not pd.api.types.is_datetime64_any_dtype(df[col]):
            try:
                df[col] = pd.to_datetime(df[col], errors="coerce", format="mixed")
            except Exception:
                try:
                    df[col] = pd.to_datetime(df[col], errors="coerce")
                except Exception:
                    pass
    return df
