"""
config.py

Central configuration module. All constants live here.
Every other module imports from this file — nothing is hardcoded elsewhere.
"""

import os

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

PATHS = {
    "forecasts" : os.path.join(DATA_DIR, "stage_9_all_forecasts.csv"),
    "test_preds": os.path.join(DATA_DIR, "stage_8_predictions.csv"),
    "evaluation": os.path.join(DATA_DIR, "stage_8_evaluation.csv"),
    "cv_results": os.path.join(DATA_DIR, "stage_7_cv_results.csv"),
    "selection" : os.path.join(DATA_DIR, "stage_7_model_selection.csv"),
}

# stage_4_{store_id}_{gran}.csv — one file per store per granularity
HISTORICAL_PATH = os.path.join(DATA_DIR, "stage_4_{store_id}_{gran}.csv")

# ---------------------------------------------------------------------------
# Domain constants
# ---------------------------------------------------------------------------

GRANS    = ["daily", "hourly"]
TARGETS  = ["revenue", "units_sold"]
HORIZONS = {"daily": 14, "hourly": 48}

# Rows of history shown behind the forecast on the chart
CONTEXT_ROWS = {"daily": 60, "hourly": 336}

# Confidence level used throughout — affects CI labels and coverage target
CONFIDENCE_LEVEL = 0.80

# Auto-refresh interval in seconds
REFRESH_INTERVAL = 300

# Seasonal periods — matches pipeline Stage 8 baseline logic
SEASONAL_PERIOD = {"daily": 7, "hourly": 24}

# ---------------------------------------------------------------------------
# Display labels
# ---------------------------------------------------------------------------

TARGET_LABELS = {
    "revenue"   : "Revenue",
    "units_sold": "Units Sold",
}

TARGET_UNITS = {
    "revenue"   : "N",   # Naira symbol as plain text
    "units_sold": "units",
}

MODEL_LABELS = {
    "prophet": "Prophet",
    "sarima" : "SARIMA",
    "xgb"    : "XGBoost",
}

GRAN_LABELS = {
    "daily" : "Daily",
    "hourly": "Hourly",
}

DAY_LABELS  = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
HOUR_LABELS = [f"{h:02d}:00" for h in range(24)]

# ---------------------------------------------------------------------------
# Colour palettes
# ---------------------------------------------------------------------------

COLOURS_LIGHT = {
    # Primary accent: blue
    "accent"        : "#1A6BAC",
    "historical"    : "#8BAFC9",
    "forecast"      : "#1A6BAC",
    "ci_fill"       : "rgba(26, 107, 172, 0.10)",
    "ci_border"     : "rgba(26, 107, 172, 0.30)",
    "actual_test"   : "#1A6BAC",
    "predicted"     : "#C0392B",
    "naive"         : "#7B5EA7",
    "prophet"       : "#1A6BAC",
    "sarima"        : "#1E8BC3",
    "xgb"           : "#1A7A4A",
    "good"          : "#1A7A4A",
    "bad"           : "#C0392B",
    "neutral"       : "#999999",
    "page_bg"       : "#FFFFFF",
    "sidebar_bg"    : "#F4F6FA",
    "card_bg"       : "#EBF2FA",
    "text"          : "#0D0D0D",
    "text_muted"    : "#555555",
    "divider"       : "#D0D7E2",
}

COLOURS_DARK = {
    # Primary accent: orange
    "accent"        : "#F0944D",
    "historical"    : "#5A7A94",
    "forecast"      : "#F0944D",
    "ci_fill"       : "rgba(240, 148, 77, 0.14)",
    "ci_border"     : "rgba(240, 148, 77, 0.38)",
    "actual_test"   : "#5B9BD5",
    "predicted"     : "#E05C5C",
    "naive"         : "#A98FD4",
    "prophet"       : "#F0944D",
    "sarima"        : "#F5C26B",
    "xgb"           : "#4CAF7D",
    "good"          : "#4CAF7D",
    "bad"           : "#E05C5C",
    "neutral"       : "#888888",
    "page_bg"       : "#0A0A0F",
    "sidebar_bg"    : "#13131C",
    "card_bg"       : "#1C1C2E",
    "text"          : "#F2F2F2",
    "text_muted"    : "#AAAAAA",
    "divider"       : "#2A2A3E",
}

PLOTLY_TEMPLATE = {
    "light": "plotly_white",
    "dark" : "plotly_dark",
}

HEATMAP_COLORSCALE = "YlOrRd"

# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------

def get_css(theme: str) -> str:
    """
    Return a CSS string for the given theme ('light' or 'dark').
    Injected via st.markdown(unsafe_allow_html=True) at the top of each page.
    """
    c = COLOURS_LIGHT if theme == "light" else COLOURS_DARK
    return f"""
    <style>
        .stApp {{
            background-color: {c['page_bg']};
            color: {c['text']};
        }}
        section[data-testid="stSidebar"] {{
            background-color: {c['sidebar_bg']};
            border-right: 1px solid {c['divider']};
        }}
        section[data-testid="stSidebar"] * {{
            color: {c['text']};
        }}
        div[data-testid="metric-container"] {{
            background-color: {c['card_bg']};
            border: 1px solid {c['divider']};
            border-radius: 8px;
            padding: 12px 16px;
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }}
        div[data-testid="metric-container"]:hover {{
            border-color: {c['accent']};
            box-shadow: 0 0 0 2px {c['accent']}40;
        }}
        div[data-testid="stDataFrame"]:hover {{
            outline: 2px solid {c['accent']};
            border-radius: 6px;
        }}
        hr {{
            border-color: {c['divider']};
        }}
        .sidebar-section-label {{
            color: {c['text_muted']};
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 4px;
        }}
    </style>
    """


def get_colours(theme: str) -> dict:
    """Return the colour palette dict for the given theme."""
    return COLOURS_LIGHT if theme == "light" else COLOURS_DARK
