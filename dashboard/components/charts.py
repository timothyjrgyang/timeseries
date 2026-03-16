"""
components/charts.py

Plotly figure builder functions. All functions are pure:
    (data, parameters) -> go.Figure

No st.* calls inside any function. Pages call st.plotly_chart(fig).
Theme is passed as a parameter — chart functions do not read session state.
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import (
    TARGET_LABELS, TARGET_UNITS, MODEL_LABELS,
    DAY_LABELS, HOUR_LABELS, HEATMAP_COLORSCALE,
    CONFIDENCE_LEVEL, PLOTLY_TEMPLATE, get_colours,
)


# ---------------------------------------------------------------------------
# Forecast chart — Page 1
# ---------------------------------------------------------------------------

def forecast_chart(
    history    : pd.Series,
    forecast_df: pd.DataFrame,
    gran       : str,
    target     : str,
    horizon    : int,
    theme      : str,
) -> go.Figure:
    """
    Historical context + point forecast + CI band.

    Parameters
    ----------
    history     : pd.Series with DatetimeIndex
    forecast_df : columns [datetime, forecast, lower_80, upper_80]
    gran        : 'daily' or 'hourly'
    target      : 'revenue' or 'units_sold'
    horizon     : number of forecast steps to display
    theme       : 'light' or 'dark'
    """
    c      = get_colours(theme)
    fc     = forecast_df.iloc[:horizon]
    label  = TARGET_LABELS[target]
    unit   = TARGET_UNITS[target]
    period = "days" if gran == "daily" else "hours"
    tmpl   = PLOTLY_TEMPLATE[theme]

    # CI band — built by concatenating upper then reversed lower
    ci_x = pd.concat([fc["datetime"], fc["datetime"].iloc[::-1]])
    ci_y = pd.concat([fc["upper_80"], fc["lower_80"].iloc[::-1]])

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x             = history.index,
        y             = history.values,
        mode          = "lines",
        name          = "Historical",
        line          = dict(color=c["historical"], width=1.5),
        hovertemplate = (
            f"<b>%{{x|%b %d %H:%M}}</b><br>"
            f"Actual {label}: {unit} %{{y:,.2f}}"
            "<extra></extra>"
        ),
    ))

    fig.add_trace(go.Scatter(
        x         = ci_x,
        y         = ci_y,
        fill      = "toself",
        fillcolor = c["ci_fill"],
        line      = dict(color=c["ci_border"], width=0.5),
        name      = f"{int(CONFIDENCE_LEVEL * 100)}% CI",
        hoverinfo = "skip",
    ))

    fig.add_trace(go.Scatter(
        x             = fc["datetime"],
        y             = fc["forecast"],
        mode          = "lines",
        name          = "Forecast",
        line          = dict(color=c["forecast"], width=2),
        hovertemplate = (
            f"<b>%{{x|%b %d %H:%M}}</b><br>"
            f"Forecast: {unit} %{{y:,.2f}}<br>"
            f"Lower 80%: {unit} " + "%{customdata[0]:,.2f}<br>"
            f"Upper 80%: {unit} " + "%{customdata[1]:,.2f}<br>"
            f"CI Width: {unit} " + "%{customdata[2]:,.2f}"
            "<extra></extra>"
        ),
        customdata = fc[["lower_80", "upper_80", "interval_w"]].values,
    ))

    fig.add_vline(
        x                   = fc["datetime"].iloc[0].timestamp() * 1000,
        line_width          = 1,
        line_dash           = "dot",
        line_color          = c["neutral"],
        annotation_text     = "Forecast start",
        annotation_position = "top right",
        annotation_font_size= 11,
    )

    fig.update_layout(
        title      = f"{label} Forecast — Next {horizon} {period}",
        xaxis_title= "Date" if gran == "daily" else "Datetime",
        yaxis_title= f"{label} ({unit})",
        hovermode  = "x unified",
        legend     = dict(orientation="h", y=-0.15),
        margin     = dict(t=50, b=60, l=60, r=20),
        height     = 420,
        template   = tmpl,
    )
    return fig


# ---------------------------------------------------------------------------
# Heatmaps — Page 2
# ---------------------------------------------------------------------------

def historical_heatmap(
    matrix: pd.DataFrame,
    target: str,
    theme : str,
) -> go.Figure:
    """
    Hour x weekday mean historical demand heatmap.
    Rows: hours 0-23. Columns: Mon-Sun.
    """
    label = TARGET_LABELS[target]
    unit  = TARGET_UNITS[target]
    tmpl  = PLOTLY_TEMPLATE[theme]

    fig = go.Figure(data=go.Heatmap(
        z             = matrix.values,
        x             = DAY_LABELS,
        y             = HOUR_LABELS,
        colorscale    = HEATMAP_COLORSCALE,
        colorbar      = dict(title=f"Mean {label}"),
        hovertemplate = (
            "Day: %{x}<br>Hour: %{y}<br>"
            f"Mean {label}: {unit} %{{z:,.2f}}<extra></extra>"
        ),
    ))

    fig.update_layout(
        title      = f"Mean Historical {label} by Hour and Day of Week",
        xaxis_title= "Day of Week",
        yaxis_title= "Hour of Day",
        yaxis      = dict(autorange="reversed"),
        height     = 520,
        margin     = dict(t=50, b=50, l=80, r=20),
        template   = tmpl,
    )
    return fig


def future_heatmap(
    forecast_df: pd.DataFrame,
    target     : str,
    theme      : str,
) -> go.Figure:
    """
    48-hour forecast mapped to a 2 x 24 grid (Day 1 / Day 2 x hours).
    """
    label = TARGET_LABELS[target]
    unit  = TARGET_UNITS[target]
    tmpl  = PLOTLY_TEMPLATE[theme]

    df        = forecast_df.copy()
    df["hour"]= pd.to_datetime(df["datetime"]).dt.hour
    dates     = pd.to_datetime(df["datetime"]).dt.date
    unique_dates = dates.unique()
    date_map  = {d: f"Day {i+1}" for i, d in enumerate(sorted(unique_dates))}
    df["day"] = dates.map(date_map)

    matrix = (
        df.pivot_table(
            index   = "day",
            columns = "hour",
            values  = "forecast",
            aggfunc = "first",
        )
        .reindex([f"Day {i+1}" for i in range(len(unique_dates))])
    )

    fig = go.Figure(data=go.Heatmap(
        z             = matrix.values,
        x             = HOUR_LABELS,
        y             = matrix.index.tolist(),
        colorscale    = HEATMAP_COLORSCALE,
        colorbar      = dict(title=f"Forecast {label}"),
        hovertemplate = (
            "Hour: %{x}<br>%{y}<br>"
            f"{label}: {unit} %{{z:,.2f}}<extra></extra>"
        ),
    ))

    fig.update_layout(
        title      = f"48-Hour {label} Forecast by Hour",
        xaxis_title= "Hour of Day",
        height     = 260,
        margin     = dict(t=50, b=50, l=80, r=20),
        template   = tmpl,
    )
    return fig


# ---------------------------------------------------------------------------
# Model comparison bar chart — Page 3
# ---------------------------------------------------------------------------

def cv_comparison_chart(
    cv_mean_df: pd.DataFrame,
    gran      : str,
    target    : str,
    theme     : str,
) -> go.Figure:
    """
    Bar chart of mean CV MAE per model.
    One bar per model, height = mean MAE across 5 folds.
    """
    c     = get_colours(theme)
    label = TARGET_LABELS[target]
    tmpl  = PLOTLY_TEMPLATE[theme]
    df    = cv_mean_df.copy()

    df["model_label"]  = df["model"].map(MODEL_LABELS).fillna(df["model"])
    df["bar_colour"]   = df["model"].map({
        "prophet": c["prophet"],
        "sarima" : c["sarima"],
        "xgb"    : c["xgb"],
    }).fillna(c["neutral"])

    fig = go.Figure(go.Bar(
        x             = df["model_label"],
        y             = df["mae"],
        marker_color  = df["bar_colour"].tolist(),
        text          = df["mae"].round(2),
        textposition  = "outside",
        hovertemplate = "%{x}<br>Mean CV MAE: %{y:,.4f}<extra></extra>",
    ))

    fig.update_layout(
        title      = f"CV Mean MAE — {gran.title()} {label}",
        xaxis_title= "Model",
        yaxis_title= "Mean MAE (5 folds)",
        height     = 360,
        margin     = dict(t=50, b=50, l=60, r=20),
        template   = tmpl,
        showlegend = False,
    )
    return fig


# ---------------------------------------------------------------------------
# Test set actual vs predicted — Page 3
# ---------------------------------------------------------------------------

def test_actual_vs_predicted(
    test_df: pd.DataFrame,
    gran   : str,
    target : str,
    theme  : str,
) -> go.Figure:
    """
    Actual vs predicted on held-out test set with CI band and naive baseline.
    """
    c     = get_colours(theme)
    label = TARGET_LABELS[target]
    unit  = TARGET_UNITS[target]
    tmpl  = PLOTLY_TEMPLATE[theme]

    ci_x = pd.concat([test_df["datetime"], test_df["datetime"].iloc[::-1]])
    ci_y = pd.concat([test_df["upper"],    test_df["lower"].iloc[::-1]])

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x         = ci_x,
        y         = ci_y,
        fill      = "toself",
        fillcolor = c["ci_fill"],
        line      = dict(color=c["ci_border"], width=0.5),
        name      = f"{int(CONFIDENCE_LEVEL * 100)}% CI",
        hoverinfo = "skip",
    ))

    fig.add_trace(go.Scatter(
        x             = test_df["datetime"],
        y             = test_df["naive"],
        mode          = "lines",
        name          = "Seasonal Naive",
        line          = dict(color=c["naive"], width=1.2, dash="dot"),
        hovertemplate = (
            f"<b>%{{x|%b %d}}</b><br>"
            f"Naive baseline: {unit} %{{y:,.2f}}"
            "<extra></extra>"
        ),
    ))

    fig.add_trace(go.Scatter(
        x             = test_df["datetime"],
        y             = test_df["actual"],
        mode          = "lines+markers",
        name          = "Actual",
        line          = dict(color=c["actual_test"], width=1.5),
        marker        = dict(size=4),
        hovertemplate = (
            f"<b>%{{x|%b %d}}</b><br>"
            f"Actual: {unit} %{{y:,.2f}}<br>"
            f"Error vs predicted: {unit} " + "%{customdata:,.2f}"
            "<extra></extra>"
        ),
        customdata = (test_df["actual"] - test_df["predicted"]).values,
    ))

    fig.add_trace(go.Scatter(
        x             = test_df["datetime"],
        y             = test_df["predicted"],
        mode          = "lines+markers",
        name          = "Predicted",
        line          = dict(color=c["predicted"], width=1.5),
        marker        = dict(size=4, symbol="x"),
        hovertemplate = (
            f"<b>%{{x|%b %d}}</b><br>"
            f"Predicted: {unit} %{{y:,.2f}}<br>"
            f"Lower 80%: {unit} " + "%{customdata[0]:,.2f}<br>"
            f"Upper 80%: {unit} " + "%{customdata[1]:,.2f}"
            "<extra></extra>"
        ),
        customdata = test_df[["lower", "upper"]].values,
    ))

    fig.update_layout(
        title      = f"Test Set: Actual vs Predicted — {gran.title()} {label}",
        xaxis_title= "Date",
        yaxis_title= f"{label} ({unit})",
        hovermode  = "x unified",
        legend     = dict(orientation="h", y=-0.18),
        height     = 400,
        margin     = dict(t=50, b=70, l=60, r=20),
        template   = tmpl,
    )
    return fig


# ---------------------------------------------------------------------------
# CI width chart — Page 4
# ---------------------------------------------------------------------------

def ci_width_chart(
    forecast_df: pd.DataFrame,
    gran       : str,
    target     : str,
    horizon    : int,
    theme      : str,
) -> go.Figure:
    """
    Area line chart of CI width over forecast steps.
    Widening curve indicates growing uncertainty with horizon.
    """
    c      = get_colours(theme)
    label  = TARGET_LABELS[target]
    unit   = TARGET_UNITS[target]
    period = "Day" if gran == "daily" else "Hour"
    tmpl   = PLOTLY_TEMPLATE[theme]
    fc     = forecast_df.iloc[:horizon].copy()
    fc["step"] = range(1, len(fc) + 1)

    fig = go.Figure(go.Scatter(
        x             = fc["step"],
        y             = fc["interval_w"],
        mode          = "lines+markers",
        line          = dict(color=c["forecast"], width=2),
        marker        = dict(size=4),
        fill          = "tozeroy",
        fillcolor     = c["ci_fill"],
        hovertemplate = f"{period} %{{x}}<br>Width: {unit} %{{y:,.2f}}<extra></extra>",
    ))

    fig.update_layout(
        title      = f"Forecast Uncertainty Width — {gran.title()} {label}",
        xaxis_title= f"Forecast {period}",
        yaxis_title= f"CI Width ({unit})",
        height     = 340,
        margin     = dict(t=50, b=50, l=60, r=20),
        template   = tmpl,
        showlegend = False,
    )
    return fig


# ---------------------------------------------------------------------------
# Scenario bands chart — Page 4
# ---------------------------------------------------------------------------

def scenario_bands_chart(
    forecast_df: pd.DataFrame,
    gran       : str,
    target     : str,
    horizon    : int,
    theme      : str,
) -> go.Figure:
    """
    Three labelled scenario lines: Conservative / Expected / Optimistic.
    CI band rendered as a fill between lower_80 and upper_80.
    """
    c      = get_colours(theme)
    label  = TARGET_LABELS[target]
    unit   = TARGET_UNITS[target]
    tmpl   = PLOTLY_TEMPLATE[theme]
    fc     = forecast_df.iloc[:horizon]

    ci_x = pd.concat([fc["datetime"], fc["datetime"].iloc[::-1]])
    ci_y = pd.concat([fc["upper_80"], fc["lower_80"].iloc[::-1]])

    scenarios = [
        ("upper_80", "Optimistic",   c["good"],    "solid", 1.4),
        ("forecast", "Expected",     c["forecast"], "solid", 2.0),
        ("lower_80", "Conservative", c["bad"],      "solid", 1.4),
    ]

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x         = ci_x,
        y         = ci_y,
        fill      = "toself",
        fillcolor = c["ci_fill"],
        line      = dict(color="rgba(0,0,0,0)"),
        showlegend= False,
        hoverinfo = "skip",
    ))

    for col, name, colour, dash, width in scenarios:
        fig.add_trace(go.Scatter(
            x             = fc["datetime"],
            y             = fc[col],
            mode          = "lines",
            name          = name,
            line          = dict(color=colour, width=width, dash=dash),
            hovertemplate = (
                f"<b>%{{x|%b %d}}</b><br>"
                f"{name}: {unit} %{{y:,.2f}}"
                "<extra></extra>"
            ),
        ))

    fig.update_layout(
        title      = f"Planning Scenarios — {gran.title()} {label}",
        xaxis_title= "Date",
        yaxis_title= f"{label} ({unit})",
        hovermode  = "x unified",
        legend     = dict(orientation="h", y=-0.18),
        height     = 380,
        margin     = dict(t=50, b=70, l=60, r=20),
        template   = tmpl,
    )
    return fig
