"""Design tokens shared by Python figures. CSS mirrors these in assets/css/00-tokens.css."""
import plotly.graph_objects as go
import plotly.io as pio

MIDNIGHT = "#080A0D"
CHARCOAL = "#14181E"
AMBER = "#FFB547"
RED = "#E5484D"
STEEL = "#6495ED"
IVORY = "#F2F0E9"
MUTED = "#8A8F98"
FAINT = "rgba(242,240,233,0.07)"
LINE = "rgba(242,240,233,0.16)"

HEAD = "Space Grotesk, Helvetica Neue, Arial, sans-serif"
BODY = "Inter, Helvetica Neue, Arial, sans-serif"
MONO = "IBM Plex Mono, SFMono-Regular, Menlo, monospace"

# Ordered warm-to-cool so neighbouring OPTICS labels stay distinguishable.
CLUSTER_TONES = ["#FFB547", "#6495ED", "#E5484D", "#F2F0E9", "#C98A2E", "#8FB3F5", "#F08A5D",
                 "#B9C3D1", "#FFD38A", "#4A6FB8", "#B8343A", "#D9C9A3", "#7FA0C9", "#FF8F6B"]
KMEANS_TONES = {0: AMBER, 1: STEEL}
NOISE = "#3A3F47"

AMBER_SCALE = [[0, "rgba(255,181,71,0.05)"], [0.35, "rgba(255,181,71,0.35)"],
               [0.7, "#FFB547"], [1, "#FFF1D6"]]


def cluster_color(label):
    return NOISE if label == -1 else CLUSTER_TONES[label % len(CLUSTER_TONES)]


pio.templates["after_dark"] = go.layout.Template(layout=dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family=BODY, color=IVORY, size=12),
    colorway=[AMBER, STEEL, RED, IVORY, "#C98A2E", "#8FB3F5"],
    margin=dict(l=8, r=8, t=8, b=8),
    xaxis=dict(gridcolor=FAINT, zerolinecolor=LINE, linecolor=LINE, tickcolor=LINE,
               tickfont=dict(family=MONO, size=10, color=MUTED), title_font=dict(size=11, color=MUTED)),
    yaxis=dict(gridcolor=FAINT, zerolinecolor=LINE, linecolor=LINE, tickcolor=LINE,
               tickfont=dict(family=MONO, size=10, color=MUTED), title_font=dict(size=11, color=MUTED)),
    hoverlabel=dict(bgcolor=CHARCOAL, bordercolor=AMBER, font=dict(family=MONO, size=11, color=IVORY)),
    legend=dict(font=dict(family=MONO, size=10, color=MUTED), bgcolor="rgba(0,0,0,0)"),
    polar=dict(bgcolor="rgba(0,0,0,0)",
               angularaxis=dict(gridcolor=FAINT, linecolor=LINE, tickfont=dict(family=MONO, size=10, color=MUTED)),
               radialaxis=dict(gridcolor=FAINT, linecolor=LINE, tickfont=dict(family=MONO, size=9, color=MUTED))),
))
pio.templates.default = "after_dark"

GRAPH_CONFIG = {"displaylogo": False, "responsive": True,
                "modeBarButtonsToRemove": ["select2d", "lasso2d", "autoScale2d", "toggleSpikelines"]}
MAP_CONFIG = {"displaylogo": False, "responsive": True, "scrollZoom": True,
              "modeBarButtonsToRemove": ["select2d", "lasso2d", "toImage"]}
