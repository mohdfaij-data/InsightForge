"""Structured application logging. Never logs credentials or secrets."""
from __future__ import annotations

import logging
import sys

_LOGGER_NAME = "insightforge"


def get_logger() -> logging.Logger:
    logger = logging.getLogger(_LOGGER_NAME)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


SENSITIVE_KEYS = {"password", "api_key", "token", "secret", "database_url"}


def safe_log_context(context: dict) -> dict:
    """Strip anything that looks like a credential before logging."""
    return {k: ("***" if any(s in k.lower() for s in SENSITIVE_KEYS) else v) for k, v in context.items()}


def log_event(event: str, **context) -> None:
    logger = get_logger()
    safe_ctx = safe_log_context(context)
    logger.info(f"{event} | {safe_ctx}")
