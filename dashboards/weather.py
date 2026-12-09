"""Original weather dashboard by Dinh Chi NGUYEN.

Extracted from notebooks/03_weather_and_dashboard.ipynb (cells 1, 2, 4, 8,
12 and 14). The original analytical functions, layout and callbacks are retained.
The standalone launcher adds an offline density-map option.
The entry point loads the frozen CSVs instead of rerunning the notebook.
"""
from pathlib import Path
import pandas as pd

def load_and_clean_data(file_name):
    df = pd.read_csv(file_name, low_memory=False)

    # remove the extra spaces in the column names
    df.columns = df.columns.str.strip()
    df = df.rename(columns={'DATE  OF OCCURRENCE': 'DATE'})

    # change the date (text) into a real date
    df['DATE'] = pd.to_datetime(df['DATE'], format='%m/%d/%Y %I:%M:%S %p')

    # remove the crimes without a position on the map
    df = df.dropna(subset=['LATITUDE', 'LONGITUDE'])

    return df

import os
import requests
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from dash import Dash, dcc, html, Input, Output

TYPE_COL = 'PRIMARY DESCRIPTION'        # crime type column (name after the strip() of the shared code)
CHICAGO_LAT, CHICAGO_LON = 41.88, -87.63
TEMP_LABELS = ['Below 0°C', '0 to 10°C', '10 to 20°C', 'Above 20°C']

# chart colors (one color = one meaning, the same everywhere)
BLUE = '#257de0'      # crimes
ORANGE = '#f47230'    # temperature / positive correlation
GREY = '#666666'
TEMPLATE = 'plotly_white'

def remove_incomplete_days(crimes):
    days = crimes['DATE'].dt.normalize()
    first_day, last_day = days.min(), days.max()
    print('Crimes on the first day', first_day.date(), ':', (days == first_day).sum())
    print('Crimes on the last day ', last_day.date(), ':', (days == last_day).sum())
    print('Average crimes per day :', round(days.value_counts().mean()))
    return crimes[(days > first_day) & (days < last_day)].copy()

def build_daily_table(crimes, weather):
    days = crimes['DATE'].dt.normalize().astype('datetime64[ns]')
    daily = days.value_counts().rename_axis('DATE').reset_index(name='CRIMES')

    weather = weather.copy()
    weather['DATE'] = weather['DATE'].astype('datetime64[ns]')
    daily = daily.merge(weather, on='DATE', how='inner').sort_values('DATE').reset_index(drop=True)

    daily['TEMP_GROUP'] = pd.cut(daily['TEMP_MEAN'], bins=[-100, 0, 10, 20, 100], labels=TEMP_LABELS)
    daily['WET_DAY'] = np.where(daily['PRECIP_MM'] >= 1, 'Wet day (≥ 1 mm)', 'Dry day')
    return daily

def empty_figure(message='No data for this selection'):
    fig = go.Figure()
    fig.add_annotation(text=message, showarrow=False, font=dict(size=16, color=GREY))
    fig.update_layout(template=TEMPLATE, xaxis_visible=False, yaxis_visible=False)
    return fig

def fig_crimes_and_temperature(daily):
    if len(daily) < 2:
        return empty_figure()
    d = daily.sort_values('DATE')
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
                        subplot_titles=('Crimes per day (7-day average)', 'Mean temperature, °C (7-day average)'))
    fig.add_trace(go.Scatter(x=d['DATE'], y=d['CRIMES'], mode='lines', line=dict(color=BLUE, width=1),
                             opacity=0.3, name='Crimes (each day)',
                             hovertemplate='%{x|%d %b %Y}<br>%{y} crimes<extra></extra>'), row=1, col=1)
    fig.add_trace(go.Scatter(x=d['DATE'], y=d['CRIMES'].rolling(7, center=True, min_periods=1).mean(),
                             mode='lines', line=dict(color=BLUE, width=2), name='Crimes (7-day average)',
                             hovertemplate='%{x|%d %b %Y}<br>%{y:.0f} crimes / day<extra></extra>'), row=1, col=1)
    fig.add_trace(go.Scatter(x=d['DATE'], y=d['TEMP_MEAN'].rolling(7, center=True, min_periods=1).mean(),
                             mode='lines', line=dict(color=ORANGE, width=2), name='Temperature (7-day average)',
                             hovertemplate='%{x|%d %b %Y}<br>%{y:.1f} °C<extra></extra>'), row=2, col=1)
    fig.update_layout(template=TEMPLATE, height=520, hovermode='x unified',
                      legend=dict(orientation='h', y=-0.12), margin=dict(t=50, l=50, r=20, b=40))
    return fig

def fig_crimes_vs_temperature(daily):
    if len(daily) < 3:
        return empty_figure()
    fig = px.scatter(daily, x='TEMP_MEAN', y='CRIMES', color='WET_DAY',
                     color_discrete_map={'Dry day': BLUE, 'Wet day (≥ 1 mm)': ORANGE},
                     hover_data={'DATE': '|%d %b %Y', 'PRECIP_MM': True},
                     labels={'TEMP_MEAN': 'Mean temperature of the day (°C)', 'CRIMES': 'Crimes that day',
                             'WET_DAY': '', 'PRECIP_MM': 'Precipitation (mm)'},
                     template=TEMPLATE)
    fig.update_traces(marker=dict(size=8, opacity=0.7, line=dict(width=1, color='white')))

    slope, intercept = np.polyfit(daily['TEMP_MEAN'], daily['CRIMES'], 1)
    x = np.linspace(daily['TEMP_MEAN'].min(), daily['TEMP_MEAN'].max(), 50)
    r = daily['CRIMES'].corr(daily['TEMP_MEAN'])
    fig.add_trace(go.Scatter(x=x, y=slope * x + intercept, mode='lines', line=dict(color='#191919', width=2),
                             name=f'Trend: {slope:+.1f} crimes per °C (r = {r:.2f})', hoverinfo='skip'))
    fig.update_layout(title='Crimes per day vs temperature', height=450,
                      legend=dict(orientation='h', y=-0.2), margin=dict(t=50, l=50, r=20, b=40))
    return fig

def fig_sensitivity_by_type(sensitivity):
    s = sensitivity.copy()
    s['Direction'] = np.where(s['CORRELATION'] >= 0, 'More crimes when warm', 'Fewer crimes when warm')
    fig = px.bar(s, x='CORRELATION', y='CRIME TYPE', orientation='h', color='Direction',
                 color_discrete_map={'More crimes when warm': ORANGE, 'Fewer crimes when warm': BLUE},
                 text='CORRELATION', template=TEMPLATE,
                 labels={'CORRELATION': 'Correlation r with mean temperature', 'CRIME TYPE': '', 'Direction': ''})
    fig.update_traces(textposition='outside', marker_line_width=0)
    fig.update_xaxes(range=[min(-0.1, s['CORRELATION'].min() - 0.15), max(0.1, s['CORRELATION'].max() + 0.15)],
                     zeroline=True, zerolinecolor=GREY)
    fig.update_layout(title='Which crimes follow the temperature?', height=450,
                      legend=dict(orientation='h', y=-0.2), margin=dict(t=50, l=10, r=20, b=40))
    return fig

# Role: True where a Y/N column means "yes"
# Input: a column (Y/N, true/false...)
# Output: a column of True/False
def is_yes(column):
    return column.astype(str).str.strip().str.upper().isin(['Y', 'YES', 'TRUE', '1'])


# Role: keep only the crimes of the chosen types and dates
# Input: crimes table, list of types (empty or None = all), start and end dates (text)
# Output: the filtered table
def filter_crimes(crimes, types, start_date, end_date):
    df = crimes
    if types:
        df = df[df[TYPE_COL].isin(types)]
    if start_date:
        df = df[df['DATE'] >= pd.to_datetime(start_date).normalize()]
    if end_date:
        df = df[df['DATE'] < pd.to_datetime(end_date).normalize() + pd.Timedelta(days=1)]   # end day included
    return df


# Role: compute the KPIs of the dashboard
# Input: the (filtered) crimes table and its daily table
# Output: a dictionary {name of the KPI: value as text}
def compute_kpis(df, daily):
    n = len(df)
    n_days = df['DATE'].dt.normalize().nunique()

    def percent(col):
        return f"{is_yes(df[col]).mean() * 100:.1f} %" if col in df.columns and n > 0 else 'n/a'

    r = daily['CRIMES'].corr(daily['TEMP_MEAN']) if len(daily) > 2 else float('nan')
    return {
        'Crimes': f'{n:,}'.replace(',', ' '),
        'Crimes per day': f'{n / n_days:.0f}' if n_days else 'n/a',
        'Arrest rate': percent('ARREST'),
        'Domestic crimes': percent('DOMESTIC'),
        'Link with temperature (r)': 'n/a' if np.isnan(r) else f'{r:+.2f}',
    }


# Role: density map of the crimes
# Input: the (filtered) crimes table, max number of points drawn
# Output: a plotly figure
def fig_map(df, max_points=20000):
    if df.empty:
        return empty_figure()
    sample = df.sample(min(len(df), max_points), random_state=0)
    common = dict(lat='LATITUDE', lon='LONGITUDE', radius=4, zoom=9.2,
                  center=dict(lat=41.84, lon=-87.68), color_continuous_scale='Blues')
    if hasattr(px, 'density_map'):       # plotly 5.24 and newer
        fig = px.density_map(sample, map_style='carto-positron', **common)
    else:                                # older plotly
        fig = px.density_mapbox(sample, mapbox_style='carto-positron', **common)
    fig.update_layout(title=f'Where the crimes happen ({len(sample):,} points shown)'.replace(',', ' '),
                      margin=dict(t=40, l=0, r=0, b=0), coloraxis_showscale=False, height=520)
    return fig


# Role: top 10 crime types of the selection
# Input: the (filtered) crimes table
# Output: a plotly figure
def fig_top_types(df):
    if df.empty:
        return empty_figure()
    counts = df[TYPE_COL].value_counts().head(10).sort_values().reset_index()
    counts.columns = ['CRIME TYPE', 'CRIMES']
    fig = px.bar(counts, x='CRIMES', y='CRIME TYPE', orientation='h', text='CRIMES', template=TEMPLATE,
                 labels={'CRIME TYPE': '', 'CRIMES': 'Number of crimes'})
    fig.update_traces(marker_color=BLUE, marker_line_width=0, textposition='outside')
    fig.update_layout(title='Top 10 crime types', height=420, margin=dict(t=40, l=10, r=30, b=40))
    return fig


# Role: average crimes per day for each temperature group
# Input: the daily table of the selection
# Output: a plotly figure
def fig_by_temperature_group(daily):
    if daily.empty:
        return empty_figure()
    g = daily.groupby('TEMP_GROUP', observed=True)['CRIMES'].agg(['mean', 'count']).reset_index()
    g.columns = ['Temperature', 'Average crimes per day', 'Number of days']
    fig = px.bar(g, x='Temperature', y='Average crimes per day', text=g['Average crimes per day'].round(0),
                 hover_data=['Number of days'], template=TEMPLATE, labels={'Temperature': 'Mean temperature of the day'})
    fig.update_traces(marker_color=ORANGE, marker_line_width=0, textposition='outside')
    fig.update_layout(title='Average crimes per day by temperature', height=420, margin=dict(t=40, l=50, r=20, b=40))
    return fig


# Role: all the charts of the dashboard for one selection
# Input: the (filtered) crimes table, the weather table
# Output: (kpis, dictionary of figures)
def make_dashboard_content(df, weather):
    daily = build_daily_table(df, weather)
    figures = {
        'map': fig_map(df),
        'timeline': fig_crimes_and_temperature(daily),
        'types': fig_top_types(df),
        'temperature': fig_by_temperature_group(daily),
    }
    return compute_kpis(df, daily), figures


CARD_STYLE = {'background': 'white', 'borderRadius': '10px', 'padding': '14px 18px',
              'boxShadow': '0 1px 3px rgba(0,0,0,0.12)', 'flex': '1', 'minWidth': '160px'}
BOX_STYLE = {'background': 'white', 'borderRadius': '10px', 'padding': '8px',
             'boxShadow': '0 1px 3px rgba(0,0,0,0.12)'}


# Role: one KPI card
# Input: name and value of the KPI
# Output: a Dash component
def kpi_card(name, value):
    return html.Div([
        html.Div(name, style={'color': GREY, 'fontSize': '13px'}),
        html.Div(value, style={'fontSize': '26px', 'fontWeight': '600', 'color': '#191919'}),
    ], style=CARD_STYLE)


# Role: build the Dash app (layout + callback)
# Input: the crimes table, the weather table
# Output: the Dash app (start it with app.run)
def create_dashboard(crimes, weather):
    app = Dash(__name__)
    app.title = 'Chicago crimes dashboard'
    types = sorted(crimes[TYPE_COL].dropna().unique())
    first_day, last_day = crimes['DATE'].min().date(), crimes['DATE'].max().date()

    app.layout = html.Div([
        html.H1('Chicago crimes — dashboard', style={'margin': '0 0 4px 0'}),
        html.Div(f'Data from {first_day:%d/%m/%Y} to {last_day:%d/%m/%Y} · weather: Open-Meteo',
                 style={'color': GREY, 'marginBottom': '16px'}),

        # filters, in one row above everything
        html.Div([
            html.Div([html.Label('Crime type (empty = all)'),
                      dcc.Dropdown(id='type-filter', options=types, value=[], multi=True,
                                   placeholder='All crime types')], style={'flex': '2', 'minWidth': '280px'}),
            html.Div([html.Label('Dates'),
                      dcc.DatePickerRange(id='date-filter', min_date_allowed=first_day, max_date_allowed=last_day,
                                          start_date=first_day, end_date=last_day, display_format='DD/MM/YYYY')],
                     style={'flex': '1', 'minWidth': '280px'}),
        ], style={'display': 'flex', 'gap': '16px', 'flexWrap': 'wrap', 'marginBottom': '16px'}),

        html.Div(id='kpis', style={'display': 'flex', 'gap': '12px', 'flexWrap': 'wrap', 'marginBottom': '16px'}),

        html.Div([
            html.Div(dcc.Graph(id='map'), style=BOX_STYLE),
            html.Div(dcc.Graph(id='timeline'), style=BOX_STYLE),
            html.Div(dcc.Graph(id='types'), style=BOX_STYLE),
            html.Div(dcc.Graph(id='temperature'), style=BOX_STYLE),
        ], style={'display': 'grid', 'gridTemplateColumns': 'repeat(auto-fit, minmax(480px, 1fr))', 'gap': '16px'}),
    ], style={'fontFamily': 'Arial, sans-serif', 'background': '#f4f5f7', 'padding': '20px'})

    @app.callback(
        Output('kpis', 'children'),
        Output('map', 'figure'),
        Output('timeline', 'figure'),
        Output('types', 'figure'),
        Output('temperature', 'figure'),
        Input('type-filter', 'value'),
        Input('date-filter', 'start_date'),
        Input('date-filter', 'end_date'),
    )
    def update_dashboard(selected_types, start_date, end_date):
        df = filter_crimes(crimes, selected_types, start_date, end_date)
        kpis, figures = make_dashboard_content(df, weather)
        cards = [kpi_card(name, value) for name, value in kpis.items()]
        return cards, figures['map'], figures['timeline'], figures['types'], figures['temperature']

    return app

# The original live map remains available. Default to an offline density grid
# to avoid missing MapLibre layers / external tiles during a presentation.
ROOT = Path(__file__).resolve().parents[1]
original_density_map = fig_map


def offline_density_map(df, max_points=20000):
    if df.empty:
        return empty_figure()
    import json
    from pyproj import Transformer
    # Count all selected records in 400 m cells in the same metric CRS as the
    # team's spatial analysis. A rectangular Cartesian plot needs no WebGL/tiles.
    project = Transformer.from_crs("EPSG:4326", "EPSG:32616", always_xy=True)
    x, y = project.transform(df["LONGITUDE"].to_numpy(), df["LATITUDE"].to_numpy())
    cells = pd.DataFrame({"x": np.floor(x / 400) * 400 + 200, "y": np.floor(y / 400) * 400 + 200})
    grid = cells.value_counts().rename("records").reset_index()
    boundary = json.loads((ROOT / "mj/website/assets/geo/chicago-boundary.geojson").read_text())
    bx, by = [], []
    for feature in boundary["features"]:
        geometry = feature["geometry"]
        polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        for polygon in polygons:
            for ring in polygon:
                lon, lat = zip(*ring)
                east, north = project.transform(lon, lat)
                bx.extend([*east, None]); by.extend([*north, None])
    fig = go.Figure(go.Scatter(x=bx, y=by, mode="lines", line=dict(color="#9ba5ae", width=1), hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=grid.x, y=grid.y, mode="markers", marker=dict(symbol="square", size=5, color=np.log1p(grid.records), colorscale="Blues", cmin=0, colorbar=dict(title="log(1 + count)", thickness=10), line=dict(width=0)), customdata=grid.records, hovertemplate="%{customdata} records / 400 m cell<extra></extra>", showlegend=False))
    fig.update_layout(title=f"Where the crimes happen ({len(df):,} records)", template=TEMPLATE, height=520, margin=dict(t=48,l=4,r=4,b=4), plot_bgcolor="#f4f5f7", xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor="x", scaleratio=1))
    return fig


def create_app(online_map=False):
    global fig_map
    fig_map = original_density_map if online_map else offline_density_map
    crimes = remove_incomplete_days(load_and_clean_data(ROOT / "data/chicago_crimes.csv"))
    weather = pd.read_csv(ROOT / "data/chicago_weather.csv", parse_dates=["DATE"])
    return create_dashboard(crimes, weather)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run Chi's original weather dashboard")
    parser.add_argument("--online-map", action="store_true", help="Use the original MapLibre density map (requires internet/WebGL)")
    args = parser.parse_args()
    create_app(online_map=args.online_map).run(host="127.0.0.1", port=8060, debug=False)
