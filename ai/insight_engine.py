"""Generates grounded, ranked business insights.

Every insight here is computed directly from the dataframe — nothing
is invented. An LLM (via ai_provider) may optionally be used later to
rephrase these into more natural prose, but the underlying numbers
always come from pandas, never from the model.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from core.schema_detector import get_columns_by_semantic


@dataclass
class Insight:
    category: str  # Opportunity / Risk / Growth / Decline / Observation / Anomaly
    icon: str
    title: str
    narrative: str
    evidence: list[str]
    confidence: str  # High / Medium / Low
    score: float  # for ranking


CATEGORY_ICONS = {
    "Opportunity": "🚀",
    "Risk": "⚠",
    "Growth": "📈",
    "Decline": "📉",
    "Observation": "💡",
    "Anomaly": "🔎",
}


def _confidence_from_n(n: int) -> str:
    if n >= 12:
        return "High"
    if n >= 5:
        return "Medium"
    return "Low"


def generate_insights(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> list[Insight]:
    insights: list[Insight] = []

    numeric_cols = [c for c, s in schema.items() if s["kind"] == "numeric"]
    categorical_cols = [c for c, s in schema.items() if s["kind"] == "categorical"]
    date_cols = get_columns_by_semantic(schema, "date")
    revenue_cols = get_columns_by_semantic(schema, "revenue")
    profit_cols = get_columns_by_semantic(schema, "profit")

    # --- Performance / Growth / Decline insights via time trend -----------
    if date_cols and (revenue_cols or profit_cols):
        date_col = date_cols[0]
        metric_col = (revenue_cols or profit_cols)[0]
        dts = pd.to_datetime(df[date_col], errors="coerce")
        tmp = df.assign(_d=dts).dropna(subset=["_d"])
        if len(tmp) >= 4:
            monthly = tmp.set_index("_d")[metric_col].resample("ME").sum()
            monthly = monthly[monthly.index.notna()]
            if len(monthly) >= 2:
                current, previous = monthly.iloc[-1], monthly.iloc[-2]
                if previous != 0:
                    change = (current - previous) / abs(previous) * 100
                    category = "Growth" if change > 0 else "Decline"
                    insights.append(Insight(
                        category=category,
                        icon=CATEGORY_ICONS[category],
                        title=f"{metric_col} {'increased' if change>0 else 'decreased'} {abs(change):.1f}% month-over-month",
                        narrative=f"{metric_col} {'grew' if change>0 else 'declined'} from {previous:,.0f} to {current:,.0f} in the most recent period.",
                        evidence=[
                            f"Current period {metric_col}: {current:,.2f}",
                            f"Previous period {metric_col}: {previous:,.2f}",
                            f"Change: {change:+.1f}%",
                            f"Periods observed: {len(monthly)}",
                        ],
                        confidence=_confidence_from_n(len(monthly)),
                        score=abs(change) * (2 if category == "Decline" else 1.2),
                    ))
                # consecutive decline risk
                if len(monthly) >= 3:
                    diffs = monthly.diff().dropna()
                    last_three = diffs.tail(3)
                    if len(last_three) == 3 and (last_three < 0).all():
                        insights.append(Insight(
                            category="Risk",
                            icon=CATEGORY_ICONS["Risk"],
                            title=f"{metric_col} has declined for 3 consecutive periods",
                            narrative=f"{metric_col} has fallen in each of the last three observed periods, suggesting a persistent downward trend rather than normal fluctuation.",
                            evidence=[f"{idx.strftime('%Y-%m')}: {val:+,.2f}" for idx, val in last_three.items()],
                            confidence="High",
                            score=85,
                        ))

    # --- Category-level performance ----------------------------------------
    metric_col = (revenue_cols or profit_cols or numeric_cols)
    if categorical_cols and metric_col:
        metric_col = metric_col[0]
        for cat_col in categorical_cols[:3]:
            if df[cat_col].nunique() < 2 or df[cat_col].nunique() > 50:
                continue
            grouped = df.groupby(cat_col)[metric_col].sum().sort_values(ascending=False)
            if len(grouped) < 2:
                continue
            top_cat, top_val = grouped.index[0], grouped.iloc[0]
            total = grouped.sum()
            share = (top_val / total * 100) if total else 0
            insights.append(Insight(
                category="Observation",
                icon=CATEGORY_ICONS["Observation"],
                title=f"{top_cat} leads in {metric_col}",
                narrative=f"'{top_cat}' generated the highest {metric_col} among all {cat_col} values, contributing {share:.1f}% of the total.",
                evidence=[
                    f"{cat_col} = {top_cat}: {top_val:,.2f}",
                    f"Total {metric_col} across all {cat_col}: {total:,.2f}",
                    f"Share of total: {share:.1f}%",
                ],
                confidence=_confidence_from_n(len(df)),
                score=share,
            ))

    # --- Opportunity: high revenue, low margin category ---------------------
    if categorical_cols and revenue_cols and profit_cols:
        cat_col = categorical_cols[0]
        rev_col, prof_col = revenue_cols[0], profit_cols[0]
        grouped = df.groupby(cat_col).agg({rev_col: "sum", prof_col: "sum"})
        if len(grouped) >= 2:
            grouped["margin"] = np.where(grouped[rev_col] != 0, grouped[prof_col] / grouped[rev_col] * 100, np.nan)
            avg_margin = grouped["margin"].mean()
            median_rev = grouped[rev_col].median()
            candidates = grouped[(grouped[rev_col] >= median_rev) & (grouped["margin"] < avg_margin)]
            if len(candidates):
                worst = candidates.sort_values("margin").index[0]
                row = candidates.loc[worst]
                insights.append(Insight(
                    category="Opportunity",
                    icon=CATEGORY_ICONS["Opportunity"],
                    title=f"{worst} has strong revenue but below-average margin",
                    narrative=f"'{worst}' generates above-median {rev_col} ({row[rev_col]:,.0f}) but its margin ({row['margin']:.1f}%) is below the average of {avg_margin:.1f}%, suggesting a pricing or cost optimization opportunity.",
                    evidence=[
                        f"{rev_col}: {row[rev_col]:,.2f} (above median {median_rev:,.2f})",
                        f"Margin: {row['margin']:.1f}% (average: {avg_margin:.1f}%)",
                    ],
                    confidence="Medium",
                    score=60,
                ))

    # --- Anomaly: outlier detection on primary metric -----------------------
    if metric_col and isinstance(metric_col, str) and metric_col in df.columns:
        s = df[metric_col].dropna()
        if len(s) > 5:
            q1, q3 = s.quantile(0.25), s.quantile(0.75)
            iqr = q3 - q1
            hi = q3 + 1.5 * iqr
            spikes = s[s > hi]
            if len(spikes) > 0:
                insights.append(Insight(
                    category="Anomaly",
                    icon=CATEGORY_ICONS["Anomaly"],
                    title=f"{len(spikes)} unusually high {metric_col} value(s) detected",
                    narrative=f"{len(spikes)} record(s) have {metric_col} significantly above the normal range (>{hi:,.0f}), which may indicate exceptional performance or a data quality issue worth reviewing.",
                    evidence=[f"Normal upper bound: {hi:,.2f}", f"Highest value observed: {s.max():,.2f}", f"Count above bound: {len(spikes)}"],
                    confidence="Medium",
                    score=40,
                ))

    insights.sort(key=lambda i: i.score, reverse=True)
    return insights
