"""Robust file ingestion supporting CSV, Excel, JSON and ZIP archives.

Auto-detects encoding and delimiter for CSV files rather than assuming
UTF-8 / comma, which is the most common cause of "upload just fails"
bugs in DIY BI tools.
"""
from __future__ import annotations

import io
import json
import zipfile
from dataclasses import dataclass

import pandas as pd

SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls", ".json", ".zip", ".parquet", ".tsv"}


@dataclass
class LoadResult:
    df: pd.DataFrame | None
    filename: str
    detected_delimiter: str | None = None
    detected_encoding: str | None = None
    error: str | None = None


def _detect_encoding(raw: bytes) -> str:
    for enc in ("utf-8", "utf-8-sig", "latin-1", "cp1252"):
        try:
            raw.decode(enc)
            return enc
        except (UnicodeDecodeError, LookupError):
            continue
    return "latin-1"  # latin-1 never raises


def _detect_delimiter(sample_text: str) -> str:
    candidates = [",", ";", "\t", "|"]
    counts = {c: sample_text.count(c) for c in candidates}
    best = max(counts, key=counts.get)
    return best if counts[best] > 0 else ","


def _load_csv_bytes(raw: bytes, filename: str) -> LoadResult:
    encoding = _detect_encoding(raw)
    text_sample = raw[:5000].decode(encoding, errors="replace")
    delimiter = _detect_delimiter(text_sample)
    try:
        df = pd.read_csv(io.BytesIO(raw), encoding=encoding, sep=delimiter)
        return LoadResult(df, filename, delimiter, encoding)
    except Exception as e:
        return LoadResult(None, filename, delimiter, encoding, str(e))


def _load_excel_bytes(raw: bytes, filename: str) -> LoadResult:
    try:
        df = pd.read_excel(io.BytesIO(raw))
        return LoadResult(df, filename)
    except Exception as e:
        return LoadResult(None, filename, error=str(e))


def _load_json_bytes(raw: bytes, filename: str) -> LoadResult:
    encoding = _detect_encoding(raw)
    try:
        data = json.loads(raw.decode(encoding))
        if isinstance(data, list):
            df = pd.json_normalize(data)
        elif isinstance(data, dict):
            # try common shapes: {"data": [...]}, or a single record
            if "data" in data and isinstance(data["data"], list):
                df = pd.json_normalize(data["data"])
            elif "records" in data and isinstance(data["records"], list):
                df = pd.json_normalize(data["records"])
            else:
                df = pd.json_normalize([data])
        else:
            return LoadResult(None, filename, error="Unsupported JSON structure.")
        return LoadResult(df, filename, detected_encoding=encoding)
    except Exception as e:
        return LoadResult(None, filename, error=str(e))


def _load_parquet_bytes(raw: bytes, filename: str) -> LoadResult:
    try:
        df = pd.read_parquet(io.BytesIO(raw))
        return LoadResult(df, filename)
    except Exception as e:
        return LoadResult(None, filename, error=str(e))


def load_file(filename: str, raw: bytes) -> LoadResult:
    """Dispatch on file extension. Returns a LoadResult (never raises)."""
    lower = filename.lower()
    if lower.endswith(".csv") or lower.endswith(".tsv"):
        return _load_csv_bytes(raw, filename)
    if lower.endswith(".xlsx") or lower.endswith(".xls"):
        return _load_excel_bytes(raw, filename)
    if lower.endswith(".json"):
        return _load_json_bytes(raw, filename)
    if lower.endswith(".parquet"):
        return _load_parquet_bytes(raw, filename)
    return LoadResult(None, filename, error=f"Unsupported file type: {filename}")


def load_zip(raw: bytes) -> list[LoadResult]:
    """Load every supported file inside a ZIP archive."""
    results: list[LoadResult] = []
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            for name in zf.namelist():
                if name.endswith("/") or name.startswith("__MACOSX"):
                    continue
                ext = "." + name.split(".")[-1].lower() if "." in name else ""
                if ext in SUPPORTED_EXTENSIONS and ext != ".zip":
                    with zf.open(name) as f:
                        raw_inner = f.read()
                    results.append(load_file(name, raw_inner))
    except Exception as e:
        results.append(LoadResult(None, "archive.zip", error=str(e)))
    return results
