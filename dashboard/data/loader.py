"""
data/loader.py

All data loading and transformation functions for the dashboard.

Rules:
- Every function reading from disk is decorated with @st.cache_data.
- All joins, pivots, and groupby operations happen here.
- Pages and components receive clean, pre-shaped data — no transforms elsewhere.
- Functions are pure with respect to their arguments; session state is
  read by pages, not by loaders.
"""

import glob
import os
import pandas as pd
import streamlit as st
import sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import PATHS, HISTORICAL_PATH, GRANS


# ---------------------------------------------------------------------------
# Raw file loaders
# ---------------------------------------------------------------------------

@st.cache_data
def load_forecasts() -> pd.DataFrame:
    return pd.read_csv(PATHS["forecasts"], parse_dates=["datetime"])


@st.cache_data
def load_test_predictions() -> pd.DataFrame:
    return pd.read_csv(PATHS["test_preds"], parse_dates=["datetime"])


@st.cache_data
def load_evaluation() -> pd.DataFrame:
    return pd.read_csv(PATHS["evaluation"])


@st.cache_data
def load_cv_results() -> pd.DataFrame:
    return pd.read_csv(PATHS["cv_results"])


@st.cache_data
def load_model_selection() -> pd.DataFrame:
    return pd.read_csv(PATHS["selection"])


@st.cache_data
def load_historical(store_id: str, gran: str) -> pd.DataFrame:
    """
    Load Stage 4 aggregated series for one store and granularity.
    Returns a DataFrame with DatetimeIndex and columns [revenue, units_sold].
    """
    path = HISTORICAL_PATH.format(store_id=store_id, gran=gran)
    return pd.read_csv(path, parse_dates=["datetime"], index_col="datetime")


# ---------------------------------------------------------------------------
# Derived views — called by pages, shaped here
# ---------------------------------------------------------------------------

@st.cache_data
def get_store_ids() -> list:
    """Sorted list of unique store IDs from the forecast file."""
    return sorted(load_forecasts()["store_id"].unique().tolist())


@st.cache_data
def get_forecast_for(store_id: str, gran: str, target: str) -> pd.DataFrame:
    """
    Forecast rows for one store x granularity x target.
    Columns: datetime, forecast, lower_80, upper_80, interval_w, model.
    Sorted by datetime ascending.
    """
    df = load_forecasts()
    mask = (
        (df["store_id"] == store_id) &
        (df["gran"]     == gran)     &
        (df["target"]   == target)
    )
    return df.loc[mask].sort_values("datetime").reset_index(drop=True)


@st.cache_data
def get_cv_mean_mae(store_id: str, gran: str, target: str) -> pd.DataFrame:
    """
    Mean CV metrics per model for one store x gran x target.
    Columns: model, mae, rmse, mape, smape.
    """
    df = load_cv_results()
    mask = (
        (df["store_id"] == store_id) &
        (df["gran"]     == gran)     &
        (df["target"]   == target)
    )
    return (
        df.loc[mask]
        .groupby("model")[["mae", "rmse", "mape", "smape"]]
        .mean()
        .round(4)
        .reset_index()
    )


@st.cache_data
def get_test_predictions_for(
    store_id: str, gran: str, target: str
) -> pd.DataFrame:
    """
    Test set predictions for one store x gran x target.
    Columns: datetime, actual, predicted, lower, upper, naive.
    """
    df = load_test_predictions()
    mask = (
        (df["store_id"] == store_id) &
        (df["gran"]     == gran)     &
        (df["target"]   == target)
    )
    return df.loc[mask].sort_values("datetime").reset_index(drop=True)


@st.cache_data
def get_evaluation_for(store_id: str) -> pd.DataFrame:
    """All evaluation rows for one store across grans and targets."""
    df = load_evaluation()
    return df[df["store_id"] == store_id].reset_index(drop=True)


@st.cache_data
def build_heatmap_matrix(store_id: str, target: str) -> pd.DataFrame:
    """
    Hour x weekday mean demand matrix for the historical heatmap.
    Rows: hours 0-23. Columns: weekdays 0-6 (Mon-Sun).
    Values: mean of target at that hour x weekday combination.
    """
    df = load_historical(store_id, "hourly")[[target]].copy()
    df["hour"]    = df.index.hour
    df["weekday"] = df.index.weekday

    matrix = (
        df.groupby(["hour", "weekday"])[target]
        .mean()
        .unstack("weekday")
        .fillna(0)
    )
    # Guarantee all 7 columns exist even if some weekdays have no data
    for col in range(7):
        if col not in matrix.columns:
            matrix[col] = 0.0

    return matrix[[0, 1, 2, 3, 4, 5, 6]]
