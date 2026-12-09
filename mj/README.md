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
| **Prophet forecast** | **Weather analysis** |
| ![Timeline & forecast](website/media/screenshots/pixel-06-timeline-and-forecast.webp) | ![Weather](website/media/screenshots/pixel-07-atmospheric-intelligence.webp) |
| **Explorer mode** | **Explorer forecast** |
| ![Explorer](website/media/screenshots/pixel-08-explorer-records.webp) | ![Forecast](website/media/screenshots/pixel-08b-explorer-forecast.webp) |

[All screenshots](website/media/screenshots/) · [Final integrated status](website/media/screenshots/pixel-13-explorer-status.webp)

## How to use my work

```text
mj/
├── notebook/    My executed spatial clustering and Apriori notebook
├── website/     Dash application, assets and showcase media
└── README.md
```

### Run the notebook

The dashboard and final integrated notebook are available on `main`. From the repository root, using Python 3.12:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m jupyter lab
```

Open [spatial_and_patterns.ipynb](notebook/spatial_and_patterns.ipynb) and select Run All. If you already have the project environment, just install the requirements and reuse it.

This is a handoff copy of the [shared notebook](../notebooks/02_spatial_and_patterns.ipynb). It reads `data/chicago_crimes.csv` and writes fresh exports to `mj/notebook/generated/` (ignored by Git), so the shared results are not overwritten.

The final combined notebook reuses these function definitions and calls `run_spatial_and_patterns(crimes, out=...)` with the group's cleaned DataFrame and an agreed output directory. The function returns the results as a dictionary. The existing validated exports are already in [results/spatial_patterns](../results/spatial_patterns/).

### Run the website

From the repository root, with the same environment activated:

```bash
python -m mj.website.app
```

Open [http://127.0.0.1:8050](http://127.0.0.1:8050). Story Mode is for the presentation, Explorer Mode is for checking individual charts and changing filters.

To launch it from the final notebook, with the repository root on the Python import path:

```python
from mj.website.app import run_dashboard

run_dashboard()
```

The website uses the shared crime CSV, weather CSV, existing spatial exports and Russine's Prophet forecast handoff under `mj/website/data/`. It does not modify the shared files. The clustering and Apriori sections have a fixed data scope; date and crime-type filters do not retrain the algorithms.

## Other team contributions

The website also includes Rakesh PALLEPOGU's crime grouping and statistics, Dinh Chi NGUYEN's weather analysis (excluding the two incomplete days), and Russine POUELMO NGONDIA's Prophet forecast of city-wide daily counts.

The forecast uses Russine's `Prophet_part.ipynb` export: a handoff copy lives at [`website/data/prophet_forecast.csv`](website/data/prophet_forecast.csv) with [`metrics.json`](website/data/metrics.json) (MAE 58.2 records/day, MAPE 10.1% on a 30-day backtest, trained on the preceding 333 days; the final model uses all 363 complete days). Columns are `ds`, `yhat`, `yhat_lower`, `yhat_upper`. The story timeline and Explorer Forecast panel show the observed history (red), uncertainty band (mustard) and point forecast (navy). The model is city-wide on complete days only — Explorer crime-type and ward filters do not change it. A notebook copy is in [`notebook/Prophet_part.ipynb`](notebook/Prophet_part.ipynb). The Prophet notebook is preserved as supplied; to rerun it, install `prophet` and point its CSV input at the shared `data/chicago_crimes.csv`. Russine's [final combined notebook](../notebooks/00_integrated_analysis.ipynb) is integrated on main. The dashboard checks its saved execution evidence when displaying the status. The website keeps the supplied Prophet CSV and its matching saved metrics together; a fresh fit with a different library version may give slightly different values. In Explorer, filtered daily series include zero-count days within the chosen calendar range.

The map shows recorded crime concentrations, not neighbourhood risk. The association rules and weather correlations do not establish causation.

Data: [Chicago Data Portal](https://data.cityofchicago.org/Public-Safety/Crimes-One-Year-Prior-to-Present/x2n5-8w5q), frozen snapshot 26 Nov 2025 – 25 Nov 2026; weather from Open-Meteo via Chi's notebook. City and ward boundaries are from the Chicago Data Portal (qqq8-j68g, p293-wvbd).

To run the dashboard regression checks from the repository root: `python -m unittest discover -s mj/website/tests -v`.
