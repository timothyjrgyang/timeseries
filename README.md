# Coffee Chain Sales Forecasting Pipeline and Dashboard

End-to-end time series forecasting pipeline and Streamlit dashboard
for a multi-store coffee chain. Forecasts revenue and units sold on
daily (14-day) and hourly (48-hour) horizons across three stores.

---

## Repository Structure

```
/
    .gitignore
    README.md
    notebooks/
        stage_1_timestamp_reconstruction.ipynb
        stage_2_feature_derivation.ipynb
        stage_3_store_partitioning.ipynb
        stage_4_aggregation.ipynb
        stage_5_eda.ipynb
        stage_6_splits_and_cv.ipynb
        stage_7_model_training.ipynb
        stage_8_evaluation.ipynb
        stage_9_production_forecasting.ipynb
    dashboard/
        app.py
        config.py
        requirements.txt
        README.md
        .streamlit/
            config.toml
        data/
            loader.py
            stage_1_output.csv
            stage_2_output.csv
            stage_3_store_{store_id}.csv
            stage_4_{store_id}_daily.csv
            stage_4_{store_id}_hourly.csv
            stage_5_eda_summary.csv
            stage_6_{store_id}_{gran}_train.csv
            stage_6_{store_id}_{gran}_test.csv
            stage_6_cv_folds_{store_id}_{gran}.csv
            stage_7_cv_results.csv
            stage_7_model_selection.csv
            stage_8_evaluation.csv
            stage_8_predictions.csv
            stage_9_{store_id}_{gran}_forecast.csv
            stage_9_all_forecasts.csv
        components/
            charts.py
            tables.py
            export.py
        pages/
            1_Forecast_Charts.py
            2_Heatmaps.py
            3_Model_Comparison.py
            4_Confidence_Intervals.py
```

---

## Pipeline Overview

Nine stages transform raw transaction data into production forecasts.

| Stage | Notebook | Output |
|---|---|---|
| 1 | stage_1_timestamp_reconstruction | stage_1_output.csv |
| 2 | stage_2_feature_derivation | stage_2_output.csv |
| 3 | stage_3_store_partitioning | stage_3_store_{id}.csv x 3 |
| 4 | stage_4_aggregation | stage_4_{id}_{gran}.csv x 6 |
| 5 | stage_5_eda | stage_5_eda_summary.csv |
| 6 | stage_6_splits_and_cv | train/test/fold CSVs x 18 |
| 7 | stage_7_model_training | cv_results, model_selection CSVs |
| 8 | stage_8_evaluation | evaluation, predictions CSVs |
| 9 | stage_9_production_forecasting | forecast CSVs x 7 |

### Models

- Prophet (Meta)
- SARIMA via statsmodels
- XGBoost

### Targets

- Revenue (transaction_qty x unit_price)
- Units Sold (transaction_qty)

---

## Dashboard

See dashboard/README.md for setup and deployment instructions.

Quick start:

```bash
cd dashboard
pip install -r requirements.txt
streamlit run app.py
```

Deploy to Streamlit Community Cloud:
1. Push this repository to GitHub.
2. Go to share.streamlit.io.
3. Connect the repository.
4. Set main file to dashboard/app.py.
5. Deploy.

---

## What Is Not in This Repository

| File | Reason | Location |
|---|---|---|
| sales_data.csv | Raw business data | Local machine only |
| *.pkl | Model artefacts not needed by dashboard | Local machine only |

To regenerate model files, run the pipeline notebooks in order
from stage_1 through stage_9 with the raw sales_data.csv available locally.
All pipeline outputs committed here are reproducible from that run.

---

## Dependencies

Pipeline notebooks require:

```
pandas
numpy
matplotlib
statsmodels
prophet
xgboost
lightgbm
scikit-learn
pmdarima
joblib
```

Dashboard requires only:

```
streamlit>=1.32.0
pandas>=2.0.0
numpy>=1.26.0
plotly>=5.19.0
openpyxl>=3.1.0
```
