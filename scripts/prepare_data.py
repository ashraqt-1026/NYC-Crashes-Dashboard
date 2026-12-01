"""Clean a CSV once and print the cleaning report.

Usage:  python scripts/prepare_data.py data/nyc_collisions_2024.csv
The app does the same thing automatically the first time it opens a file.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules import loading  # noqa: E402

path = sys.argv[1] if len(sys.argv) > 1 else loading.find_source()

df, report = loading.load_from_path(path)
print(f"{len(df):,} rows cleaned from {path}")
print(json.dumps(report, indent=2))
