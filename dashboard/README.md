# Sales Forecast Dashboard

Multi-store time series forecasting dashboard built with Streamlit.
Displays 14-day daily and 48-hour hourly forecasts for revenue and units sold
across three coffee chain stores, with model comparison and CI analysis.

---

## Requirements

Python 3.10 or later.

```
streamlit>=1.32.0
pandas>=2.0.0
numpy>=1.26.0
plotly>=5.19.0
openpyxl>=3.1.0
```

No model libraries are required at runtime. Forecasts are pre-generated
by the pipeline and served from CSV files.

---

## Local Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## Data Setup

Place the following pipeline output files in the data/ directory
before running the dashboard:

```
data/
    stage_9_all_forecasts.csv
    stage_8_predictions.csv
    stage_8_evaluation.csv
    stage_7_cv_results.csv
    stage_7_model_selection.csv
    stage_4_{store_id}_daily.csv      one per store
    stage_4_{store_id}_hourly.csv     one per store
```

Store IDs are discovered automatically from filenames.
No hardcoded store IDs in any source file.

---

## Deployment — Streamlit Community Cloud

1. Place all data/ CSVs in the repository.
2. Push the dashboard/ directory to a GitHub repository.
3. Go to share.streamlit.io and connect the GitHub account.
4. Set the main file path to app.py.
5. Set Python version to 3.10.
6. Deploy. requirements.txt is read automatically.

No secrets or environment variables are required.

---

## Live Refresh Constraint

The auto-refresh mechanism clears the data cache every 5 minutes
and re-reads CSV files from disk. On Streamlit Community Cloud,
files are served from the committed repository. Updated CSVs will
only be reflected after a new commit triggers a redeployment.

For true live data refresh without redeployment, replace the CSV
sources in data/loader.py with reads from external storage
(AWS S3, Google Cloud Storage, or Supabase) and update
requirements.txt accordingly. The loader function signatures
and caching approach remain unchanged.

---

## File Structure

```
dashboard/
    app.py                          Entry point, sidebar, session state,
                                    polling refresh, landing page
    config.py                       All constants: paths, colours, labels,
                                    CSS, horizons, refresh interval
    requirements.txt
    .streamlit/
        config.toml                 headless=true, base theme
    data/
        loader.py                   Cached data loading and derived views
        stage_9_all_forecasts.csv
        stage_8_predictions.csv
        stage_8_evaluation.csv
        stage_7_cv_results.csv
        stage_7_model_selection.csv
        stage_4_{store_id}_daily.csv
        stage_4_{store_id}_hourly.csv
    components/
        charts.py                   Plotly figure builders (pure functions)
        tables.py                   DataFrame formatters and Styler functions
        export.py                   CSV and XLSX download button renderer
    pages/
        1_Forecast_Charts.py        14-day daily and 48-hour hourly forecasts
        2_Heatmaps.py               Historical and 48-hour demand heatmaps
        3_Model_Comparison.py       CV comparison and test set evaluation
        4_Confidence_Intervals.py   CI width, coverage, and scenario planning
```

---

## Pages

| Page | Contents |
|---|---|
| Forecast Charts | Daily and hourly forecasts with CI band, horizon slider, export |
| Hourly Heatmap | Historical hour x weekday demand matrix and 48-hour forecast grid |
| Model Comparison | CV MAE comparison, selection table, test set actual vs predicted |
| Confidence Intervals | CI width over horizon, coverage rate table, planning scenarios with export |
