"""Smart KPI detection: only computes KPIs whose required columns exist."""
from __future__ import annotations

from typing import Any

import pandas as pd

from core.schema_detector import get_columns_by_semantic


def _first_col(schema: dict, semantic: str) -> str | None:
    cols = get_columns_by_semantic(schema, semantic)
    return cols[0] if cols else None


def compute_kpis(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Returns a list of {name, value, format, previous, change_pct} dicts.

    Only includes KPIs whose underlying columns actually exist — never
    fabricates a metric.
    """
    kpis: list[dict[str, Any]] = []

    revenue_col = _first_col(schema, "revenue")
    profit_col = _first_col(schema, "profit")
    cost_col = _first_col(schema, "cost")
    quantity_col = _first_col(schema, "quantity")
    customer_col = _first_col(schema, "customer")
    order_col = _first_col(schema, "order_id")
    date_col = _first_col(schema, "date")
    employee_col = _first_col(schema, "employee")
    salary_col = _first_col(schema, "salary")

    def split_periods(sub_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame] | None:
        if not date_col or date_col not in sub_df.columns:
            return None
        dates = pd.to_datetime(sub_df[date_col], errors="coerce")
        valid = sub_df[dates.notna()].copy()
        valid["_parsed_date"] = dates[dates.notna()]
        if len(valid) < 2:
            return None
        midpoint = valid["_parsed_date"].median()
        prev = valid[valid["_parsed_date"] < midpoint]
        curr = valid[valid["_parsed_date"] >= midpoint]
        if len(prev) == 0 or len(curr) == 0:
            return None
        return prev, curr

    periods = split_periods(df)

    def add_kpi(name: str, current_value: float, fmt: str, col_for_period: str | None = None, agg: str = "sum"):
        entry = {"name": name, "value": current_value, "format": fmt, "previous": None, "change_pct": None}
        if periods and col_for_period:
            prev_df, curr_df = periods
            try:
                prev_val = getattr(prev_df[col_for_period], agg)()
                curr_val = getattr(curr_df[col_for_period], agg)()
                if prev_val and prev_val != 0:
                    entry["previous"] = float(prev_val)
                    entry["change_pct"] = round((curr_val - prev_val) / abs(prev_val) * 100, 2)
            except Exception:
                pass
        kpis.append(entry)

    if revenue_col:
        add_kpi("Revenue", float(df[revenue_col].sum()), "currency", revenue_col, "sum")
    if profit_col:
        add_kpi("Profit", float(df[profit_col].sum()), "currency", profit_col, "sum")
    if revenue_col and profit_col:
        total_rev = df[revenue_col].sum()
        margin = (df[profit_col].sum() / total_rev * 100) if total_rev else 0
        kpis.append({"name": "Profit Margin", "value": round(float(margin), 2), "format": "percent", "previous": None, "change_pct": None})
    if order_col:
        add_kpi("Orders", float(df[order_col].nunique()), "count")
    elif date_col:
        add_kpi("Records", float(len(df)), "count")
    if customer_col:
        add_kpi("Customers", float(df[customer_col].nunique()), "count")
    if revenue_col and order_col:
        n_orders = df[order_col].nunique()
        aov = df[revenue_col].sum() / n_orders if n_orders else 0
        kpis.append({"name": "Average Order Value", "value": round(float(aov), 2), "format": "currency", "previous": None, "change_pct": None})
    if quantity_col:
        add_kpi("Units Sold", float(df[quantity_col].sum()), "count", quantity_col, "sum")
    if revenue_col and customer_col:
        n_cust = df[customer_col].nunique()
        rpc = df[revenue_col].sum() / n_cust if n_cust else 0
        kpis.append({"name": "Revenue / Customer", "value": round(float(rpc), 2), "format": "currency", "previous": None, "change_pct": None})
    if employee_col:
        add_kpi("Employees", float(df[employee_col].nunique()), "count")
    if salary_col:
        add_kpi("Average Salary", float(df[salary_col].mean()), "currency")

    return kpis


def format_kpi_value(value: float, fmt: str) -> str:
    if fmt == "currency":
        if abs(value) >= 1_000_000:
            return f"${value/1_000_000:.2f}M"
        if abs(value) >= 1_000:
            return f"${value/1_000:.1f}K"
        return f"${value:,.2f}"
    if fmt == "percent":
        return f"{value:.1f}%"
    if fmt == "count":
        return f"{int(value):,}"
    if fmt == "score_100":
        return f"{value:.0f}/100"
    return f"{value:,.2f}"


def kpi_sparkline_series(df: pd.DataFrame, date_col: str | None, metric_col: str | None, periods: int = 8) -> list[float] | None:
    """Monthly-resampled series for a KPI's sparkline, or None if no valid
    time dimension exists for this metric (callers should render the KPI
    card without a sparkline rather than fabricate one).
    """
    if not date_col or not metric_col or date_col not in df.columns or metric_col not in df.columns:
        return None
    dts = pd.to_datetime(df[date_col], errors="coerce")
    tmp = df.assign(_d=dts).dropna(subset=["_d"])
    if len(tmp) < 3:
        return None
    monthly = tmp.set_index("_d")[metric_col].resample("ME").sum()
    monthly = monthly.dropna()
    if len(monthly) < 2:
        return None
    return monthly.tail(periods).tolist()
