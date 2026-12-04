"""Small layout builders shared by Story and Explorer modes."""
from dash import dcc, html

from dashboard.theme import GRAPH_CONFIG


def chapter_head(num, kicker, title, lede=None):
    return html.Header(className="chapter-head", children=[
        html.Div(f"{num:02d}", className="chapter-num", **{"aria-hidden": "true"}),
        html.P([html.Span(f"CHAPTER {num:02d}", className="mono"), html.Span(" / "), kicker], className="kicker"),
        html.H2(title, className="chapter-title", id=f"ch{num:02d}-title"),
        html.P(lede, className="lede") if lede else None,
    ])


def chapter(num, slug, kicker, title, lede, children, **attrs):
    return html.Section(
        id=f"ch{num:02d}", className=f"chapter chapter--{slug}",
        **{"data-chapter": f"{num:02d}", "aria-labelledby": f"ch{num:02d}-title"}, **attrs,
        children=[chapter_head(num, kicker, title, lede), *children],
    )


def stat(value, label, note=None, count=None, decimals=0, suffix="", cls=""):
    attrs = {}
    if count is not None:
        attrs = {"data-count": str(count), "data-decimals": str(decimals), "data-suffix": suffix}
    return html.Div(className=f"stat {cls}", children=[
        html.Div(value, className="stat-value", **attrs),
        html.Div(label, className="stat-label"),
        html.Div(note, className="stat-note") if note else None,
    ])


def info(text, summary="How to read this"):
    return html.Details(className="info", children=[html.Summary(summary), html.Div(text, className="info-body")])


def panel(title, body, kicker=None, explain=None, cls="", expand=True, pid=None):
    head = [html.Div([html.Span(kicker, className="panel-kicker") if kicker else None,
                      html.H3(title, className="panel-title")])]
    if expand:
        head.append(html.Button("⤢", className="icon-btn", title="Expand panel",
                                **{"data-expand": "", "aria-label": f"Expand {title}"}))
    return html.Div(className=f"panel {cls}", **({"id": pid} if pid else {}), children=[
        html.Div(head, className="panel-head"),
        html.Div(body, className="panel-body"),
        info(explain) if explain else None,
    ])


def graph(gid, figure=None, height=None, config=GRAPH_CONFIG, cls=""):
    style = {"height": f"{height}px"} if height else {}
    return dcc.Graph(id=gid, figure=figure or {}, config=config, className=f"graph {cls}", style=style)


def pending(feature, owner, detail, contract=None):
    return html.Div(className="pending", role="status", children=[
        html.Div("UNDER DEVELOPMENT", className="stamp"),
        html.H4(feature),
        html.P(detail),
        html.P([html.Span("Owner ", className="mono dim"), owner], className="pending-owner"),
        html.P([html.Span("Integration ", className="mono dim"), html.Code(contract)], className="pending-contract")
        if contract else None,
    ])


def scope(text):
    return html.Div(className="scope", children=[html.Span("FIXED SCOPE", className="scope-tag"), html.Span(text)])


def status_chip(level):
    labels = {"verified": "Verified export", "integrated": "Integrated", "pending": "Pending"}
    return html.Span(labels[level], className=f"chip chip--{level}")


def note(text, cls=""):
    return html.P(text, className=f"note {cls}")
