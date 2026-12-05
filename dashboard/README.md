# Chicago After Dark

![Chicago After Dark](website/media/screenshots/pixel-01-landing-page.webp)

**Mahij Gosai — Programming for Data Science, ESILV**

This folder contains my part of the Chicago Crime Analysis project. I worked on K-Means, OPTICS, Apriori and the interactive maps. I also built the new pixel-art dashboard so we can present everyone's results from the same website instead of switching between notebooks during the demo.

## My work

| Analysis | What I did |
|---|---|
| K-Means | Projected the coordinates into metres and compared cluster counts. The selected model has 2 clusters and a silhouette score of 0.541, using all 229,785 cleaned records. |
| OPTICS | Compared density-based settings on a reproducible sample of 15,000 records. The selected extraction has 27 clusters, with 71.6% assigned and 28.4% noise. Its negative silhouette means the result is exploratory. |
| Apriori | Found 678 frequent itemsets and retained 75 association rules. I checked them on a later period; 69 met the same thresholds. |
| Website | Built Story and Explorer modes, scroll animations, interactive maps, the K-Means/OPTICS comparison, an evidence board for Apriori and analytical filters. |

The notebook contains the code, charts, results and observations. The website reads saved results rather than rerunning the models each time a filter changes.

## Preview

[Watch the 59-second demo](website/media/demo/pixel-chicago-after-dark.mp4)

| Spatial analysis | Association rules |
|---|---|
| ![Cluster comparison](website/media/screenshots/pixel-04-kmeans-optics-comparison.webp) | ![Apriori evidence board](website/media/screenshots/pixel-05-evidence-board.webp) |
| **Weather analysis** | **Explorer mode** |
| ![Weather](website/media/screenshots/pixel-07-atmospheric-intelligence.webp) | ![Explorer](website/media/screenshots/pixel-08-explorer-records.webp) |

[All screenshots](website/media/screenshots/)

## How to use my work

```text
dashboard/
├── notebook/    My executed spatial clustering and Apriori notebook
├── website/     Dash application, assets and showcase media
└── README.md
```

### Run the notebook

Use the `feature/chicago-after-dark` branch to test my work before it is integrated into the main project. From the repository root, using Python 3.12:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r dashboard/website/requirements.txt
python -m jupyter lab
```

Open [spatial_and_patterns.ipynb](notebook/spatial_and_patterns.ipynb) and select Run All. If you already have the project environment, just install the requirements and reuse it.

This is a handoff copy of the [shared notebook](../notebooks/02_spatial_and_patterns.ipynb). It reads `data/chicago_crimes.csv` and writes fresh exports to `dashboard/notebook/generated/` (ignored by Git), so the shared results are not overwritten.

For the final combined notebook, reuse the function definitions and call `run_spatial_and_patterns(crimes, out=...)` with the group's cleaned DataFrame and an agreed output directory. The function returns the results as a dictionary. The existing validated exports are already in [results/spatial_patterns](../results/spatial_patterns/).

### Run the website

From the repository root, with the same environment activated:

```bash
python -m dashboard.website.app
```

Open [http://127.0.0.1:8050](http://127.0.0.1:8050). Story Mode is for the presentation, Explorer Mode is for checking individual charts and changing filters.

To launch it from the final notebook, with the repository root on the Python import path:

```python
from dashboard.website.app import run_dashboard

run_dashboard()
```

The website uses the shared crime CSV, weather CSV and existing spatial exports. It does not modify them. The clustering and Apriori sections have a fixed data scope; date and crime-type filters do not retrain the algorithms.

## Other team contributions

The website also includes Rakesh PALLEPOGU's crime grouping and statistics, and Dinh Chi NGUYEN's weather analysis (excluding the two incomplete days). Russine POUELMO NGONDIA's Prophet forecasting and final notebook integration are still pending in the version available to this branch.

For the forecast, the website expects `results/forecasting/forecast.csv` with `ds`, `yhat`, `yhat_lower` and `yhat_upper`. An optional `metrics.json` in the same folder can provide MAE, RMSE, MAPE and the forecast horizon. Until the export exists, the forecast section is marked as under development.

The map shows recorded crime concentrations, not neighbourhood risk. The association rules and weather correlations do not establish causation.

Data: [Chicago Data Portal](https://data.cityofchicago.org/Public-Safety/Crimes-One-Year-Prior-to-Present/x2n5-8w5q), frozen snapshot 26 Nov 2025 – 25 Nov 2026; weather from Open-Meteo via Chi's notebook. City and ward boundaries are from the Chicago Data Portal (qqq8-j68g, p293-wvbd).
