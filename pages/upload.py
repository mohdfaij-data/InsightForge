"""Upload Center: file upload, database connection, sample data mode."""
from __future__ import annotations

import streamlit as st

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from data.loaders.file_loader import load_file, load_zip
from data.loaders import db_loader
from sample_data.generator import SAMPLE_DATASETS
from utils.logging import log_event
from ui.icons import span, md
from ui.components import page_header

st.set_page_config(page_title="Upload Center — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

page_header("Upload Center", "upload", "Upload a file, connect a database, or try a sample dataset. Once loaded, your data stays available across every page.")
st.write("")

tab_file, tab_db, tab_sample = st.tabs([f"{md('upload')} File Upload", f"{md('database')} Database Connection", f"{md('flask')} Sample Data"])

# ---------------------------------------------------------------- File Upload
with tab_file:
    uploaded = st.file_uploader(
        "Upload CSV, Excel, JSON, Parquet, or a ZIP containing supported files",
        type=["csv", "xlsx", "xls", "json", "zip", "parquet", "tsv"],
    )
    if uploaded is not None:
        raw = uploaded.getvalue()
        with st.spinner("Analyzing file..."):
            if uploaded.name.lower().endswith(".zip"):
                results = load_zip(raw)
            else:
                results = [load_file(uploaded.name, raw)]

        for result in results:
            if result.error:
                st.error(f"**{result.filename}**: {result.error}")
                continue

            st.success(f"**{result.filename}** loaded successfully")
            info_cols = st.columns(4)
            info_cols[0].metric("Rows", f"{len(result.df):,}")
            info_cols[1].metric("Columns", len(result.df.columns))
            if result.detected_delimiter:
                info_cols[2].metric("Delimiter", repr(result.detected_delimiter))
            if result.detected_encoding:
                info_cols[3].metric("Encoding", result.detected_encoding)

            st.dataframe(result.df.head(10), use_container_width=True)

            if st.button(f"Use {result.filename} as active dataset", key=f"use_{result.filename}", type="primary", icon=md("check")):
                DatasetManager.load_dataframe(result.df, result.filename)
                log_event("dataset_uploaded", filename=result.filename, rows=len(result.df), cols=len(result.df.columns))
                st.success("Dataset loaded. Redirecting to Dashboard...")
                st.switch_page("pages/dashboard.py")

# ----------------------------------------------------------- Database Connect
with tab_db:
    st.markdown("Connect to SQLite, PostgreSQL, MySQL, or any SQLAlchemy-compatible database.")
    st.caption("Connection strings are never stored or logged. Only read-only SELECT queries are permitted.")

    conn_str = st.text_input(
        "Connection string",
        placeholder="postgresql://user:password@host:5432/dbname",
        type="password",
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("List Tables", icon=md("database_conn")) and conn_str:
            try:
                tables = db_loader.list_tables(conn_str)
                st.session_state["_if_db_tables"] = tables
                st.success(f"Found {len(tables)} table(s).")
            except Exception as e:
                st.error(f"Could not connect: {e}")

    tables = st.session_state.get("_if_db_tables", [])
    if tables:
        table_choice = st.selectbox("Select a table", tables)
        if st.button("Load Table", type="primary", icon=md("download")):
            with st.spinner("Loading..."):
                result = db_loader.load_table(conn_str, table_choice)
            if result.error:
                st.error(result.error)
            else:
                st.dataframe(result.df.head(10), use_container_width=True)
                DatasetManager.load_dataframe(result.df, table_choice)
                log_event("dataset_loaded_from_db", table=table_choice, rows=len(result.df))
                st.success("Dataset loaded. Redirecting to Dashboard...")
                st.switch_page("pages/dashboard.py")

    with st.expander("Or run a custom read-only SQL query"):
        sql = st.text_area("SQL (SELECT only)", placeholder="SELECT * FROM orders WHERE region = 'West'")
        if st.button("Run Query", icon=md("play")) and conn_str and sql:
            result = db_loader.run_readonly_query(conn_str, sql)
            if result.error:
                st.error(result.error)
                st.session_state.pop("_if_query_result", None)
            else:
                st.session_state["_if_query_result"] = result.df
        query_df = st.session_state.get("_if_query_result")
        if query_df is not None:
            st.dataframe(query_df.head(10), use_container_width=True)
            if st.button("Use query result as active dataset", type="primary", icon=md("check")):
                DatasetManager.load_dataframe(query_df, "Custom Query")
                st.session_state.pop("_if_query_result", None)
                st.switch_page("pages/dashboard.py")

# ----------------------------------------------------------------- Sample Data
with tab_sample:
    st.markdown("Experience InsightForge instantly with a realistic demo dataset.")
    cols = st.columns(2)
    for i, (name, generator_fn) in enumerate(SAMPLE_DATASETS.items()):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"**{name}**")
                descriptions = {
                    "E-commerce Sales": "Orders, revenue, profit, region, category, and product data across two years.",
                    "HR Analytics": "Employee records with department, salary, tenure, and attrition.",
                    "Customer Churn": "Subscription customers with plan, tenure, charges, and churn status.",
                    "Marketing Campaigns": "Campaign spend, impressions, clicks, conversions, and revenue by channel.",
                }
                st.caption(descriptions.get(name, ""))
                if st.button(f"Load {name}", key=f"sample_{name}", use_container_width=True):
                    df = generator_fn()
                    DatasetManager.load_dataframe(df, f"{name} (Sample)")
                    log_event("sample_dataset_loaded", name=name, rows=len(df))
                    st.switch_page("pages/dashboard.py")
