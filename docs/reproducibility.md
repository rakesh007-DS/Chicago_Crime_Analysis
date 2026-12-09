# Reproducibility

All four analyses use `data/chicago_crimes.csv` (frozen snapshot, 230,296 rows; 229,785 with coordinates). Do not download a newer rolling snapshot for comparisons. The weather CSV is saved locally. The first and last dates are incomplete; the weather and forecast analyses use the 363 complete days.

## Notebooks

- `notebooks/00_integrated_analysis.ipynb` is Russine's final combined notebook, moved from `POUELMO_notebook.ipynb` without changing its contents. Run the analysis cells; the last cell launches the original dashboard on port 8050. Stop the extended app first. Rerunning writes new outputs under `results/`, including `results/forecasting/` and `results/dashboard/`.
- `notebooks/01_exploration_and_grouping.ipynb` is Rakesh's original grouping and K-Means baseline.
- `notebooks/02_spatial_and_patterns.ipynb` is Mahij's spatial and Apriori notebook. [Methodology](spatial_and_patterns.md).
- `notebooks/03_weather_and_dashboard.ipynb` is Chi's original notebook. Run it from the `notebooks/` directory; its paths are relative to that directory. Its Dash cell uses port 8060.
- `mj/notebook/Prophet_part.ipynb` is Russine's supplied original handoff. To rerun it, point its CSV input at `data/chicago_crimes.csv` relative to the notebook working directory. `mj/notebook/spatial_and_patterns.ipynb` is an isolated handoff copy, with outputs in the ignored `mj/notebook/generated/` directory.

## Dashboards

`python -m dashboards.after_dark` launches the extended app on 8050. The legacy `python -m mj.website.app` command remains valid. `python -m dashboards.weather` launches Chi's original app on 8060. Its functions and callback are extracted from Chi's notebook. The standalone launcher defaults to an offline 400 m density grid for reliable display; use `python -m dashboards.weather --online-map` for Chi's original density layer and external basemap. It loads the two frozen CSVs. The original notebook and `results/weather_dashboard/dashboard_proof.html` remain unchanged. The online-map option needs internet and WebGL; the default map and saved proof work offline.

The extended website reads the validated spatial exports and Russine's original paired forecast CSV and metrics, not newly generated model outputs. Prophet retraining with a different library version may yield slightly different metrics or intervals. The saved handoff has MAE 58.2 and MAPE 10.1%; the local audit with Prophet 1.5.0 yielded 58.0 and 10.0%. The final 30-day backtest trained on 333 days, and the final fit used 363 complete days.

## Checks

`python -m unittest discover -s mj/website/tests -v`

Counts are recorded events, not population-adjusted risk. Midnight can represent a default occurrence time. OPTICS uses a reproducible 15,000-record sample; its boundaries are exploratory. Association rule persistence is not prediction accuracy. Temperature correlation does not imply causation. The Prophet forecast is city-wide, not a prediction of individual incidents. One year is too short to estimate annual seasonality reliably.
