"""Builds a compact, structured AnalyticsContext for AI features so we
never send raw datasets to an LLM — only schema, stats and aggregates.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from core.configuration import SAMPLE_ROWS_FOR_AI
from analytics.kpis import compute_kpis
from analytics.statistics import top_correlated_pairs


@dataclass
class AnalyticsContext:
    dataset_name: str
    row_count: int
    column_count: int
    schema: dict[str, Any]
    kpis: list[dict[str, Any]]
    detected_domain: dict[str, Any]
    correlations: list[dict[str, Any]]
    sample_rows: list[dict[str, Any]] = field(default_factory=list)

    def to_prompt_text(self) -> str:
        """Compact textual summary suitable for an LLM prompt (no raw dataset)."""
        lines = [
            f"Dataset: {self.dataset_name} ({self.row_count} rows, {self.column_count} columns)",
            f"Detected domain: {self.detected_domain.get('domain')} ({self.detected_domain.get('confidence')}% confidence)",
            "Columns: " + ", ".join(
                f"{c} [{s['kind']}{', ' + s['semantic'] if s.get('semantic') else ''}]"
                for c, s in self.schema.items()
            ),
        ]
        if self.kpis:
            lines.append("KPIs: " + "; ".join(f"{k['name']}={k['value']}" for k in self.kpis))
        if self.correlations:
            lines.append("Top correlations: " + "; ".join(
                f"{p['col1']}~{p['col2']}=r{p['r']:.2f}" for p in self.correlations
            ))
        return "\n".join(lines)


def build_context(df: pd.DataFrame, schema: dict, dataset_name: str, detected_domain: dict) -> AnalyticsContext:
    numeric_cols = [c for c, s in schema.items() if s["kind"] == "numeric"]
    kpis = compute_kpis(df, schema)
    correlations = top_correlated_pairs(df, numeric_cols, top_n=5) if len(numeric_cols) >= 2 else []
    sample = df.head(min(SAMPLE_ROWS_FOR_AI, len(df))).to_dict(orient="records") if len(df) else []

    return AnalyticsContext(
        dataset_name=dataset_name,
        row_count=len(df),
        column_count=len(df.columns),
        schema=schema,
        kpis=kpis,
        detected_domain=detected_domain,
        correlations=correlations,
        sample_rows=sample[:20],  # keep prompt payload small
    )
