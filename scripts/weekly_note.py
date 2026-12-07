"""Draft this week's analyst note from the latest numbers. You add the view and the risks.

    python scripts/weekly_note.py   ->  notes/YYYY-MM-DD.md
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TEMPLATE = """# Hormuz Flow Monitor: week to {as_of}

**Headline:** AIS-visible oil through the Strait of Hormuz averaged an estimated **{flow_mbd_7d} million b/d** over the past
7 days, **{pct_of_normal}% of the pre-crisis 20.7 million b/d**, {direction} {abs_change} million b/d on the week.
About **{shortfall_mbd} million b/d** of normal supply is still missing.

| Measure | This week | Change vs last week |
| --- | --- | --- |
| Estimated flow (7-day avg) | {flow_mbd_7d} mb/d | {flow_change_wow:+} mb/d |
| Share of normal | {pct_of_normal}% | |
| Tanker transits per day | {tankers_per_day_7d} | |
| Brent spot | ${brent_usd} | {brent_change_wow:+} USD |

## What it means for oil
_Your view in 2-3 sentences: is the shortfall being covered (bypass pipelines, stock draws, other producers)?
Does Brent's move fit the change in flow, or is something else driving it?_

## Cross-check
_Compare with a published estimate this week (Kpler, Lloyd's List, Windward) and explain any gap._

## Caveats
- Estimate, not a measurement: PortWatch cargo tonnes scaled to EIA's 2024 baseline.
- A floor: tankers sailing with AIS off are not counted. Since March 2026 that is most of them, so compare with\n  published estimates (data/benchmarks.csv) before drawing conclusions.
- PortWatch data lags by several days; Brent is the spot price, not front-month futures.
"""


def main() -> None:
    s = json.loads((ROOT / "data" / "summary.json").read_text())
    if s.get("source") == "sample":
        print("Warning: summary.json holds SAMPLE data. Run scripts/update_data.py first.")
    s.setdefault("brent_usd", "n/a")
    s.setdefault("brent_change_wow", 0.0)
    change = s["flow_change_wow"]
    note = TEMPLATE.format(direction="up" if change >= 0 else "down", abs_change=abs(change), **s)
    out = ROOT / "notes" / f"{s['as_of']}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(note)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
