# CHICAGO / AFTER DARK

![CHICAGO / AFTER DARK](docs/media/banner.svg)

**One city. One year. A story hidden in the data.**

An investigation through 229,785 recorded crime records. CHICAGO / AFTER DARK is the interactive dashboard for our Programming for Data Science project at ESILV. It turns one frozen year of Chicago Data Portal records into a scroll-driven story, then opens every result in an analyst's explorer. Every number on screen is computed from the shared CSV or read from the notebook exports in `results/`. Nothing is retrained in the browser, and nothing still in progress is presented as finished.

## Demo

[![Watch the 59-second demo](docs/media/screenshots/04-kmeans-optics-comparison.webp)](docs/media/demo/chicago-after-dark.mp4)

[Watch the demo (MP4, 59 s)](docs/media/demo/chicago-after-dark.mp4). It was recorded from the running dashboard in Microsoft Edge with `docs/media/capture.py`.

## Gallery

| | |
|---|---|
| ![Landing page](docs/media/screenshots/01-landing-page.webp) | ![Anatomy of crime](docs/media/screenshots/02-anatomy-of-crime.webp) |
| **01 The city speaks.** Official city outline, 400 m cells and a live coordinate readout. | **02 Anatomy of crime.** Selecting a type redraws every chart in the chapter. |
| ![Hidden geography](docs/media/screenshots/03-hidden-geography.webp) | ![K-Means and OPTICS](docs/media/screenshots/04-kmeans-optics-comparison.webp) |
| **03 The hidden geography.** Six scroll stages on one pinned map. | **K-Means and OPTICS** behind a draggable divider, with synchronised cameras. |
| ![Evidence board](docs/media/screenshots/05-evidence-board.webp) | ![Timeline](docs/media/screenshots/06-timeline-and-forecast-status.webp) |
| **04 Connecting the evidence.** Apriori rules as a directed evidence board. | **05 Beyond the present.** The observed year; the forecast is marked as not yet delivered. |
| ![Weather](docs/media/screenshots/07-atmospheric-intelligence.webp) | ![Explorer](docs/media/screenshots/08-explorer-records.webp) |
| **06 Atmospheric intelligence.** Weather joined to daily counts. | **07 The intelligence centre.** Explorer Mode. |
| ![Filtered explorer](docs/media/screenshots/09-explorer-filtered.webp) | ![Explorer clusters](docs/media/screenshots/10-explorer-clusters.webp) |
| Filters and presets, with a ward choropleth. | Cluster inspector with fixed-scope labels. |

<p align="center"><img src="docs/media/screenshots/11-mobile-experience.webp" alt="Mobile layout" width="300"></p>

## Features

**Story Mode** (default) is seven chapters driven by scroll, with GSAP ScrollTrigger motion.

1. **The city speaks.** A 3–5 second opening sequence shown once per session (skip with the button, Esc, a click or a scroll). It draws the official boundary and lights 3,422 cells of 400 m.
2. **Anatomy of crime.** Top types, a 24-hour clock, a day × hour heatmap, monthly rates per complete day, arrest and domestic shares, locations, wards and beats. All of these cross-filter by type.
3. **The hidden geography.** A pinned map with six stages: density, the UTM 16N metre grid, K-Means, OPTICS, OPTICS noise and a split-screen comparison. It includes cluster selection with verified statistics and a full section on limitations.
4. **Connecting the evidence.** 75 Apriori rules on an evidence board that keeps antecedent → consequent direction. Support, confidence and lift thresholds, search, a persisted-only toggle, a case file per rule and an accessible table.
5. **Beyond the present.** The daily record and a calendar view. The Prophet forecast is shown as under development, with its file contract.
6. **Atmospheric intelligence.** Temperature, rain and snow against daily counts, with restrained rain and snow effects. Correlation is kept separate from causation.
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
| Cleaning, exploration and grouping | Rakesh PALLEPOGU | Verified export ([notebook 01](notebooks/01_exploration_and_grouping.ipynb)) |
| K-Means on projected coordinates | Mahij Gosai | Verified export ([notebook 02](notebooks/02_spatial_and_patterns.ipynb)) |
| OPTICS density clustering | Mahij Gosai | Verified export (notebook 02) |
| Apriori association rules | Mahij Gosai | Verified export (notebook 02) |
| Weather and crime | Dinh Chi NGUYEN | Integrated from `feature/chi-dashboard`, recomputed on the frozen CSV |
| Prophet forecasting | Russine POUELMO NGONDIA | **Pending.** The dashboard shows "under development" until `results/forecasting/` exists |
| Final combined notebook | Russine POUELMO NGONDIA | **Pending** team integration |

## Stack

Python 3.12, pandas, NumPy, scikit-learn, mlxtend, pyproj, Dash 4, Plotly 7 (MapLibre maps), Dash Cytoscape, GSAP 3 with ScrollTrigger (standard licence, served locally), and the Space Grotesk, Inter and IBM Plex Mono fonts (SIL Open Font License, files and licences in `dashboard/assets/fonts/`). Weather comes from the Open-Meteo archive, which is free and needs no key.

## Project structure

```text
data/                  Frozen crime CSV and the daily weather join
notebooks/             Executable analyses with saved outputs
results/               Exported tables and maps, grouped by analysis
dashboard/
  app.py               Dash app, page shell and run_dashboard()
  data.py              Loading, cached aggregates and read-only access to results/
  story.py, explorer.py  Story Mode chapters and Explorer Mode panels
  figures.py, network.py Plotly figures and the Apriori evidence board
  callbacks.py         Routing, cross-filtering and explorer callbacks
  weather.py           Dinh Chi NGUYEN's weather functions (attributed)
  build_reference_data.py  One-off download of boundaries and weather
  assets/              CSS, JS, fonts, boundaries and images
docs/                  Integration notes, screenshots, demo and capture script
```

## Install and launch

```bash
git clone https://github.com/rakesh007-DS/Chicago_Crime_Analysis.git
cd Chicago_Crime_Analysis
uv venv --python 3.12 && source .venv/bin/activate   # or: python3.12 -m venv .venv
uv pip install -r requirements.txt                   # or: pip install -r requirements.txt
python -m dashboard.app
```

Then open <http://127.0.0.1:8050>. Add `?intro=1` to replay the opening. The notebooks run with `python -m jupyter lab`; select the project kernel and run all cells. To refresh the screenshots and the demo, install Playwright (`pip install playwright`) and run `python docs/media/capture.py` while the app is running. Integration details for the final notebook are in [docs/dashboard.md](docs/dashboard.md) and [docs/spatial_and_patterns.md](docs/spatial_and_patterns.md).

## Team

| Member | Contribution |
|---|---|
| Rakesh PALLEPOGU | Grouping queries, statistics, visualizations, original K-Means baseline, repository |
| Mahij Gosai | Spatial clustering (K-Means, OPTICS), Apriori, maps, CHICAGO / AFTER DARK dashboard design and development |
| Russine POUELMO NGONDIA | Exploratory analysis, Prophet forecasting, final notebook integration |
| Dinh Chi NGUYEN | Weather data and analysis, original Dash dashboard |

## Limitations

- **What the counts mean.** Counts describe recorded offences, which reflect policing and reporting as well as crime. They are not adjusted for population and are not risk scores.
- **Partial edge days.** The first and last days of the snapshot are partial (493 and 14 records). Per-day rates exclude them, and the weather correlation is reported with and without them.
- **Default midnight times.** Times recorded exactly at midnight may be default values, so the midnight peak may be partly an artefact.
- **Different clustering scopes.** K-Means uses all records; OPTICS uses a reproducible 15,000-record sample and is exploratory. Its negative silhouette (−0.054) means weak separation by distance. Neither method defines risk zones.
- **Apriori rules.** These describe co-occurrence within single records, not causes.
- **Weather.** Weather and season move together, so the temperature correlation is not causal.
- **Forecast.** None is shown until the Prophet export is delivered.

## Source

[Chicago Data Portal: Crimes, One Year Prior to Present](https://data.cityofchicago.org/Public-Safety/Crimes-One-Year-Prior-to-Present/x2n5-8w5q). This is a frozen snapshot from 26 November 2025 to 25 November 2026: 230,296 raw rows, 229,785 after removing rows without coordinates. Every analysis uses the same CSV, so do not download a newer rolling snapshot for comparisons. City and ward boundaries come from the same portal (datasets `qqq8-j68g` and `p293-wvbd`), and daily weather from [Open-Meteo](https://open-meteo.com/).
