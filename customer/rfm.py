"""RFM (Recency, Frequency, Monetary) analysis and customer segmentation."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


SEGMENT_RULES: list[tuple[str, callable]] = []


def compute_rfm(
    df: pd.DataFrame,
    customer_col: str,
    date_col: str,
    monetary_col: str,
    order_col: str | None = None,
    reference_date: pd.Timestamp | None = None,
) -> pd.DataFrame:
    dts = pd.to_datetime(df[date_col], errors="coerce")
    tmp = df.assign(_d=dts).dropna(subset=["_d", customer_col])
    if len(tmp) == 0:
        return pd.DataFrame(columns=[customer_col, "recency", "frequency", "monetary"])

    ref_date = reference_date or (tmp["_d"].max() + pd.Timedelta(days=1))

    agg = {
        "_d": lambda x: (ref_date - x.max()).days,
        monetary_col: "sum",
    }
    freq_col = order_col if order_col and order_col in tmp.columns else "_d"
    freq_agg = tmp.groupby(customer_col)[freq_col].nunique() if freq_col != "_d" else tmp.groupby(customer_col).size()

    rfm = tmp.groupby(customer_col).agg(agg).rename(columns={"_d": "recency", monetary_col: "monetary"})
    rfm["frequency"] = freq_agg
    rfm = rfm.reset_index()
    return rfm[[customer_col, "recency", "frequency", "monetary"]]


def _score_quantile(series: pd.Series, ascending: bool, bins: int = 4) -> pd.Series:
    try:
        return pd.qcut(series.rank(method="first"), bins, labels=list(range(1, bins + 1)) if ascending else list(range(bins, 0, -1))).astype(int)
    except Exception:
        return pd.Series([bins // 2] * len(series), index=series.index)


def segment_customers(rfm: pd.DataFrame) -> pd.DataFrame:
    if len(rfm) == 0:
        return rfm

    rfm = rfm.copy()
    rfm["R_score"] = _score_quantile(rfm["recency"], ascending=False)  # lower recency -> higher score
    rfm["F_score"] = _score_quantile(rfm["frequency"], ascending=True)
    rfm["M_score"] = _score_quantile(rfm["monetary"], ascending=True)
    rfm["RFM_score"] = rfm["R_score"] + rfm["F_score"] + rfm["M_score"]

    def label(row) -> str:
        r, f, m = row["R_score"], row["F_score"], row["M_score"]
        if r >= 4 and f >= 4 and m >= 4:
            return "Champions"
        if r >= 3 and f >= 3:
            return "Loyal Customers"
        if r >= 4 and f <= 2:
            return "New Customers"
        if r >= 3 and f <= 3 and m <= 3:
            return "Potential Loyalists"
        if r <= 2 and f >= 3:
            return "At Risk"
        if r <= 2 and f <= 2:
            return "Lost Customers"
        return "Potential Loyalists"

    rfm["segment"] = rfm.apply(label, axis=1)
    return rfm


SEGMENT_RECOMMENDATIONS = {
    "Champions": "Reward loyalty — early access, referral incentives, premium upsells.",
    "Loyal Customers": "Maintain engagement with consistent value and loyalty perks.",
    "Potential Loyalists": "Encourage repeat purchase with targeted offers.",
    "New Customers": "Nurture with onboarding content and a strong second-purchase incentive.",
    "At Risk": "Re-engage with win-back campaigns before they churn.",
    "Lost Customers": "Low-cost re-activation only; deprioritize heavy investment.",
}
