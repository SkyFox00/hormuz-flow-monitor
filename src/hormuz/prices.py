"""Price analysis: how did oil prices react to the Hormuz closure, and what if flows recover?

Three pieces, each simple on purpose:
1. Event study: Brent's move from the last close before the closure to N trading days after.
2. Market stress: the Brent-WTI spread and Brent's volatility, before vs after.
3. Scenario: a back-of-envelope link between missing supply and Brent's price premium,
   used to ask "what would Brent be if flows recovered to X% of normal?"

The scenario is a straight-line rule of thumb from one episode, not a forecast. Real prices also depend on
stock draws, spare capacity elsewhere, demand, and fear of what happens next.
"""

import numpy as np
import pandas as pd

from . import config


def add_market_measures(prices: pd.DataFrame) -> pd.DataFrame:
    """Add the Brent-WTI spread and Brent's 20-day annualised volatility."""
    df = prices.sort_values("date").copy()
    if "wti_usd" in df.columns:
        df["spread_usd"] = df["brent_usd"] - df["wti_usd"]
    log_ret = np.log(df["brent_usd"]).diff()
    df["brent_vol_20d"] = log_ret.rolling(20, min_periods=15).std() * np.sqrt(252) * 100  # percent a year
    return df


def event_study(prices: pd.DataFrame, event_date: str = config.CLOSURE_DATE,
                horizons: list[int] = config.EVENT_HORIZONS) -> tuple[pd.DataFrame, dict]:
    """Brent's change from the last close before the event to N trading days after it."""
    p = prices.dropna(subset=["brent_usd"]).sort_values("date").reset_index(drop=True)
    before = p[p["date"] < event_date]
    after = p[p["date"] >= event_date].reset_index(drop=True)
    base = before.iloc[-1]
    rows = []
    for h in horizons:
        if h > len(after):
            continue
        r = after.iloc[h - 1]
        rows.append({
            "trading_days_after": h,
            "date": r["date"].date().isoformat(),
            "brent_usd": round(float(r["brent_usd"]), 2),
            "change_usd": round(float(r["brent_usd"] - base["brent_usd"]), 2),
            "change_pct": round(float(100 * (r["brent_usd"] / base["brent_usd"] - 1)), 1),
        })
    peak = after.loc[after["brent_usd"].idxmax()]
    return pd.DataFrame(rows), {
        "base_date": base["date"].date().isoformat(),
        "base_brent_usd": round(float(base["brent_usd"]), 2),
        "peak_date": peak["date"].date().isoformat(),
        "peak_brent_usd": round(float(peak["brent_usd"]), 2),
        "peak_change_pct": round(float(100 * (peak["brent_usd"] / base["brent_usd"] - 1)), 1),
    }


def before_after(prices: pd.DataFrame, event_date: str = config.CLOSURE_DATE,
                 pre_days: int = config.PRE_EVENT_DAYS) -> pd.DataFrame:
    """Average price, spread and volatility in the 60 days before the closure vs everything since."""
    df = add_market_measures(prices)
    event = pd.Timestamp(event_date)
    pre = df[(df["date"] >= event - pd.Timedelta(days=pre_days)) & (df["date"] < event)]
    post = df[df["date"] >= event]
    cols = [c for c in ["brent_usd", "wti_usd", "spread_usd", "brent_vol_20d"] if c in df.columns]
    out = pd.DataFrame({"before": pre[cols].mean(), "since_closure": post[cols].mean()}).round(2)
    out["change"] = (out["since_closure"] - out["before"]).round(2)
    return out


def price_sensitivity(prices: pd.DataFrame, current_flow_mbd: float,
                      event_date: str = config.CLOSURE_DATE, pre_days: int = config.PRE_EVENT_DAYS,
                      baseline_mbd: float = config.BASELINE_MBD,
                      world_mbd: float = config.WORLD_DEMAND_MBD) -> dict:
    """Dollars of Brent premium per million b/d of missing Hormuz supply, from today's numbers.

    premium   = Brent now (20-trading-day average) - Brent before the closure (60-day average)
    shortfall = normal Hormuz flow - current flow estimate
    """
    p = prices.dropna(subset=["brent_usd"]).sort_values("date")
    event = pd.Timestamp(event_date)
    pre_price = p[(p["date"] >= event - pd.Timedelta(days=pre_days)) & (p["date"] < event)]["brent_usd"].mean()
    now_price = p["brent_usd"].tail(20).mean()
    shortfall = baseline_mbd - current_flow_mbd
    if shortfall <= 0:
        raise ValueError("Current flow is at or above normal; there is no shortfall to price.")
    premium = now_price - pre_price
    return {
        "pre_crisis_brent_usd": round(float(pre_price), 2),
        "current_brent_usd_20d": round(float(now_price), 2),
        "premium_usd": round(float(premium), 2),
        "current_flow_mbd": round(float(current_flow_mbd), 2),
        "shortfall_mbd": round(float(shortfall), 2),
        "shortfall_pct_world": round(float(100 * shortfall / world_mbd), 1),
        "usd_per_mbd": round(float(premium / shortfall), 2),
        "pct_price_per_pct_supply": round(float((premium / pre_price) / (shortfall / world_mbd)), 2),
    }


def scenario_price(recovery_pct: float, sens: dict, baseline_mbd: float = config.BASELINE_MBD) -> float:
    """Implied Brent if Hormuz flow recovers to recovery_pct of normal, using the straight-line rule."""
    shortfall = baseline_mbd * (1 - recovery_pct / 100)
    return sens["pre_crisis_brent_usd"] + sens["usd_per_mbd"] * max(shortfall, 0)
