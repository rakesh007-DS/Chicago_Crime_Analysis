"""Weather and crime analysis by Dinh Chi NGUYEN (notebooks/03_weather_and_dashboard.ipynb).

The functions below are Chi's, kept with their original logic. The dashboard only reads his
data/chicago_weather.csv; it never downloads or rewrites it. remove_incomplete_days drops his
diagnostic prints, nothing else.
"""
from pathlib import Path

import numpy as np
import pandas as pd

TYPE_COL = "PRIMARY DESCRIPTION"
TEMP_LABELS = ["Below 0°C", "0 to 10°C", "10 to 20°C", "Above 20°C"]
WEATHER_PATH = Path(__file__).resolve().parents[2] / "data" / "chicago_weather.csv"


# Role: read the daily weather saved by Chi's notebook
# Input: path of data/chicago_weather.csv
# Output: a table with one row per day (DATE, TEMP_MEAN, TEMP_MAX, TEMP_MIN, PRECIP_MM, SNOW_CM)
def read_chicago_weather(file_name=WEATHER_PATH):
    return pd.read_csv(file_name, parse_dates=["DATE"])


# Role: remove the first and the last day of the file (incomplete days)
# Input: the crimes table
# Output: the same table without the first and the last day
def remove_incomplete_days(crimes):
    days = crimes["DATE"].dt.normalize()
    first_day, last_day = days.min(), days.max()
    return crimes[(days > first_day) & (days < last_day)].copy()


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
