"""Single source of data for the dashboard: the frozen crime CSV and the notebooks' exports.

Nothing here retrains a model. Clustering and Apriori values are read from results/; record-level
aggregates are recomputed from data/chicago_crimes.csv with the team's shared cleaning step.
"""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer

from mj.website import weather as chi

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "chicago_crimes.csv"
SPATIAL = ROOT / "results" / "spatial_patterns"
FORECAST = ROOT / "results" / "forecasting"
# Local handoff copy of Russine's export (preferred). Shared results/forecasting/ remains the optional team path.
FORECAST_LOCAL = Path(__file__).resolve().parent / "data"
GEO = Path(__file__).resolve().parent / "assets" / "geo"

GRID_M = 400  # same cell size as export_cluster_map in notebook 02
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
SOURCE_URL = "https://data.cityofchicago.org/Public-Safety/Crimes-One-Year-Prior-to-Present/x2n5-8w5q"

TEAM = [
    ("Rakesh PALLEPOGU", "Grouping queries, statistics, visualizations, original K-Means baseline, repository"),
    ("Mahij Gosai", "Spatial clustering, K-Means, OPTICS, Apriori, maps, Chicago / After Dark dashboard"),
    ("Russine POUELMO NGONDIA", "Exploratory analysis, Prophet forecasting, final notebook integration"),
    ("Dinh Chi NGUYEN", "Weather data and analysis, original Dash dashboard"),
]

# verified: executed notebook export; integrated: teammate method reused on the frozen data; pending: not delivered.
STATUS = [
    ("Cleaning, exploration and grouping", "Rakesh PALLEPOGU", "verified", "notebooks/01_exploration_and_grouping.ipynb"),
    ("K-Means on projected coordinates", "Mahij Gosai", "verified", "results/spatial_patterns/"),
    ("OPTICS density clustering", "Mahij Gosai", "verified", "results/spatial_patterns/"),
    ("Apriori association rules", "Mahij Gosai", "verified", "results/spatial_patterns/"),
    ("Weather and crime", "Dinh Chi NGUYEN", "verified", "notebooks/03_weather_and_dashboard.ipynb"),
    ("Prophet forecasting", "Russine POUELMO NGONDIA", "verified", "mj/website/data/prophet_forecast.csv · Prophet_part.ipynb"),
    ("Final combined notebook", "Russine POUELMO NGONDIA", "pending", "team integration"),
]


# Role: load and clean the shared CSV exactly as agreed by the group
# Input: CSV path
# Output: (cleaned DataFrame, number of raw rows)
def load_and_clean_data(file_name):
    df = pd.read_csv(file_name, low_memory=False)
    raw = len(df)
    df.columns = df.columns.str.strip()
    df = df.rename(columns={"DATE  OF OCCURRENCE": "DATE"})
    df["DATE"] = pd.to_datetime(df["DATE"], format="%m/%d/%Y %I:%M:%S %p")
    return df.dropna(subset=["LATITUDE", "LONGITUDE"]).copy(), raw


@lru_cache(maxsize=1)
def _load():
    df, raw = load_and_clean_data(DATA_PATH)
    df["DAY"] = df["DATE"].dt.normalize()
    df["HOUR"] = df["DATE"].dt.hour
    df["DOW"] = df["DATE"].dt.day_of_week
    df["LOCATION DESCRIPTION"] = df["LOCATION DESCRIPTION"].fillna("UNKNOWN")
    df["IS_ARREST"] = df["ARREST"].eq("Y")
    df["IS_DOMESTIC"] = df["DOMESTIC"].eq("Y")
    east, north = Transformer.from_crs("EPSG:4326", "EPSG:32616", always_xy=True).transform(
        df["LONGITUDE"].to_numpy(), df["LATITUDE"].to_numpy())
    df["GX"] = np.floor(east / GRID_M).astype(int)
    df["GY"] = np.floor(north / GRID_M).astype(int)
    return df.reset_index(drop=True), raw


def crimes():
    return _load()[0]


@lru_cache(maxsize=1)
def facts():
    df, raw = _load()
    days = df["DAY"].value_counts().sort_index()
    first, last = days.index[0], days.index[-1]
    return {
        "raw_records": raw,
        "records": len(df),
        "dropped": raw - len(df),
        "start": df["DATE"].min(),
        "end": df["DATE"].max(),
        "days": len(days),
        "types": df["PRIMARY DESCRIPTION"].nunique(),
        "wards": int(df.loc[df["WARD"] > 0, "WARD"].nunique()),
        "beats": df["BEAT"].nunique(),
        "ward_zero": int((df["WARD"] == 0).sum()),
        # The rolling export starts mid-morning and ends at midnight, so both edge days are incomplete.
        "partial_days": {first: int(days.iloc[0]), last: int(days.iloc[-1])},
        "complete_days": len(days) - 2,
        "arrest_pct": 100 * df["IS_ARREST"].mean(),
        "domestic_pct": 100 * df["IS_DOMESTIC"].mean(),
        "midnight_exact": int(((df["HOUR"] == 0) & (df["DATE"].dt.minute == 0)).sum()),
    }


@lru_cache(maxsize=1)
def time_facts():
    df = crimes()
    daily = per_day(df)
    daily = daily[~daily.index.isin(list(facts()["partial_days"]))]
    months = month_rates(df)
    full = months[~months["partial"]]
    dow = df[complete_day_mask(df)].groupby("DOW").size()
    types = df["PRIMARY DESCRIPTION"].value_counts()
    narcotics = df.loc[df["PRIMARY DESCRIPTION"] == "NARCOTICS", "IS_ARREST"].mean()
    return {
        "busiest": (daily.idxmax(), int(daily.max())),
        "quietest": (daily.idxmin(), int(daily.min())),
        "top_month": (full["per_day"].idxmax(), full["per_day"].max()),
        "low_month": (full["per_day"].idxmin(), full["per_day"].min()),
        "busiest_days": [DAYS[i] for i in dow.sort_values(ascending=False).index[:2]],
        "top_type": (types.index[0], int(types.iloc[0]), 100 * types.iloc[0] / len(df)),
        "top_two_share": 100 * types.iloc[:2].sum() / len(df),
        "narcotics_arrest_pct": 100 * narcotics,
    }


def complete_day_mask(df):
    edges = list(facts()["partial_days"])
    return ~df["DAY"].isin(edges)


# ---------- validated notebook exports ----------

@lru_cache(maxsize=1)
def spatial_summary():
    return json.loads((SPATIAL / "summary.json").read_text())


@lru_cache(maxsize=1)
def kmeans_grid():
    return pd.read_csv(SPATIAL / "kmeans_grid.csv")


@lru_cache(maxsize=1)
def optics_grid():
    return pd.read_csv(SPATIAL / "optics_grid.csv")


@lru_cache(maxsize=1)
def density_grid():
    """All 229,785 records per 400 m cell, from the K-Means export (every record is in it)."""
    g = kmeans_grid().groupby(["grid_x", "grid_y"], as_index=False).agg(
        records=("records", "sum"), latitude=("latitude", "first"), longitude=("longitude", "first"))
    return g.sort_values("records").reset_index(drop=True)


@lru_cache(maxsize=1)
def rules():
    r = pd.read_csv(SPATIAL / "association_rules.csv")
    r["rule_id"] = [f"R{i + 1:02d}" for i in range(len(r))]
    r["persistent"] = r["persistent"].astype(bool)
    return r


@lru_cache(maxsize=1)
def itemsets():
    return pd.read_csv(SPATIAL / "frequent_itemsets.csv")


@lru_cache(maxsize=1)
def cluster_tables():
    tables = spatial_summary()["spatial_tables"]
    return {name: pd.DataFrame(rows) for name, rows in tables.items()}


@lru_cache(maxsize=1)
def geojson(name):
    return json.loads((GEO / f"{name}.geojson").read_text())


# ---------- weather (Chi's notebook 03 and his data/chicago_weather.csv) ----------

@lru_cache(maxsize=1)
def weather():
    """Chi's table covers complete days only, so joining on it also drops the partial edge days."""
    try:
        return chi.read_chicago_weather()
    except FileNotFoundError:
        return None


def weather_daily(df=None):
    w = weather()
    if w is None:
        return None
    return chi.build_daily_table(crimes() if df is None else df, w)


@lru_cache(maxsize=1)
def weather_results():
    """Same steps and numbers as notebook 03; the snowfall split is the only addition."""
    w = weather()
    if w is None:
        return None
    full = chi.remove_incomplete_days(crimes())
    daily = chi.build_daily_table(full, w)
    snow = daily.assign(SNOW_DAY=np.where(daily["SNOW_CM"] >= 1, "Snow ≥ 1 cm", "No snow"))
    return {
        "daily": daily,
        "records": len(full),
        "indicators": chi.weather_indicators(daily),
        "sensitivity": chi.temperature_sensitivity_by_type(full, w),
        "by_snow": snow.groupby("SNOW_DAY")["CRIMES"].agg(["mean", "count"]).round(1),
    }


# ---------- forecasting (integration contract for the Prophet notebook) ----------

@lru_cache(maxsize=1)
def forecast():
    """Prophet daily forecast from Russine's notebook export.

    Looks first in mj/website/data/prophet_forecast.csv (handoff copy), then in
    results/forecasting/forecast.csv. Requires ds, yhat, yhat_lower, yhat_upper.
    Metrics come from the matching metrics.json when present (MAE and MAPE verified
    in Prophet_part.ipynb). The forecast is city-wide on complete days only.
    """
    candidates = [
        (FORECAST_LOCAL / "prophet_forecast.csv", FORECAST_LOCAL / "metrics.json"),
        (FORECAST / "forecast.csv", FORECAST / "metrics.json"),
        (FORECAST / "prophet_forecast.csv", FORECAST / "metrics.json"),
    ]
    path = metrics_path = None
    for csv_path, m_path in candidates:
        if csv_path.is_file():
            path, metrics_path = csv_path, m_path
            break
    if path is None:
        return None
    fc = pd.read_csv(path, parse_dates=["ds"]).sort_values("ds").reset_index(drop=True)
    if not {"ds", "yhat", "yhat_lower", "yhat_upper"} <= set(fc.columns):
        return None
    # Complete observed days match Russine's count_crimes_per_day (first and last partial days removed).
    daily = per_day(crimes())
    partial = set(facts()["partial_days"])
    complete = daily.drop([d for d in partial if d in daily.index], errors="ignore")
    cutoff = complete.index.max() if len(complete) else daily.index.max()
    future = fc[fc["ds"] > cutoff].copy()
    fitted = fc[fc["ds"] <= cutoff].copy()
    metrics = json.loads(metrics_path.read_text()) if metrics_path and metrics_path.is_file() else {}
    return {
        "forecast": fc,
        "future": future,
        "fitted": fitted,
        "cutoff": cutoff,
        "metrics": metrics,
        "path": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
    }


# ---------- filtering and aggregates ----------

def select(start=None, end=None, types=None, wards=None):
    df = crimes()
    mask = np.ones(len(df), dtype=bool)
    if start:
        mask &= df["DATE"].to_numpy() >= np.datetime64(pd.Timestamp(start).normalize())
    if end:
        mask &= df["DATE"].to_numpy() < np.datetime64(pd.Timestamp(end).normalize() + pd.Timedelta(days=1))
    if types:
        mask &= df["PRIMARY DESCRIPTION"].isin(types).to_numpy()
    if wards:
        mask &= df["WARD"].isin([int(w) for w in wards]).to_numpy()
    return df[mask]


def per_day(df):
    """Daily record counts over the full calendar of the selection (days without records count as 0)."""
    counts = df["DAY"].value_counts().sort_index()
    if counts.empty:
        return counts
    full = pd.date_range(counts.index.min(), counts.index.max(), freq="D")
    return counts.reindex(full, fill_value=0)


def month_rates(df):
    """Records per complete day, by month. Partial months stay comparable; edge days are excluded."""
    sub = df[complete_day_mask(df)]
    months = sub["DAY"].dt.to_period("M")
    counts = months.value_counts().sort_index()
    all_days = pd.Series(pd.date_range(facts()["start"].normalize(), facts()["end"].normalize(), freq="D"))
    all_days = all_days[~all_days.isin(list(facts()["partial_days"]))]
    n_days = all_days.dt.to_period("M").value_counts().sort_index()
    out = pd.DataFrame({"records": counts}).join(n_days.rename("days"), how="right").fillna(0)
    out["per_day"] = out["records"] / out["days"]
    out["partial"] = out["days"] < out.index.days_in_month
    return out


def grid_counts(df):
    g = df.groupby(["GX", "GY"]).size().rename("records").reset_index()
    centres = density_grid().set_index(["grid_x", "grid_y"])[["latitude", "longitude"]]
    return g.join(centres, on=["GX", "GY"]).sort_values("records")


def summary_stats(df, start=None, end=None):
    n = len(df)
    if start and end:
        n_days = (pd.Timestamp(end) - pd.Timestamp(start)).days + 1
    else:
        n_days = df["DAY"].nunique()
    top = df["PRIMARY DESCRIPTION"].value_counts()
    return {
        "records": n,
        "per_day": n / n_days if n_days else 0,
        "arrest_pct": 100 * df["IS_ARREST"].mean() if n else 0,
        "domestic_pct": 100 * df["IS_DOMESTIC"].mean() if n else 0,
        "top_type": top.index[0] if n else "—",
        "top_share": 100 * top.iloc[0] / n if n else 0,
        "days": n_days,
    }
