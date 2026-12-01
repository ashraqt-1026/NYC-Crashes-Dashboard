"""Cleaning and feature engineering, written as small steps like in the notebooks.

Use clean_data(raw_df) -> (clean_df, report_dict).
"""
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from sklearn.neighbors import KNeighborsClassifier

from . import config


# ------------------------------------------------------------------
# Step 1: dates and time features
# ------------------------------------------------------------------
def add_time_features(df):
    # crash_date always has a midnight time part, so keep the first 10 characters
    df["crash_datetime"] = pd.to_datetime(df["crash_date"].str[:10] + " " + df["crash_time"],
                                          format="%Y-%m-%d %H:%M")
    df["date"] = df["crash_datetime"].dt.normalize()
    df["hour"] = df["crash_datetime"].dt.hour
    df["weekday"] = df["crash_datetime"].dt.day_name()
    df["month"] = df["crash_datetime"].dt.month
    df["is_weekend"] = df["crash_datetime"].dt.dayofweek >= 5

    season_by_month = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Spring", 4: "Spring", 5: "Spring",
                       6: "Summer", 7: "Summer", 8: "Summer", 9: "Autumn", 10: "Autumn", 11: "Autumn"}
    df["season"] = df["month"].map(season_by_month)

    df["time_block"] = pd.cut(df["hour"], bins=[-1, 5, 9, 15, 19, 23], labels=config.TIME_BLOCKS)
    df["time_block"] = df["time_block"].astype(str)
    return df


# ------------------------------------------------------------------
# Step 2: street names
# ------------------------------------------------------------------
WORDS = {"PKWY": "PARKWAY", "BLVD": "BOULEVARD", "EXPY": "EXPRESSWAY", "EXPWY": "EXPRESSWAY",
         "HWY": "HIGHWAY"}
ENDINGS = {"AVE": "AVENUE", "AV": "AVENUE", "ST": "STREET", "RD": "ROAD", "DR": "DRIVE",
           "PL": "PLACE", "LN": "LANE", "TER": "TERRACE"}
DIRECTIONS = {"E": "EAST", "W": "WEST", "N": "NORTH", "S": "SOUTH"}
STREET_TYPES = set(ENDINGS) | set(ENDINGS.values())


def clean_street(s):
    """One spelling per street: upper case, no house number, full words."""
    s = s.str.upper().str.replace(r"\s+", " ", regex=True).str.strip()

    # drop a leading house number ("2727 PALISADE AVE" -> "PALISADE AVE"),
    # but keep numbered avenues such as "1 AVENUE"
    rest = s.str.replace(r"^\d+[A-Z]?(-\d+)*\s+", "", regex=True)
    s = s.where(rest.isin(STREET_TYPES) | (rest == s), rest)

    s = s.str.replace(r"^([EWNS]) (?=\w)", lambda m: DIRECTIONS[m.group(1)] + " ", regex=True)
    s = s.str.replace(r"\b(\d+)(ST|ND|RD|TH)\b", r"\1", regex=True)
    s = s.str.replace(r"\b(" + "|".join(WORDS) + r")\b", lambda m: WORDS[m.group()], regex=True)
    s = s.str.replace(r"\b(" + "|".join(ENDINGS) + r")$", lambda m: ENDINGS[m.group()], regex=True)
    return s


def add_streets(df, report):
    # exactly one of on_street / off_street is filled in each row, so merge them
    raw_street = df["on_street_name"].fillna(df["off_street_name"])
    report["street_names_before"] = int(raw_street.nunique())

    df["street"] = clean_street(raw_street)
    df["cross_street"] = clean_street(df["cross_street_name"])
    report["street_names_after"] = int(df["street"].nunique())

    # an intersection needs two different streets; sort them so A & B equals B & A
    both = df["street"].notna() & df["cross_street"].notna() & (df["street"] != df["cross_street"])
    low = df["street"].where(df["street"] <= df["cross_street"], df["cross_street"])
    high = df["cross_street"].where(df["street"] <= df["cross_street"], df["street"])
    df["intersection"] = np.where(both, low + " & " + high, None)
    return df


# ------------------------------------------------------------------
# Step 3: coordinates and borough
# ------------------------------------------------------------------
def fix_coordinates(df, report):
    # (0, 0) means "unknown"; anything outside the NYC box is also wrong
    outside = ~df["latitude"].between(40.4, 41.0) | ~df["longitude"].between(-74.4, -73.6)
    bad = outside & df["latitude"].notna()
    df.loc[bad, ["latitude", "longitude"]] = np.nan
    report["bad_coordinates"] = int(bad.sum())
    return df


def borough_map(rows, key):
    """Streets (or intersections) that belong to exactly one borough."""
    g = rows.groupby(key)["borough"].agg(["nunique", "first"])
    return g.loc[g["nunique"] == 1, "first"]


def evaluate_borough_methods(df):
    """Accuracy of both methods on rows whose borough is known."""
    result = {"coords_accuracy": None, "street_accuracy": None, "street_coverage": None}
    known = df[df["borough"].notna()]

    # Coordinates: hold out whole map squares (about 1 km), a harder test than a random split
    lab = known.dropna(subset=["latitude", "longitude"])
    if len(lab) > 500:
        lab = lab.sample(min(len(lab), 20000), random_state=0)
        cells = lab["latitude"].round(2).astype(str) + "_" + lab["longitude"].round(2).astype(str)
        X = np.radians(lab[["latitude", "longitude"]].values)
        y = lab["borough"].values
        scores = []
        for train, test in GroupKFold(5).split(X, y, cells):
            knn = KNeighborsClassifier(n_neighbors=5, metric="haversine").fit(X[train], y[train])
            scores.append((knn.predict(X[test]) == y[test]).mean())
        result["coords_accuracy"] = float(np.mean(scores))

    # Street names: hide 10% of the rows and predict them from the rest
    rows = known.dropna(subset=["street"])
    if len(rows) > 500:
        test_idx = rows.sample(frac=0.1, random_state=1).index
        train = rows.drop(test_idx)
        test = rows.loc[test_idx]
        pred = test["intersection"].map(borough_map(train.dropna(subset=["intersection"]), "intersection"))
        pred = pred.fillna(test["street"].map(borough_map(train, "street")))
        found = pred.notna()
        result["street_coverage"] = float(found.mean())
        result["street_accuracy"] = float((pred[found] == test.loc[found, "borough"]).mean())
    return result


def fill_borough(df, report):
    df["borough"] = df["borough"].str.upper()
    report["borough_missing_raw"] = int(df["borough"].isna().sum())
    report["borough_methods"] = evaluate_borough_methods(df)

    df["borough_source"] = np.where(df["borough"].notna(), "reported", "unknown")

    # Method 1: nearest labelled crashes on the map (k-NN with haversine distance)
    has_xy = df[["latitude", "longitude"]].notna().all(axis=1)
    known = has_xy & df["borough"].notna()
    todo = has_xy & df["borough"].isna()
    if known.sum() > 50 and todo.any():
        knn = KNeighborsClassifier(n_neighbors=5, metric="haversine")
        knn.fit(np.radians(df.loc[known, ["latitude", "longitude"]]), df.loc[known, "borough"])
        df.loc[todo, "borough"] = knn.predict(np.radians(df.loc[todo, ["latitude", "longitude"]]))
        df.loc[todo, "borough_source"] = "from coordinates"

    # Method 2: for crashes without coordinates, use the street or intersection
    reported = df[df["borough_source"] == "reported"]
    by_pair = reported.dropna(subset=["intersection"])
    by_pair = borough_map(by_pair, "intersection") if len(by_pair) else pd.Series(dtype=object)
    by_street = borough_map(reported.dropna(subset=["street"]), "street")

    guess = df["intersection"].map(by_pair).fillna(df["street"].map(by_street))
    todo = df["borough"].isna() & guess.notna()
    df.loc[todo, "borough"] = guess[todo]
    df.loc[todo, "borough_source"] = "from street names"

    report["borough_from_coordinates"] = int((df["borough_source"] == "from coordinates").sum())
    report["borough_from_streets"] = int((df["borough_source"] == "from street names").sum())
    df["borough"] = df["borough"].fillna("UNKNOWN")
    report["borough_unknown"] = int((df["borough"] == "UNKNOWN").sum())
    return df


# ------------------------------------------------------------------
# Step 4: people, causes, vehicles
# ------------------------------------------------------------------
def add_people_features(df, report):
    groups_injured = (df["number_of_pedestrians_injured"] + df["number_of_cyclist_injured"]
                      + df["number_of_motorist_injured"])
    groups_killed = (df["number_of_pedestrians_killed"] + df["number_of_cyclist_killed"]
                     + df["number_of_motorist_killed"])
    report["injury_total_gap_rows"] = int((df["number_of_persons_injured"] != groups_injured).sum())

    df["injured"] = df["number_of_persons_injured"]    # official totals
    df["killed"] = df["number_of_persons_killed"]
    df["any_injury"] = df["injured"] > 0
    df["any_fatal"] = df["killed"] > 0
    df["severity"] = np.select([df["any_fatal"], df["any_injury"]], ["Fatal", "Injury"], default="No injury")

    # hurt = injured + killed, per road user
    df["pedestrians_hurt"] = df["number_of_pedestrians_injured"] + df["number_of_pedestrians_killed"]
    df["cyclists_hurt"] = df["number_of_cyclist_injured"] + df["number_of_cyclist_killed"]
    df["motorists_hurt"] = df["number_of_motorist_injured"] + df["number_of_motorist_killed"]
    return df


def add_cause(df, report):
    cause = df["contributing_factor_vehicle_1"]
    # "Unspecified", "Does Not Apply" and stray numbers are not real causes
    not_real = cause.isin(config.NO_CAUSE) | cause.str.fullmatch(r"\d+", na=False)
    df["cause"] = cause.mask(not_real)
    report["cause_missing_pct"] = float(df["cause"].isna().mean() * 100)
    return df


def group_vehicle(s):
    """Map free-text vehicle types to a short list of groups."""
    s = s.str.lower().str.strip()
    group = s.map(config.VEHICLE_MAP)

    # a few truncated spellings that are very common ("pickup tru", "ambu", "fdny ems v")
    prefixes = {"Emergency": ("ambu", "fdny"), "Truck": ("pick", "tract", "dump", "flat")}
    for name, start in prefixes.items():
        match = group.isna() & s.str.startswith(start, na=False)
        group = group.mask(match, name)

    group = group.fillna("Other")
    return group.where(s.notna(), None)


def add_vehicles(df, report):
    raw_cols = ["vehicle_type_code_1", "vehicle_type_code_2", "vehicle_type_code_3",
                "vehicle_type_code_4", "vehicle_type_code_5"]
    group_cols = [f"vehicle_{i}" for i in range(1, 6)]
    for raw, new in zip(raw_cols, group_cols):
        df[new] = group_vehicle(df[raw])

    df["n_vehicles"] = df[group_cols].notna().sum(axis=1)
    df["main_vehicle"] = df["vehicle_1"].fillna("Unknown")

    # sorted list of the vehicle groups in a crash, e.g. "Sedan + SUV / Wagon"
    def combo(row):
        names = sorted({v for v in row if isinstance(v, str) and v != "Unknown"})
        return " + ".join(names) if names else None

    df["vehicle_combo"] = df[group_cols].apply(combo, axis=1)
    df["micromobility"] = df[group_cols].isin(config.MICROMOBILITY).any(axis=1)
    return df


# ------------------------------------------------------------------
# Run everything
# ------------------------------------------------------------------
KEEP = ["collision_id", "crash_datetime", "date", "hour", "weekday", "month", "season", "is_weekend",
        "time_block", "borough", "borough_source", "latitude", "longitude", "street", "cross_street",
        "intersection", "injured", "killed", "any_injury", "any_fatal", "severity",
        "number_of_pedestrians_injured", "number_of_pedestrians_killed",
        "number_of_cyclist_injured", "number_of_cyclist_killed",
        "number_of_motorist_injured", "number_of_motorist_killed",
        "pedestrians_hurt", "cyclists_hurt", "motorists_hurt",
        "cause", "main_vehicle", "n_vehicles", "vehicle_combo", "micromobility",
        "vehicle_1", "vehicle_2", "vehicle_3", "vehicle_4", "vehicle_5"]


def clean_data(raw):
    report = {}
    df = raw.copy()
    df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed")])
    df = df.rename(columns={"vehicle_type_code1": "vehicle_type_code_1",
                            "vehicle_type_code2": "vehicle_type_code_2"})

    report["rows_raw"] = int(len(df))
    df = df.drop_duplicates("collision_id")
    report["duplicates_dropped"] = report["rows_raw"] - int(len(df))

    df = add_time_features(df)
    df = fix_coordinates(df, report)
    df = add_streets(df, report)
    df = fill_borough(df, report)
    df = add_people_features(df, report)
    df = add_cause(df, report)
    df = add_vehicles(df, report)

    report["rows"] = int(len(df))
    report["date_min"] = str(df["date"].min().date())
    report["date_max"] = str(df["date"].max().date())
    return df[KEEP].reset_index(drop=True), report
