"""Story Mode: seven chapters. Chapters 03-06 receive their figures lazily when scrolled near."""
import dash_cytoscape as cyto
import numpy as np
from dash import dcc, html

from mj.website import data, figures as fx
from mj.website.components import (SQUAD, chapter, chapter_head, detective, graph, icon, img, note, panel, pending,
                                  scope, sign, stat, status_chip, status_sources)
from mj.website.network import STYLESHEET
from mj.website.theme import MAP_CONFIG

TOP_TYPES = 12


def _date(ts):
    return f"{ts:%d %b %Y}"


def lazy(key):
    return dcc.Store(id=f"lazy-{key}", data=False)


# ---------- 01 ----------

def opening():
    f = data.facts()
    clouds = [("cloud-long", "c1", 98, 21), ("cloud-big", "c2", 94, 54), ("cloud-puff", "c3", 81, 47), ("cloud-long", "c4", 98, 21)]
    return html.Section(id="ch01", className="chapter opening", **{"data-chapter": "01", "aria-labelledby": "hero-title"},
                        children=[
        html.Div(className="op-stage", **{"aria-hidden": "true"}, children=[
            html.Div(className="op-sky"),
            html.Div(className="op-night"),
            html.Div(className="op-clouds", children=[img(f"environment/{n}.webp", cls=f"cloud {c}", width=w, height=h)
                                                      for n, c, w, h in clouds]),
            html.Div(className="op-city", children=[
                img("environment/skyline-dusk.webp", cls="op-skyline", width=638, height=287),
                img("environment/skyline-night.webp", cls="op-skyline op-skyline--night", width=638, height=287),
                html.Canvas(id="op-windows"),
            ]),
            html.Div(className="op-rail", children=[
                html.Div(className="op-train", children=img("environment/el-train.webp", width=603, height=82)),
                html.Div(className="op-deck"),
            ]),
            html.Div(className="op-roof", children=[
                html.Div(className="op-squad", children=[detective(k, f"idle i{i}", alt="") for i, (k, *_) in enumerate(SQUAD)]),
                html.Div(className="op-ledge"),
            ]),
        ]),
        html.Div(className="op-copy", children=[
            html.P([html.Span("CASE FILE", className="op-case-tag"), "CHICAGO, IL"], className="op-case px"),
            html.H1(id="hero-title", className="wordmark", **{"aria-label": "Chicago After Dark"}, children=[
                html.Span("CHICAGO", className="wm-a"), html.Span("AFTER DARK", className="wm-b")]),
            html.P("A DATA INVESTIGATION", className="op-ribbon px"),
            html.P(["One city. One year.", html.Br(), "A team of data detectives following the evidence."],
                   className="tagline"),
            html.Div(className="op-count", children=[
                html.Span(f"{f['records']:,}", className="hero-count", **{"data-count": str(f["records"])}),
                html.Span("recorded crime records, verified", className="op-count-l"),
                html.Span(f"{_date(f['start'])} – {_date(f['end'])} · City of Chicago Data Portal", className="op-count-s"),
            ]),
            html.Div(className="hero-actions", children=[
                html.A([icon("search"), "Start the investigation"], href="#case", className="btn btn--primary",
                       **{"data-nav": "case"}),
                dcc.Link([icon("explorer"), "Explore the data"], href="/explorer", className="btn btn--paper"),
            ]),
        ]),
        html.A(className="scroll-cue px", href="#case", **{"data-nav": "case", "aria-label": "Scroll to the case file"},
               children=["SCROLL", html.Span(className="cue-arrow")]),
    ])


def case_file():
    f = data.facts()
    s = data.spatial_summary()
    w = data.weather_results()
    did = dict(data.TEAM)
    partial = list(f["partial_days"].values())
    steps = [
        ("02", "Anatomy of crime", "What is recorded, when, and where.", "chart"),
        ("03", "The hidden geography", f"K-Means on all records; OPTICS on a {s['optics_sample']:,}-record sample.", "clusters"),
        ("04", "Connecting the evidence", f"{s['rules']} Apriori rules, checked again on later records.", "network"),
        ("05", "Beyond the present", "The daily record, and Russine's 30-day Prophet forecast.", "forecast"),
        ("06", "Atmospheric intelligence", "Daily weather joined to daily counts." if w else "Weather join pending.", "cloud"),
        ("07", "Back to headquarters", "Filters, maps and every result in one place.", "explorer"),
    ]
    notes = [
        ("RECORDS", f"{f['records']:,}", f"analysed of {f['raw_records']:,} raw rows; {f['dropped']} had no coordinates"),
        ("COVERAGE", f"{f['days']} days", f"{_date(f['start'])} – {_date(f['end'])}"),
        ("CATEGORIES", f"{f['types']}", f"primary types · {f['wards']} wards · {f['beats']} beats"),
        ("EDGES", "2 partial days", f"{partial[0]} and {partial[1]} records; per-day rates skip them"),
    ]
    return html.Section(id="case", className="chapter casefile", **{"data-chapter": "01", "aria-labelledby": "ch01-title"},
                        children=[
        chapter_head(1, "THE CITY, ON FILE", "The squad and the evidence",
                     "Four data detectives, one shared dataset. Every number in this investigation comes from the "
                     "team's notebooks and exported results."),
        html.Div(className="case-grid", children=[
            html.Div(className="squad", children=[
                html.Article(className=f"agent agent--{k}", children=[
                    html.Div(className="agent-tile", children=detective(k)),
                    html.Div(className="agent-body", children=[
                        html.Span(f"DETECTIVE {num}", className="px agent-num"),
                        html.H3(role, className="agent-role"),
                        html.P(name, className="agent-name"),
                        html.P(did[name], className="agent-did"),
                    ]),
                ]) for k, _sprite, num, role, name, *_ in SQUAD
            ] + [note("The detectives are fictional illustrated avatars, not portraits.", cls="squad-note")]),
            html.Div(className="case-board", children=[
                html.Div(className="overview", children=[
                    html.P([icon("pin"), "ANIMATED OVERVIEW · 400 M CELLS"], className="tag-label"),
                    html.Div(className="hero-map", children=[
                        html.Canvas(id="hero-density"),
                        html.Div(className="hero-coords", children=[
                            html.Span("41.6446° N", className="c-s"), html.Span("42.0225° N", className="c-n"),
                            html.Span("87.9397° W", className="c-w"), html.Span("87.5245° W", className="c-e"),
                        ]),
                    ]),
                ]),
                html.Div(className="case-notes", children=[html.Div(className="notes", children=[
                    html.Div(className=f"pin-note n{i}", children=[
                        html.Span(className="pushpin"), html.Span(k, className="px note-k"),
                        html.Strong(v, className="note-v"), html.Span(t, className="note-t")])
                    for i, (k, v, t) in enumerate(notes)
                ]),
                html.P(["Source: ", html.A("Chicago Data Portal · Crimes, one year prior to present", href=data.SOURCE_URL,
                                           target="_blank", rel="noopener"),
                        ". A record is one reported offence: counts reflect policing and reporting as well as crime, "
                        "and are not adjusted for population."], className="note source-note"),
                    html.Div(className="desk-props", **{"aria-hidden": "true"}, children=[
                        img(f"objects/{n}.webp", cls=f"desk-prop dp-{n}", width=w, height=h, style={"width": 2 * w, "height": 2 * h})
                        for n, w, h in [("folder", 59, 53), ("map", 56, 54), ("photo", 51, 54), ("magnifier", 55, 56), ("mug", 52, 47)]
                    ]),
                ]),
            ]),
        ]),
        html.Ol(className="case-index", **{"aria-label": "Investigation plan"}, children=[
            html.Li(html.A(href=f"#ch{n}", **{"data-nav": f"ch{n}"}, children=[
                html.Span(n, className="px step-n"), icon(ic), html.Span(t, className="step-t"), html.Span(d, className="step-d")]))
            for n, t, d, ic in steps
        ]),
    ])


def transit(n, night=False):
    """Elevated-train interlude between chapters; the sky darkens as the story moves into the night."""
    return html.Div(className=f"transit transit--{n}" + (" is-night" if night else ""), **{"aria-hidden": "true"}, children=[
        html.Div(className="tr-city"),
        html.Div(className="tr-train", children=img("environment/el-train.webp", width=603, height=82)),
        html.Div(className="tr-deck"),
    ])


# ---------- 02 ----------

def crime_ranking():
    counts = data.crimes()["PRIMARY DESCRIPTION"].value_counts()
    top = counts.head(TOP_TYPES)
    total = counts.sum()
    rows = [html.Button(id={"type": "crime-pick", "index": "ALL"}, className="rank-row is-active", n_clicks=0,
                        **{"aria-pressed": "true"}, children=[
        html.Span("ALL RECORDS", className="rank-name"), html.Span(f"{total:,}", className="rank-val mono")])]
    for i, (name, n) in enumerate(top.items(), 1):
        rows.append(html.Button(id={"type": "crime-pick", "index": name}, className="rank-row", n_clicks=0,
                                **{"aria-pressed": "false"}, style={"--w": f"{100 * n / top.iloc[0]:.1f}%"}, children=[
            html.Span(f"{i:02d}", className="rank-i mono"), html.Span(name, className="rank-name"),
            html.Span(f"{n:,}", className="rank-val mono"), html.Span(className="rank-bar")]))
    return html.Div(className="ranking", role="group", **{"aria-label": "Select a crime type"}, children=rows)


def anatomy_stats(df, selected=None):
    f = data.facts()
    s = data.summary_stats(df)
    share = 100 * len(df) / f["records"]
    label = selected.title() if selected else "All records"
    return [
        html.P(label, className="sel-label"),
        html.Div(className="stat-row", children=[
            stat(f"{s['records']:,}", "records", f"{share:.1f}% of all" if selected else f"{f['days']} days"),
            stat(f"{s['arrest_pct']:.1f}%", "arrest recorded", f"all records {f['arrest_pct']:.1f}%"),
            stat(f"{s['domestic_pct']:.1f}%", "flagged domestic", f"all records {f['domestic_pct']:.1f}%"),
            stat(f"{df['HOUR'].value_counts().idxmax():02d}:00", "busiest hour", "midnight includes default times"
                 if df["HOUR"].value_counts().idxmax() == 0 else None),
        ]),
    ]


def anatomy_figures(df, selected=None):
    full = data.crimes()
    return {
        "clock": fx.hour_clock(df, compare=full if selected else None),
        "week": fx.week_heatmap(df),
        "month": fx.month_line(df),
        "locations": fx.ranked_bars(df["LOCATION DESCRIPTION"].value_counts().head(8), label_width=250),
        "wards": fx.lollipop(df.loc[df.WARD > 0, "WARD"].value_counts().head(8), "Ward", color="#F9BE32"),
        "beats": fx.lollipop(df["BEAT"].value_counts().head(8), "Beat", color="#168C88"),
    }


def anatomy():
    df = data.crimes()
    figs = anatomy_figures(df)
    f = data.facts()
    t = data.time_facts()
    return chapter(2, "anatomy", "THE RECORD", "Anatomy of crime",
                   f"{f['types']} offence types, but theft and battery alone make up {t['top_two_share']:.0f}% of "
                   "records. Select a type to redraw every chart in this chapter.", setting=dict(
                       bg="office", cast=[]), children=[
        html.Div(className="anatomy-grid", children=[
            html.Aside(className="anatomy-rail", children=[
                html.P("PRIMARY TYPE · RECORDS", className="kicker mono"), crime_ranking(),
                note(f"Top {TOP_TYPES} of {f['types']} types shown."),
            ]),
            html.Div(className="anatomy-main", children=[
                html.Div(id="anatomy-stats", className="anatomy-stats", children=anatomy_stats(df)),
                html.Div(className="grid-2-1", children=[
                    panel("Around the clock", graph("a-clock", figs["clock"]), kicker="HOUR OF OCCURRENCE",
                          explain=f"Share of records by hour. Midnight is high partly because {f['midnight_exact']:,} "
                                  "records carry exactly 00:00, a common default when the real time is unknown. "
                                  "With a type selected, the outline shows all records for comparison."),
                    panel("The weekly shape", graph("a-week", figs["week"]), kicker="DAY × HOUR",
                          explain="Each cell counts records for one weekday and hour across the year. "
                                  "Brighter cells hold more records."),
                ]),
                panel("Month by month", graph("a-month", figs["month"]), kicker="RECORDS PER COMPLETE DAY",
                      explain="Monthly totals divided by the number of complete days in that month, so the partial "
                              "first and last months stay comparable. Hollow markers are partial months."),
                html.Div(className="grid-3", children=[
                    panel("Where it is recorded", graph("a-locations", figs["locations"]), kicker="LOCATION DESCRIPTION",
                          explain="The location category written on the report. Missing values are shown as UNKNOWN."),
                    panel("Wards", graph("a-wards", figs["wards"]), kicker="TOP 8 BY RECORDS",
                          explain="Wards are the city's 50 council districts. Higher counts can reflect population, "
                                  f"commercial activity and visitors, not only risk. {f['ward_zero']} records have "
                                  "ward 0 in the source and are excluded."),
                    panel("Police beats", graph("a-beats", figs["beats"]), kicker="TOP 8 BY RECORDS",
                          explain=f"Beats are the smallest patrol areas ({f['beats']} in this data)."),
                ]),
            ]),
        ]),
    ])


# ---------- 03 ----------

def geo_steps():
    s = data.spatial_summary()
    km = data.cluster_tables()["kmeans_summary"].set_index("cluster")
    cells = len(data.density_grid())
    lon_km = 111.32 * np.cos(np.radians(fx.CENTER["lat"]))
    return [
        ("density", "Every record, placed",
         f"{s['records']:,} records fall into {cells:,} cells of 400 m. Size and brightness grow with the records "
         "inside each cell. The Loop and the West and South Sides stand out; O'Hare sits apart at the north-west edge."),
        ("grid", "Metres, not degrees",
         f"At Chicago's latitude a degree of longitude spans about {lon_km:.0f} km but a degree of latitude about 111 km. "
         "Both algorithms therefore work on UTM zone 16N coordinates (EPSG:32616), where distance is in metres."),
        ("kmeans", "K-Means draws a line",
         f"Testing k = 2 to 10, the highest silhouette is k = {s['k']} ({s['kmeans_silhouette']:.3f}). Every record is "
         f"assigned: a northern region of {km.loc[0, 'records']:,} records and a southern region of {km.loc[1, 'records']:,}."),
        ("optics", "OPTICS looks for density",
         f"OPTICS needs pairwise neighbourhoods, so it runs on a reproducible {s['optics_sample']:,}-record sample "
         f"(seed 42). With {s['optics_min_samples']} neighbours and a {s['optics_eps_m']} m extraction distance it "
         f"finds {s['optics_clusters']} clusters."),
        ("noise", "What stays unassigned",
         f"{s['optics_noise']:,} sampled records ({1 - s['optics_coverage']:.1%}) are noise: too sparse to join a "
         f"cluster. An independent second sample gives {s['optics_repeat_clusters']} clusters and "
         f"{s['optics_repeat_coverage']:.1%} coverage, so the exact boundaries move between runs."),
        ("compare", "Two methods, two scopes",
         "Drag the divider. K-Means (all records) partitions; OPTICS (sample) keeps only dense cores. On the same "
         f"sample, OPTICS has a silhouette of {s['optics_clustered_silhouette']:.3f}: its clusters are weakly "
         "separated by distance."),
    ]


def geo_block(prefix, figs=(None, None)):
    """Map with mode switch, HUD and split comparison. assets/js/geo.js drives modes and the divider."""
    modes = [("density", "Density"), ("kmeans", "K-Means"), ("optics", "OPTICS"), ("compare", "Compare")]
    return html.Div(className="geo-frame", id=f"{prefix}-geo", **{"data-geo": prefix, "data-mode": "density"}, children=[
        html.Div(className="geo-modes", role="tablist", **{"aria-label": "Map layer"}, children=[
            html.Button(label, className="mode-btn" + (" is-active" if m == "density" else ""), role="tab",
                        **{"data-geo-mode": m, "aria-selected": "true" if m == "density" else "false"})
            for m, label in modes
        ]),
        html.Div(className="geo-maps", children=[
            dcc.Graph(id=f"{prefix}-map-a", className="geo-map geo-map-a", config=MAP_CONFIG, figure=figs[0] or {}),
            dcc.Graph(id=f"{prefix}-map-b", className="geo-map geo-map-b", config=MAP_CONFIG, figure=figs[1] or {}),
            html.Div(className="split-handle", tabIndex=0, role="slider", **{
                "aria-label": "Comparison divider", "aria-valuemin": "5", "aria-valuemax": "95", "aria-valuenow": "50"},
                children=[html.Span("K-MEANS · ALL RECORDS", className="split-l mono"),
                          html.Span("OPTICS · 15,000 SAMPLE", className="split-r mono")]),
            html.Div(className="geo-loading mono", children="LOADING GEOGRAPHY…"),
        ]),
        html.Div(className="geo-hud mono", children=[
            html.Span("CHICAGO · IL", className="hud-a"),
            html.Span("", className="hud-cam"),
            html.Span("CELL 400 M · EPSG:32616", className="hud-b"),
        ]),
        html.Div(className="geo-legend", **{"aria-live": "polite"}),
        html.Div(className="geo-inspect", **{"aria-live": "polite"}),
    ])


def comparison_table():
    t = data.cluster_tables()["spatial_comparison"]
    s = data.spatial_summary()
    km, op = t.iloc[0], t.iloc[1]
    rows = [
        ("Data scope", f"All {s['records']:,} records", f"Sample of {s['optics_sample']:,}"),
        ("Clusters", f"{int(km.clusters)}", f"{int(op.clusters)} + noise"),
        ("Records assigned (sample)", f"{km.coverage:.0%}", f"{op.coverage:.1%}"),
        ("Largest cluster share", f"{km.largest_assigned_share:.1%}", f"{op.largest_assigned_share:.1%}"),
        ("Silhouette, own assigned points", f"{km.clustered_silhouette:.3f}", f"{op.clustered_silhouette:.3f}"),
        ("Silhouette, OPTICS-assigned points", f"{km.silhouette_on_optics_assigned:.3f}",
         f"{op.silhouette_on_optics_assigned:.3f}"),
        ("Repeat-sample check", "—", f"{s['optics_repeat_clusters']} clusters · ARI {s['optics_overlap_ari']:.3f}"),
    ]
    return html.Table(className="data-table compare-table", children=[
        html.Caption("Matched 15,000-record sample, from summary.json → spatial_comparison"),
        html.Thead(html.Tr([html.Th("Indicator"), html.Th("K-Means"), html.Th("OPTICS")])),
        html.Tbody([html.Tr([html.Th(a, scope="row"), html.Td(b, className="mono"), html.Td(c, className="mono")])
                    for a, b, c in rows]),
    ])


def limitations():
    return html.Ul(className="limits", children=[
        html.Li("K-Means uses every cleaned record; OPTICS uses a reproducible 15,000-record sample. The maps do not share a data scope."),
        html.Li("OPTICS clusters are exploratory density structures. Their boundaries shift on a repeat sample."),
        html.Li("A negative silhouette means points are, on average, closer to another cluster than to their own."),
        html.Li("Neither map is a crime-risk map. Counts are not adjusted for population, footfall or reporting."),
    ])


def geography():
    s = data.spatial_summary()
    op = data.cluster_tables()["optics_summary"]
    big = op[op.cluster != -1].sort_values("records").iloc[-1]
    return chapter(3, "geography", "SPATIAL CLUSTERING", "The hidden geography",
                   "Two clustering methods read the same city differently. Scroll to move through the analysis, "
                   "or use the layer switch at any time.", setting=dict(
                       bg="street", cast=[("spatial", "pos-a", True)]), children=[
        lazy("ch03"),
        html.Div(className="geo-stage", **{"data-lazy": "ch03"}, children=[
            html.Div(className="geo-steps", children=[
                html.Article(className="geo-step", **{"data-step": m}, children=[
                    html.Span(f"STAGE {i}/6", className="mono step-tag"), html.H3(t), html.P(p)])
                for i, (m, t, p) in enumerate(geo_steps(), 1)
            ]),
            html.Div(className="geo-sticky", children=geo_block("st")),
        ]),
        html.Div(className="geo-after", children=[
            html.Div(className="grid-2-1", children=[
                panel("Comparing the methods", [comparison_table(), limitations()], kicker="VERIFIED NOTEBOOK EXPORT",
                      explain="Silhouette ranges from −1 to 1 and measures how much closer each point is to its own "
                              "cluster than to the next one. Coverage is the share of sampled records assigned to a "
                              "cluster. ARI (adjusted Rand index) compares two partitions: 1 is identical, 0 is chance.",
                      expand=False),
                html.Div(className="stack", children=[
                    panel("Choosing k", graph("g-kselect"), kicker="K-MEANS · SILHOUETTE BY K",
                          explain="Silhouette is computed on a fixed 4,000-record evaluation sample for each k. "
                                  "k = 2 scores highest; larger k values split the city further but separate it less cleanly."),
                    panel("OPTICS cluster sizes", graph("g-osizes"), kicker=f"{s['optics_clusters']} CLUSTERS + NOISE",
                          explain=f"Sampled records per OPTICS cluster, with noise shown separately. The largest "
                                  f"assigned cluster, C{int(big.cluster)}, holds {int(big.records):,} records with a "
                                  f"mean distance to its centre of {big.mean_radius_m / 1000:.1f} km."),
                ]),
            ]),
        ]),
    ])


# ---------- 04 ----------

def apriori_block(prefix):
    s = data.spatial_summary()
    return html.Div(className="board", id=f"{prefix}-board", children=[
        html.Div(className="board-controls", children=[
            html.Div(className="ctrl", children=[html.Label("Minimum support", htmlFor=f"{prefix}-sup"),
                dcc.Slider(id=f"{prefix}-sup", min=1, max=10, step=0.5, value=1, marks={1: "1%", 5: "5%", 10: "10%"},
                           tooltip={"placement": "bottom", "template": "{value}%"})]),
            html.Div(className="ctrl", children=[html.Label("Minimum confidence", htmlFor=f"{prefix}-conf"),
                dcc.Slider(id=f"{prefix}-conf", min=25, max=95, step=5, value=25, marks={25: "25%", 60: "60%", 95: "95%"},
                           tooltip={"placement": "bottom", "template": "{value}%"})]),
            html.Div(className="ctrl", children=[html.Label("Minimum lift", htmlFor=f"{prefix}-lift"),
                dcc.Slider(id=f"{prefix}-lift", min=1.25, max=9.5, step=0.25, value=2, marks={1.25: "1.25", 3: "3", 6: "6", 9.5: "9.5"},
                           tooltip={"placement": "bottom"})]),
            html.Div(className="ctrl ctrl--row", children=[
                html.Label("Search association rules", htmlFor=f"{prefix}-search", className="sr-only"),
                dcc.Input(id=f"{prefix}-search", type="search", placeholder="Search items, e.g. street",
                          debounce=0.3, className="search"),
                dcc.Checklist(id=f"{prefix}-persist", options=[{"label": "Persisted only", "value": "p"}],
                              value=[], className="toggle"),
            ]),
            html.P(id=f"{prefix}-count", className="mono board-count", **{"aria-live": "polite"}),
        ]),
        html.Div(className="board-canvas", children=[
            cyto.Cytoscape(id=f"{prefix}-net", elements=[], stylesheet=STYLESHEET, minZoom=0.35, maxZoom=2.5,
                           layout={"name": "preset", "fit": True, "padding": 28, "animate": True, "animationDuration": 350},
                           style={"width": "100%", "height": "100%"}, boxSelectionEnabled=False,
                           responsive=True),
            html.Div(className="board-legend mono", children=[
                html.Span([html.I(className="lg-item"), "evidence card"]),
                html.Span([html.I(className="lg-rule"), "rule pin (size = support, colour = lift)"]),
                html.Span([html.I(className="lg-ante"), "red string: antecedent"]),
                html.Span([html.I(className="lg-cons"), "arrow: consequent"]),
                html.Span([html.I(className="lg-lapsed"), "did not persist"]),
            ]),
        ]),
        html.Aside(className="board-inspect", children=[
            html.Div(id=f"{prefix}-inspect", className="case-card"),
            html.Div(className="top-rules", children=[html.P("STRONGEST RULES BY LIFT", className="kicker mono"),
                                                       html.Ol(id=f"{prefix}-top")]),
        ]),
        html.Details(className="table-alt", children=[
            html.Summary("Table view of the filtered rules"),
            html.Div(id=f"{prefix}-table", className="table-scroll"),
        ]),
        dcc.Store(id=f"{prefix}-focus"),
        html.P([f"Discovery: {s['discovery_records']:,} records before {s['cutoff']}. "
                f"Later check: {s['later_records']:,} records from {s['cutoff']}. "
                "A rule persisted if it kept support ≥ 1%, confidence ≥ 25% and lift ≥ 1.25 in the later period."],
               className="note board-note"),
    ])


def method_track():
    s = data.spatial_summary()
    cards = [
        (f"{s['discovery_records']:,}", "records before the cutoff become transactions of six items each."),
        (f"{s['frequent_items']}", "single items appear in at least 1% of those records."),
        (f"{s['itemsets']:,}", "frequent itemsets of one to three items survive Apriori's pruning."),
        (f"{s['rules']}", "rules keep confidence ≥ 25% and lift ≥ 1.25, start from a type or location, and add "
                          "at least 3 points of confidence when they use two items."),
        (f"{s['later_records']:,}", f"later records, from {s['cutoff']}, are used only for the check."),
        (f"{s['persistent_rules']}", "rules meet all three thresholds again on those later records."),
    ]
    return html.Div(className="htrack-wrap", **{"data-htrack": ""}, children=html.Div(className="htrack", children=[
        html.Div(className="hcard", children=[html.Span(f"STEP {i}", className="mono step-tag"),
                                              html.Div(n, className="hc-n"), html.P(t)])
        for i, (n, t) in enumerate(cards, 1)
    ]))


def evidence():
    s = data.spatial_summary()
    return chapter(4, "evidence", "FREQUENT PATTERNS", "Connecting the evidence",
                   f"Apriori treats each record as a set of six facts: type, location, time of day, weekday or weekend, "
                   f"arrest and domestic flag. {s['rules']} rules passed the thresholds; {s['persistent_rules']} held again "
                   "on later records.", setting=dict(bg="board-room", cast=[("spatial", "pos-a", True)]), children=[
        method_track(),
        lazy("ch04"),
        html.Div(**{"data-lazy": "ch04"}, children=[scope("Precomputed by notebook 02. Filters elsewhere do not retrain Apriori."),
                                                    apriori_block("st")]),
    ])


# ---------- 05 ----------

def forecast_pending():
    return pending(
        "Prophet forecast of daily record counts",
        "Russine POUELMO NGONDIA",
        "The forecast, its uncertainty interval and its evaluation are being produced in the team's forecasting "
        "notebook. Nothing on this page is a prediction.",
        "mj/website/data/prophet_forecast.csv (ds, yhat, yhat_lower, yhat_upper) + metrics.json",
    )


def forecast_summary(fc):
    """Side card for Russine's verified Prophet export: horizon, MAE/MAPE and a short reading note."""
    m = fc["metrics"]
    future = fc["future"]
    mean_hat = float(future["yhat"].mean()) if len(future) else None
    horizon_stats = [
        stat(str(m.get("horizon_days", len(future))), "days ahead",
             f"{future['ds'].min():%d %b %Y} – {future['ds'].max():%d %b %Y}" if len(future) else None),
    ]
    if mean_hat is not None:
        horizon_stats.append(stat(f"{mean_hat:.0f}", "mean forecast / day", "across the 30-day horizon"))
    children = [
        html.P([html.Span("PROPHET · 30 DAYS", className="ch-tab"), " CITY-WIDE"], className="kicker"),
        html.Div(className="stat-row stat-row--tight", children=horizon_stats),
    ]
    if "mae" in m and "mape" in m:
        children.append(html.Div(className="stat-row stat-row--tight", children=[
            stat(f"{m['mae']:.1f}", "MAE (records / day)", f"backtest on last {m.get('test_days', 30)} complete days"),
            stat(f"{m['mape']:.1f}%", "MAPE", f"backtest: {m.get('backtest_train_days', 333)} training days"),
        ]))
    children.extend([
        note("The final Prophet model was trained on 363 complete days. The backtest used 333 training days and 30 held-out days. "
             "The mustard band is the uncertainty interval; the navy dotted line is the point forecast. "
             "This is a city-wide model — it does not change with crime-type or ward filters."),
        note("Analysis and export by Russine POUELMO NGONDIA (Prophet_part.ipynb).", cls="credit-note"),
    ])
    return html.Div(className="forecast-card", children=children)


def time_chapter():
    t = data.time_facts()
    fc = data.forecast()
    (hi_m, hi_v), (lo_m, lo_v) = t["top_month"], t["low_month"]
    (b_day, b_n), (q_day, q_n) = t["busiest"], t["quietest"]
    explain = ("Thin line: observed records per day. Red: centred 7-day average. Hollow markers are the two "
               "partial edge days.")
    if fc is not None:
        explain += (" Navy dotted line: Prophet point forecast for the next "
                    f"{fc['metrics'].get('horizon_days', len(fc['future']))} days. Mustard band: uncertainty interval "
                    "(yhat_lower – yhat_upper). Methodology and export by Russine POUELMO NGONDIA.")
    else:
        explain += " The shaded zone to the right is where the forecast will appear once delivered."
    return chapter(5, "time", "TEMPORAL PATTERNS", "Beyond the present",
                   f"The record, day by day. {hi_m:%B} runs {100 * (hi_v / lo_v - 1):.0f}% above {lo_m:%B}; "
                   f"{t['busiest_days'][0]}s and {t['busiest_days'][1]}s are the busiest days of the week.", setting=dict(
                       bg="time-desk", cast=[("time", "pos-a", False)],
                       props=[sign("prop-barricade")] if fc is None else []),
                   children=[
        lazy("ch05"),
        html.Div(className="time-grid", **{"data-lazy": "ch05"}, children=[
            html.Div(className="time-main", children=[
                panel("A year of records — and the next 30 days" if fc is not None else "A year of records",
                      graph("t-line", cls="draw-line"),
                      kicker="OBSERVED · PROPHET FORECAST" if fc is not None else "HISTORICAL · OBSERVED",
                      explain=explain),
                panel("The year as a calendar", graph("t-cal"), kicker="ONE CELL PER DAY",
                      explain="Rows are weekdays, columns are weeks. Brighter cells hold more records. Partial edge days are blank."),
            ]),
            html.Aside(className="time-side", children=[
                stat(f"{b_n}", "busiest complete day", f"{b_day:%A %d %B %Y}", count=b_n),
                stat(f"{q_n}", "quietest complete day", f"{q_day:%A %d %B %Y}", count=q_n),
                stat(f"{hi_v:.0f}", f"records / day, {hi_m:%B}", "highest monthly rate", count=round(hi_v)),
                stat(f"{lo_v:.0f}", f"records / day, {lo_m:%B}", "lowest monthly rate", count=round(lo_v)),
                html.Div(id="t-forecast", children=forecast_pending() if fc is None else forecast_summary(fc)),
            ]),
        ]),
    ])


# ---------- 06 ----------

def weather_chapter():
    w = data.weather_results()
    if w is None:
        body = [pending("Weather and crime", "Dinh Chi NGUYEN", "The weather table could not be loaded.",
                        "data/chicago_weather.csv")]
    else:
        ind = w["indicators"]
        wet = ind["by_precipitation"]
        snow = w["by_snow"]
        temp = ind["by_temperature"]
        body = [
            lazy("ch06"),
            html.Div(className="weather-grid", **{"data-lazy": "ch06"}, children=[
                html.Div(className="weather-stats", children=[
                    stat(f"r = {ind['correlation']:.2f}", "daily records vs mean temperature",
                         f"{len(w['daily'])} complete days · partial first and last days removed", cls="stat--big"),
                    stat(f"+{ind['crimes_per_degree']:.1f}", "records per day for each extra °C", "slope of the trend line"),
                    html.Div(className="atmo-cards", children=[
                        html.Button(className="atmo-card", **{"data-atmo": "warm"}, children=[
                            html.Span("ABOVE 20 °C", className="mono"),
                            html.Strong(f"{temp.loc['Above 20°C', 'mean']:.0f}"),
                            html.Span(f"per day · {int(temp.loc['Above 20°C', 'count'])} days")]),
                        html.Button(className="atmo-card", **{"data-atmo": "cold"}, children=[
                            html.Span("BELOW 0 °C", className="mono"),
                            html.Strong(f"{temp.loc['Below 0°C', 'mean']:.0f}"),
                            html.Span(f"per day · {int(temp.loc['Below 0°C', 'count'])} days")]),
                        html.Button(className="atmo-card", **{"data-atmo": "rain"}, children=[
                            html.Span("WET ≥ 1 MM", className="mono"),
                            html.Strong(f"{wet.loc['Wet day (≥ 1 mm)', 'mean']:.0f}"),
                            html.Span(f"vs {wet.loc['Dry day', 'mean']:.0f} dry · {int(wet.loc['Wet day (≥ 1 mm)', 'count'])} days")]),
                        html.Button(className="atmo-card", **{"data-atmo": "snow"}, children=[
                            html.Span("SNOW ≥ 1 CM", className="mono"),
                            html.Strong(f"{snow.loc['Snow ≥ 1 cm', 'mean']:.0f}"),
                            html.Span(f"vs {snow.loc['No snow', 'mean']:.0f} · {int(snow.loc['Snow ≥ 1 cm', 'count'])} days")]),
                    ]),
                    note("Warm days are also summer days: longer evenings, school holidays, more people outside. "
                         "Temperature and season move together, so this is correlation, not causation. "
                         f"Rain barely moves the daily count; the {int(snow.loc['Snow ≥ 1 cm', 'count'])} snow days "
                         "are few and all in winter."),
                ]),
                html.Div(className="weather-charts", children=[
                    panel("Records and temperature through the year", graph("w-line"), kicker="7-DAY AVERAGES",
                          explain="Top: records per day. Bottom: daily mean temperature at 41.88° N, 87.63° W "
                                  "(Open-Meteo archive). Two panels with one shared date axis, as in Chi's original design."),
                    html.Div(className="grid-2", children=[
                        panel("One dot per day", graph("w-scatter"), kicker="TEMPERATURE × RECORDS",
                              explain="Pearson r measures how closely the two move together (−1 to 1). The dashed line "
                                      "is the least-squares trend; its slope is the records-per-degree figure."),
                        panel("Which types follow the heat", graph("w-sens"), kicker="r BY CRIME TYPE",
                              explain="Correlation between each type's daily count and daily mean temperature, for the "
                                      "ten most common types."),
                    ]),
                    panel("Average day by temperature band", graph("w-groups"), kicker="RECORDS PER DAY",
                          explain="Days grouped by mean temperature. Each bar is the average daily count for its group; "
                                  "hover for the number of days."),
                ]),
            ]),
            note("Analysis, functions and weather table by Dinh Chi NGUYEN (notebooks/03_weather_and_dashboard.ipynb). "
                 f"The figures above are his notebook's results on {w['records']:,} records from complete days; the "
                 "snowfall comparison is added with the same daily table. Weather: Open-Meteo historical archive, "
                 "CC BY 4.0.", cls="credit-note"),
        ]
    sky = html.Div(className="wx", children=[
        html.Div(className="wx-tint"),
        img("environment/sun.webp", cls="wx-sun", width=65, height=65),
        img("environment/cloud-big.webp", cls="wx-cloud k1", width=94, height=54),
        img("environment/cloud-long.webp", cls="wx-cloud k2", width=98, height=21),
        img("environment/cloud-rain.webp", cls="wx-storm k3", width=94, height=53),
        img("environment/cloud-rain.webp", cls="wx-storm k4", width=94, height=53),
        html.Canvas(id="atmo", className="atmo"),
    ])
    return chapter(6, "weather", "EXTERNAL DATASET", "Atmospheric intelligence",
                   "Daily Chicago weather joined to daily record counts. Temperature tracks the record closely; "
                   "rain does not.", body, setting=dict(bg="weather-roof", cast=[("weather", "pos-a", False)],
                       props=[img("environment/umbrella.webp", cls="prop prop-umbrella", width=72, height=63)],
                       extra=sky))


# ---------- 07 ----------

def finale():
    f = data.facts()
    s = data.spatial_summary()
    w = data.weather_results()
    t = data.time_facts()
    name, n, share = t["top_type"]
    fc = data.forecast()
    findings = [
        ("02", f"{n:,}", f"{name.lower()} records, the most common type at {share:.1f}% of all records"),
        ("02", f"{f['arrest_pct']:.1f}%", f"of records note an arrest; for narcotics it is {t['narcotics_arrest_pct']:.0f}%"),
        ("03", f"{s['kmeans_silhouette']:.3f}", "K-Means silhouette for a two-region north/south split"),
        ("03", f"{s['optics_coverage']:.1%}", f"of the OPTICS sample assigned to {s['optics_clusters']} dense clusters"),
        ("04", f"{s['top_lift']:.1f}×", "lift of the strongest rule: arrest on the street → narcotics"),
        ("05", f"{fc['metrics']['mape']:.1f}%" if fc and "mape" in fc["metrics"] else "—",
         "Prophet MAPE on a 30-day backtest (Russine POUELMO NGONDIA)"),
        ("06", f"{w['indicators']['correlation']:.2f}" if w else "—", "correlation between daily records and temperature"),
    ]
    return chapter(7, "finale", "CASE SUMMARY", "Back to headquarters",
                   "Every result in this story, with filters, maps and exports, in the Intelligence Centre.", setting=dict(
                       bg="headquarters", cast=[("statistician", "pos-0", False), ("time", "pos-1", False),
                                                  ("weather", "pos-2", False)]), children=[
        html.Div(className="finale-grid", children=[
            html.Ol(className="findings", children=[
                html.Li(html.A(href=f"#ch{c}", **{"data-nav": f"ch{c}"}, children=[
                    html.Span(f"CH {c}", className="px f-c"), html.Span(v, className="f-v"), html.Span(t, className="f-t")]))
                for c, v, t in findings
            ]),
            html.Div(className="finale-cta", children=[
                dcc.Link(className="cta-block", href="/explorer", children=[
                    html.Span("OPEN THE", className="px"), html.Strong("Intelligence Centre"),
                    html.Span("Explorer mode · press E", className="cta-s")]),
                html.Table(className="data-table status-table", children=[
                    html.Caption("Analysis status"),
                    html.Tbody([html.Tr([html.Td([name, status_sources(sources)]), html.Td(owner, className="dim"), html.Td(status_chip(level))])
                                for name, owner, level, sources in data.analysis_status()]),
                ]),
            ]),
        ]),
    ])


def footer():
    f = data.facts()
    return html.Footer(className="site-foot", children=[
        html.Div(className="foot-grid", children=[
            html.Div([html.P(["CHICAGO", html.Br(), "AFTER DARK"], className="foot-mark"),
                      html.P("Programming for Data Science · ESILV · final project", className="dim")]),
            html.Div([html.P("TEAM", className="kicker mono"),
                      html.Ul([html.Li([html.Strong(n), html.Span(r, className="dim")]) for n, r in data.TEAM])]),
            html.Div([html.P("DATA", className="kicker mono"),
                      html.P(["Crimes — One year prior to present, ",
                              html.A("City of Chicago Data Portal", href=data.SOURCE_URL, target="_blank", rel="noopener"),
                              f". Frozen copy, {f['start']:%d %b %Y} – {f['end']:%d %b %Y}."]),
                      html.P(["Weather: ", html.A("Open-Meteo", href="https://open-meteo.com/", target="_blank", rel="noopener"),
                              " historical archive (CC BY 4.0). Boundaries: City of Chicago."], className="dim")]),
        ]),
        html.P("Dashboard design and development: Mahij Gosai. Each analysis is credited to its author above.",
               className="foot-credit dim"),
    ])


def layout():
    return html.Div(className="story", id="story", children=[
        opening(), case_file(), transit(1), anatomy(), transit(2), geography(), transit(3), evidence(),
        transit(4, night=True), time_chapter(), transit(5, night=True), weather_chapter(), transit(6, night=True),
        finale(), footer(),
    ])
