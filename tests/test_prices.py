import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hormuz import prices as pa  # noqa: E402


def make_prices():
    dates = pd.bdate_range("2025-12-01", "2026-06-30")
    brent = [70.0 if d < pd.Timestamp("2026-02-28") else 100.0 for d in dates]
    return pd.DataFrame({"date": dates, "brent_usd": brent, "wti_usd": [b - 4 for b in brent]})


def test_event_study_measures_from_last_close_before_event():
    table, head = pa.event_study(make_prices(), "2026-02-28", [1, 5])
    assert head["base_date"] == "2026-02-27"
    assert head["base_brent_usd"] == 70.0
    assert table["change_pct"].tolist() == [pytest.approx(42.9, abs=0.1)] * 2


def test_before_after_spread_and_prices():
    out = pa.before_after(make_prices(), "2026-02-28")
    assert out.loc["brent_usd", "change"] == 30.0
    assert out.loc["spread_usd", "since_closure"] == 4.0


def test_sensitivity_and_scenarios():
    sens = pa.price_sensitivity(make_prices(), current_flow_mbd=10.7, event_date="2026-02-28", baseline_mbd=20.7)
    assert sens["premium_usd"] == 30.0
    assert sens["shortfall_mbd"] == 10.0
    assert sens["usd_per_mbd"] == 3.0
    assert pa.scenario_price(100, sens, baseline_mbd=20.7) == pytest.approx(70.0)
    assert pa.scenario_price(0, sens, baseline_mbd=20.7) == pytest.approx(70.0 + 3.0 * 20.7)


def test_no_shortfall_raises():
    with pytest.raises(ValueError):
        pa.price_sensitivity(make_prices(), current_flow_mbd=25.0)
