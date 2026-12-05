"""CHICAGO AFTER DARK — Dash entry point.

Run from the repository root:  python -m dashboard.website.app   → http://127.0.0.1:8050
From the final notebook's main block:  from dashboard.website.app import run_dashboard; run_dashboard()
"""
from pathlib import Path

from dash import Dash, dcc, html
from flask import jsonify

from dashboard.website import theme  # noqa: F401  (registers the Plotly template)
from dashboard.website import callbacks, data
from dashboard.website.components import icon
from dashboard.website.explorer import PANELS

ASSETS = Path(__file__).resolve().parent / "assets"

INDEX = """<!DOCTYPE html>
<html lang="en">
<head>
{%metas%}
<title>{%title%}</title>
<link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg">
{%favicon%}
<link rel="preload" href="/assets/fonts/pixelify-sans-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/press-start-2p-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/barlow-condensed-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
{%css%}
</head>
<body data-mode="story">
<script>
  try {
    var forced = /[?&]intro=1/.test(location.search);
    if ((forced || !sessionStorage.getItem('cad-intro')) && location.pathname.indexOf('/explorer') < 0
        && !matchMedia('(prefers-reduced-motion: reduce)').matches) document.body.classList.add('intro-pending');
    // Never leave the page veiled if scripts or data fail to load.
    setTimeout(function () { document.body.classList.remove('intro-pending'); }, 8000);
  } catch (e) {}
</script>
{%app_entry%}
<noscript>CHICAGO AFTER DARK needs JavaScript for its charts and maps.</noscript>
<footer>{%config%}{%scripts%}{%renderer%}</footer>
</body>
</html>"""


def nav():
    chapters = ["The squad and the evidence", "Anatomy of crime", "The hidden geography", "Connecting the evidence",
                "Beyond the present", "Atmospheric intelligence", "Back to headquarters"]
    return html.Nav(className="topbar", **{"aria-label": "Primary"}, children=[
        dcc.Link(className="brand", href="/", title="CHICAGO AFTER DARK", children=[
            html.Img(src="/assets/images/favicon.svg", alt="", width=28, height=28, className="brand-mark"),
            html.Span([html.Span("CHICAGO"), html.Span("AFTER DARK", className="brand-b")], className="brand-word"),
        ]),
        html.Ol(className="chapter-rail", **{"aria-label": "Chapters"}, children=[
            html.Li(html.A(f"{i:02d}", href=f"#ch{i:02d}", title=t, **{"data-nav": f"ch{i:02d}"}))
            for i, t in enumerate(chapters, 1)
        ]),
        html.Div(className="modes", children=[
            dcc.Link([icon("story"), "Story"], href="/", id="nav-story", className="mode-link is-active"),
            dcc.Link([icon("explorer"), "Explorer"], href="/explorer", id="nav-explorer", className="mode-link"),
        ]),
        html.Button([icon("search"), html.Span("⌘K", className="kbd-k")], id="palette-open", className="kbd-btn",
                    **{"aria-label": "Open command palette", "aria-keyshortcuts": "Meta+K Control+K"}),
        html.Div(className="read-progress", **{"aria-hidden": "true"}),
    ])


def palette():
    chapters = [("01", "The squad and the evidence"), ("02", "Anatomy of crime"), ("03", "The hidden geography"),
                ("04", "Connecting the evidence"), ("05", "Beyond the present"), ("06", "Atmospheric intelligence"),
                ("07", "Back to headquarters")]
    items = [(f"Chapter {n} · {t}", f"/#ch{n}", "story") for n, t in chapters]
    items += [(f"Explorer · {lab}", f"/explorer?panel={key}", "explorer") for key, lab in PANELS]
    items += [("Replay the opening sequence", "action:intro", "action"),
              ("Presentation mode (full screen)", "action:present", "action")]
    return html.Div(id="palette", className="palette", hidden=True, role="dialog",
                    **{"aria-modal": "true", "aria-label": "Command palette"}, children=[
        html.Div(className="palette-box", children=[
            html.Label("Search destinations", htmlFor="palette-q", className="sr-only"),
            dcc.Input(id="palette-q", type="text", placeholder="Jump to a chapter, panel or action…",
                      autoComplete="off", className="palette-input"),
            html.Ul(id="palette-list", role="listbox", children=[
                html.Li(role="option", children=html.Button(className="palette-item", **{"data-go": go}, children=[
                    html.Span(kind.upper(), className="mono dim"), html.Span(label)]))
                for label, go, kind in items
            ]),
            html.P("↑ ↓ to move · enter to open · esc to close · ? for shortcuts", className="palette-hint mono"),
        ]),
    ])


def intro_layer():
    return html.Div(id="intro", className="intro", **{"aria-hidden": "true"}, children=[
        html.Button("Skip intro", id="intro-skip", className="intro-skip mono", **{"aria-label": "Skip opening sequence"}),
    ])


def create_app():
    app = Dash(__name__, title="CHICAGO AFTER DARK · A data investigation", assets_folder=str(ASSETS), suppress_callback_exceptions=True,
               update_title=None, index_string=INDEX,
               meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"},
                          {"name": "description", "content": "A data investigation by four data detectives through "
                                                             "229,785 recorded crime records in Chicago, Nov 2025 – Nov 2026."},
                          {"name": "theme-color", "content": "#14283D"}])
    app.layout = html.Div(className="shell", children=[
        dcc.Location(id="url", refresh=False),
        dcc.Store(id="mode"),
        html.A("Skip to content", href="#page", className="skip-link"),
        nav(),
        html.Main(id="page", tabIndex="-1"),
        palette(),
        intro_layer(),
    ])

    @app.server.route("/api/cells")
    def cells():
        g = data.density_grid()
        return jsonify({"records": int(g.records.sum()),
                        "cells": g[["latitude", "longitude", "records"]].round(5).values.tolist()})

    callbacks.register(app)
    data.crimes()  # warm the cache before the first request
    return app


def run_dashboard(port=8050, debug=False):
    create_app().run(host="127.0.0.1", port=port, debug=debug)


if __name__ == "__main__":
    run_dashboard()
