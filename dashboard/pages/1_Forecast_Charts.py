"""
pages/1_Forecast_Charts.py

Module 1 — Sales Forecast Charts

Displays:
  - Daily forecast: 14-day point forecast + CI band over 60-day historical context
  - Hourly forecast: 48-hour point forecast + CI band over 14-day historical context

Horizon sliders filter the pre-generated forecast rows from stage_9_all_forecasts.csv.
No model is called at runtime.

Export: four download buttons per chart (visible/full x CSV/XLSX).
"""

import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import (
    HORIZONS, CONTEXT_ROWS, TARGET_LABELS, TARGET_UNITS, get_css,
)
from data.loader import get_forecast_for, load_historical
from components.charts import forecast_chart
from components.export import export_buttons

st.set_page_config(
    page_title = "Forecast Charts",
    page_icon  = None,
    layout     = "wide",
)

# Apply theme
theme = st.session_state.get("theme", "light")
st.markdown(get_css(theme), unsafe_allow_html=True)

store_id = st.session_state.get("store_id")
target   = st.session_state.get("target", "revenue")

if not store_id:
    st.warning("No store selected. Use the sidebar to select a store.")
    st.stop()

st.title("Forecast Charts")
st.write(
    f"Store: {store_id}   |   "
    f"Target: {TARGET_LABELS[target]}   |   "
    f"Confidence: 80%"
)
st.divider()

# ---------------------------------------------------------------------------
# Daily forecast
# ---------------------------------------------------------------------------

st.subheader("Daily Forecast")

daily_horizon = st.slider(
    label     = "Daily forecast horizon (days)",
    min_value = 1,
    max_value = HORIZONS["daily"],
    value     = HORIZONS["daily"],
    step      = 1,
    key       = "daily_horizon_slider",
    help      = "Filter how many forecast days are displayed and exported.",
)

daily_fc   = get_forecast_for(store_id, "daily", target)
daily_hist = load_historical(store_id, "daily")[target].iloc[-CONTEXT_ROWS["daily"]:]

if daily_fc.empty:
    st.info("No daily forecast available for this selection.")
else:
    fig = forecast_chart(
        history     = daily_hist,
        forecast_df = daily_fc,
        gran        = "daily",
        target      = target,
        horizon     = daily_horizon,
        theme       = theme,
    )
    st.plotly_chart(fig, use_container_width=True)

    # Summary metrics
    fc_slice = daily_fc.iloc[:daily_horizon]
    unit     = TARGET_UNITS[target]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Forecast period",     f"{daily_horizon} days")
    col2.metric("Expected total",      f"{unit} {fc_slice['forecast'].sum():,.0f}")
    col3.metric("Peak day",            fc_slice.loc[
                                           fc_slice["forecast"].idxmax(), "datetime"
                                       ].strftime("%a %b %d"))
    col4.metric("Mean CI width",       f"{unit} {fc_slice['interval_w'].mean():,.2f}")

    # Export
    st.write("Export daily forecast:")
    export_buttons(
        df_visible   = fc_slice,
        df_full      = daily_fc,
        filename_stem= f"forecast_{store_id}_{target}_daily",
    )

st.divider()

# ---------------------------------------------------------------------------
# Hourly forecast
# ---------------------------------------------------------------------------

st.subheader("Hourly Forecast")

hourly_horizon = st.slider(
    label     = "Hourly forecast horizon (hours)",
    min_value = 1,
    max_value = HORIZONS["hourly"],
    value     = HORIZONS["hourly"],
    step      = 1,
    key       = "hourly_horizon_slider",
    help      = "Filter how many forecast hours are displayed and exported.",
)

hourly_fc   = get_forecast_for(store_id, "hourly", target)
hourly_hist = load_historical(store_id, "hourly")[target].iloc[-CONTEXT_ROWS["hourly"]:]

if hourly_fc.empty:
    st.info("No hourly forecast available for this selection.")
else:
    fig = forecast_chart(
        history     = hourly_hist,
        forecast_df = hourly_fc,
        gran        = "hourly",
        target      = target,
        horizon     = hourly_horizon,
        theme       = theme,
    )
    st.plotly_chart(fig, use_container_width=True)

    fc_slice = hourly_fc.iloc[:hourly_horizon]
    unit     = TARGET_UNITS[target]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Forecast period",   f"{hourly_horizon} hours")
    col2.metric("Expected total",    f"{unit} {fc_slice['forecast'].sum():,.0f}")
    col3.metric("Peak hour",         fc_slice.loc[
                                         fc_slice["forecast"].idxmax(), "datetime"
                                     ].strftime("%a %b %d %H:%M"))
    col4.metric("Mean CI width",     f"{unit} {fc_slice['interval_w'].mean():,.2f}")

    # Export
    st.write("Export hourly forecast:")
    export_buttons(
        df_visible   = fc_slice,
        df_full      = hourly_fc,
        filename_stem= f"forecast_{store_id}_{target}_hourly",
    )
