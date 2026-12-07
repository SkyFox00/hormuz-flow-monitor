import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hormuz import config, fetch, model  # noqa: E402


def flat_flows(tonnes=3_000_000.0, start="2024-01-01", end="2024-12-31"):
    dates = pd.date_range(start, end, freq="D")
    return pd.DataFrame({"date": dates, "n_tanker": 40, "capacity_tanker": tonnes, "n_total": 60})


def test_calibration_matches_baseline():
    table, factor = model.estimate_flows(flat_flows())
    assert factor == pytest.approx(config.BASELINE_MBD * 1e6 / 3_000_000)
    cal = table[(table["date"] >= config.CALIBRATION_START) & (table["date"] <= config.CALIBRATION_END)]
    assert cal["flow_mbd"].mean() == pytest.approx(config.BASELINE_MBD)


def test_half_the_tonnes_is_half_the_flow():
    flows = pd.concat([flat_flows(), flat_flows(1_500_000.0, "2025-01-01", "2025-01-31")])
    table, _ = model.estimate_flows(flows)
    jan25 = table[table["date"] >= "2025-01-10"]
    assert jan25["pct_of_normal"].iloc[-1] == pytest.approx(50.0)


def test_short_calibration_window_fails():
    with pytest.raises(ValueError):
        model.estimate_flows(flat_flows(end="2024-03-01"))


def test_missing_days_become_gaps_not_shifts():
    flows = flat_flows().drop(index=[100, 101])
    table, _ = model.estimate_flows(flows)
    assert len(table) == 366  # 2024 is a leap year; the dropped days are kept as empty rows
    assert table["capacity_tanker"].isna().sum() == 2


def test_prices_carried_over_weekends():
    prices = pd.DataFrame({"date": pd.to_datetime(["2024-12-27"]), "brent_usd": [74.0]})  # a Friday
    table, _ = model.estimate_flows(flat_flows(), prices)
    assert table.set_index("date").loc["2024-12-29", "brent_usd"] == 74.0  # Sunday


def test_weekly_summary_fields():
    prices = pd.DataFrame({"date": pd.date_range("2024-01-01", "2024-12-31"), "brent_usd": 80.0})
    table, _ = model.estimate_flows(flat_flows(), prices)
    s = model.weekly_summary(table)
    assert s["as_of"] == "2024-12-31"
    assert s["pct_of_normal"] == pytest.approx(100.0)
    assert s["brent_change_wow"] == 0.0


@pytest.mark.parametrize("header", ["observation_date,DCOILBRENTEU", "DATE,DCOILBRENTEU"])
def test_parse_fred_csv(header):
    df = fetch.parse_fred_csv(f"{header}\n2026-11-27,97.10\n2026-11-28,.\n2026-12-01,98.28\n")
    assert list(df.columns) == ["date", "brent_usd"]
    assert len(df) == 2
    assert df["brent_usd"].iloc[-1] == 98.28
