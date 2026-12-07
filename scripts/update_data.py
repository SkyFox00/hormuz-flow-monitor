"""Download the latest data and rebuild data/hormuz_flows.csv. Run daily (GitHub Actions does this for you).

    python scripts/update_data.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hormuz import config, fetch, model  # noqa: E402


def main() -> None:
    config.DATA_DIR.mkdir(exist_ok=True)

    print("Fetching PortWatch transits...")
    flows = fetch.fetch_portwatch()
    print(f"  {len(flows)} days, {flows['date'].min().date()} to {flows['date'].max().date()}")

    print("Fetching Brent prices from FRED...")
    prices = fetch.fetch_brent()
    print(f"  {len(prices)} trading days, latest {prices['date'].max().date()}")

    flows.to_csv(config.DATA_DIR / "raw_portwatch.csv", index=False)
    prices.to_csv(config.DATA_DIR / "raw_brent.csv", index=False)

    table, factor = model.estimate_flows(flows, prices)
    table.to_csv(config.DATA_DIR / "hormuz_flows.csv", index=False)

    summary = model.weekly_summary(table)
    summary["barrels_per_tonne_calibrated"] = round(factor, 2)
    summary["source"] = "live"
    (config.DATA_DIR / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
