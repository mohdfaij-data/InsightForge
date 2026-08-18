"""Shared formatting helpers."""
from __future__ import annotations


def format_number(n: float) -> str:
    if abs(n) >= 1_000_000:
        return f"{n/1_000_000:.2f}M"
    if abs(n) >= 1_000:
        return f"{n/1_000:.1f}K"
    return f"{n:,.2f}"


def format_pct(n: float) -> str:
    return f"{n:.1f}%"


def truncate(text: str, length: int = 50) -> str:
    return text if len(text) <= length else text[: length - 1] + "…"
