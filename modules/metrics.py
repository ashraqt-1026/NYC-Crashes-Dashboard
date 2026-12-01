"""Small helpers that turn the clean table into numbers for the charts."""
import numpy as np
import pandas as pd

from . import config


# ------------------------------------------------------------------
# Rates with an honest uncertainty range
# ------------------------------------------------------------------
def rate_table(df, by, flag, per=100, min_n=1):
    """Share of rows where `flag` is True for each group, with a 95% Wilson interval.

    `rate` is expressed per `per` rows (100 -> percent, 1000 -> per 1,000).
    """
    g = df.groupby(by, observed=True)[flag].agg(events="sum", n="size").reset_index()
    g = g[g["n"] >= min_n].copy()
    z = 1.96
    p = g["events"] / g["n"]
    n = g["n"]
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    g["rate"] = p * per
    g["low"] = (centre - half) * per
    g["high"] = (centre + half) * per
    return g


def overall_rate(df, flag, per=100):
    return df[flag].mean() * per if len(df) else 0.0


# ------------------------------------------------------------------
# Calendar helpers: compare per day, not raw totals
# ------------------------------------------------------------------
def days_between(start, end):
    return pd.date_range(pd.Timestamp(start), pd.Timestamp(end), freq="D")


def weekday_day_counts(start, end):
    """How many Mondays, Tuesdays... fall inside the selected dates."""
    days = days_between(start, end)
    return pd.Series(days.day_name()).value_counts().reindex(config.DAY_ORDER).fillna(0)


def hour_weekday_table(df, start, end, value="count"):
    """Average crashes (or % with injury) for each weekday x hour slot."""
    if value == "count":
        table = df.pivot_table(index="weekday", columns="hour", values="collision_id",
                               aggfunc="count", observed=False)
        table = table.reindex(index=config.DAY_ORDER, columns=range(24)).fillna(0)
        # divide by how many of that weekday are in the range -> average per day
        table = table.div(weekday_day_counts(start, end).replace(0, np.nan), axis=0)
    else:
        table = df.pivot_table(index="weekday", columns="hour", values="any_injury",
                               aggfunc="mean", observed=False) * 100
        table = table.reindex(index=config.DAY_ORDER, columns=range(24))
    return table


def daily_table(df, start, end):
    """One row per calendar day (days without crashes count as 0)."""
    daily = df.groupby("date").agg(crashes=("collision_id", "size"), injured=("injured", "sum"),
                                   killed=("killed", "sum"))
    return daily.reindex(days_between(start, end)).fillna(0).rename_axis("date").reset_index()


def per_day_by(daily, by):
    """Average crashes per day for month / season / weekday groups."""
    daily = daily.copy()
    daily["month"] = daily["date"].dt.month
    daily["weekday"] = daily["date"].dt.day_name()
    daily["season"] = daily["month"].map({12: "Winter", 1: "Winter", 2: "Winter", 3: "Spring",
                                          4: "Spring", 5: "Spring", 6: "Summer", 7: "Summer",
                                          8: "Summer", 9: "Autumn", 10: "Autumn", 11: "Autumn"})
    return daily.groupby(by).agg(days=("date", "size"), crashes_per_day=("crashes", "mean"),
                                 injured_per_day=("injured", "mean")).reset_index()


# ------------------------------------------------------------------
# Boroughs, streets, intersections, map cells
# ------------------------------------------------------------------
def borough_table(df):
    known = df[df["borough"] != "UNKNOWN"]
    t = known.groupby("borough").agg(crashes=("collision_id", "size"), injured=("injured", "sum"),
                                     killed=("killed", "sum")).reset_index()
    t["injured_per_100_crashes"] = t["injured"] / t["crashes"] * 100
    t["population"] = t["borough"].map(config.POPULATION)
    t["injured_per_100k"] = t["injured"] / t["population"] * 100_000
    t["crashes_per_100k"] = t["crashes"] / t["population"] * 100_000
    return t


def street_table(df, column="street"):
    rows = df.dropna(subset=[column])
    rows = rows[rows["borough"] != "UNKNOWN"]
    t = rows.groupby(["borough", column]).agg(crashes=("collision_id", "size"), injured=("injured", "sum"),
                                              killed=("killed", "sum")).reset_index()
    t["injured_per_100_crashes"] = t["injured"] / t["crashes"] * 100
    t["label"] = (t[column].str.title().str.replace("Fdr", "FDR") + " (" + t["borough"].str.title() + ")")
    return t


def map_cells(df):
    """Group crashes into cells of about 100 m and name each cell by its most common street."""
    geo = df.dropna(subset=["latitude", "longitude"]).copy()
    geo["lat"] = geo["latitude"].round(3)
    geo["lon"] = geo["longitude"].round(3)
    cells = geo.groupby(["lat", "lon"]).agg(crashes=("collision_id", "size"), injured=("injured", "sum"),
                                            killed=("killed", "sum")).reset_index()
    names = (geo.dropna(subset=["street"]).groupby(["lat", "lon", "street"]).size().reset_index(name="n")
             .sort_values("n").drop_duplicates(["lat", "lon"], keep="last")[["lat", "lon", "street"]])
    cells = cells.merge(names, on=["lat", "lon"], how="left")
    cells["street"] = cells["street"].fillna("unnamed").str.title()
    return cells


# ------------------------------------------------------------------
# Causes
# ------------------------------------------------------------------
def cause_table(df, min_crashes=1):
    known = df.dropna(subset=["cause"])
    t = known.groupby("cause").agg(crashes=("collision_id", "size"), with_injury=("any_injury", "sum"),
                                   fatal_crashes=("any_fatal", "sum")).reset_index()
    t = t[t["crashes"] >= min_crashes].copy()
    t["injury_pct"] = t["with_injury"] / t["crashes"] * 100
    t["fatal_per_1000"] = t["fatal_crashes"] / t["crashes"] * 1000
    return t


# ------------------------------------------------------------------
# Road users and vehicles
# ------------------------------------------------------------------
def road_user_table(df):
    rows = []
    for name, key in [("Pedestrians", "pedestrians"), ("Cyclists", "cyclist"), ("Motorists", "motorist")]:
        injured = df[f"number_of_{key}_injured"].sum()
        killed = df[f"number_of_{key}_killed"].sum()
        rows.append({"user": name, "injured": injured, "killed": killed,
                     "died_pct": killed / (injured + killed) * 100 if injured + killed else 0})
    return pd.DataFrame(rows)


def vehicle_long(df):
    """One row per (crash, vehicle group), so a crash counts once per group it involves."""
    cols = [f"vehicle_{i}" for i in range(1, 6)]
    long = df[["collision_id", "any_injury", "any_fatal", "injured", "killed"] + cols]
    long = long.melt(id_vars=["collision_id", "any_injury", "any_fatal", "injured", "killed"],
                     value_name="vehicle").dropna(subset=["vehicle"])
    return long.drop_duplicates(["collision_id", "vehicle"])


def vehicle_table(df):
    long = vehicle_long(df)
    long = long[~long["vehicle"].isin(["Unknown", "Other"])]
    t = long.groupby("vehicle").agg(crashes=("collision_id", "size"), with_injury=("any_injury", "sum"),
                                    fatal_crashes=("any_fatal", "sum")).reset_index()
    t["injury_pct"] = t["with_injury"] / t["crashes"] * 100
    t["fatal_per_1000"] = t["fatal_crashes"] / t["crashes"] * 1000
    return t


def combo_table(df, min_crashes=1):
    rows = df.dropna(subset=["vehicle_combo"])
    t = rows.groupby("vehicle_combo").agg(crashes=("collision_id", "size"), injured=("injured", "sum")).reset_index()
    t["injured_per_crash"] = t["injured"] / t["crashes"]
    return t[t["crashes"] >= min_crashes]


def vehicles_count_table(df):
    t = df[df["n_vehicles"] > 0].copy()
    t["n_vehicles"] = t["n_vehicles"].clip(upper=4)
    g = t.groupby("n_vehicles").agg(crashes=("collision_id", "size"), injured=("injured", "sum")).reset_index()
    g["injured_per_crash"] = g["injured"] / g["crashes"]
    g["label"] = g["n_vehicles"].astype(str).replace({"4": "4+"})
    return g
