"""
app.py

Dashboard entry point.

Responsibilities:
  - Page configuration (must be first st call)
  - Session state initialisation
  - Global sidebar: store selector, target toggle, theme toggle,
    refresh status and controls
  - Polling refresh loop (every 5 minutes)
  - Landing page content
"""

import time
import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(__file__))
from config import TARGET_LABELS, REFRESH_INTERVAL, get_css
from data.loader import get_store_ids

# ---------------------------------------------------------------------------
# Page configuration — must be the first Streamlit call
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title            = "Sales Forecast Dashboard",
    page_icon             = None,
    layout                = "wide",
    initial_sidebar_state = "expanded",
)

# ---------------------------------------------------------------------------
# Session state defaults — initialised once on first load
# ---------------------------------------------------------------------------

def _init_state():
    store_ids = get_store_ids()
    defaults = {
        "store_id"    : store_ids[0] if store_ids else None,
        "target"      : "revenue",
        "theme"       : "light",
        "auto_refresh": True,
        "last_refresh": time.time(),
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

_init_state()

# ---------------------------------------------------------------------------
# Apply theme CSS
# ---------------------------------------------------------------------------

st.markdown(get_css(st.session_state["theme"]), unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Polling refresh logic
# ---------------------------------------------------------------------------

if st.session_state["auto_refresh"]:
    elapsed = time.time() - st.session_state["last_refresh"]
    if elapsed >= REFRESH_INTERVAL:
        st.cache_data.clear()
        st.session_state["last_refresh"] = time.time()
        st.rerun()

# ---------------------------------------------------------------------------
# Global sidebar
# All pages read from session_state — they do not redeclare these widgets.
# ---------------------------------------------------------------------------

with st.sidebar:
    st.title("Controls")
    st.divider()

    # -- Store --
    st.markdown('<p class="sidebar-section-label">Store</p>', unsafe_allow_html=True)
    store_ids = get_store_ids()
    selected_store = st.selectbox(
        label            = "Store",
        options          = store_ids,
        index            = store_ids.index(st.session_state["store_id"])
                           if st.session_state["store_id"] in store_ids else 0,
        key              = "_store_selector",
        label_visibility = "collapsed",
        help             = "Select a store. All pages update on change.",
    )
    st.session_state["store_id"] = selected_store

    st.divider()

    # -- Target --
    st.markdown('<p class="sidebar-section-label">Forecast Target</p>', unsafe_allow_html=True)
    units_on = st.toggle(
        label = "Units Sold",
        value = st.session_state["target"] == "units_sold",
        key   = "_target_toggle",
        help  = "Off = Revenue. On = Units Sold.",
    )
    st.session_state["target"] = "units_sold" if units_on else "revenue"
    st.caption("Units Sold" if units_on else "Revenue")

    st.divider()

    # -- Appearance --
    st.markdown('<p class="sidebar-section-label">Appearance</p>', unsafe_allow_html=True)
    dark_mode = st.toggle(
        label = "Dark mode",
        value = st.session_state["theme"] == "dark",
        key   = "_theme_toggle",
    )
    st.session_state["theme"] = "dark" if dark_mode else "light"

    st.divider()

    # -- Data --
    st.markdown('<p class="sidebar-section-label">Data</p>', unsafe_allow_html=True)
    last_dt = time.strftime(
        "%H:%M:%S", time.localtime(st.session_state["last_refresh"])
    )
    st.caption(f"Last refreshed: {last_dt}")

    if st.button("Refresh now", key="_refresh_now"):
        st.cache_data.clear()
        st.session_state["last_refresh"] = time.time()
        st.rerun()

    st.session_state["auto_refresh"] = st.toggle(
        label = "Auto-refresh (5 min)",
        value = st.session_state["auto_refresh"],
        key   = "_auto_refresh_toggle",
    )

    st.divider()
    st.caption(
        "6-month sales data | "
        "Models: Prophet, SARIMA, XGBoost | "
        "80% CI"
    )

# ---------------------------------------------------------------------------
# Landing page
# ---------------------------------------------------------------------------

st.title("Sales Forecast Dashboard")
st.write(
    "Production forecasts from a nine-stage time series pipeline "
    "trained on coffee chain transaction data."
)
st.divider()

st.write("Navigate using the sidebar pages:")

col1, col2 = st.columns(2)
with col1:
    st.markdown("**Forecast Charts**")
    st.write("14-day daily and 48-hour hourly forecasts with confidence intervals.")

    st.markdown("**Hourly Heatmap**")
    st.write("Intraday demand patterns and 48-hour forecast grid.")

with col2:
    st.markdown("**Model Comparison**")
    st.write("Cross-validation results, model selection, test set accuracy.")

    st.markdown("**Confidence Intervals**")
    st.write("Uncertainty analysis, coverage rates, and planning scenarios.")

st.divider()

col_a, col_b, col_c = st.columns(3)
col_a.metric("Active Store",  f"Store {st.session_state['store_id']}")
col_b.metric("Target",        TARGET_LABELS[st.session_state["target"]])
col_c.metric("Daily Horizon", "14 days")
