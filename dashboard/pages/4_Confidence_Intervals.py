"""
pages/4_Confidence_Intervals.py

Module 4 — Confidence Interval Analysis

Three sections:
  1. Interval width over forecast horizon — shows widening uncertainty
  2. Coverage rate table — actual vs 80% target per series
  3. Planning scenarios — Conservative / Expected / Optimistic bands

Export on Section 3 (scenario bands contain forecast data).
"""

import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import (
    HORIZONS, CONFIDENCE_LEVEL, TARGET_LABELS, TARGET_UNITS, get_css,
)
from data.loader import get_forecast_for, load_evaluation
from components.charts import ci_width_chart, scenario_bands_chart
from components.tables import ci_coverage_table, colour_coverage_gap
from components.export import export_buttons

st.set_page_config(
    page_title = "Confidence Intervals",
    page_icon  = None,
    layout     = "wide",
)

theme    = st.session_state.get("theme", "light")
st.markdown(get_css(theme), unsafe_allow_html=True)

store_id = st.session_state.get("store_id")
target   = st.session_state.get("target", "revenue")

if not store_id:
    st.warning("No store selected. Use the sidebar to select a store.")
    st.stop()

st.title("Confidence Interval Analysis")
st.write(
    f"Store: {store_id}   |   "
    f"Target: {TARGET_LABELS[target]}   |   "
    f"Confidence: {int(CONFIDENCE_LEVEL * 100)}%"
)
st.divider()

eval_df = load_evaluation()

# ---------------------------------------------------------------------------
# Section 1 — Interval width over horizon
# ---------------------------------------------------------------------------

st.subheader("Forecast Uncertainty Width Over Horizon")
st.write(
    "How forecast uncertainty grows as the horizon extends. "
    "A widening curve is expected — it reflects accumulated uncertainty. "
    "A flat line may indicate a miscalibrated model."
)

tab_daily, tab_hourly = st.tabs(["Daily", "Hourly"])

for gran, tab in [("daily", tab_daily), ("hourly", tab_hourly)]:
    with tab:
        horizon = st.slider(
            label     = f"Horizon ({gran})",
            min_value = 1,
            max_value = HORIZONS[gran],
            value     = HORIZONS[gran],
            key       = f"ci_width_slider_{gran}",
        )

        fc_df = get_forecast_for(store_id, gran, target)

        if fc_df.empty:
            st.info(f"No {gran} forecast available.")
            continue

        fig = ci_width_chart(fc_df, gran, target, horizon, theme)
        st.plotly_chart(fig, use_container_width=True)

        fc_slice = fc_df.iloc[:horizon]
        unit     = TARGET_UNITS[target]
        col1, col2, col3 = st.columns(3)
        col1.metric("Min width",  f"{unit} {fc_slice['interval_w'].min():,.2f}")
        col2.metric("Mean width", f"{unit} {fc_slice['interval_w'].mean():,.2f}")
        col3.metric("Max width",  f"{unit} {fc_slice['interval_w'].max():,.2f}")

st.divider()

# ---------------------------------------------------------------------------
# Section 2 — Coverage rate table
# ---------------------------------------------------------------------------

st.subheader(f"Coverage Rate vs {int(CONFIDENCE_LEVEL * 100)}% Target")
st.write(
    f"What proportion of held-out test actuals fell inside the stated "
    f"{int(CONFIDENCE_LEVEL * 100)}% prediction interval. "
    "Gap = Actual minus Target. "
    "Negative gap means the interval is too narrow (overconfident). "
    "Positive gap means the interval is too wide (over-conservative)."
)

ci_table = ci_coverage_table(eval_df, store_id)

if ci_table.empty:
    st.info("No coverage data available for this store.")
else:
    styled = (
        ci_table.style
        .applymap(
            lambda v: colour_coverage_gap(v, theme),
            subset=["Gap"],
        )
        .format({
            "Target (%)": "{:.0f}",
            "Actual (%)": "{:.1f}",
            "Gap"       : "{:+.1f}",
            "Mean Width": "{:,.2f}",
        })
    )
    st.dataframe(styled, use_container_width=True, hide_index=True)

st.divider()

# ---------------------------------------------------------------------------
# Section 3 — Planning scenarios
# ---------------------------------------------------------------------------

st.subheader("Planning Scenarios")
st.write(
    "The forecast bounds labelled for operational use. "
    "Use the Conservative scenario for minimum stock planning. "
    "Use the Optimistic scenario for maximum demand preparation."
)

tab2_daily, tab2_hourly = st.tabs(["Daily", "Hourly"])

for gran, tab in [("daily", tab2_daily), ("hourly", tab2_hourly)]:
    with tab:
        horizon2 = st.slider(
            label     = f"Horizon ({gran})",
            min_value = 1,
            max_value = HORIZONS[gran],
            value     = HORIZONS[gran],
            key       = f"scenario_slider_{gran}",
        )

        fc_df = get_forecast_for(store_id, gran, target)

        if fc_df.empty:
            st.info(f"No {gran} forecast available.")
            continue

        fig = scenario_bands_chart(fc_df, gran, target, horizon2, theme)
        st.plotly_chart(fig, use_container_width=True)

        fc_slice = fc_df.iloc[:horizon2]
        unit     = TARGET_UNITS[target]
        col1, col2, col3 = st.columns(3)
        col1.metric(
            "Conservative total",
            f"{unit} {fc_slice['lower_80'].sum():,.0f}",
            help="Cumulative lower bound.",
        )
        col2.metric(
            "Expected total",
            f"{unit} {fc_slice['forecast'].sum():,.0f}",
            help="Point forecast total.",
        )
        col3.metric(
            "Optimistic total",
            f"{unit} {fc_slice['upper_80'].sum():,.0f}",
            help="Cumulative upper bound.",
        )

        # Export
        st.write("Export scenario forecast:")
        export_buttons(
            df_visible   = fc_slice,
            df_full      = fc_df,
            filename_stem= f"scenarios_{store_id}_{target}_{gran}",
        )
