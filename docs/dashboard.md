# Dashboard integration

CHICAGO / AFTER DARK lives in `dashboard/`. It reads the frozen CSV and existing exports only; it never retrains a model.

## Launching from the final notebook

```python
from dashboard.app import run_dashboard

if __name__ == "__main__":
    run_dashboard()          # http://127.0.0.1:8050, port and debug are optional arguments
```

Run it from the repository root so `dashboard` is importable. From the terminal, use `python -m dashboard.app`.

## Inputs

| Input | Used for |
|---|---|
| `data/chicago_crimes.csv` | Every count, rate, map and filter (loaded once, cached) |
| `results/spatial_patterns/*.csv`, `summary.json` | K-Means, OPTICS, Apriori and all their statistics |
| `data/chicago_weather.csv` | The daily weather join (Open-Meteo archive, 365 days) |
| `dashboard/assets/geo/*.geojson` | Official city and ward boundaries (Chicago Data Portal) |

`python -m dashboard.build_reference_data` re-downloads the boundaries and the weather. It is only needed if those files are missing.

## Prophet forecast contract

Until these files exist, chapter 05 and the Forecast panel show the forecast as under development and draw no predicted values:

- `results/forecasting/forecast.csv` with Prophet's columns `ds, yhat, yhat_lower, yhat_upper` (daily, aggregate counts).
- `results/forecasting/metrics.json` (optional), for example `{"mae": …, "rmse": …, "mape": …, "horizon_days": …}`.

When the CSV is present, the observed timeline shows the forecast line and its interval, and the metrics appear as given. Nothing is computed or estimated by the dashboard.

## Weather

`dashboard/weather.py` keeps Dinh Chi NGUYEN's functions from `feature/chi-dashboard`, with attribution. His original outputs came from a different data snapshot, so the dashboard recomputes them on the frozen CSV. Because the two edge days are partial, the correlation is reported both with and without them.
