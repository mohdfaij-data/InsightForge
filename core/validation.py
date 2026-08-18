"""Shared validation helpers used across cleaning, transformation and
chart configuration to prevent invalid operations from silently
producing meaningless results.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class ValidationResult:
    is_valid: bool
    message: str = ""
    suggestion: str = ""

    def __bool__(self) -> bool:
        return self.is_valid


def validate_columns_exist(df: pd.DataFrame, columns: list[str]) -> ValidationResult:
    missing = [c for c in columns if c not in df.columns]
    if missing:
        return ValidationResult(False, f"Column(s) not found: {', '.join(missing)}")
    return ValidationResult(True)


def validate_numeric(df: pd.DataFrame, column: str) -> ValidationResult:
    if column not in df.columns:
        return ValidationResult(False, f"Column '{column}' does not exist.")
    if not pd.api.types.is_numeric_dtype(df[column]):
        return ValidationResult(
            False,
            f"'{column}' is not numeric.",
            f"Choose a numeric column for this operation, or convert '{column}' first.",
        )
    return ValidationResult(True)


def validate_formula_columns(formula: str, df: pd.DataFrame) -> ValidationResult:
    """Very lightweight check that column names referenced in a formula exist."""
    import re
    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_ ]*", formula)
    referenced = [t.strip() for t in tokens if t.strip() in df.columns]
    if not referenced:
        return ValidationResult(
            False,
            "No known columns were referenced in the formula.",
            f"Available columns: {', '.join(df.columns[:10])}...",
        )
    return ValidationResult(True)


def safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    """Division that returns NaN instead of raising / inf on zero denominators."""
    with pd_option_context():
        result = numerator / denominator.replace(0, pd.NA)
    return result


class pd_option_context:
    """No-op context manager placeholder (kept for extensibility)."""
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False
