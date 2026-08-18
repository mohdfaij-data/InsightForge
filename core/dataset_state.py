"""Central dataset state object.

This is the single source of truth for the currently loaded dataset,
its metadata, and the history of operations applied to it. Every page
in the app reads from / writes to this object via DatasetManager so
users never have to re-upload data when navigating between pages.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import pandas as pd


@dataclass
class LogEntry:
    """A single recorded action (cleaning, transformation, etc.)."""
    timestamp: str
    action: str
    details: str
    rows_affected: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "action": self.action,
            "details": self.details,
            "rows_affected": self.rows_affected,
        }


@dataclass
class DatasetState:
    """Holds everything about the active dataset for the whole session."""

    dataset_name: str
    original_df: pd.DataFrame
    current_df: pd.DataFrame

    # Metadata / schema (populated by schema_detector)
    schema: dict[str, dict[str, Any]] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    detected_domain: dict[str, Any] = field(default_factory=dict)

    # History
    cleaning_log: list[LogEntry] = field(default_factory=list)
    transformation_log: list[LogEntry] = field(default_factory=list)

    # Undo stack: list of (df_snapshot, description)
    undo_stack: list[tuple[pd.DataFrame, str]] = field(default_factory=list)

    # User additions
    calculated_columns: list[str] = field(default_factory=list)
    filters: dict[str, Any] = field(default_factory=dict)

    uploaded_at: str = field(default_factory=lambda: datetime.now().isoformat())

    # ---- convenience -----------------------------------------------
    def filtered_df(self) -> pd.DataFrame:
        """Return current_df with active filters applied."""
        df = self.current_df
        for col, rule in self.filters.items():
            if col not in df.columns:
                continue
            kind = rule.get("type")
            if kind == "range":
                lo, hi = rule.get("min"), rule.get("max")
                if lo is not None:
                    df = df[df[col] >= lo]
                if hi is not None:
                    df = df[df[col] <= hi]
            elif kind == "categories":
                values = rule.get("values") or []
                if values:
                    df = df[df[col].isin(values)]
            elif kind == "date_range":
                lo, hi = rule.get("min"), rule.get("max")
                if lo is not None:
                    df = df[df[col] >= pd.Timestamp(lo)]
                if hi is not None:
                    df = df[df[col] <= pd.Timestamp(hi)]
        return df

    def snapshot(self, description: str) -> None:
        """Push current_df onto the undo stack before a destructive op."""
        self.undo_stack.append((self.current_df.copy(), description))
        # keep the stack bounded
        if len(self.undo_stack) > 20:
            self.undo_stack.pop(0)

    def undo(self) -> str | None:
        if not self.undo_stack:
            return None
        df, description = self.undo_stack.pop()
        self.current_df = df
        return description

    def log_cleaning(self, action: str, details: str, rows_affected: int | None = None) -> None:
        self.cleaning_log.append(
            LogEntry(datetime.now().strftime("%H:%M:%S"), action, details, rows_affected)
        )

    def log_transformation(self, action: str, details: str, rows_affected: int | None = None) -> None:
        self.transformation_log.append(
            LogEntry(datetime.now().strftime("%H:%M:%S"), action, details, rows_affected)
        )

    def numeric_columns(self) -> list[str]:
        return [c for c, s in self.schema.items() if s.get("kind") == "numeric"]

    def categorical_columns(self) -> list[str]:
        return [c for c, s in self.schema.items() if s.get("kind") == "categorical"]

    def date_columns(self) -> list[str]:
        return [c for c, s in self.schema.items() if s.get("kind") == "date"]

    def identifier_columns(self) -> list[str]:
        return [c for c, s in self.schema.items() if s.get("kind") == "identifier"]
