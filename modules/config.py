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

# ---- colors: a traffic control room ----
# Every color has ONE meaning on every page.
BG = "#101820"           # page background (dark navy)
CARD = "#1B2836"         # charts and cards
GRID = "rgba(148, 163, 184, 0.14)"   # light grid lines
TEXT = "#F1F5F9"
MUTED = "#94A3B8"

CRASH = "#38BDF8"        # blue: crashes and general counts
INJURY = "#F59E0B"       # orange: injuries and injury rates
FATAL = "#EF4444"        # red: deaths and fatal crashes
FATAL_DARK = "#C81E1E"   # dark red: fatal crashes card
LOWER = "#22C55E"        # green: lower risk / comparison
WARN = "#FACC15"         # yellow: warnings and missing data
NEUTRAL = "#64748B"      # gray: neutral (for example "no injury")

# Colors for charts that compare several groups. They avoid red, orange and blue-for-crashes
# so they never get confused with the meanings above (validated for color-blind readers).
USER_COLORS = {"Pedestrians": "#00a888", "Cyclists": "#9887ef", "Motorists": "#e24d8b"}
DAYTYPE_COLORS = {"Weekday": "#338ced", "Weekend": "#00a888"}
CATEGORY_COLORS = ["#9887ef", "#00a888", "#338ced", "#d28e05", "#e24d8b"]

# Heat map ramps: dark to bright, one hue each
CRASH_SCALE = [[0.0, "#223245"], [0.3, "#1d5a7a"], [0.6, "#2a97c9"], [0.85, "#38BDF8"], [1.0, "#BAE6FD"]]
INJURY_SCALE = [[0.0, "#223245"], [0.3, "#5c4413"], [0.6, "#b7790a"], [0.85, "#F59E0B"], [1.0, "#FDE68A"]]
FATAL_SCALE = [[0.0, "#223245"], [0.3, "#5a2530"], [0.6, "#a93232"], [0.85, "#EF4444"], [1.0, "#FECACA"]]

# Map dots: brighter low end so small cells stay visible. Color follows what is ranked.
MAP_SCALES = {
    "crashes": [[0.0, "#2a8bb5"], [0.5, "#38BDF8"], [1.0, "#E0F2FE"]],
    "injured": [[0.0, "#b7790a"], [0.5, "#F59E0B"], [1.0, "#FEF3C7"]],
    "killed":  [[0.0, "#b02a2a"], [0.5, "#EF4444"], [1.0, "#FEE2E2"]],
}