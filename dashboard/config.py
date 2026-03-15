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
    "historical"    : "#2C6FAC",
    "forecast"      : "#D4620A",
    "ci_fill"       : "rgba(212, 98, 10, 0.12)",
    "ci_border"     : "rgba(212, 98, 10, 0.35)",
    "actual_test"   : "#2C6FAC",
    "predicted"     : "#B83232",
    "naive"         : "#7B5EA7",
    "prophet"       : "#2C6FAC",
    "sarima"        : "#D4620A",
    "xgb"           : "#2E8B57",
    "good"          : "#2E8B57",
    "bad"           : "#B83232",
    "neutral"       : "#888888",
    "page_bg"       : "#FFFFFF",
    "sidebar_bg"    : "#F5F5F5",
    "text"          : "#1A1A1A",
    "divider"       : "#DDDDDD",
}

COLOURS_DARK = {
    "historical"    : "#5B9BD5",
    "forecast"      : "#F0944D",
    "ci_fill"       : "rgba(240, 148, 77, 0.15)",
    "ci_border"     : "rgba(240, 148, 77, 0.40)",
    "actual_test"   : "#5B9BD5",
    "predicted"     : "#E05C5C",
    "naive"         : "#A98FD4",
    "prophet"       : "#5B9BD5",
    "sarima"        : "#F0944D",
    "xgb"           : "#4CAF7D",
    "good"          : "#4CAF7D",
    "bad"           : "#E05C5C",
    "neutral"       : "#AAAAAA",
    "page_bg"       : "#0E1117",
    "sidebar_bg"    : "#1A1D23",
    "text"          : "#FAFAFA",
    "divider"       : "#333333",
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
    Targets Streamlit's root app container and sidebar.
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
        }}
        section[data-testid="stSidebar"] * {{
            color: {c['text']};
        }}
        hr {{
            border-color: {c['divider']};
        }}
    </style>
    """


def get_colours(theme: str) -> dict:
    """Return the colour palette dict for the given theme."""
    return COLOURS_LIGHT if theme == "light" else COLOURS_DARK
