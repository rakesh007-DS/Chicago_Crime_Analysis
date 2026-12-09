"""Explorer Mode (Intelligence Centre): global filters on the left, one analysis panel at a time."""
import pandas as pd
from dash import dcc, html

from mj.website import data, figures as fx
from mj.website.components import graph, icon, img, note, panel, pending, scope, stat, status_chip, status_sources
from mj.website.story import apriori_block, comparison_table, forecast_pending, geo_block, limitations
from mj.website.theme import MAP_CONFIG

PANELS = [("records", "Records"), ("clusters", "Clusters"), ("rules", "Associations"),
          ("forecast", "Forecast"), ("weather", "Weather"), ("status", "Sources & status")]


def presets():
    s = data.spatial_summary()
    f = data.facts()
    start, end = f["start"].normalize(), f["end"].normalize()
    cutoff = pd.Timestamp(s["cutoff"])
    return {
        "year": ("Full year", start, end),
        "winter": ("Dec – Feb", pd.Timestamp("2025-12-01"), pd.Timestamp("2026-02-28")),
        "summer": ("Jun – Aug", pd.Timestamp("2026-06-01"), pd.Timestamp("2026-08-31")),
        "discovery": ("Apriori discovery", start, cutoff - pd.Timedelta(days=1)),
        "later": ("Apriori later check", cutoff, end),
    }


def rail():
    f = data.facts()
    types = data.crimes()["PRIMARY DESCRIPTION"].value_counts().index.tolist()
    return html.Aside(className="ex-rail", **{"aria-label": "Filters"}, children=[
        html.P([icon("folder"), "CASE FILTERS"], className="rail-title px"),
        html.Div(className="ctrl", children=[
            html.Label("Date range", htmlFor="ex-dates"),
            dcc.DatePickerRange(id="ex-dates", min_date_allowed=f["start"].date(), max_date_allowed=f["end"].date(),
                                start_date=f["start"].date(), end_date=f["end"].date(),
                                display_format="DD MMM YYYY", first_day_of_week=1, minimum_nights=0),
            html.Div(className="presets", children=[
                html.Button(label, id={"type": "ex-preset", "index": key}, className="chip-btn", n_clicks=0)
                for key, (label, _, _) in presets().items()
            ]),
        ]),
        html.Div(className="ctrl", children=[
            html.Label("Crime type", htmlFor="ex-types"),
            dcc.Dropdown(id="ex-types", options=types, value=[], multi=True, placeholder="All types",
                         className="dd"),
        ]),
        html.Div(className="ctrl", children=[
            html.Label("Ward", htmlFor="ex-wards"),
            dcc.Dropdown(id="ex-wards", options=[{"label": f"Ward {w}", "value": w} for w in range(1, 51)],
                         value=[], multi=True, placeholder="All 50 wards", className="dd"),
        ]),
        note("Filters change record counts, maps, time charts and weather. Clustering and Apriori results "
             "and the city-wide Prophet forecast are fixed notebook outputs and do not respond.", cls="rail-note"),
        html.Div(className="rail-actions", children=[
            html.Button([icon("reset"), "Reset filters"], id="ex-reset", className="btn btn--ghost btn--sm", n_clicks=0),
            html.Button([icon("download"), "Export aggregates (CSV)"], id="ex-export", className="btn btn--ghost btn--sm", n_clicks=0),
            dcc.Download(id="ex-download"),
        ]),
        html.Div(className="rail-keys mono dim", children=[
            html.P("⌘K / CTRL K  command palette"), html.P("1 – 6  switch panel"),
            html.P("F  presentation mode"), html.P("S  back to story"),
        ]),
    ])


def kpis(df, start, end):
    s = data.summary_stats(df, start, end)
    f = data.facts()
    days = s["days"]
    return [
        stat(f"{s['records']:,}", "records", f"{100 * s['records'] / f['records']:.1f}% of {f['records']:,}"),
        stat(f"{s['per_day']:.0f}", "records per day", f"over {days} calendar days"),
        stat(f"{s['arrest_pct']:.1f}%", "arrest recorded", f"all records {f['arrest_pct']:.1f}%"),
        stat(f"{s['domestic_pct']:.1f}%", "flagged domestic", f"all records {f['domestic_pct']:.1f}%"),
        stat(s["top_type"].title() if s["records"] else "—", "most recorded type",
             f"{s['top_share']:.1f}% of selection" if s["records"] else None, cls="stat--text"),
    ]


def records_panel():
    return html.Div(className="ex-panel ex-records", children=[
        html.Div(className="ex-grid-map", children=[
            panel("Where", [
                dcc.RadioItems(id="ex-mapview", options=[{"label": "400 m density", "value": "grid"},
                                                         {"label": "Wards", "value": "wards"}],
                               value="grid", className="seg", inline=True),
                dcc.Graph(id="ex-map", className="ex-map", config=MAP_CONFIG, figure={}, style={"height": "520px"}),
            ], kicker="GEOGRAPHY", cls="panel--map",
                  explain="Density: records per 400 m cell, the same grid used in the clustering notebook. "
                          "Wards: records per council ward; click a ward to add it to the filter."),
            panel("What", graph("ex-types-fig"), kicker="PRIMARY TYPE · CLICK TO FILTER",
                  explain="The twelve most recorded types in the current selection. Click a bar to filter by it."),
        ]),
        panel("When, day by day", graph("ex-daily"), kicker="DAILY RECORDS",
              explain="Records per calendar day in the selection, with a centred 7-day average."),
        html.Div(className="grid-3", children=[
            panel("Hour of day", graph("ex-clock"), kicker="SHARE BY HOUR",
                  explain="Share of selected records by hour. 00:00 includes records with a default time."),
            panel("Week rhythm", graph("ex-week"), kicker="DAY × HOUR",
                  explain="Records by weekday and hour for the selection."),
            panel("Location", graph("ex-locations"), kicker="TOP 8 CATEGORIES",
                  explain="Most common location descriptions in the selection."),
        ]),
    ])


def cluster_table(name, cols, labels, limit=None):
    t = data.cluster_tables()[name]
    if limit:
        t = t.head(limit)
    rows = []
    for r in t.itertuples():
        cells = []
        for c in cols:
            v = getattr(r, c)
            if c == "cluster":
                v = "Noise" if v == -1 else f"C{v}"
            elif isinstance(v, float):
                v = "—" if pd.isna(v) else (f"{v:,.0f}" if c.endswith("_m") else f"{v:.2f}" if v < 100 else f"{v:,.0f}")
            elif isinstance(v, int):
                v = f"{v:,}"
            cells.append(html.Td(v, className="mono"))
        rows.append(html.Tr(cells))
    return html.Table(className="data-table", children=[
        html.Thead(html.Tr([html.Th(lab) for lab in labels])), html.Tbody(rows)])


def clusters_panel():
    block = geo_block("ex", fx.geo_figures())
    cols = ["cluster", "records", "share_pct", "arrest_pct", "top_crime", "mean_radius_m"]
    labels = ["Cluster", "Records", "Share %", "Arrest %", "Top type", "Mean radius m"]
    return html.Div(className="ex-panel", children=[
        scope("K-Means on all 229,785 records; OPTICS on the fixed 15,000-record sample. Date, type and ward "
              "filters do not apply."),
        html.Div(className="ex-geo", children=block),
        html.Div(className="grid-2", children=[
            panel("Method comparison", [comparison_table(), limitations()], kicker="MATCHED SAMPLE", expand=False),
            html.Div(className="stack", children=[
                panel("Choosing k", graph("ex-kselect", fx.kmeans_selection()), kicker="SILHOUETTE BY K"),
                panel("K-Means clusters", cluster_table("kmeans_summary", cols, labels), kicker="ALL RECORDS",
                      explain="Arrest % is the share of a cluster's records marked as an arrest. Mean radius is the "
                              "average distance from a record to its cluster centre."),
            ]),
        ]),
        html.Div(className="grid-2", children=[
            panel("OPTICS clusters", cluster_table("optics_summary", cols, labels), kicker="15,000-RECORD SAMPLE",
                  explain="Noise records belong to no cluster, so they have no radius."),
            panel("OPTICS cluster sizes", graph("ex-osizes", fx.optics_sizes()), kicker="SAMPLED RECORDS"),
        ]),
    ])


def rules_panel():
    return html.Div(className="ex-panel", children=[
        scope("Rules mined on records before the cutoff date, checked on later records. Global filters do not apply."),
        apriori_block("ex"),
        html.Div(className="grid-2-1", children=[
            panel("Support, confidence and lift", graph("ex-rules-scatter"), kicker="RULES IN CURRENT THRESHOLDS",
                  explain="Support: share of discovery records containing every item of the rule. Confidence: share "
                          "of records with the antecedent that also have the consequent. Lift: confidence divided by "
                          "the consequent's overall share; 1 means no association. Marker size follows lift."),
            html.Div(className="stack", children=[
                html.Button([icon("download"), "Export filtered rules (CSV)"], id="ex-rules-export", className="btn btn--ghost btn--sm"),
                dcc.Download(id="ex-rules-download"),
            ]),
        ]),
    ])


def forecast_panel():
    """Filtered daily history plus the city-wide Prophet horizon (never refiltered by type/ward)."""
    fc = data.forecast()
    body = [
        scope("The history chart follows the rail filters. The Prophet chart below is always city-wide "
              "on complete days — crime-type and ward filters do not change it."),
        panel("History for the selection", graph("ex-history", cls="draw-line"), kicker="OBSERVED DAILY RECORDS",
              explain="Observed daily records for the current filters, with the 7-day average. No values are predicted."),
    ]
    if fc is None:
        body.append(forecast_pending())
    else:
        m = fc["metrics"]
        future = fc["future"]
        metrics_row = []
        if "mae" in m and "mape" in m:
            metrics_row = [
                stat(f"{m['mae']:.1f}", "MAE (records / day)",
                     f"backtest · last {m.get('test_days', 30)} complete days"),
                stat(f"{m['mape']:.1f}%", "MAPE",
                     f"backtest: {m.get('backtest_train_days', 333)} training days"),
                stat(str(m.get("horizon_days", len(future))), "days ahead",
                     f"{future['ds'].min():%d %b %Y} – {future['ds'].max():%d %b %Y}" if len(future) else None),
            ]
        body.extend([
            panel("City-wide Prophet forecast", graph("ex-forecast", cls="draw-line"),
                  kicker="OBSERVED · UNCERTAINTY · POINT FORECAST",
                  explain="Navy dotted line: Prophet point forecast. Mustard band: uncertainty interval "
                          "(yhat_lower – yhat_upper). Red history is the full city record for complete days. "
                          "Methodology and export by Russine POUELMO NGONDIA."),
            html.Div(className="stat-row", children=metrics_row) if metrics_row else None,
            note("Analysis and export by Russine POUELMO NGONDIA (Prophet_part.ipynb). "
                 f"Source: {fc['path']}.", cls="credit-note"),
        ])
    return html.Div(className="ex-panel ex-forecast", children=[c for c in body if c is not None])


def weather_panel():
    if data.weather() is None:
        return pending("Weather and crime", "Dinh Chi NGUYEN", "Weather table unavailable.", "data/chicago_weather.csv")
    return html.Div(className="ex-panel", children=[
        html.Div(id="ex-weather-kpis", className="stat-row"),
        panel("Records and temperature", graph("ex-w-line"), kicker="7-DAY AVERAGES",
              explain="Daily records in the selection (top) and daily mean temperature (bottom)."),
        html.Div(className="grid-2", children=[
            panel("Temperature × records", graph("ex-w-scatter"), kicker="ONE DOT PER DAY",
                  explain="Pearson r and the least-squares slope for the selected records. Narrow selections give "
                          "few records per day, so r becomes noisy."),
            panel("By temperature band", graph("ex-w-groups"), kicker="RECORDS PER DAY",
                  explain="Average daily records for each mean-temperature band, from Chi's build_daily_table."),
        ]),
        note("Correlation does not imply causation: temperature and season move together."),
    ])


def status_panel():
    f = data.facts()
    edges = ", ".join(f"{d:%d %b %Y} ({n} records)" for d, n in f["partial_days"].items())
    return html.Div(className="ex-panel", children=[
        html.Div(className="grid-2", children=[
            panel("Analysis status", html.Table(className="data-table analysis-status-table", children=[
                html.Thead(html.Tr([html.Th("Analysis"), html.Th("Owner"), html.Th("Status"), html.Th("Source")])),
                html.Tbody([html.Tr([html.Td(a), html.Td(o), html.Td(status_chip(lv)), html.Td(status_sources(src))])
                            for a, o, lv, src in data.analysis_status()]),
            ]), kicker="AVAILABLE DELIVERABLES", expand=False),
            panel("Team", html.Ul(className="team", children=[html.Li([html.Strong(n), html.Span(r)]) for n, r in data.TEAM]),
                  kicker="PROGRAMMING FOR DATA SCIENCE · ESILV", expand=False),
        ]),
        panel("Data notes", html.Ul(className="limits", children=[
            html.Li(["Dataset: ", html.A("Crimes — One year prior to present", href=data.SOURCE_URL, target="_blank",
                                         rel="noopener"), ", City of Chicago. Frozen file data/chicago_crimes.csv."]),
            html.Li(f"{f['raw_records']:,} raw rows; {f['dropped']} without coordinates removed, leaving {f['records']:,}."),
            html.Li(f"Partial edge days: {edges}. Per-day rates by month exclude them."),
            html.Li(f"{f['midnight_exact']:,} records carry exactly 00:00, often a default time."),
            html.Li(f"{f['ward_zero']} records have ward 0 and are left out of ward charts."),
            html.Li("Weather: data/chicago_weather.csv from Chi's notebook 03 (Open-Meteo archive, 41.88° N, "
                    "87.63° W), complete days only, so weather views leave out the partial edge days."),
            html.Li("Prophet forecast: city-wide daily counts on complete days only (partial first/last days removed). Verified MAE/MAPE from Russine's Prophet_part.ipynb; filters do not retrain or subset the forecast."),
            html.Li("Counts describe reported offences, not population-adjusted risk."),
        ]), kicker="METHOD", expand=False),
    ])


PANEL_BUILDERS = {"records": records_panel, "clusters": clusters_panel, "rules": rules_panel,
                  "forecast": forecast_panel, "weather": weather_panel, "status": status_panel}


def layout(panel_key="records"):
    if panel_key not in PANEL_BUILDERS:
        panel_key = "records"
    f = data.facts()
    return html.Div(className="explorer", id="explorer", children=[
        rail(),
        html.Div(className="ex-main", children=[
            html.Div(className="ex-top", children=[
                html.Div(className="ex-id", children=[
                    img("characters/team.webp", cls="ex-squad", width=460, height=244),
                    html.Div([html.P([html.Span("HQ", className="ch-tab"), f"{f['records']:,} RECORDS · EXPLORER MODE"],
                                     className="kicker"),
                              html.H1("Intelligence Centre", className="ex-title")]),
                ]),
                dcc.RadioItems(id="ex-panel", options=[{"label": lab, "value": key} for key, lab in PANELS],
                               value=panel_key, className="tabs", inline=True),
                html.Button("Present", id="ex-present", className="btn btn--ghost btn--sm",
                            title="Full-screen presentation mode (F)"),
            ]),
            html.Div(id="ex-kpis", className="kpi-strip", **{"aria-live": "polite"}),
            dcc.Loading(html.Div(id="ex-content", className="ex-content"), type="dot", color="#D93632",
                        delay_show=250, overlay_style={"visibility": "visible", "opacity": 0.6}),
            dcc.Store(id="ex-filter"),
        ]),
    ])
