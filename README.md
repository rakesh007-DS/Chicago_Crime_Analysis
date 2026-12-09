# Chicago After Dark

Programming for Data Science · ESILV · 2026

A year of Chicago crime records, explored through statistics, spatial clustering, association rules, forecasting and weather data.

![Chicago After Dark](mj/website/media/screenshots/pixel-01-landing-page.webp)

[Final notebook](notebooks/00_integrated_analysis.ipynb) · [Demo video](mj/website/media/demo/pixel-chicago-after-dark.mp4) · [Screenshots](mj/website/media/screenshots/) · [Original dashboard proof](results/weather_dashboard/dashboard_proof.html)

## What we found

| 229,785 records | 27 OPTICS clusters | 92% rule persistence | 10.1% forecast MAPE |
|---|---|---|---|
| 511 missing coordinates removed | 15,000-record sample; exploratory | 69 of 75 rules persist | 30-day backtest |

- Theft is the most recorded category (50,120). K-Means identifies two broad regions (silhouette 0.541).
- Temperature and daily crime counts have a positive correlation (r = 0.72).
- Recorded counts are not individual risk; associations do not establish causation.

## Two dashboards

| Chicago After Dark | Original weather dashboard |
|---|---|
| Story + Explorer, maps, rules and forecast | Crime filters, density map and weather charts |
| `python -m dashboards.after_dark` | `python -m dashboards.weather` |
| [localhost:8050](http://127.0.0.1:8050) | [localhost:8060](http://127.0.0.1:8060) |

| Explorer · Prophet | Chi’s weather dashboard |
|---|---|
| ![Explorer with forecasting](mj/website/media/screenshots/pixel-08b-explorer-forecast.webp) | ![Weather dashboard](dashboards/media/weather-dashboard.webp) |

## Run locally

Python 3.12. Clone the repository and run from its root:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m dashboards.after_dark
```

Use a separate terminal with the same environment for the original dashboard. Both read the saved data; no model training is needed. Chi’s standalone app uses an offline density map by default; add `--online-map` for his original live basemap. For the notebooks, run `python -m jupyter lab`. The final notebook reruns the analyses and starts the original Dash app on port 8050 in its last cell; stop After Dark first.

## Project structure

```text
 dashboards/   Launchers for both dashboards
 data/         Frozen crime and weather CSVs
 notebooks/    Final notebook + individual analyses
 results/      Tables, maps and original dashboard proof
 mj/           Chicago After Dark implementation and handoff notebooks
 docs/         Methodology and reproducibility notes
```

## Team

| Member | Contribution |
|---|---|
| Rakesh PALLEPOGU | [Grouping, statistics, baseline K-Means](notebooks/01_exploration_and_grouping.ipynb), repository |
| Mahij Gosai | [K-Means, OPTICS, Apriori](notebooks/02_spatial_and_patterns.ipynb), [Chicago After Dark](mj/README.md) |
| Russine POUELMO NGONDIA | Exploration, [Prophet](mj/notebook/Prophet_part.ipynb), [final integration](notebooks/00_integrated_analysis.ipynb) |
| Dinh Chi NGUYEN | [Weather analysis and original Dash app](notebooks/03_weather_and_dashboard.ipynb) |

Data: [Chicago Data Portal](https://data.cityofchicago.org/Public-Safety/Crimes-One-Year-Prior-to-Present/x2n5-8w5q), frozen 26 Nov 2025 – 25 Nov 2026 (230,296 raw records); weather: [Open-Meteo](https://open-meteo.com/). [Reproducibility and limitations](docs/reproducibility.md).
