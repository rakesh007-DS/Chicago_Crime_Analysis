# Chicago Crime Analysis

A Programming for Data Science project using recorded Chicago crime events to explore geographical concentrations, frequent patterns and temporal trends.

**Dataset:** [Chicago Data Portal — Crimes, One Year Prior to Present](https://data.cityofchicago.org/api/views/x2n5-8w5q). Frozen snapshot: 26 November 2025 – 25 November 2026; 230,296 raw records, 229,785 after removing missing coordinates. All analyses use the same CSV.

## Website preview

![Chicago After Dark landing page](mj/website/media/screenshots/pixel-01-landing-page.webp)

| Crime statistics | Spatial clustering |
|---|---|
| ![Anatomy of crime](mj/website/media/screenshots/pixel-02-anatomy-of-crime.webp) | ![K-Means and OPTICS comparison](mj/website/media/screenshots/pixel-04-kmeans-optics-comparison.webp) |
| **Apriori association rules** | **Prophet forecasting** |
| ![Apriori evidence board](mj/website/media/screenshots/pixel-05-evidence-board.webp) | ![Timeline and Prophet forecast](mj/website/media/screenshots/pixel-06-timeline-and-forecast.webp) |
| **Weather analysis** | **Explorer mode** |
| ![Weather analysis](mj/website/media/screenshots/pixel-07-atmospheric-intelligence.webp) | ![Explorer mode](mj/website/media/screenshots/pixel-08-explorer-records.webp) |

[Website instructions](mj/README.md) · [All screenshots](mj/website/media/screenshots/)

## Project structure

```text
data/        Shared frozen dataset
notebooks/   Executable analyses with saved outputs
results/     Exported tables and interactive maps, grouped by analysis
docs/        Integration notes and methodology
```

## Analysis

| Component | Notebook / status |
|---|---|
| Exploration and grouping | [01_exploration_and_grouping.ipynb](notebooks/01_exploration_and_grouping.ipynb) |
| K-Means, OPTICS and Apriori | [02_spatial_and_patterns.ipynb](notebooks/02_spatial_and_patterns.ipynb) |
| Prophet forecasting | Awaiting team integration |
| Weather analysis and Dash dashboard | Awaiting team integration |

The first notebook retains the original standardized-coordinate K-Means baseline. The second uses projected metre-based coordinates and contains the updated spatial results. See [integration notes](docs/spatial_and_patterns.md) and [results](results/spatial_patterns/).

## Run locally

Python 3.12 recommended.

```bash
git clone https://github.com/rakesh007-DS/Chicago_Crime_Analysis.git
cd Chicago_Crime_Analysis
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m jupyter lab
```

Open a notebook in `notebooks/`, select the project Python kernel and run all cells. Each notebook resolves the shared CSV and output locations automatically. HTML maps need internet access for the basemap and Leaflet assets. The dataset is already included; do not download a newer rolling snapshot for comparisons.

## Integration

For new team notebooks, use the shared loader with `data/chicago_crimes.csv` when running from the repository root (or `../data/chicago_crimes.csv` from `notebooks/`). Spatial results previously in `results/mj/` now live in `results/spatial_patterns/`. The final notebook should use the current paths.

## Team

| Member | Responsibilities |
|---|---|
| Rakesh PALLEPOGU | Grouping, statistics, visualizations, original K-Means baseline, repository |
| Mahij Gosai | K-Means, OPTICS, maps, Apriori |
| Russine POUELMO NGONDIA | Exploration, Prophet, final notebook integration |
| Dinh Chi NGUYEN | Weather analysis, Dash dashboard |

## Limitations

Counts describe recorded offenses, not population-adjusted risk. Midnight may represent approximate occurrence times. OPTICS uses a reproducible sample; the cluster boundaries are exploratory. Association rules are not causal. Future forecasts concern aggregate counts, not individual crimes.

The final submission will integrate the functions into one notebook with a main block and launch the dashboard, following the instructor's requirements. This repository still contains the separate team analyses pending that integration.
