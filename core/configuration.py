"""Application-wide configuration constants."""
from __future__ import annotations
import os

APP_NAME = "InsightForge"
APP_TAGLINE = "Forge Data. Discover Insights."

# File upload limits
MAX_UPLOAD_ROWS_PREVIEW = 100_000
MAX_TABLE_DISPLAY_ROWS = 500
SAMPLE_ROWS_FOR_AI = 200

# Data quality thresholds
HIGH_CARDINALITY_RATIO = 0.5
OUTLIER_IQR_MULTIPLIER = 1.5

# Colors (dark theme) — matches ui/theme.py CSS variables
COLOR_BG = "#080D18"
COLOR_CARD = "#131D2E"
COLOR_BORDER = "#243149"
COLOR_ACCENT = "#5B7CFA"
COLOR_SUCCESS = "#22C55E"
COLOR_WARNING = "#F59E0B"
COLOR_DANGER = "#EF4444"
COLOR_TEXT = "#F3F6FC"
COLOR_MUTED = "#94A3B8"

# Environment / secrets (never hardcode keys)
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
DATABASE_URL = os.environ.get("DATABASE_URL", "")
