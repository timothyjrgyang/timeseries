"""
pages/3_Model_Comparison.py

Module 3 — Model Selection and Comparison

Three sections:
  1. Model selection summary table — winning model and key metrics per series
  2. CV mean MAE bar chart — all three models compared across 5 folds
  3. Test set actual vs predicted — winning model on the held-out test window

No export on this page — evaluation metrics are pipeline diagnostics,
not operational forecast outputs.
"""

import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import TARGET_LABELS, get_css
from data.loader import (
    load_model_selection,
    load_evaluation,
    get_cv_mean_mae,
    get_test_predictions_for,
    get_evaluation_for,
)
from components.charts import cv_comparison_chart, test_actual_vs_predicted
from components.tables import (
    model_selection_summary,
    colour_beats_baseline,
    colour_coverage_gap,
)

st.set_page_config(
    page_title = "Model Comparison",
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

st.title("Model Selection and Comparison")
st.write(
    f"Store: {store_id}   |   Target: {TARGET_LABELS[target]}"
)
st.divider()

# ---------------------------------------------------------------------------
# Load data shared across all three sections
# ---------------------------------------------------------------------------

sel_df  = load_model_selection()
eval_df = load_evaluation()

# ---------------------------------------------------------------------------
# Section 1 — Model selection summary
# ---------------------------------------------------------------------------

st.subheader("Model Selection Summary")
st.write(
    "Winning model per granularity and target, selected by lowest mean CV MAE. "
    "Beats Baseline compares the winning model against the seasonal naive benchmark."
)

summary = model_selection_summary(sel_df, eval_df, store_id)

if summary.empty:
    st.info("No selection data available for this store.")
else:
    styled = (
        summary.style
        .applymap(
            lambda v: colour_beats_baseline(v, theme),
            subset=["Beats Baseline"],
        )
        .applymap(
            lambda v: colour_coverage_gap(v, theme),
            subset=["Coverage (%)"],
        )
        .format({
            "MAE"         : "{:,.2f}",
            "RMSE"        : "{:,.2f}",
            "sMAPE (%)"   : "{:.1f}",
            "Coverage (%)": "{:.1f}",
        })
    )
    st.dataframe(styled, use_container_width=True, hide_index=True)

st.divider()

# ---------------------------------------------------------------------------
# Section 2 — CV model comparison
# ---------------------------------------------------------------------------

st.subheader("Cross-Validation Model Comparison")
st.write(
    "Mean MAE across 5 expanding-window CV folds for all three models. "
    "Lower is better."
)

tab_daily, tab_hourly = st.tabs(["Daily", "Hourly"])

for gran, tab in [("daily", tab_daily), ("hourly", tab_hourly)]:
    with tab:
        cv_df = get_cv_mean_mae(store_id, gran, target)

        if cv_df.empty:
            st.info(f"No CV data available for {gran}.")
            continue

        fig = cv_comparison_chart(cv_df, gran, target, theme)
        st.plotly_chart(fig, use_container_width=True)

        # Raw CV metrics table below the chart
        display_df = cv_df.copy()
        display_df["model"] = display_df["model"].map(
            {"prophet": "Prophet", "sarima": "SARIMA", "xgb": "XGBoost"}
        ).fillna(display_df["model"])
        display_df.columns = [
            c.upper() if c != "model" else "Model"
            for c in display_df.columns
        ]
        st.dataframe(
            display_df.style.format({
                "MAE"  : "{:,.4f}",
                "RMSE" : "{:,.4f}",
                "MAPE" : "{:.2f}",
                "SMAPE": "{:.2f}",
            }),
            use_container_width=True,
            hide_index=True,
        )

st.divider()

# ---------------------------------------------------------------------------
# Section 3 — Test set actual vs predicted
# ---------------------------------------------------------------------------

st.subheader("Held-Out Test Set: Actual vs Predicted")
st.write(
    "The winning model's predictions on the Stage 6 sealed test set. "
    "The model never saw this data during training or cross-validation. "
    "The seasonal naive baseline is shown as a dotted line."
)

tab2_daily, tab2_hourly = st.tabs(["Daily", "Hourly"])

for gran, tab in [("daily", tab2_daily), ("hourly", tab2_hourly)]:
    with tab:
        test_df = get_test_predictions_for(store_id, gran, target)
        ev_rows = eval_df[
            (eval_df["store_id"] == store_id) &
            (eval_df["gran"]     == gran)     &
            (eval_df["target"]   == target)
        ]

        if test_df.empty:
            st.info(f"No test predictions for {gran}.")
            continue

        fig = test_actual_vs_predicted(test_df, gran, target, theme)
        st.plotly_chart(fig, use_container_width=True)

        if not ev_rows.empty:
            r = ev_rows.iloc[0]
            col1, col2, col3, col4, col5 = st.columns(5)
            col1.metric("Model",        str(r.get("model", "")).title())
            col2.metric("MAE",          f"{r['mae']:,.2f}")
            col3.metric("RMSE",         f"{r['rmse']:,.2f}")
            col4.metric("sMAPE",        f"{r['smape']:.1f}%")
            col5.metric(
                "Beats Baseline",
                "Yes" if r.get("beats_baseline") else "No",
            )
