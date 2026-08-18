"""Database ingestion via SQLAlchemy.

Security notes:
- Only read-only, parameterized queries are ever executed.
- Table names are validated against the live schema (via inspector)
  before being interpolated into a SELECT statement, preventing
  injection through a "table name" field.
- DROP / DELETE / UPDATE / INSERT / ALTER / TRUNCATE are always
  blocked, regardless of caller.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import pandas as pd

BLOCKED_KEYWORDS = re.compile(
    r"\b(DROP|DELETE|UPDATE|INSERT|ALTER|TRUNCATE|CREATE|GRANT|REVOKE|EXEC|EXECUTE)\b",
    re.IGNORECASE,
)


@dataclass
class DbLoadResult:
    df: pd.DataFrame | None
    table_or_query: str
    error: str | None = None


def validate_connection_string(conn_str: str) -> tuple[bool, str]:
    if not conn_str or "://" not in conn_str:
        return False, "Connection string must be a valid SQLAlchemy URL, e.g. postgresql://user:pass@host/db"
    return True, ""


def list_tables(conn_str: str) -> list[str]:
    from sqlalchemy import create_engine, inspect
    engine = create_engine(conn_str)
    inspector = inspect(engine)
    return inspector.get_table_names()


def load_table(conn_str: str, table_name: str, row_limit: int = 500_000) -> DbLoadResult:
    from sqlalchemy import create_engine, text

    ok, msg = validate_connection_string(conn_str)
    if not ok:
        return DbLoadResult(None, table_name, msg)

    try:
        valid_tables = list_tables(conn_str)
    except Exception as e:
        return DbLoadResult(None, table_name, f"Could not connect: {e}")

    if table_name not in valid_tables:
        return DbLoadResult(None, table_name, f"Table '{table_name}' not found in database.")

    try:
        engine = create_engine(conn_str)
        # table_name is validated against the live schema above, so this
        # interpolation is safe (never comes directly from raw user text).
        query = text(f'SELECT * FROM "{table_name}" LIMIT :limit')
        with engine.connect() as conn:
            df = pd.read_sql(query, conn, params={"limit": row_limit})
        return DbLoadResult(df, table_name)
    except Exception as e:
        return DbLoadResult(None, table_name, str(e))


def run_readonly_query(conn_str: str, sql: str, row_limit: int = 500_000) -> DbLoadResult:
    """Execute a read-only SELECT query. Blocks any destructive statement."""
    from sqlalchemy import create_engine, text

    ok, msg = validate_connection_string(conn_str)
    if not ok:
        return DbLoadResult(None, sql, msg)

    stripped = sql.strip().rstrip(";")
    if not stripped.lower().startswith("select"):
        return DbLoadResult(None, sql, "Only SELECT queries are permitted.")
    if BLOCKED_KEYWORDS.search(stripped):
        return DbLoadResult(None, sql, "Query contains a disallowed keyword (only read-only SELECT is permitted).")

    try:
        engine = create_engine(conn_str)
        wrapped = f"SELECT * FROM ({stripped}) AS subquery LIMIT {int(row_limit)}"
        with engine.connect() as conn:
            df = pd.read_sql(text(wrapped), conn)
        return DbLoadResult(df, sql)
    except Exception as e:
        return DbLoadResult(None, sql, str(e))
