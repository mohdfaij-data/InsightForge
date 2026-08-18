"""Auto business-domain detection based on which semantic columns are present."""
from __future__ import annotations

from typing import Any

import pandas as pd

DOMAIN_SIGNATURES: dict[str, list[str]] = {
    "E-commerce / Sales": ["revenue", "product", "customer", "date", "order_id"],
    "Retail": ["revenue", "product", "category", "quantity"],
    "Finance": ["revenue", "cost", "profit"],
    "HR": ["employee", "salary"],
    "Marketing": ["category"],
    "Customer Analytics": ["customer"],
}


def detect_domain(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> dict[str, Any]:
    present_semantics = {s.get("semantic") for s in schema.values() if s.get("semantic")}

    scores: dict[str, float] = {}
    for domain, required in DOMAIN_SIGNATURES.items():
        matches = sum(1 for r in required if r in present_semantics)
        scores[domain] = matches / len(required) if required else 0

    best_domain = max(scores, key=scores.get) if scores else "General"
    confidence = round(scores.get(best_domain, 0) * 100)

    if confidence < 30:
        return {"domain": "General / Unclassified", "confidence": 0, "scores": scores}

    return {"domain": best_domain, "confidence": confidence, "scores": scores}
