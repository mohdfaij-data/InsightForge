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

# Colors (premium white theme) — matches ui/theme.py CSS variables
COLOR_BG = "#F5F7FC"
COLOR_CARD = "#FFFFFF"
COLOR_BORDER = "#E3E9F4"
COLOR_ACCENT = "#4F46E5"
COLOR_SUCCESS = "#059669"
COLOR_WARNING = "#D97706"
COLOR_DANGER = "#DC2626"
COLOR_TEXT = "#0B1220"
COLOR_MUTED = "#64748B"

# Environment / secrets (never hardcode keys)
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
DATABASE_URL = os.environ.get("DATABASE_URL", "")
