"""
components/tables.py

DataFrame formatting and Pandas Styler functions for the dashboard.
All functions are pure: (DataFrame, ...) -> DataFrame or Styler.
No st.* calls. Pages call st.dataframe(format_*(df)).
"""

import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import MODEL_LABELS, TARGET_LABELS, GRAN_LABELS, get_colours


# ---------------------------------------------------------------------------
# Column rename maps — shared across table functions
# ---------------------------------------------------------------------------

_EVAL_RENAME = {
    "store_id"       : "Store",
    "gran"           : "Granularity",
    "target"         : "Target",
    "model"          : "Model",
    "mae"            : "MAE",
    "rmse"           : "RMSE",
    "smape"          : "sMAPE (%)",
    "naive_mae"      : "Naive MAE",
    "beats_baseline" : "Beats Baseline",
    "coverage_pct"   : "Coverage (%)",
    "mean_width"     : "Mean CI Width",
    "coverage_gap"   : "Coverage Gap",
}

_CI_RENAME = {
    "gran"        : "Granularity",
    "target"      : "Target",
    "model"       : "Model",
    "target_pct"  : "Target (%)",
    "coverage_pct": "Actual (%)",
    "coverage_gap": "Gap",
    "mean_width"  : "Mean Width",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _apply_labels(df: pd.DataFrame) -> pd.DataFrame:
    """Map internal keys to display labels in model, target, gran columns."""
    df = df.copy()
    if "model"  in df.columns:
        df["model"]  = df["model"].map(MODEL_LABELS).fillna(df["model"])
    if "target" in df.columns:
        df["target"] = df["target"].map(TARGET_LABELS).fillna(df["target"])
    if "gran"   in df.columns:
        df["gran"]   = df["gran"].map(GRAN_LABELS).fillna(df["gran"])
    return df


# ---------------------------------------------------------------------------
# Model selection summary — Page 3
# ---------------------------------------------------------------------------

def model_selection_summary(
    selection_df : pd.DataFrame,
    eval_df      : pd.DataFrame,
    store_id     : str,
) -> pd.DataFrame:
    """
    Compact model selection table for one store.
    Merges selection and evaluation data.
    Returns a formatted DataFrame for st.dataframe().
    """
    sel = selection_df[selection_df["store_id"] == store_id].copy()
    ev  = eval_df[eval_df["store_id"] == store_id][
        ["gran", "target", "mae", "rmse", "smape",
         "beats_baseline", "coverage_pct"]
    ].copy()

    merged = sel.merge(ev, on=["gran", "target"], how="left")
    merged = _apply_labels(merged)

    rename = {
        "gran"           : "Granularity",
        "target"         : "Target",
        "winning_model"  : "Winning Model",
        "mae"            : "MAE",
        "rmse"           : "RMSE",
        "smape"          : "sMAPE (%)",
        "beats_baseline" : "Beats Baseline",
        "coverage_pct"   : "Coverage (%)",
    }
    merged = merged.rename(columns=rename)

    for col in ["MAE", "RMSE", "sMAPE (%)"]:
        if col in merged.columns:
            merged[col] = merged[col].round(2)
    if "Coverage (%)" in merged.columns:
        merged["Coverage (%)"] = merged["Coverage (%)"].round(1)

    cols = [c for c in rename.values() if c in merged.columns]
    return merged[cols].reset_index(drop=True)


# ---------------------------------------------------------------------------
# CI coverage table — Page 4
# ---------------------------------------------------------------------------

def ci_coverage_table(
    eval_df  : pd.DataFrame,
    store_id : str,
) -> pd.DataFrame:
    """
    Coverage rate table for one store.
    Shows target coverage (80%) vs actual coverage and the gap.
    """
    df = eval_df[eval_df["store_id"] == store_id][
        ["gran", "target", "model", "coverage_pct", "mean_width", "coverage_gap"]
    ].copy()

    df["target_pct"] = 80.0
    df = _apply_labels(df)
    df = df.rename(columns=_CI_RENAME)

    for col in ["Actual (%)", "Gap"]:
        if col in df.columns:
            df[col] = df[col].round(1)
    if "Mean Width" in df.columns:
        df["Mean Width"] = df["Mean Width"].round(2)

    cols = [c for c in _CI_RENAME.values() if c in df.columns]
    return df[cols].reset_index(drop=True)


# ---------------------------------------------------------------------------
# Styler colour functions — applied via df.style.applymap()
# ---------------------------------------------------------------------------

def colour_beats_baseline(val, theme: str = "light") -> str:
    """Green for True, red for False."""
    c = get_colours(theme)
    if val is True:
        return f"background-color: {c['good']}22; color: {c['good']}; font-weight: bold"
    if val is False:
        return f"background-color: {c['bad']}22; color: {c['bad']}; font-weight: bold"
    return ""


def colour_coverage_gap(val, theme: str = "light") -> str:
    """
    Green for gap within +/-5 (well-calibrated).
    Purple for gap > +5 (over-conservative).
    Red for gap < -5 (overconfident).
    """
    c = get_colours(theme)
    try:
        v = float(val)
        if abs(v) <= 5:
            return f"color: {c['good']}"
        if v > 5:
            return f"color: {c['naive']}"
        return f"color: {c['bad']}"
    except (TypeError, ValueError):
        return ""
