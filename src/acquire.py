"""Read the official ZIP, an unmodified local CSV/ZIP, or the explicit teaching sample."""
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
URL = "https://archive.ics.uci.edu/static/public/851/steel+industry+energy+consumption.zip"
NAME = "Steel_industry_data.csv"
SAMPLE = ROOT / "data/sample/first_ten.csv"
RAW = ROOT / "data/raw"


def extract_csv(content):
    with ZipFile(BytesIO(content)) as archive:
        files = [f for f in archive.infolist() if Path(f.filename).name.lower() == NAME.lower()]
        if len(files) != 1 or files[0].file_size > 20_000_000:
            raise ValueError(f"Expected one {NAME} under 20 MB")
        return archive.read(files[0])


def load(path=None, *, sample=False):
    if sample and path is not None:
        raise ValueError("Select only one source")
    source = "Published excerpt" if sample else "Local file"
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if sample:
        path = SAMPLE
    if path is None:
        for name in (NAME, "steel+industry+energy+consumption.zip", "uci851.zip"):
            if (RAW / name).is_file():
                path = RAW / name
                break
    if path is None:
        with urlopen(URL, timeout=40) as response:
            content = response.read(10_000_001)
        if len(content) > 10_000_000:
            raise ValueError("Unexpected download size")
        csv = extract_csv(content)
        RAW.mkdir(exist_ok=True, parents=True)
        path = RAW / "uci851.zip"
        path.write_bytes(content)
        source = URL
        (RAW / "download.json").write_text(json.dumps({
            "url": URL, "retrieved_utc": now, "archive_sha256": sha256(content).hexdigest()
        }, indent=2), encoding="utf-8")
    else:
        path = Path(path)
        raw = path.read_bytes()
        csv = extract_csv(raw) if path.suffix.lower() == ".zip" else raw
    df = pd.read_csv(BytesIO(csv), encoding="utf-8-sig", skip_blank_lines=False)
    df.columns = df.columns.str.strip()
    return df, {"source": source, "filename": path.name, "audit_utc": now,
                "csv_sha256": sha256(csv).hexdigest()}
