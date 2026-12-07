"""Turn daily tanker tonnes into an estimate of million barrels per day (mb/d) through Hormuz.

Method, in plain words:
1. PortWatch estimates the cargo each tanker carries (metric tonnes), from its size and how low it sits in the water.
2. We find the factor that makes the 2024 average equal EIA's published 20.7 mb/d.
   That factor absorbs things we can't see: the crude/products mix, LPG carriers, ships with AIS switched off.
3. We apply the same factor to every day, smooth with a 7-day average, and compare to the baseline.

The result is an estimate, not a measurement. During the 2026 crisis many tankers sail with AIS off,
so the true flow is likely higher than this number (it is a floor).
"""

import pandas as pd

from . import config


def calibration_factor(
    flows: pd.DataFrame,
    start: str = config.CALIBRATION_START,
    end: str = config.CALIBRATION_END,
    baseline_mbd: float = config.BASELINE_MBD,
) -> float:
    """Barrels per tonne of tanker cargo that makes the calibration-period average match the EIA baseline."""
    window = flows[(flows["date"] >= start) & (flows["date"] <= end)]
    if len(window) < 300:
        raise ValueError(f"Only {len(window)} days in the calibration window; need most of the year.")
    avg_tonnes_per_day = window["capacity_tanker"].mean()
    return baseline_mbd * 1_000_000 / avg_tonnes_per_day


def estimate_flows(flows: pd.DataFrame, prices: pd.DataFrame | None = None) -> tuple[pd.DataFrame, float]:
    """Add flow estimates (mb/d), a 7-day average, % of normal, and Brent. Returns (table, factor)."""
    df = flows.sort_values("date").copy()
    df = df.set_index("date").asfreq("D")  # make missing days explicit instead of silently skipping them
    df.index.name = "date"

    factor = calibration_factor(df.reset_index())
    df["flow_mbd"] = df["capacity_tanker"] * factor / 1_000_000
    df["flow_mbd_7d"] = df["flow_mbd"].rolling(config.ROLLING_DAYS, min_periods=5).mean()
    df["tankers_7d"] = df["n_tanker"].rolling(config.ROLLING_DAYS, min_periods=5).mean()
    df["pct_of_normal"] = 100 * df["flow_mbd_7d"] / config.BASELINE_MBD
    # Cross-check: the same tonnes at the textbook crude conversion, no calibration.
    df["flow_mbd_physical"] = df["capacity_tanker"] * config.BARRELS_PER_TONNE_CRUDE / 1_000_000

    if prices is not None:
        p = prices.set_index("date")["brent_usd"]
        # Prices only exist on trading days; carry the last price over weekends and holidays.
        df["brent_usd"] = p.reindex(df.index.union(p.index)).ffill().reindex(df.index)

    return df.reset_index(), factor


def weekly_summary(table: pd.DataFrame) -> dict:
    """Headline numbers for the dashboard and the weekly note: latest week vs the week before."""
    t = table.dropna(subset=["flow_mbd_7d"]).set_index("date")
    latest_date = t.index.max()
    latest = t.loc[latest_date]
    prior_date = latest_date - pd.Timedelta(days=7)
    prior = t.loc[:prior_date].iloc[-1] if (t.index <= prior_date).any() else latest
    out = {
        "as_of": latest_date.date().isoformat(),
        "flow_mbd_7d": round(float(latest["flow_mbd_7d"]), 2),
        "flow_change_wow": round(float(latest["flow_mbd_7d"] - prior["flow_mbd_7d"]), 2),
        "pct_of_normal": round(float(latest["pct_of_normal"]), 1),
        "tankers_per_day_7d": round(float(latest["tankers_7d"]), 1),
        "shortfall_mbd": round(config.BASELINE_MBD - float(latest["flow_mbd_7d"]), 2),
    }
    if "brent_usd" in t.columns and pd.notna(latest.get("brent_usd")):
        out["brent_usd"] = round(float(latest["brent_usd"]), 2)
        out["brent_change_wow"] = round(float(latest["brent_usd"] - prior["brent_usd"]), 2)
    return out
