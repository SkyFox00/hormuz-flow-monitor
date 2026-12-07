"""Create SAMPLE (made-up) data so the dashboard runs before you have fetched real data.

The shape loosely follows 2026: normal flows, a collapse after the 28 Feb closure, then a partial recovery.
The numbers are invented. The dashboard shows a warning banner whenever it is reading sample data.

    python scripts/make_sample_data.py
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hormuz import config, model, prices as price_analysis  # noqa: E402
from update_data import write_price_analysis  # noqa: E402


def main() -> None:
    rng = np.random.default_rng(7)
    dates = pd.date_range("2023-01-01", "2026-11-30", freq="D")
    n = len(dates)

    # Normal: ~2.8m tonnes of tanker cargo a day; share of normal drops after the closure, then recovers.
    share = np.ones(n)
    closure = dates >= config.CLOSURE_DATE
    days_since = np.clip((dates - pd.Timestamp(config.CLOSURE_DATE)).days, 0, None)
    share[closure] = 0.08 + 0.45 * (1 - np.exp(-days_since[closure] / 160))
    tonnes = 2_800_000 * share * rng.normal(1, 0.12, n)
    tankers = np.round(tonnes / 80_000 + rng.normal(0, 2, n)).clip(0)

    flows = pd.DataFrame({"date": dates, "n_tanker": tankers, "capacity_tanker": tonnes.round(), "n_total": tankers * 1.6})

    trading = dates[dates.dayofweek < 5]
    brent = 80 + rng.normal(0, 1.2, len(trading)).cumsum() * 0.3
    shock = trading >= config.CLOSURE_DATE
    brent[shock] += 35 * np.exp(-(trading[shock] - pd.Timestamp(config.CLOSURE_DATE)).days / 200) + 10
    wti = brent - 4 - 3 * shock + rng.normal(0, 0.5, len(trading))
    prices = pd.DataFrame({"date": trading, "brent_usd": brent.round(2), "wti_usd": wti.round(2)})

    config.DATA_DIR.mkdir(exist_ok=True)
    table, factor = model.estimate_flows(flows, prices)
    table.to_csv(config.DATA_DIR / "hormuz_flows.csv", index=False)
    summary = model.weekly_summary(table)
    summary["barrels_per_tonne_calibrated"] = round(factor, 2)
    summary["source"] = "sample"
    (config.DATA_DIR / "summary.json").write_text(json.dumps(summary, indent=2))
    price_analysis.add_market_measures(prices).to_csv(config.DATA_DIR / "prices.csv", index=False)
    print("Wrote SAMPLE data:", json.dumps(summary, indent=2))
    write_price_analysis(prices, table)


if __name__ == "__main__":
    main()
