"""Generates evidence-based business recommendations from insights + KPIs.

Grounded rule: every recommendation must cite at least one concrete,
computed number as evidence. No speculative business advice.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from ai.insight_engine import Insight, generate_insights
from core.schema_detector import get_columns_by_semantic


@dataclass
class Recommendation:
    category: str  # Revenue / Profitability / Customer / Product / Operations / Marketing / Risk
    title: str
    why: list[str]
    expected_opportunity: str


def generate_recommendations(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> list[Recommendation]:
    insights = generate_insights(df, schema)
    recs: list[Recommendation] = []

    revenue_cols = get_columns_by_semantic(schema, "revenue")
    profit_cols = get_columns_by_semantic(schema, "profit")
    region_cols = get_columns_by_semantic(schema, "region")
    category_cols = get_columns_by_semantic(schema, "category")

    for ins in insights:
        if ins.category == "Opportunity":
            recs.append(Recommendation(
                category="Profitability",
                title=ins.title,
                why=ins.evidence,
                expected_opportunity="Review pricing and cost structure for this segment to improve margin without sacrificing revenue.",
            ))
        elif ins.category == "Risk":
            recs.append(Recommendation(
                category="Risk",
                title=f"Address declining trend: {ins.title}",
                why=ins.evidence,
                expected_opportunity="Investigate root cause before the trend compounds further; consider a targeted intervention.",
            ))
        elif ins.category == "Growth" and revenue_cols:
            recs.append(Recommendation(
                category="Revenue",
                title=f"Sustain momentum: {ins.title}",
                why=ins.evidence,
                expected_opportunity="Double down on whatever drove this growth period (channel, campaign, or segment) to extend the trend.",
            ))

    # Top-performer focus recommendation (Region x Category cross)
    if region_cols and category_cols and (revenue_cols or profit_cols):
        metric = (profit_cols or revenue_cols)[0]
        region_col, cat_col = region_cols[0], category_cols[0]
        grouped = df.groupby([region_col, cat_col])[metric].sum()
        if len(grouped):
            top_idx = grouped.idxmax()
            top_val = grouped.max()
            total = grouped.sum()
            share = (top_val / total * 100) if total else 0
            recs.append(Recommendation(
                category="Marketing",
                title=f"Increase focus on {top_idx[1]} in the {top_idx[0]} region",
                why=[
                    f"Highest {metric} contribution: {top_val:,.2f} ({share:.1f}% of total)",
                    f"Segment: {region_col}={top_idx[0]}, {cat_col}={top_idx[1]}",
                ],
                expected_opportunity="Prioritize inventory and marketing allocation toward this segment.",
            ))

    return recs[:8]
