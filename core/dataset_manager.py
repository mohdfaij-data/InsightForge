"""DatasetManager centralizes access to the dataset stored in Streamlit
session state, so no page ever has to ask the user to re-upload data.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from core.dataset_state import DatasetState
from core.schema_detector import detect_schema
from analytics.business_metrics import detect_domain

_STATE_KEY = "insightforge_dataset_state"


class DatasetManager:
    """Static-style accessor around st.session_state."""

    @staticmethod
    def has_dataset() -> bool:
        return st.session_state.get(_STATE_KEY) is not None

    @staticmethod
    def get() -> DatasetState | None:
        return st.session_state.get(_STATE_KEY)

    @staticmethod
    def load_dataframe(df: pd.DataFrame, name: str) -> DatasetState:
        """Register a new dataset as the active dataset for the session."""
        schema = detect_schema(df)
        domain = detect_domain(df, schema)
        state = DatasetState(
            dataset_name=name,
            original_df=df.copy(),
            current_df=df.copy(),
            schema=schema,
            detected_domain=domain,
            metadata={
                "rows": len(df),
                "columns": len(df.columns),
                "memory_mb": round(df.memory_usage(deep=True).sum() / (1024 ** 2), 2),
            },
        )
        st.session_state[_STATE_KEY] = state
        return state

    @staticmethod
    def update_current_df(df: pd.DataFrame) -> None:
        state = DatasetManager.get()
        if state is None:
            return
        state.current_df = df
        # re-detect schema since types/columns may have changed
        state.schema = detect_schema(df)
        state.metadata.update({
            "rows": len(df),
            "columns": len(df.columns),
            "memory_mb": round(df.memory_usage(deep=True).sum() / (1024 ** 2), 2),
        })

    @staticmethod
    def clear() -> None:
        if _STATE_KEY in st.session_state:
            del st.session_state[_STATE_KEY]

    @staticmethod
    def require(st_module=st) -> DatasetState | None:
        """Convenience for pages: returns state or renders an empty state and None."""
        state = DatasetManager.get()
        if state is None:
            from ui.components import empty_state
            empty_state(
                title="No dataset loaded",
                message="Upload a spreadsheet or connect a database — or explore instantly with sample data. Every workspace unlocks the moment data is loaded.",
                button_label="Go to Upload Center",
                target_page="pages/upload.py",
            )
            return None
        return state
