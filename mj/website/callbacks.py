"""Dash callbacks. Heavy results are read from cache; nothing here reruns clustering or Apriori."""
from urllib.parse import parse_qs

import math

import pandas as pd
from dash import ALL, Input, Output, State, ctx, dcc, html
from dash.exceptions import PreventUpdate

from mj.website import data, explorer, figures as fx, story
from mj.website.components import stat
from mj.website.network import FIELD_COLORS, build_elements, interpret, split


def _story_layout():
    if not hasattr(_story_layout, "tree"):
        _story_layout.tree = story.layout()
    return _story_layout.tree


def filter_rules(sup, conf, lift, query, persist):
    r = data.rules()
    t = r[(r.support >= (sup or 1) / 100 - 1e-12) & (r.confidence >= (conf or 25) / 100 - 1e-12) & (r.lift >= (lift or 1.25))]
    if persist and "p" in persist:
        t = t[t.persistent]
    if query:
        text = (t.antecedent + " " + t.consequent).str.lower()
        for token in query.lower().split():
            t = t[text.loc[t.index].str.contains(token, regex=False)]
    return t.sort_values(["lift", "support"], ascending=False)


def _chip(item):
    field, value = item.split("=", 1)
    return html.Span([html.Span(field.upper(), className="chip-f"), value],
                     className="item-chip", style={"--c": FIELD_COLORS.get(field, "#F7E5BC")})


def _pct(v):
    return f"{100 * v:.2f}%"


def inspector(prefix, table, focus):
    s = data.spatial_summary()
    clear = html.Button("Clear selection", id={"type": f"{prefix}-pick", "index": "__clear"}, className="link-btn")
    if focus and focus in set(table.rule_id):
        r = table.set_index("rule_id").loc[focus]
        rows = [("Records", f"{r.discovery_count:,}", f"{r.later_count:,}"),
                ("Support", _pct(r.support), _pct(r.later_support)),
                ("Confidence", f"{100 * r.confidence:.1f}%", f"{100 * r.later_confidence:.1f}%"),
                ("Lift", f"{r.lift:.2f}", f"{r.later_lift:.2f}")]
        return [
            html.Div(className="case-top", children=[html.Span(f"CASE {focus}", className="mono accent"),
                                                     html.Span("PERSISTED" if r.persistent else "DID NOT PERSIST",
                                                               className="verdict " + ("ok" if r.persistent else "lapsed"))]),
            html.P("IF A RECORD HAS", className="kicker mono"),
            html.Div([_chip(i) for i in split(r.antecedent)], className="chips"),
            html.P("IT OFTEN ALSO HAS", className="kicker mono"),
            html.Div([_chip(r.consequent)], className="chips"),
            html.Table(className="data-table case-table", children=[
                html.Thead(html.Tr([html.Th(""), html.Th("Discovery"), html.Th(f"From {s['cutoff']}")])),
                html.Tbody([html.Tr([html.Th(a, scope="row"), html.Td(b, className="mono"), html.Td(c, className="mono")])
                            for a, b, c in rows])]),
            html.P(interpret(r, s["cutoff"]), className="interp"),
            clear,
        ]
    if focus and "=" in focus:
        support = data.itemsets().set_index("itemset")["support"].get(focus)
        as_ante = table.antecedent.map(lambda a: focus in split(a)).sum()
        as_cons = (table.consequent == focus).sum()
        return [
            html.Div(className="case-top", children=[html.Span("ITEM", className="mono accent")]),
            html.Div([_chip(focus)], className="chips"),
            html.P(f"Present in {_pct(support)} of discovery records." if support is not None else "", className="interp"),
            html.P(f"Antecedent in {as_ante} and consequent in {as_cons} of the {len(table)} rules shown.", className="interp"),
            clear,
        ]
    persisted = int(table.persistent.sum())
    return [
        html.Div(className="case-top", children=[html.Span("CASE FILE", className="mono accent")]),
        html.P("Select a pushpin (rule) or a card (item) on the board, or a rule from the list below.", className="interp"),
        html.Div(className="stat-row stat-row--tight", children=[
            stat(f"{len(table)}", "rules shown"), stat(f"{persisted}", "persisted"),
            stat(f"{table.lift.max():.2f}" if len(table) else "—", "highest lift")]),
    ]


def rules_table(prefix, table):
    if table.empty:
        return html.P("No rule meets these thresholds.", className="note")
    head = ["Rule", "Antecedent", "Consequent", "Support", "Confidence", "Lift", "Later lift", "Persisted"]
    body = [html.Tr([
        html.Td(html.Button(r.rule_id, id={"type": f"{prefix}-pick", "index": r.rule_id}, className="link-btn mono")),
        html.Td(r.antecedent), html.Td(r.consequent), html.Td(_pct(r.support), className="mono"),
        html.Td(f"{100 * r.confidence:.1f}%", className="mono"), html.Td(f"{r.lift:.2f}", className="mono"),
        html.Td(f"{r.later_lift:.2f}", className="mono"), html.Td("yes" if r.persistent else "no", className="mono"),
    ]) for r in table.itertuples()]
    return html.Table(className="data-table rules-table", children=[
        html.Caption("Association rules from results/spatial_patterns/association_rules.csv"),
        html.Thead(html.Tr([html.Th(h, scope="col") for h in head])), html.Tbody(body)])


def register_apriori(app, p, gate=None):
    inputs = [Input(f"{p}-sup", "value"), Input(f"{p}-conf", "value"), Input(f"{p}-lift", "value"),
              Input(f"{p}-search", "value"), Input(f"{p}-persist", "value"), Input(f"{p}-focus", "data")]
    if gate:
        inputs.append(Input(gate, "data"))

    @app.callback(Output(f"{p}-net", "elements"), Output(f"{p}-count", "children"), Output(f"{p}-table", "children"),
                  Output(f"{p}-top", "children"), Output(f"{p}-inspect", "children"), *inputs,
                  prevent_initial_call=bool(gate))
    def update(sup, conf, lift, query, persist, focus, *ready):
        if gate and not ready[0]:
            raise PreventUpdate
        t = filter_rules(sup, conf, lift, query, persist)
        top = [html.Li(html.Button(id={"type": f"{p}-pick", "index": r.rule_id}, className="top-rule", children=[
            html.Span(r.rule_id, className="mono dim"), html.Span(f"{r.antecedent} → {r.consequent}"),
            html.Span(f"{r.lift:.2f}×", className="mono accent")])) for r in t.head(6).itertuples()]
        count = f"{len(t)} OF {len(data.rules())} RULES · {int(t.persistent.sum())} PERSISTED"
        return build_elements(t, focus), count, rules_table(p, t), top, inspector(p, t, focus)

    @app.callback(Output(f"{p}-focus", "data"), Input(f"{p}-net", "tapNodeData"),
                  Input({"type": f"{p}-pick", "index": ALL}, "n_clicks"), prevent_initial_call=True)
    def set_focus(node, _clicks):
        trig = ctx.triggered_id
        if isinstance(trig, dict):
            if not ctx.triggered[0]["value"]:
                raise PreventUpdate
            return None if trig["index"] == "__clear" else trig["index"]
        return node["id"] if node else None


def register(app):
    @app.callback(Output("page", "children"), Output("nav-story", "className"), Output("nav-explorer", "className"),
                  Input("url", "pathname"), State("url", "search"))
    def route(path, search):
        if path and path.rstrip("/").endswith("/explorer"):
            panel_key = parse_qs((search or "").lstrip("?")).get("panel", ["records"])[0]
            return explorer.layout(panel_key), "mode-link", "mode-link is-active"
        return _story_layout(), "mode-link is-active", "mode-link"

    app.clientside_callback(
        """function(path){ document.body.dataset.mode = (path || '').indexOf('/explorer') >= 0 ? 'explorer' : 'story';
                           return window.dash_clientside.no_update; }""",
        Output("mode", "data"), Input("url", "pathname"))

    # ----- Chapter 02 cross-filter -----
    @app.callback(Output("anatomy-stats", "children"), Output("a-clock", "figure"), Output("a-week", "figure"),
                  Output("a-month", "figure"), Output("a-locations", "figure"), Output("a-wards", "figure"),
                  Output("a-beats", "figure"), Output({"type": "crime-pick", "index": ALL}, "className"),
                  Input({"type": "crime-pick", "index": ALL}, "n_clicks"), prevent_initial_call=True)
    def pick_type(_):
        if not ctx.triggered[0]["value"]:
            raise PreventUpdate
        sel = ctx.triggered_id["index"]
        sel = None if sel == "ALL" else sel
        df = data.crimes()
        if sel:
            df = df[df["PRIMARY DESCRIPTION"] == sel]
        figs = story.anatomy_figures(df, sel)
        classes = ["rank-row is-active" if (i["id"]["index"] == (sel or "ALL")) else "rank-row"
                   for i in ctx.inputs_list[0]]
        return (story.anatomy_stats(df, sel), figs["clock"], figs["week"], figs["month"], figs["locations"],
                figs["wards"], figs["beats"], classes)

    # ----- lazy chapters -----
    @app.callback(Output("st-map-a", "figure"), Output("st-map-b", "figure"), Output("g-kselect", "figure"),
                  Output("g-osizes", "figure"), Input("lazy-ch03", "data"), prevent_initial_call=True)
    def ch03(ready):
        if not ready:
            raise PreventUpdate
        a, b = fx.geo_figures()
        return a, b, fx.kmeans_selection(), fx.optics_sizes()

    @app.callback(Output("t-line", "figure"), Output("t-cal", "figure"), Input("lazy-ch05", "data"),
                  prevent_initial_call=True)
    def ch05(ready):
        if not ready:
            raise PreventUpdate
        return fx.timeline(), fx.calendar()

    @app.callback(Output("w-line", "figure"), Output("w-scatter", "figure"), Output("w-sens", "figure"),
                  Output("w-groups", "figure"), Input("lazy-ch06", "data"), prevent_initial_call=True)
    def ch06(ready):
        w = data.weather_results()
        if not ready or w is None:
            raise PreventUpdate
        return (fx.weather_timeline(w["daily"]), fx.weather_scatter(w["daily"]), fx.weather_sensitivity(w["sensitivity"]),
                fx.temperature_groups(w["indicators"]["by_temperature"]))

    register_apriori(app, "st", gate="lazy-ch04")
    register_apriori(app, "ex")

    # ----- Explorer -----
    @app.callback(Output("ex-filter", "data"), Input("ex-dates", "start_date"), Input("ex-dates", "end_date"),
                  Input("ex-types", "value"), Input("ex-wards", "value"))
    def collect(start, end, types, wards):
        return {"start": start, "end": end, "types": types or [], "wards": wards or []}

    @app.callback(Output("ex-dates", "start_date", allow_duplicate=True), Output("ex-dates", "end_date", allow_duplicate=True),
                  Input({"type": "ex-preset", "index": ALL}, "n_clicks"), prevent_initial_call=True)
    def preset(_):
        if not ctx.triggered[0]["value"]:
            raise PreventUpdate
        _, start, end = explorer.presets()[ctx.triggered_id["index"]]
        return start.date(), end.date()

    @app.callback(Output("ex-dates", "start_date", allow_duplicate=True), Output("ex-dates", "end_date", allow_duplicate=True),
                  Output("ex-types", "value", allow_duplicate=True), Output("ex-wards", "value", allow_duplicate=True),
                  Input("ex-reset", "n_clicks"), prevent_initial_call=True)
    def reset(n):
        if not n:
            raise PreventUpdate
        f = data.facts()
        return f["start"].date(), f["end"].date(), [], []

    @app.callback(Output("ex-types", "value", allow_duplicate=True), Input("ex-types-fig", "clickData"),
                  State("ex-types", "value"), prevent_initial_call=True)
    def click_type(click, current):
        if not click:
            raise PreventUpdate
        name = click["points"][0]["y"]
        current = list(current or [])
        return [t for t in current if t != name] if name in current else current + [name]

    @app.callback(Output("ex-wards", "value", allow_duplicate=True), Input("ex-map", "clickData"),
                  State("ex-wards", "value"), State("ex-mapview", "value"), prevent_initial_call=True)
    def click_ward(click, current, view):
        if not click or view != "wards":
            raise PreventUpdate
        ward = int(click["points"][0]["location"])
        current = list(current or [])
        return [w for w in current if w != ward] if ward in current else current + [ward]

    @app.callback(Output("ex-content", "children"), Input("ex-panel", "value"))
    def show_panel(key):
        return explorer.PANEL_BUILDERS.get(key, explorer.records_panel)()

    app.clientside_callback(
        """function(key){ const u = new URL(window.location); u.searchParams.set('panel', key);
                          window.history.replaceState(window.history.state, '', u); return window.dash_clientside.no_update; }""",
        Output("ex-panel", "id"), Input("ex-panel", "value"), prevent_initial_call=True)

    def selection(f):
        f = f or {}
        return data.select(f.get("start"), f.get("end"), f.get("types"), f.get("wards")), f.get("start"), f.get("end")

    @app.callback(Output("ex-kpis", "children"), Input("ex-filter", "data"))
    def kpi_strip(f):
        df, start, end = selection(f)
        return explorer.kpis(df, start, end)

    @app.callback(Output("ex-map", "figure"), Output("ex-types-fig", "figure"), Output("ex-daily", "figure"),
                  Output("ex-clock", "figure"), Output("ex-week", "figure"), Output("ex-locations", "figure"),
                  Input("ex-filter", "data"), Input("ex-mapview", "value"))
    def records(f, view):
        df, start, end = selection(f)
        if df.empty:
            e = fx.empty()
            return fx.explorer_map(df), e, e, e, e, e
        types = fx.ranked_bars(df["PRIMARY DESCRIPTION"].value_counts().head(12), label_width=190)
        types.update_traces(marker_color=[("#D93632" if t in (f or {}).get("types", []) else "#F17B65")
                                          for t in df["PRIMARY DESCRIPTION"].value_counts().head(12).index[::-1]])
        return (fx.explorer_map(df, view, (f or {}).get("wards")), types, fx.timeline(df, show_forecast_zone=False, include_forecast=False, start=start, end=end),
                fx.hour_clock(df), fx.week_heatmap(df),
                fx.ranked_bars(df["LOCATION DESCRIPTION"].value_counts().head(8), label_width=250))

    @app.callback(Output("ex-history", "figure"), Input("ex-filter", "data"))
    def history(f):
        df, start, end = selection(f)
        # Filtered history only — never overlay the city-wide Prophet series on a subset.
        return fx.timeline(df, show_forecast_zone=False, include_forecast=False, start=start, end=end) if not df.empty else fx.empty()

    @app.callback(Output("ex-forecast", "figure"), Input("ex-panel", "value"))
    def explorer_forecast(panel):
        if panel != "forecast" or data.forecast() is None:
            raise PreventUpdate
        return fx.prophet_forecast_figure()

    @app.callback(Output("ex-weather-kpis", "children"), Output("ex-w-line", "figure"), Output("ex-w-scatter", "figure"),
                  Output("ex-w-groups", "figure"), Input("ex-filter", "data"))
    def weather(f):
        df, start, end = selection(f)
        daily = data.weather_daily(df, start, end) if not df.empty else None
        if daily is None or len(daily) < 3:
            e = fx.empty("Not enough days in this selection")
            return [], e, e, e
        from mj.website.weather import weather_indicators
        if daily.TEMP_MEAN.nunique() < 2:
            e = fx.empty("Not enough distinct temperatures")
            return [], fx.weather_timeline(daily), e, e
        ind = weather_indicators(daily)
        correlation = ind["correlation"]
        kp = [stat(f"r = {correlation:.2f}" if math.isfinite(correlation) else "—", "records vs temperature", f"{len(daily)} days"),
              stat(f"{ind['crimes_per_degree']:+.1f}", "records per day per °C"),
              *[stat(f"{row['mean']:.0f}", f"per day · {label.lower()}", f"{int(row['count'])} days")
                for label, row in ind["by_precipitation"].iterrows()]]
        return kp, fx.weather_timeline(daily), fx.weather_scatter(daily), fx.temperature_groups(ind["by_temperature"])

    @app.callback(Output("ex-rules-scatter", "figure"), Input("ex-sup", "value"), Input("ex-conf", "value"),
                  Input("ex-lift", "value"), Input("ex-search", "value"), Input("ex-persist", "value"))
    def rules_scatter(sup, conf, lift, query, persist):
        t = filter_rules(sup, conf, lift, query, persist)
        return fx.rules_scatter(t) if len(t) else fx.empty("No rule meets these thresholds")

    @app.callback(Output("ex-rules-download", "data"), Input("ex-rules-export", "n_clicks"), State("ex-sup", "value"),
                  State("ex-conf", "value"), State("ex-lift", "value"), State("ex-search", "value"),
                  State("ex-persist", "value"), prevent_initial_call=True)
    def export_rules(n, sup, conf, lift, query, persist):
        if not n:
            raise PreventUpdate
        t = filter_rules(sup, conf, lift, query, persist)
        return dcc.send_data_frame(t.to_csv, "chicago_after_dark_rules.csv", index=False)

    @app.callback(Output("ex-download", "data"), Input("ex-export", "n_clicks"), State("ex-filter", "data"),
                  prevent_initial_call=True)
    def export(n, f):
        if not n:
            raise PreventUpdate
        df, start, end = selection(f)
        parts = []
        for dim, series in (("type", df["PRIMARY DESCRIPTION"]), ("date", df["DAY"].dt.strftime("%Y-%m-%d")),
                            ("hour", df["HOUR"]), ("weekday", df["DOW"].map(dict(enumerate(data.DAYS)))),
                            ("ward", df["WARD"]), ("location", df["LOCATION DESCRIPTION"])):
            c = series.value_counts().rename_axis("value").reset_index(name="records")
            c.insert(0, "dimension", dim)
            parts.append(c)
        out = pd.concat(parts, ignore_index=True)
        tag = f"{(start or '')[:10]}_{(end or '')[:10]}".strip("_") or "all"
        return dcc.send_data_frame(out.to_csv, f"chicago_after_dark_aggregates_{tag}.csv", index=False)
