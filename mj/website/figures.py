"""Plotly figures. Every function takes already-aggregated or filtered data and returns a figure."""
from functools import lru_cache

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pyproj import Transformer

from mj.website import data
from mj.website.theme import (DENSITY_SCALE, FAINT, HEAT_SCALE, INK, KMEANS_TONES, LINE, MONO, MUSTARD, MUTED,
                             NAVY, PAPER, RED, TEAL, cluster_color)

CENTER = {"lat": 41.836, "lon": -87.684}
BOUNDS = {"west": -88.35, "east": -86.95, "south": 41.45, "north": 42.22}
# Offline style: background only. MapLibre rejects updates whose "sources" is empty, so keep one empty source.
MAP_STYLE = {"version": 8, "name": "after-dark",
             "sources": {"void": {"type": "geojson", "data": {"type": "FeatureCollection", "features": []}}},
             "layers": [{"id": "void", "type": "background", "paint": {"background-color": "#E6CF9C"}}]}


def empty(message="No records match this selection"):
    fig = go.Figure()
    fig.add_annotation(text=message, showarrow=False, font=dict(family=MONO, size=12, color=MUTED))
    fig.update_layout(xaxis_visible=False, yaxis_visible=False, height=260)
    return fig


def _fmt(n):
    return f"{n:,.0f}"


# ---------- base map ----------

def base_map(fig, zoom=9.55, wards=True, height=None):
    layers = [
        dict(sourcetype="geojson", source=data.geojson("chicago-boundary"), type="fill",
             color="#FCF2DA", below="traces"),
    ]
    if wards:
        layers.append(dict(sourcetype="geojson", source=data.geojson("wards"), type="line",
                           color="rgba(24,32,34,0.16)", line=dict(width=0.7), below="traces"))
    layers.append(dict(sourcetype="geojson", source=data.geojson("chicago-boundary"), type="line",
                       color="#182022", line=dict(width=2), below="traces"))
    fig.update_layout(
        map=dict(style=MAP_STYLE, center=CENTER, zoom=zoom, layers=layers, bounds=BOUNDS),
        margin=dict(l=0, r=0, t=0, b=0), showlegend=False, dragmode="pan",
        uirevision="map", **({"height": height} if height else {}),
    )
    return fig


def _cell_size(records, scale=0.42, low=2.6, high=11):
    return np.clip(low + np.sqrt(records) * scale, low, high)


def density_trace(grid, name="density", label="records", size=(0.42, 2.6, 11)):
    logc = np.log10(grid["records"].clip(lower=1))
    return go.Scattermap(
        lat=grid["latitude"], lon=grid["longitude"], mode="markers", meta=name, name="Recorded crime density",
        marker=dict(size=_cell_size(grid["records"], *size), color=logc, colorscale=DENSITY_SCALE, opacity=0.92,
                    cmin=0, cmax=float(max(logc.max(), 1))),
        customdata=np.column_stack([grid["records"], grid["latitude"], grid["longitude"]]),
        hovertemplate=(f"<b>%{{customdata[0]:,}} {label}</b><br>400 m cell<br>"
                       "%{customdata[1]:.4f}° N · %{customdata[2]:.4f}° W<extra></extra>"),
    )


def utm_grid_trace(step=2000):
    """2 km reference lines in UTM zone 16N (EPSG:32616), the projection used for clustering."""
    g = data.density_grid()
    x0, x1 = g.grid_x.min() * data.GRID_M, (g.grid_x.max() + 1) * data.GRID_M
    y0, y1 = g.grid_y.min() * data.GRID_M, (g.grid_y.max() + 1) * data.GRID_M
    xs = np.arange(np.floor(x0 / step) * step, x1 + step, step)
    ys = np.arange(np.floor(y0 / step) * step, y1 + step, step)
    back = Transformer.from_crs("EPSG:32616", "EPSG:4326", always_xy=True)
    lat, lon = [], []
    for x in xs:
        lo, la = back.transform([x, x], [ys[0], ys[-1]])
        lon += [*lo, None]; lat += [*la, None]
    for y in ys:
        lo, la = back.transform([xs[0], xs[-1]], [y, y])
        lon += [*lo, None]; lat += [*la, None]
    return go.Scattermap(lat=lat, lon=lon, mode="lines", meta="grid", name="UTM 2 km grid", hoverinfo="skip",
                         line=dict(color="rgba(22,140,136,0.45)", width=0.8), visible=False)


def kmeans_traces():
    grid = data.kmeans_grid()
    summary = data.cluster_tables()["kmeans_summary"].set_index("cluster")
    traces = []
    for c, g in grid.groupby("cluster"):
        s = summary.loc[c]
        traces.append(go.Scattermap(
            lat=g.latitude, lon=g.longitude, mode="markers", meta="kmeans", name=f"K-Means {c}", legendgroup=str(c),
            marker=dict(size=_cell_size(g.records), color=KMEANS_TONES[c], opacity=0.85),
            customdata=np.column_stack([g.records, np.full(len(g), c)]),
            hovertemplate=(f"<b>K-Means cluster {c}</b><br>%{{customdata[0]:,}} records in this 400 m cell<br>"
                           f"Cluster: {_fmt(s.records)} records · {s.share_pct:.1f}% · top type {s.top_crime}"
                           "<extra></extra>"),
            visible=False,
        ))
    return traces


def optics_traces():
    grid = data.optics_grid()
    summary = data.cluster_tables()["optics_summary"].set_index("cluster")
    traces = []
    for c, g in grid.groupby("cluster"):
        s = summary.loc[c]
        title = "Noise · not assigned to a cluster" if c == -1 else f"OPTICS cluster {c}"
        traces.append(go.Scattermap(
            lat=g.latitude, lon=g.longitude, mode="markers", meta="optics-noise" if c == -1 else "optics",
            name="Noise" if c == -1 else f"OPTICS {c}", legendgroup=str(c),
            marker=dict(size=_cell_size(g.records, scale=0.9, low=3, high=10), color=cluster_color(c),
                        opacity=0.55 if c == -1 else 0.9),
            customdata=np.column_stack([g.records, np.full(len(g), c)]),
            hovertemplate=(f"<b>{title}</b><br>%{{customdata[0]:,}} sampled records in this cell<br>"
                           f"Group: {_fmt(s.records)} of 15,000 sampled · top type {s.top_crime}<extra></extra>"),
            visible=False,
        ))
    return traces


def cluster_meta():
    t = data.cluster_tables()
    g = data.kmeans_grid()
    lat = (g.latitude * g.records).groupby(g.cluster).sum() / g.records.groupby(g.cluster).sum()
    km = t["kmeans_summary"].assign(color=lambda d: d.cluster.map(KMEANS_TONES),
                                    side=lambda d: np.where(d.cluster.map(lat) >= lat.median(), "north", "south"))
    op = t["optics_summary"].assign(color=lambda d: d.cluster.map(cluster_color))
    clean = lambda d: d.round(2).astype(object).where(d.notna(), None).to_dict("records")
    dens = data.density_grid()["records"]
    return {"kmeans": clean(km), "optics": clean(op), "density": {"min": int(dens.min()), "max": int(dens.max())}}


def geo_map_primary(zoom=9.55):
    """Story/explorer map A: density, UTM grid, K-Means and OPTICS layers; JS toggles visibility by meta."""
    fig = go.Figure([density_trace(data.density_grid()), utm_grid_trace(), *kmeans_traces(), *optics_traces()])
    base_map(fig, zoom=zoom)
    fig.update_layout(meta=cluster_meta())
    return fig


def geo_map_compare(zoom=9.55):
    """Map B for the split comparison: OPTICS only, drawn on the same camera as map A."""
    traces = optics_traces()
    for t in traces:
        t.visible = True
    fig = go.Figure(traces)
    base_map(fig, zoom=zoom)
    return fig


@lru_cache(maxsize=1)
def geo_figures():
    return geo_map_primary(), geo_map_compare()


# ---------- Chapter 02 · anatomy ----------

def hour_clock(df, compare=None):
    counts = df["HOUR"].value_counts().reindex(range(24), fill_value=0)
    share = 100 * counts / max(counts.sum(), 1)
    theta = [f"{h:02d}" for h in range(24)]
    colors = [NAVY if h == 0 else RED for h in range(24)]
    fig = go.Figure()
    if compare is not None:
        base = 100 * compare["HOUR"].value_counts().reindex(range(24), fill_value=0) / len(compare)
        fig.add_trace(go.Barpolar(r=base, theta=theta, name="All records", marker=dict(color="rgba(0,0,0,0)",
                                  line=dict(color="rgba(24,32,34,0.6)", width=1.2)), hoverinfo="skip"))
    fig.add_trace(go.Barpolar(
        r=share, theta=theta, name="Selection", marker=dict(color=colors, line=dict(color=INK, width=0.8), opacity=0.95),
        customdata=counts, hovertemplate="<b>%{theta}:00</b><br>%{customdata:,} records · %{r:.1f}%<extra></extra>"))
    fig.update_layout(
        height=380, showlegend=False, margin=dict(l=30, r=30, t=20, b=20), barmode="overlay",
        polar=dict(hole=0.32, angularaxis=dict(type="category", categoryarray=theta, rotation=90,
                                               direction="clockwise", tickfont=dict(size=9)),
                   radialaxis=dict(showticklabels=False, ticks="", gridcolor=FAINT)),
    )
    return fig


def week_heatmap(df):
    table = pd.crosstab(df["DOW"], df["HOUR"]).reindex(index=range(7), columns=range(24), fill_value=0)
    fig = go.Figure(go.Heatmap(
        z=table.values, x=[f"{h:02d}" for h in range(24)], y=[d[:3].upper() for d in data.DAYS],
        colorscale=HEAT_SCALE, showscale=False, xgap=2, ygap=2,
        hovertemplate="<b>%{y} %{x}:00</b><br>%{z:,} records<extra></extra>"))
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(size=10))
    fig.update_xaxes(showgrid=False, dtick=3, tickfont=dict(size=9))
    fig.update_layout(height=250, margin=dict(l=40, r=8, t=8, b=28))
    return fig


def month_line(df):
    m = data.month_rates(df)
    x = [p.to_timestamp() for p in m.index]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x, y=m["per_day"], mode="lines", line=dict(color=RED, width=3, shape="spline", smoothing=0.6),
        fill="tozeroy", fillcolor="rgba(217,54,50,0.08)", hoverinfo="skip"))
    fig.add_trace(go.Scatter(
        x=x, y=m["per_day"], mode="markers",
        marker=dict(size=10, symbol="square", color=[PAPER if p else RED for p in m["partial"]],
                    line=dict(color=INK, width=1.5)),
        customdata=np.column_stack([m["records"], m["days"], np.where(m["partial"], "partial month", "")]),
        hovertemplate="<b>%{x|%B %Y}</b><br>%{y:.0f} records per day<br>%{customdata[0]:,} records over "
                      "%{customdata[1]} complete days %{customdata[2]}<extra></extra>"))
    fig.update_layout(height=250, showlegend=False, margin=dict(l=44, r=12, t=10, b=30),
                      yaxis=dict(title="records / day", rangemode="tozero"), xaxis=dict(dtick="M2", tickformat="%b %y"))
    return fig


def ranked_bars(series, height=None, color=RED, label_width=210, fmt="{:,}"):
    s = series.iloc[::-1]
    fig = go.Figure(go.Bar(
        x=s.values, y=[str(i) for i in s.index], orientation="h", marker=dict(color=color, line=dict(color=INK, width=1.2)),
        text=[fmt.format(v) for v in s.values], textposition="outside", cliponaxis=False,
        textfont=dict(family=MONO, size=13, color=INK),
        hovertemplate="<b>%{y}</b><br>%{x:,} records<extra></extra>"))
    fig.update_layout(height=height or 28 * len(s) + 30, margin=dict(l=label_width, r=56, t=4, b=24),
                      xaxis=dict(showgrid=False, showticklabels=False), bargap=0.35)
    fig.update_yaxes(tickfont=dict(family=MONO, size=13, color=INK), automargin=False, showline=False)
    return fig


def lollipop(series, prefix, color=TEAL, height=300):
    s = series.iloc[::-1]
    labels = [f"{prefix} {i}" for i in s.index]
    xs, ys = [], []
    for v, lab in zip(s.values, labels):
        xs += [0, v, None]; ys += [lab, lab, None]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", hoverinfo="skip", line=dict(color="rgba(24,32,34,0.45)", width=2)))
    fig.add_trace(go.Scatter(x=s.values, y=labels, mode="markers+text", text=[f"{v:,}" for v in s.values],
                             textposition="middle right", textfont=dict(family=MONO, size=13, color=INK),
                             marker=dict(size=12, symbol="square", color=color, line=dict(color=INK, width=1.5)), cliponaxis=False,
                             hovertemplate="<b>%{y}</b><br>%{x:,} records<extra></extra>"))
    fig.update_layout(height=height, showlegend=False, margin=dict(l=78, r=60, t=4, b=20),
                      xaxis=dict(showgrid=False, showticklabels=False, rangemode="tozero"))
    fig.update_yaxes(tickfont=dict(family=MONO, size=13, color=INK), showgrid=False, showline=False)
    return fig


# ---------- Chapter 03 · diagnostics ----------

def kmeans_selection():
    t = data.cluster_tables()["kmeans_selection"].dropna(subset=["silhouette"])
    best = t.loc[t.silhouette.idxmax()]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t.k, y=t.silhouette, mode="lines+markers", line=dict(color=TEAL, width=2.5),
                             marker=dict(size=8, symbol="square", color=TEAL, line=dict(color=INK, width=1)),
                             hovertemplate="k = %{x}<br>silhouette %{y:.3f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[best.k], y=[best.silhouette], mode="markers", hoverinfo="skip",
                             marker=dict(size=16, color="rgba(0,0,0,0)", line=dict(color=RED, width=2.5))))
    fig.add_annotation(x=best.k, y=best.silhouette, text=f"k = {int(best.k)} · {best.silhouette:.3f}",
                       showarrow=False, xanchor="left", xshift=12, font=dict(family=MONO, size=13, color=RED))
    fig.update_layout(height=190, showlegend=False, margin=dict(l=40, r=12, t=6, b=30),
                      xaxis=dict(title="k", dtick=1), yaxis=dict(title="silhouette"))
    return fig


def optics_sizes():
    t = data.cluster_tables()["optics_summary"].sort_values("records")
    labels = ["Noise" if c == -1 else f"C{c}" for c in t.cluster]
    fig = go.Figure(go.Bar(x=t.records, y=labels, orientation="h",
                           marker=dict(color=[cluster_color(c) for c in t.cluster], line=dict(color=INK, width=1)),
                           customdata=t[["share_pct", "top_crime"]],
                           hovertemplate="<b>%{y}</b><br>%{x:,} sampled records · %{customdata[0]:.1f}%<br>"
                                         "top type %{customdata[1]}<extra></extra>"))
    fig.update_layout(height=430, margin=dict(l=48, r=10, t=4, b=24), bargap=0.25,
                      xaxis=dict(title="sampled records"))
    fig.update_yaxes(tickfont=dict(size=9))
    return fig


# ---------- Chapter 05 · time ----------

def timeline(df=None, show_forecast_zone=True, include_forecast=None, start=None, end=None):
    """Daily records with optional Prophet forecast.

    include_forecast: True forces the aggregate Prophet horizon on; False keeps history only;
    None (default) shows the forecast when the full crime table is plotted.
    The forecast is always city-wide and is never filtered by crime type or ward.
    """
    df = data.crimes() if df is None else df
    daily = data.per_day(df, start, end)
    if daily.empty:
        return empty()
    using_full = df is data.crimes() or len(df) == len(data.crimes())
    if include_forecast is None:
        include_forecast = using_full
    partial = data.facts()["partial_days"]
    full = daily.drop([d for d in partial if d in daily.index])
    smooth = full.rolling(7, center=True, min_periods=4).mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=full.index, y=full.values, mode="lines", name="Observed daily records", meta="daily",
                             line=dict(color="rgba(24,32,34,0.40)", width=1.2),
                             hovertemplate="%{x|%a %d %b %Y}<br>%{y:,} records<extra></extra>"))
    fig.add_trace(go.Scatter(x=smooth.index, y=smooth.values, mode="lines", name="7-day average", meta="smooth",
                             line=dict(color=RED, width=3),
                             hovertemplate="%{x|%d %b %Y}<br>7-day average %{y:.0f}<extra></extra>"))
    edge = [d for d in partial if d in daily.index]
    if edge:
        fig.add_trace(go.Scatter(x=edge, y=[daily[d] for d in edge], mode="markers", name="Partial day",
                                 marker=dict(size=10, symbol="square", color=PAPER, line=dict(color=RED, width=2)),
                                 hovertemplate="%{x|%d %b %Y}<br>%{y:,} records · partial day in the export"
                                               "<extra></extra>"))
    fc = data.forecast() if include_forecast else None
    if fc is not None and len(fc["future"]):
        f = fc["future"]
        # Mustard band for the uncertainty interval; navy for the point forecast — distinct from the red history.
        fig.add_trace(go.Scatter(x=pd.concat([f.ds, f.ds[::-1]]), y=pd.concat([f.yhat_upper, f.yhat_lower[::-1]]),
                                 fill="toself", fillcolor="rgba(249,190,50,0.35)", line=dict(width=0),
                                 name="Prophet uncertainty", hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=f.ds, y=f.yhat, mode="lines", name="Prophet forecast",
                                 line=dict(color=NAVY, width=3, dash="dot"),
                                 hovertemplate="%{x|%d %b %Y}<br>forecast %{y:.0f}"
                                               "<br>interval %{customdata[0]:.0f} – %{customdata[1]:.0f}<extra></extra>",
                                 customdata=list(zip(f.yhat_lower, f.yhat_upper))))
    elif show_forecast_zone and fc is None:
        end = daily.index.max()
        fig.add_vrect(x0=end, x1=end + pd.Timedelta(days=60), fillcolor="rgba(22,140,136,0.08)",
                      line=dict(color="rgba(22,140,136,0.6)", width=1.5, dash="dot"))
        fig.add_annotation(x=end + pd.Timedelta(days=30), y=0.5, yref="paper", showarrow=False,
                           text="FORECAST<br>NOT YET<br>DELIVERED", font=dict(family=MONO, size=13, color=TEAL))
    fig.update_layout(height=360, hovermode="x unified", margin=dict(l=48, r=16, t=10, b=34),
                      legend=dict(orientation="h", y=1.08, x=0), yaxis=dict(title="records per day", rangemode="tozero"))
    return fig


def prophet_forecast_figure():
    """City-wide Prophet chart: observed history, 30-day forecast and uncertainty band."""
    fc = data.forecast()
    if fc is None:
        return empty("Prophet forecast unavailable")
    return timeline(include_forecast=True, show_forecast_zone=False)


def calendar(df=None):
    df = data.crimes() if df is None else df
    daily = data.per_day(df)
    frame = pd.DataFrame({"day": daily.index, "records": daily.values})
    frame["week"] = frame.day - pd.to_timedelta(frame.day.dt.day_of_week, unit="D")
    frame["dow"] = frame.day.dt.day_of_week
    partial = set(data.facts()["partial_days"])
    frame.loc[frame.day.isin(partial), "records"] = np.nan
    pivot = frame.pivot(index="dow", columns="week", values="records").reindex(range(7))
    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=pivot.columns, y=[d[:3].upper() for d in data.DAYS], xgap=2, ygap=2, showscale=False,
        colorscale=HEAT_SCALE,
        hovertemplate="week of %{x|%d %b %Y} · %{y}<br>%{z:,} records<extra></extra>"))
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(size=9))
    fig.update_xaxes(showgrid=False, tickformat="%b", dtick="M1", tickfont=dict(size=9))
    fig.update_layout(height=190, margin=dict(l=36, r=8, t=4, b=24))
    return fig


# ---------- Chapter 06 · weather (Chi's chart designs, restyled) ----------

def weather_timeline(daily):
    if daily is None or len(daily) < 2:
        return empty()
    edge = pd.to_datetime(list(data.facts()["partial_days"]))
    d = daily[~pd.to_datetime(daily.DATE).isin(edge)].sort_values("DATE")
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.07, row_heights=[0.58, 0.42])
    fig.add_trace(go.Scatter(x=d.DATE, y=d.CRIMES, mode="lines", line=dict(color="rgba(24,32,34,0.3)", width=1),
                             name="Records per day", hovertemplate="%{x|%d %b}<br>%{y:,} records<extra></extra>"), 1, 1)
    fig.add_trace(go.Scatter(x=d.DATE, y=d.CRIMES.rolling(7, center=True, min_periods=1).mean(), mode="lines",
                             line=dict(color=RED, width=3), name="7-day average",
                             hovertemplate="%{x|%d %b}<br>%{y:.0f} per day (7-day)<extra></extra>"), 1, 1)
    temp = d.TEMP_MEAN.rolling(7, center=True, min_periods=1).mean()
    fig.add_trace(go.Scatter(x=d.DATE, y=temp, mode="lines", line=dict(color=TEAL, width=3), name="Mean temperature",
                             fill="tozeroy", fillcolor="rgba(22,140,136,0.12)",
                             hovertemplate="%{x|%d %b}<br>%{y:.1f} °C (7-day)<extra></extra>"), 2, 1)
    fig.update_yaxes(title_text="records / day", row=1, col=1)
    fig.update_yaxes(title_text="°C", row=2, col=1, zeroline=True, zerolinecolor=LINE)
    fig.update_layout(height=380, showlegend=False, hovermode="x unified", margin=dict(l=52, r=12, t=8, b=28))
    return fig


def weather_scatter(daily):
    if daily is None or len(daily) < 3:
        return empty()
    fig = go.Figure()
    for label, color in (("Dry day", MUSTARD), ("Wet day (≥ 1 mm)", TEAL)):
        g = daily[daily.WET_DAY == label]
        fig.add_trace(go.Scatter(x=g.TEMP_MEAN, y=g.CRIMES, mode="markers", name=label,
                                 marker=dict(size=7, symbol="square", color=color, line=dict(color=INK, width=0.8)),
                                 customdata=np.column_stack([g.DATE.dt.strftime("%d %b %Y"), g.PRECIP_MM]),
                                 hovertemplate="%{customdata[0]}<br>%{x:.1f} °C · %{customdata[1]} mm<br>"
                                               "%{y:,} records<extra></extra>"))
    if daily.TEMP_MEAN.nunique() > 1:
        slope, intercept = np.polyfit(daily.TEMP_MEAN, daily.CRIMES, 1)
        x = np.linspace(daily.TEMP_MEAN.min(), daily.TEMP_MEAN.max(), 50)
        r = daily.CRIMES.corr(daily.TEMP_MEAN) if daily.CRIMES.nunique() > 1 else np.nan
        r_label = f"{r:.2f}" if np.isfinite(r) else "undefined"
        fig.add_trace(go.Scatter(x=x, y=slope * x + intercept, mode="lines", line=dict(color=RED, width=2.5, dash="dash"),
                                 name=f"Trend {slope:+.1f} per °C · r = {r_label}", hoverinfo="skip"))
    fig.update_layout(height=360, margin=dict(l=52, r=12, t=8, b=40),
                      legend=dict(orientation="h", y=1.1, x=0),
                      xaxis=dict(title="mean temperature of the day (°C)"), yaxis=dict(title="records that day"))
    return fig


def weather_sensitivity(sens):
    s = sens.copy()
    colors = [RED if v >= 0 else TEAL for v in s.CORRELATION]
    fig = go.Figure(go.Bar(x=s.CORRELATION, y=s["CRIME TYPE"], orientation="h", marker=dict(color=colors, line=dict(color=INK, width=1.2)),
                           text=[f"{v:+.2f}" for v in s.CORRELATION], textposition="outside", cliponaxis=False,
                           textfont=dict(family=MONO, size=13, color=INK),
                           hovertemplate="<b>%{y}</b><br>r = %{x:+.2f} with daily mean temperature<extra></extra>"))
    fig.update_layout(height=340, margin=dict(l=170, r=40, t=4, b=30),
                      xaxis=dict(range=[min(-0.1, s.CORRELATION.min() - 0.1), 0.75], zeroline=True,
                                 zerolinecolor=LINE, title="correlation r"))
    fig.update_yaxes(tickfont=dict(family=MONO, size=13, color=INK), showline=False)
    return fig


def temperature_groups(by_temp):
    g = by_temp.reset_index()
    fig = go.Figure(go.Bar(
        x=g.TEMP_GROUP.astype(str), y=g["mean"], marker=dict(color=[NAVY, TEAL, MUSTARD, RED], line=dict(color=INK, width=1.5)),
        text=[f"{v:.0f}" for v in g["mean"]], textposition="outside", cliponaxis=False,
        textfont=dict(family=MONO, size=15, color=INK), customdata=g["count"],
        hovertemplate="<b>%{x}</b><br>%{y:.1f} records per day<br>%{customdata} days<extra></extra>"))
    fig.update_layout(height=280, margin=dict(l=40, r=10, t=20, b=30), bargap=0.45,
                      yaxis=dict(title="records / day", rangemode="tozero"))
    return fig


# ---------- Explorer ----------

def explorer_map(df, view="grid", wards=None):
    if df.empty:
        return base_map(empty(), height=None)
    fig = go.Figure()
    if view == "wards":
        counts = df[df.WARD > 0].groupby("WARD").size()
        selected = [int(w) for w in (wards or [])]
        fig.add_trace(go.Choroplethmap(
            geojson=data.geojson("wards"), featureidkey="properties.ward", locations=counts.index, z=counts.values,
            colorscale=HEAT_SCALE, marker=dict(line=dict(color="rgba(24,32,34,0.45)", width=0.8)),
            selectedpoints=[i for i, w in enumerate(counts.index) if w in selected] or None,
            unselected=dict(marker=dict(opacity=0.35)), showscale=False, meta="wards",
            hovertemplate="<b>Ward %{location}</b><br>%{z:,} records<br>click to filter<extra></extra>"))
    else:
        fig.add_trace(density_trace(data.grid_counts(df), size=(0.2, 2.2, 6.5)))
    return base_map(fig)


def rules_scatter(r, selected=None):
    fig = go.Figure()
    for persistent, color in ((True, RED), (False, NAVY)):
        g = r[r.persistent == persistent]
        fig.add_trace(go.Scatter(
            x=100 * g.support, y=100 * g.confidence, mode="markers",
            name="persisted in later period" if persistent else "did not persist",
            marker=dict(size=6 + 3.2 * g.lift, color=color, opacity=0.8, line=dict(width=1.2, color=INK)),
            customdata=np.column_stack([g.rule_id, g.antecedent, g.consequent, g.lift]),
            hovertemplate="<b>%{customdata[0]}</b> %{customdata[1]} → %{customdata[2]}<br>support %{x:.2f}% · "
                          "confidence %{y:.1f}% · lift %{customdata[3]:.2f}<extra></extra>"))
    fig.update_layout(height=320, margin=dict(l=48, r=12, t=8, b=40), legend=dict(orientation="h", y=1.1, x=0),
                      xaxis=dict(title="discovery support (%)", type="log"), yaxis=dict(title="discovery confidence (%)"))
    return fig
