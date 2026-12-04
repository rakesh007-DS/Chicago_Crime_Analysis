"""Design tokens shared by Python figures. assets/css/00-base.css mirrors the same palette."""
import plotly.graph_objects as go
import plotly.io as pio

CREAM = "#F7E5BC"
PAPER = "#FCF2DA"
NAVY = "#14283D"
RED = "#D93632"
MUSTARD = "#F9BE32"
TEAL = "#168C88"
TERRA = "#C96B38"
CORAL = "#F17B65"
INK = "#182022"
MUTED = "#6B6355"
FAINT = "rgba(24,32,34,0.08)"
LINE = "rgba(24,32,34,0.22)"

BODY = "Inter, Helvetica Neue, Arial, sans-serif"
COND = "Barlow Condensed, Arial Narrow, sans-serif"
PIXEL = "Pixelify Sans, Inter, sans-serif"
MONO = COND  # numeric labels use the condensed face; long text stays in Inter

# Fourteen distinguishable tones for OPTICS, ordered so neighbouring labels contrast.
CLUSTER_TONES = ["#D93632", "#168C88", "#F9BE32", "#14283D", "#F17B65", "#5E8A2E", "#C96B38", "#3F7FBF",
                 "#8E2420", "#0E5E5B", "#E8862A", "#7B4B6A", "#A8781E", "#E58FA0"]
KMEANS_TONES = {0: TEAL, 1: RED}
NOISE = "#B3A58A"

DENSITY_SCALE = [[0, "rgba(249,190,50,0.30)"], [0.4, "#F9BE32"], [0.7, "#F17B65"], [0.88, "#D93632"], [1, "#7A1C1A"]]
HEAT_SCALE = [[0, "#FCF2DA"], [0.35, "#F9BE32"], [0.7, "#F17B65"], [1, "#D93632"]]


def cluster_color(label):
    return NOISE if label == -1 else CLUSTER_TONES[label % len(CLUSTER_TONES)]


_axis = dict(gridcolor=FAINT, zerolinecolor=LINE, linecolor=INK, tickcolor=LINE, linewidth=1.5,
             tickfont=dict(family=COND, size=12, color=MUTED), title_font=dict(family=COND, size=13, color=MUTED))

pio.templates["after_dark"] = go.layout.Template(layout=dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family=BODY, color=INK, size=12),
    colorway=[RED, TEAL, MUSTARD, NAVY, CORAL, TERRA],
    margin=dict(l=8, r=8, t=8, b=8),
    xaxis=_axis, yaxis=_axis,
    hoverlabel=dict(bgcolor=PAPER, bordercolor=INK, font=dict(family=BODY, size=12, color=INK)),
    legend=dict(font=dict(family=COND, size=12, color=INK), bgcolor="rgba(0,0,0,0)"),
    polar=dict(bgcolor="rgba(0,0,0,0)",
               angularaxis=dict(gridcolor=FAINT, linecolor=INK, tickfont=dict(family=COND, size=11, color=MUTED)),
               radialaxis=dict(gridcolor=FAINT, linecolor=LINE, tickfont=dict(family=COND, size=10, color=MUTED))),
))
pio.templates.default = "after_dark"

GRAPH_CONFIG = {"displaylogo": False, "responsive": True,
                "modeBarButtonsToRemove": ["select2d", "lasso2d", "autoScale2d", "toggleSpikelines"]}
MAP_CONFIG = {"displaylogo": False, "responsive": True, "scrollZoom": True,
              "modeBarButtonsToRemove": ["select2d", "lasso2d", "toImage"]}
