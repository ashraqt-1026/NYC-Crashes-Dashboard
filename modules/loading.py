"""Find the data file, clean it once, and keep the cleaned copy on disk."""
import hashlib
import json
from pathlib import Path

import pandas as pd

from . import config
from .cleaning import clean_data


def find_source():
    """Full file if present in data/, otherwise the bundled sample."""
    for name in config.FULL_FILE_NAMES:
        for folder in [config.DATA_DIR, config.DATA_DIR / "raw"]:
            if (folder / name).exists():
                
                return folder / name
    
    return config.SAMPLE_FILE


def file_key(path):
    """A short id that changes when the file changes."""
    info = Path(path).stat()
    return hashlib.md5(f"{path}-{info.st_size}-{info.st_mtime}".encode()).hexdigest()[:10]


def bytes_key(data):
    return hashlib.md5(data).hexdigest()[:10]


def read_clean(raw_reader, key, label):
    """Return (df, report). Cleans on the first run, then reads the saved copy."""
    config.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    data_file = config.CACHE_DIR / f"clean_{key}.csv.gz"
    report_file = config.CACHE_DIR / f"report_{key}.json"

    if data_file.exists() and report_file.exists():
        df = pd.read_csv(data_file, parse_dates=["crash_datetime", "date"])
        report = json.loads(report_file.read_text())
    else:
        df, report = clean_data(raw_reader())
        df.to_csv(data_file, index=False)
        report_file.write_text(json.dumps(report, indent=2))

    report["source_label"] = label
    return df, report


def load_from_path(path):
    path = Path(path)
    print(path)
    return read_clean(lambda: pd.read_csv(path), file_key(path), path.name)


def load_from_upload(data, name):
    import io
    return read_clean(lambda: pd.read_csv(io.BytesIO(data)), bytes_key(data), name)
