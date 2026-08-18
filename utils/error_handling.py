"""Convert exceptions into user-friendly messages while logging technical
details separately for debugging.
"""
from __future__ import annotations

import functools
import traceback

from utils.logging import get_logger

logger = get_logger()


def friendly_error(user_message: str, suggestions: list[str] | None = None):
    """Decorator: catches exceptions, logs the traceback, and re-raises a
    clean UserFacingError with a friendly message + suggestions for the UI.
    """
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except Exception as e:
                logger.error(f"{fn.__name__} failed: {e}\n{traceback.format_exc()}")
                raise UserFacingError(user_message, suggestions or []) from e
        return wrapper
    return decorator


class UserFacingError(Exception):
    def __init__(self, message: str, suggestions: list[str] | None = None):
        super().__init__(message)
        self.message = message
        self.suggestions = suggestions or []
