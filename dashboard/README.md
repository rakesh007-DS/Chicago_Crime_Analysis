# CHICAGO / AFTER DARK

![CHICAGO AFTER DARK — Pixel detective edition](media/screenshots/pixel-01-landing-page.webp)

**One city. One year. A story hidden in the data.**

An investigation through 229,785 recorded crime records. CHICAGO / AFTER DARK is the interactive dashboard for our Programming for Data Science project at ESILV. It turns one frozen year of Chicago Data Portal records into a scroll-driven story, then opens every result in an analyst's explorer. Every number on screen is computed from the shared CSV or read from the notebook exports in `results/`. Nothing is retrained in the browser, and nothing still in progress is presented as finished.

Everything for the dashboard lives in this folder. It reads the shared `data/`, `notebooks/` and `results/` and never writes to them.

## Demo

[Watch the earlier demo (MP4, 59 s)](media/demo/chicago-after-dark.mp4). This recording shows the previous visual design; the screenshot gallery below shows the current pixel-art edition.

## Gallery

| | |
|---|---|
| ![Landing page](media/screenshots/pixel-01-landing-page.webp) | ![Anatomy of crime](media/screenshots/pixel-02-anatomy-of-crime.webp) |
| **01 The city speaks.** Illustrated Chicago skyline and the four data detectives. | **02 Anatomy of crime.** Selecting a type redraws every chart in the chapter. |
| ![Hidden geography](media/screenshots/pixel-03-hidden-geography.webp) | ![K-Means and OPTICS](media/screenshots/pixel-04-kmeans-optics-comparison.webp) |
| **03 The hidden geography.** Six scroll stages on one pinned map. | **K-Means and OPTICS** behind a draggable divider, with synchronised cameras. |
| ![Evidence board](media/screenshots/pixel-05-evidence-board.webp) | ![Timeline](media/screenshots/pixel-06-timeline-and-forecast-status.webp) |
| **04 Connecting the evidence.** Apriori rules as a directed evidence board. | **05 Beyond the present.** The observed year; the forecast is marked as not yet delivered. |
| ![Weather](media/screenshots/pixel-07-atmospheric-intelligence.webp) | ![Explorer](media/screenshots/pixel-08-explorer-records.webp) |
| **06 Atmospheric intelligence.** Chi's weather results on complete days. | **07 The intelligence centre.** Explorer Mode. |
| ![Filtered explorer](media/screenshots/pixel-09-explorer-filtered.webp) | ![Explorer clusters](media/screenshots/pixel-10-explorer-clusters.webp) |
| Filters and presets, with a ward choropleth. | Cluster inspector with fixed-scope labels. |

<p align="center"><img src="media/screenshots/pixel-11-mobile-experience.webp" alt="Mobile layout" width="300"></p>

## Features

**Story Mode** (default) is seven chapters driven by scroll, with GSAP ScrollTrigger motion.

1. **The city speaks.** A 3–5 second opening sequence shown once per session (skip with the button, Esc, a click or a scroll). It draws the official boundary and lights 3,422 cells of 400 m.
2. **Anatomy of crime.** Top types, a 24-hour clock, a day × hour heatmap, monthly rates per complete day, arrest and domestic shares, locations, wards and beats. All of these cross-filter by type.
3. **The hidden geography.** A pinned map with six stages: density, the UTM 16N metre grid, K-Means, OPTICS, OPTICS noise and a split-screen comparison. It includes cluster selection with verified statistics and a full section on limitations.
4. **Connecting the evidence.** 75 Apriori rules on an evidence board that keeps antecedent → consequent direction. Support, confidence and lift thresholds, search, a persisted-only toggle, a case file per rule and an accessible table.
5. **Beyond the present.** The daily record and a calendar view. The Prophet forecast is shown as under development, with its file contract.
6. **Atmospheric intelligence.** Dinh Chi NGUYEN's weather results (temperature, rain and snow against daily counts), with restrained rain and snow effects. Correlation is kept separate from causation.
7. **The intelligence centre.** The summary of findings, the status of every analysis and the team.

**Explorer Mode** has date presets, type and ward filters, KPIs, a density or ward map, daily and hourly views, cluster and rule panels, weather, sources and an aggregate CSV export. Results that cannot react to filters (clustering, Apriori) carry a FIXED SCOPE label, so a date filter never appears to retrain them.

**Everywhere:**
- A command palette (⌘K / Ctrl+K, `/`).
- Keyboard shortcuts: `E` Explorer, `S` Story, `1–7` chapters or panels, `F` presentation mode, `Esc`.
- Expandable panels, collapsible explanations, full-screen presentation mode and mobile layouts.
- Reduced-motion support: every animation has a static fallback.
- Maps work offline. The basemap is a local style with official city and ward boundaries, so no tile service or API key is needed.

## Status

| Analysis | Owner | Status |
|---|---|---|
| Cleaning, exploration and grouping | Rakesh PALLEPOGU | Verified export ([notebook 01](../notebooks/01_exploration_and_grouping.ipynb)) |
| K-Means on projected coordinates | Mahij Gosai | Verified export ([notebook 02](../notebooks/02_spatial_and_patterns.ipynb)) |
| OPTICS density clustering | Mahij Gosai | Verified export (notebook 02) |
| Apriori association rules | Mahij Gosai | Verified export (notebook 02) |
| Weather and crime | Dinh Chi NGUYEN | Verified ([notebook 03](../notebooks/03_weather_and_dashboard.ipynb)); the dashboard reproduces its results |
| Prophet forecasting | Russine POUELMO NGONDIA | **Pending.** The dashboard shows "under development" until `results/forecasting/` exists |
| Final combined notebook | Russine POUELMO NGONDIA | **Pending** team integration |

## Stack

Python 3.12, pandas, NumPy, pyproj, Dash 4, Plotly (MapLibre maps), Dash Cytoscape, GSAP 3 with ScrollTrigger (standard licence, served locally), and the Pixelify Sans, Press Start 2P, Barlow Condensed and Inter fonts (SIL Open Font License, files and licences in `assets/fonts/`).

## Structure

```text
dashboard/
  app.py                   Dash app, page shell and run_dashboard()
  data.py                  Loading, cached aggregates and read-only access to data/ and results/
  story.py, explorer.py    Story Mode chapters and Explorer Mode panels
  figures.py, network.py   Plotly figures and the Apriori evidence board
  callbacks.py             Routing, cross-filtering and explorer callbacks
  weather.py               Dinh Chi NGUYEN's weather functions from notebook 03 (attributed)
  build_reference_data.py  One-off download of the city and ward boundaries
  requirements.txt         Dashboard dependencies (includes the shared requirements)
  assets/                  CSS, JS, fonts, boundaries and images
  media/                   Screenshots, demo video and the capture script
```

## Install and launch

From the repository root, in the existing Python 3.12 `.venv`:

```bash
uv pip install -r dashboard/requirements.txt   # or: pip install -r dashboard/requirements.txt
python -m dashboard.app
```

Then open <http://127.0.0.1:8050>. Add `?intro=1` to replay the opening.

To refresh the screenshots and the demo, install the capture tools (`uv pip install playwright pillow`, then `python -m playwright install ffmpeg`; Microsoft Edge must be installed). Then run `python dashboard/media/capture.py [screens|video|all]` while the app is running.

## Integration

### Launching from the final notebook

```python
from dashboard.app import run_dashboard

if __name__ == "__main__":
    run_dashboard()          # http://127.0.0.1:8050; port and debug are optional arguments
```

Run it from the repository root so `dashboard` is importable.

### Inputs (read-only)

| Input | Used for |
|---|---|
| `data/chicago_crimes.csv` | Every count, rate, map and filter (loaded once, cached) |
| `results/spatial_patterns/*.csv`, `summary.json` | K-Means, OPTICS, Apriori and all their statistics |
| `data/chicago_weather.csv` | Chi's daily weather table from notebook 03 (363 complete days) |
| `assets/geo/*.geojson` | Official city and ward boundaries (Chicago Data Portal) |

`python -m dashboard.build_reference_data` re-downloads the boundaries only. The dashboard never downloads or rewrites the weather table.

### Weather

`weather.py` keeps Dinh Chi NGUYEN's functions from `notebooks/03_weather_and_dashboard.ipynb`, with attribution. Like his notebook, the dashboard removes the incomplete first and last days, so chapter 06 shows his results: 229,278 records over 363 days, r = 0.72 and +4.4 records per day per °C. Explorer filters apply the same functions to the selected records, still on complete days only.

### Prophet forecast contract

Until these files exist, chapter 05 and the Forecast panel show the forecast as under development and draw no predicted values:

- `results/forecasting/forecast.csv` with Prophet's columns `ds, yhat, yhat_lower, yhat_upper` (daily aggregate counts).
- `results/forecasting/metrics.json` (optional), for example `{"mae": …, "rmse": …, "mape": …, "horizon_days": …}`.

When the CSV is present, the observed timeline shows the forecast line and its interval, and the metrics appear exactly as given. The dashboard computes and estimates nothing itself.

## Team

| Member | Contribution |
|---|---|
| Rakesh PALLEPOGU | Grouping queries, statistics, visualizations, original K-Means baseline, repository |
| Mahij Gosai | Spatial clustering (K-Means, OPTICS), Apriori, maps, CHICAGO / AFTER DARK dashboard design and development |
| Russine POUELMO NGONDIA | Exploratory analysis, Prophet forecasting, final notebook integration |
| Dinh Chi NGUYEN | Weather data and analysis, original Dash dashboard |

## Limitations

- **What the counts mean.** Counts describe recorded offences, which reflect policing and reporting as well as crime. They are not adjusted for population and are not risk scores.
- **Partial edge days.** The first and last days of the snapshot are partial (493 and 14 records). Per-day rates and all weather views exclude them.
- **Default midnight times.** Times recorded exactly at midnight may be default values, so the midnight peak may be partly an artefact.
- **Different clustering scopes.** K-Means uses all records; OPTICS uses a reproducible 15,000-record sample and is exploratory. Its negative silhouette (−0.054) means weak separation by distance. Neither method defines risk zones.
- **Apriori rules.** These describe co-occurrence within single records, not causes.
- **Weather.** Weather and season move together, so the temperature correlation is not causal.
- **Forecast.** None is shown until the Prophet export is delivered.

## Source

[Chicago Data Portal: Crimes, One Year Prior to Present](https://data.cityofchicago.org/Public-Safety/Crimes-One-Year-Prior-to-Present/x2n5-8w5q). This is a frozen snapshot from 26 November 2025 to 25 November 2026: 230,296 raw rows, 229,785 after removing rows without coordinates. City and ward boundaries come from the same portal (datasets `qqq8-j68g` and `p293-wvbd`). Daily weather is from [Open-Meteo](https://open-meteo.com/), collected by Dinh Chi NGUYEN.
