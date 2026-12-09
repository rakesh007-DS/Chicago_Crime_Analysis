"""Small layout builders shared by Story and Explorer modes."""
from dash import dcc, html

from mj.website.theme import GRAPH_CONFIG


# Fictional illustrated avatars: (id, sprite file, number, role, team member, native width, native height).
SQUAD = [
    ("statistician", "statistician", "01", "The Statistician", "Rakesh PALLEPOGU", 95, 244),
    ("spatial", "spatial", "02", "The Spatial Investigator", "Mahij Gosai", 118, 244),
    ("time", "time", "03", "The Time Analyst", "Russine POUELMO NGONDIA", 111, 242),
    ("weather", "weather-man", "04", "The Weather Investigator", "Dinh Chi NGUYEN", 118, 244),
]
_SQUAD = {k: rest for k, *rest in SQUAD}


def img(rel, alt="", cls="", **attrs):
    return html.Img(src=f"/assets/images/{rel}", alt=alt, className=cls, draggable="false", **attrs)


def detective(key, cls="", flip=False, alt=None):
    sprite, num, role, name, w, h = _SQUAD[key]
    return img(f"characters/{sprite}.webp", alt=f"{role}: illustrated avatar for {name}" if alt is None else alt,
               cls=f"sprite sprite--{key} {cls}" + (" is-flipped" if flip else ""), width=w, height=h)


def icon(name, cls=""):
    return html.Img(src=f"/assets/images/icons/{name}.svg", alt="", className=f"px-icon {cls}", width=16, height=16,
                    **{"aria-hidden": "true"})


def chapter_head(num, kicker, title, lede=None):
    return html.Header(className="chapter-head", children=[
        html.P([html.Span(f"CHAPTER {num:02d}", className="ch-tab"), html.Span(kicker, className="ch-kicker")],
               className="kicker"),
        html.H2(title, className="chapter-title", id=f"ch{num:02d}-title"),
        html.P(lede, className="lede") if lede else None,
    ])


def scene(bg, head, cast=(), props=(), side="right", extra=None):
    """Illustrated chapter opening: parallax background, detectives, and the chapter title card.

    cast: (detective key, position class, face left) tuples. Positions are styled per scene in 10-story.css.
    """
    return html.Div(className=f"scene scene--{bg} card-{side}", **{"data-scene": bg}, children=[
        html.Div(className="scene-bg", style={"backgroundImage": f"url(/assets/images/backgrounds/{bg}.webp)"},
                 **{"aria-hidden": "true"}),
        extra,
        html.Div(className="scene-cast", **{"aria-hidden": "true"},
                 children=[detective(k, f"cast {pos}", flip, alt="") for k, pos, flip in cast] + list(props)),
        html.Div(head, className="scene-card"),
    ])


def chapter(num, slug, kicker, title, lede, children, setting=None, **attrs):
    head = chapter_head(num, kicker, title, lede)
    return html.Section(
        id=f"ch{num:02d}", className=f"chapter chapter--{slug}",
        **{"data-chapter": f"{num:02d}", "aria-labelledby": f"ch{num:02d}-title"}, **attrs,
        children=[scene(head=head, **setting) if setting else head, html.Div(children, className="chapter-body")],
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


def sign(cls=""):
    return html.Div(className=f"sign {cls}", children=[img("objects/barricade.webp", cls="sign-img", width=205, height=150),
                                                       html.Span(["UNDER", html.Br(), "DEVELOPMENT"], className="sign-text")])


def pending(feature, owner, detail, contract=None):
    return html.Div(className="pending", role="status", children=[
        sign(),
        html.Div(className="pending-body", children=[
            html.H4(feature),
            html.P(detail),
            html.P([html.Span("Owner ", className="mono dim"), owner], className="pending-owner"),
            html.P([html.Span("Integration ", className="mono dim"), html.Code(contract)], className="pending-contract")
            if contract else None,
        ]),
    ])


def scope(text):
    return html.Div(className="scope", children=[html.Span("FIXED SCOPE", className="scope-tag"), html.Span(text)])


def status_chip(level):
    labels = {"verified": "Verified export", "integrated": "Integrated", "pending": "Pending", "review": "Needs review"}
    return html.Span(labels[level], className=f"chip chip--{level}")


def note(text, cls=""):
    return html.P(text, className=f"note {cls}")


def status_sources(sources):
    from mj.website.data import ROOT, REPO_URL
    return html.Div(className="status-sources", children=[
        html.A(label, href=f"{REPO_URL}/blob/main/{path}", title=path,
               target="_blank", rel="noopener") if (ROOT / path).is_file()
        else html.Span(label + " (not in checkout)", title=path)
        for path, label in sources
    ])
