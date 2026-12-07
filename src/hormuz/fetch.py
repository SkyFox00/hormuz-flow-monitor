"""Download raw data: daily Hormuz tanker transits (IMF PortWatch) and Brent prices (FRED)."""

from io import StringIO

import pandas as pd
import requests

from . import config

PAGE_SIZE = 1000  # PortWatch returns at most 1,000 rows per request, so we page through.


def fetch_portwatch(chokepoint: str = config.CHOKEPOINT_NAME, start: str = config.PORTWATCH_START) -> pd.DataFrame:
    """Return one row per day for a chokepoint: date, n_tanker, capacity_tanker (tonnes), n_total."""
    # Match on a keyword ("Hormuz") rather than the exact label, which is safer if PortWatch renames it.
    keyword = chokepoint.replace("Strait of ", "")
    where = f"portname LIKE '%{keyword}%'"
    rows, offset = [], 0
    while True:
        params = {
            "where": where,
            "outFields": "date,portname,n_tanker,capacity_tanker,n_total",
            "orderByFields": "date ASC",
            "resultOffset": offset,
            "resultRecordCount": PAGE_SIZE,
            "f": "json",
        }
        resp = requests.get(config.PORTWATCH_URL, params=params, timeout=60)
        resp.raise_for_status()
        payload = resp.json()
        if "error" in payload:
            raise RuntimeError(f"PortWatch API error: {payload['error']}")
        page = [f["attributes"] for f in payload.get("features", [])]
        rows.extend(page)
        if len(page) < PAGE_SIZE:
            break
        offset += PAGE_SIZE

    if not rows:
        raise RuntimeError(f"No PortWatch rows for '{chokepoint}'. Check the name on portwatch.imf.org.")

    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"], unit="ms").dt.normalize()
    df = df[df["date"] >= start]
    df = df.drop(columns=["portname"]).drop_duplicates("date").sort_values("date")
    return df.reset_index(drop=True)


def parse_fred_csv(text: str) -> pd.DataFrame:
    """FRED CSVs use 'observation_date' (older files: 'DATE') and '.' for missing values."""
    df = pd.read_csv(StringIO(text))
    date_col = "observation_date" if "observation_date" in df.columns else "DATE"
    value_col = [c for c in df.columns if c != date_col][0]
    df = df.rename(columns={date_col: "date", value_col: "brent_usd"})
    df["date"] = pd.to_datetime(df["date"])
    df["brent_usd"] = pd.to_numeric(df["brent_usd"], errors="coerce")
    return df.dropna().reset_index(drop=True)


def fetch_brent(start: str = config.PORTWATCH_START) -> pd.DataFrame:
    resp = requests.get(config.FRED_BRENT_CSV, timeout=60)
    resp.raise_for_status()
    df = parse_fred_csv(resp.text)
    return df[df["date"] >= start].reset_index(drop=True)
