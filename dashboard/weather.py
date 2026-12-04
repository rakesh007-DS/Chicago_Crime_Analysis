"""Weather and crime analysis by Dinh Chi NGUYEN (feature/chi-dashboard, Part4_weather_and_dashboard.ipynb).

The functions below are Chi's, kept with their original logic. Only the file location changed:
the weather table is stored in data/ so every team member reads the same frozen copy.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import requests

TYPE_COL = "PRIMARY DESCRIPTION"
CHICAGO_LAT, CHICAGO_LON = 41.88, -87.63
TEMP_LABELS = ["Below 0°C", "0 to 10°C", "10 to 20°C", "Above 20°C"]
WEATHER_PATH = Path(__file__).resolve().parents[1] / "data" / "chicago_weather.csv"


# Role: get the daily weather in Chicago (Open-Meteo archive, free, no key)
# Input: first and last date as text 'YYYY-MM-DD', name of the file used to save it
# Output: a table with one row per day (DATE, TEMP_MEAN, TEMP_MAX, TEMP_MIN, PRECIP_MM, SNOW_CM)
def get_chicago_weather(start_date, end_date, file_name=WEATHER_PATH):
    try:
        return pd.read_csv(file_name, parse_dates=["DATE"])
    except FileNotFoundError:
        pass

    params = {
        "latitude": CHICAGO_LAT,
        "longitude": CHICAGO_LON,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum,snowfall_sum",
        "timezone": "America/Chicago",
    }
    response = requests.get("https://archive-api.open-meteo.com/v1/archive", params=params, timeout=60)
    response.raise_for_status()

    weather = pd.DataFrame(response.json()["daily"]).rename(columns={
        "time": "DATE",
        "temperature_2m_mean": "TEMP_MEAN",
        "temperature_2m_max": "TEMP_MAX",
        "temperature_2m_min": "TEMP_MIN",
        "precipitation_sum": "PRECIP_MM",
        "snowfall_sum": "SNOW_CM",
    })
    weather["DATE"] = pd.to_datetime(weather["DATE"])
    weather = weather.dropna(subset=["TEMP_MEAN"])
    weather.to_csv(file_name, index=False)
    return weather


# Role: count the crimes per day and add the weather of that day
# Input: the crimes table, the weather table
# Output: one row per day: DATE, CRIMES, weather columns, TEMP_GROUP, WET_DAY
def build_daily_table(crimes, weather):
    days = crimes["DATE"].dt.normalize().astype("datetime64[ns]")
    daily = days.value_counts().rename_axis("DATE").reset_index(name="CRIMES")

    weather = weather.copy()
    weather["DATE"] = weather["DATE"].astype("datetime64[ns]")
    daily = daily.merge(weather, on="DATE", how="inner").sort_values("DATE").reset_index(drop=True)

    daily["TEMP_GROUP"] = pd.cut(daily["TEMP_MEAN"], bins=[-100, 0, 10, 20, 100], labels=TEMP_LABELS)
    daily["WET_DAY"] = np.where(daily["PRECIP_MM"] >= 1, "Wet day (≥ 1 mm)", "Dry day")
    return daily


# Role: compute the main weather indicators
# Input: the daily table (from build_daily_table)
# Output: a dictionary with the correlation, the slope and the averages by group
def weather_indicators(daily):
    slope = np.polyfit(daily["TEMP_MEAN"], daily["CRIMES"], 1)[0]
    return {
        "correlation": round(daily["CRIMES"].corr(daily["TEMP_MEAN"]), 2),
        "crimes_per_degree": round(slope, 1),
        "by_temperature": daily.groupby("TEMP_GROUP", observed=True)["CRIMES"].agg(["mean", "count"]).round(1),
        "by_precipitation": daily.groupby("WET_DAY")["CRIMES"].agg(["mean", "count"]).round(1),
    }


# Role: correlation with the temperature for each of the most common crime types
# Input: the crimes table, the weather table, how many types to keep
# Output: a table CRIME TYPE / CORRELATION, sorted
def temperature_sensitivity_by_type(crimes, weather, top=10):
    top_types = crimes[TYPE_COL].value_counts().head(top).index
    subset = crimes[crimes[TYPE_COL].isin(top_types)]

    per_day = pd.crosstab(subset["DATE"].dt.normalize().astype("datetime64[ns]"), subset[TYPE_COL])
    per_day.index.name = "DATE"
    temp = weather.assign(DATE=weather["DATE"].astype("datetime64[ns]")).set_index("DATE")["TEMP_MEAN"]
    per_day = per_day.join(temp, how="inner")

    corr = per_day[list(top_types)].corrwith(per_day["TEMP_MEAN"]).sort_values()
    return pd.DataFrame({"CRIME TYPE": corr.index, "CORRELATION": corr.values.round(2)})
