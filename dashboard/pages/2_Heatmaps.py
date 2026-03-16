"""
pages/2_Heatmaps.py

Module 2 — Hourly Demand Heatmap

Two views toggled by a radio button:
  - Historical: hour x weekday mean demand over the full 6-month history
  - Future: 48-hour forecast mapped to Day 1/Day 2 x Hour grid

Export available on the future view (forecast rows only).
"""

import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import TARGET_LABELS, TARGET_UNITS, get_css
from data.loader import build_heatmap_matrix, get_forecast_for
from components.charts import historical_heatmap, future_heatmap
from components.export import export_buttons

st.set_page_config(
    page_title = "Hourly Heatmap",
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

st.title("Hourly Demand Heatmap")
st.write(
    f"Store: {store_id}   |   Target: {TARGET_LABELS[target]}"
)
st.divider()

# ---------------------------------------------------------------------------
# View toggle
# ---------------------------------------------------------------------------

view = st.radio(
    label      = "View",
    options    = ["Historical pattern", "48-hour forecast"],
    horizontal = True,
    key        = "heatmap_view",
    help       = (
        "Historical: mean demand per hour and weekday over 6 months. "
        "48-hour forecast: model predictions for the next 48 hours."
    ),
)

st.divider()

# ---------------------------------------------------------------------------
# Historical view
# ---------------------------------------------------------------------------

if view == "Historical pattern":
    matrix = build_heatmap_matrix(store_id, target)
    fig    = historical_heatmap(matrix, target, theme)
    st.plotly_chart(fig, use_container_width=True)

    st.write(
        "Each cell shows mean demand at that hour of the day on that day of the week. "
        "Darker cells indicate higher average demand."
    )

    # Top 3 demand slots
    # Assign column names explicitly after stack().reset_index() —
    # always produces exactly 3 columns regardless of axis names in matrix.
    flat = matrix.stack().reset_index()
    flat.columns = ["Hour", "Weekday", "Value"]
    day_map  = {0: "Mon", 1: "Tue", 2: "Wed", 3: "Thu", 4: "Fri", 5: "Sat", 6: "Sun"}
    flat["Weekday"] = flat["Weekday"].map(day_map)
    flat["Hour"]    = flat["Hour"].apply(lambda h: f"{h:02d}:00")
    top3            = flat.nlargest(3, "Value").reset_index(drop=True)

    unit = TARGET_UNITS[target]
    st.write("Top 3 demand time slots:")
    cols = st.columns(3)
    for i, row in top3.iterrows():
        cols[i].metric(
            label = f"{row['Weekday']} {row['Hour']}",
            value = f"{unit} {row['Value']:,.0f}",
        )

# ---------------------------------------------------------------------------
# Future heatmap view
# ---------------------------------------------------------------------------

else:
    fc_df = get_forecast_for(store_id, "hourly", target)

    if fc_df.empty:
        st.info("No hourly forecast available for this store and target.")
    else:
        fig = future_heatmap(fc_df, target, theme)
        st.plotly_chart(fig, use_container_width=True)

        st.write(
            "Each cell shows the point forecast for that hour on Day 1 or Day 2. "
            "Compare the pattern with the historical view to confirm seasonal structure."
        )

        # Peak hour per day
        fc_df["hour"] = fc_df["datetime"].dt.hour
        dates         = fc_df["datetime"].dt.date.unique()
        unit          = TARGET_UNITS[target]

        st.write("Peak forecast hour:")
        cols = st.columns(min(len(dates), 2))
        for i, date in enumerate(sorted(dates)[:2]):
            day_rows = fc_df[fc_df["datetime"].dt.date == date]
            peak_row = day_rows.loc[day_rows["forecast"].idxmax()]
            cols[i].metric(
                label = f"Day {i + 1} peak",
                value = f"{peak_row['datetime'].strftime('%H:%M')}",
                delta = f"{unit} {peak_row['forecast']:,.0f}",
            )

        # Export
        st.write("Export 48-hour forecast:")
        export_buttons(
            df_visible   = fc_df,
            df_full      = fc_df,
            filename_stem= f"heatmap_{store_id}_{target}_hourly",
        )
