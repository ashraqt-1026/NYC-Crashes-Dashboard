"""Settings shared by every module: paths, orders, labels and colors."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"

# The app looks for the full file first, then falls back to the bundled sample
FULL_FILE_NAMES = ["nyc_collisions_2024.csv", "Motor-Vehicle-Collisions-Crashes.csv"]
SAMPLE_FILE = DATA_DIR / "sample_nyc_collisions.csv"

# ---- orders used to sort charts ----
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAY_SHORT = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
SEASON_ORDER = ["Winter", "Spring", "Summer", "Autumn"]
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
TIME_BLOCKS = ["Night (0-5)", "Morning rush (6-9)", "Midday (10-15)",
               "Evening rush (16-19)", "Late evening (20-23)"]
BOROUGHS = ["BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"]

# ---- NYC population, US Census Vintage 2024 estimates (1 July 2024) ----
POPULATION = {"BRONX": 1_384_724, "BROOKLYN": 2_617_631, "MANHATTAN": 1_660_664,
              "QUEENS": 2_316_841, "STATEN ISLAND": 498_212}

# ---- vehicle spellings grouped into a few types (all lower case) ----
VEHICLE_GROUPS = {
    "Sedan":         ["sedan", "4 dr sedan", "2 dr sedan", "4dsd", "convertible", "3-door"],
    "SUV / Wagon":   ["station wagon/sport utility vehicle", "subn", "suv", "wagon"],
    "Taxi / For-hire": ["taxi", "limo", "yellow cab"],
    "Truck":         ["pick-up truck", "pk", "pick up", "pickup", "box truck", "dump", "dump truck",
                      "flat bed", "flatbed", "garbage or refuse", "tow truck / wrecker", "tow truck",
                      "tractor truck diesel", "tractor truck gasoline", "truck", "chassis cab",
                      "tanker", "flat rack", "trailer", "concrete mixer", "stake or rack",
                      "armored truck", "beverage truck", "snow plow", "van truck", "garbage tr",
                      "sanitation"],
    "Bus":           ["bus", "school bus", "mta bus"],
    "Van":           ["van", "mini van", "carry all", "refrigerated van"],
    "Emergency":     ["ambulance", "ambu", "fire truck", "firetruck", "fdny", "fdny fire",
                      "fdny truck", "fdny ambul"],
    "Bicycle":       ["bike", "bicycle"],
    "E-bike":        ["e-bike", "ebike"],
    "E-scooter":     ["e-scooter", "escooter", "e scooter"],
    "Moped":         ["moped", "motorscooter", "minibike"],
    "Motorcycle":    ["motorcycle", "motorbike"],
    "Unknown":       ["unknown", "unk"],
}
VEHICLE_MAP = {spelling: group for group, spellings in VEHICLE_GROUPS.items() for spelling in spellings}
MICROMOBILITY = ["Bicycle", "E-bike", "E-scooter"]
TWO_WHEELERS = ["Bicycle", "E-bike", "E-scooter", "Moped", "Motorcycle"]

# Causes that mean "the officer did not record a cause"
NO_CAUSE = ["Unspecified", "Does Not Apply"]

# ---- colors: a road at night ----
BG = "#0f1115"          # asphalt
CARD = "#181b21"        # raised surface (charts sit on this)
GRID = "#2a2f38"
TEXT = "#ecebe6"
MUTED = "#9aa0aa"
AMBER = "#d28e05"       # main single-series color (sodium street light)
AMBER_LIGHT = "#f5b83d"  # headings and highlights
RED = "#dc3c3d"         # fatal / critical, used only for deaths and danger
BLUE = "#338ced"

# Road users keep the same color on every chart (validated colorblind-safe set)
USER_COLORS = {"Pedestrians": "#e76624", "Cyclists": "#00a888", "Motorists": "#338ced"}
# Weekday vs weekend
DAYTYPE_COLORS = {"Weekday": BLUE, "Weekend": AMBER}

# One-hue amber ramp for counts, one-hue red ramp for danger rates (dark to bright)
AMBER_SCALE = [[0.0, "#1d1f24"], [0.25, "#4a3510"], [0.55, "#9a6a0a"], [0.8, "#d28e05"], [1.0, "#ffd36b"]]
RED_SCALE = [[0.0, "#1d1f24"], [0.25, "#4d2124"], [0.55, "#98302f"], [0.8, "#dc3c3d"], [1.0, "#ff8a80"]]

# Map dots need a brighter low end so small cells stay visible on a dark map
MAP_SCALE = [[0.0, "#8a5d08"], [0.5, "#d28e05"], [1.0, "#ffe08a"]]
