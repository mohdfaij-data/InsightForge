"""Thin wrappers around Streamlit caching so expensive computations
(profiling, correlations, forecasts) aren't recomputed on every rerun.
"""
from __future__ import annotations

import hashlib

import pandas as pd
import streamlit as st


def dataframe_fingerprint(df: pd.DataFrame) -> str:
    """Cheap fingerprint of a dataframe's shape + sample content, used as a
    cache key so we don't hash the entire (potentially large) dataframe.
    """
    try:
        sample = pd.util.hash_pandas_object(df.head(200), index=True).values.tobytes()
    except Exception:
        sample = str(df.shape).encode()
    h = hashlib.md5()
    h.update(str(df.shape).encode())
    h.update(sample)
    return h.hexdigest()


cache_data = st.cache_data
