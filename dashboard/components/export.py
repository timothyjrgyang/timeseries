"""
components/export.py

Reusable export component. Renders four download buttons:
    - Visible horizon CSV
    - Visible horizon XLSX
    - Full horizon CSV
    - Full horizon XLSX

All serialisation happens in memory (BytesIO). No files are written to disk.
"""

import io
import pandas as pd
import streamlit as st


def _to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Serialise a DataFrame to UTF-8 CSV bytes."""
    return df.to_csv(index=False).encode("utf-8")


def _to_xlsx_bytes(df: pd.DataFrame) -> bytes:
    """Serialise a DataFrame to XLSX bytes via openpyxl."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Forecast")
    return buffer.getvalue()


def export_buttons(
    df_visible  : pd.DataFrame,
    df_full     : pd.DataFrame,
    filename_stem: str,
) -> None:
    """
    Render four download buttons in a 2x2 grid.

    Parameters
    ----------
    df_visible    : DataFrame containing the currently visible horizon rows
    df_full       : DataFrame containing the full horizon rows
    filename_stem : Base name for downloaded files, e.g.
                    'forecast_S01_revenue_daily'
    """
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.download_button(
            label    = "Download visible (CSV)",
            data     = _to_csv_bytes(df_visible),
            file_name= f"{filename_stem}_visible.csv",
            mime     = "text/csv",
            key      = f"{filename_stem}_visible_csv",
        )

    with col2:
        st.download_button(
            label    = "Download visible (XLSX)",
            data     = _to_xlsx_bytes(df_visible),
            file_name= f"{filename_stem}_visible.xlsx",
            mime     = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key      = f"{filename_stem}_visible_xlsx",
        )

    with col3:
        st.download_button(
            label    = "Download full forecast (CSV)",
            data     = _to_csv_bytes(df_full),
            file_name= f"{filename_stem}_full.csv",
            mime     = "text/csv",
            key      = f"{filename_stem}_full_csv",
        )

    with col4:
        st.download_button(
            label    = "Download full forecast (XLSX)",
            data     = _to_xlsx_bytes(df_full),
            file_name= f"{filename_stem}_full.xlsx",
            mime     = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key      = f"{filename_stem}_full_xlsx",
        )
