"""Download the latest data and rebuild data/hormuz_flows.csv. Run daily (GitHub Actions does this for you).

    python scripts/update_data.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402

from hormuz import config, fetch, model, prices as price_analysis  # noqa: E402


def main() -> None:
    config.DATA_DIR.mkdir(exist_ok=True)

    print("Fetching PortWatch transits...")
    flows = fetch.fetch_portwatch()
    print(f"  {len(flows)} days, {flows['date'].min().date()} to {flows['date'].max().date()}")

    print("Fetching Brent and WTI prices from FRED...")
    prices = fetch.fetch_prices()
    print(f"  {len(prices)} trading days, latest {prices['date'].max().date()}")

    flows.to_csv(config.DATA_DIR / "raw_portwatch.csv", index=False)
    price_analysis.add_market_measures(prices).to_csv(config.DATA_DIR / "prices.csv", index=False)

    table, factor = model.estimate_flows(flows, prices)
    table.to_csv(config.DATA_DIR / "hormuz_flows.csv", index=False)

    summary = model.weekly_summary(table)
    summary["barrels_per_tonne_calibrated"] = round(factor, 2)
    summary["source"] = "live"
    (config.DATA_DIR / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))

    write_price_analysis(prices, table)


def write_price_analysis(prices: pd.DataFrame, table: pd.DataFrame) -> None:
    """Event study, before/after comparison and the scenario rule, saved to data/price_analysis.json."""
    events, headline = price_analysis.event_study(prices)
    bench_path = config.DATA_DIR / "benchmarks.csv"
    if bench_path.exists():
        bench = pd.read_csv(bench_path, parse_dates=["date"]).sort_values("date")
        latest = bench.iloc[-1]
        flow, flow_source = float(latest["flow_mbd"]), f"{latest['source']}, {latest['date'].date()}"
    else:  # fall back to the AIS-visible estimate, which understates flow during the crisis
        flow, flow_source = float(table["flow_mbd_7d"].dropna().iloc[-1]), "PortWatch AIS-visible (understates flow)"
    sens = price_analysis.price_sensitivity(prices, flow)
    sens["current_flow_source"] = flow_source
    out = {
        "event": headline,
        "event_study": events.to_dict(orient="records"),
        "before_after": price_analysis.before_after(prices).reset_index(names="measure").to_dict(orient="records"),
        "sensitivity": sens,
        "scenarios": {f"{pct}%": round(price_analysis.scenario_price(pct, sens), 2) for pct in (25, 50, 75, 100)},
    }
    (config.DATA_DIR / "price_analysis.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
