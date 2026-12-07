# Hormuz Flow Monitor

**How much oil is still getting through the Strait of Hormuz since Iran closed it on 28 February 2026, and what has
that done to oil prices?** A daily-updating dashboard and analysis built on free public data.

**Live dashboard:** _link coming soon_ · **Analyst note:** [Hormuz Gone Dark (Dec 2026)](docs/analyst-note-2026-12.md)

## Findings (as of 7 Dec 2026)

- **The oil trade has gone dark.** Public ship tracking shows about 0.1 million barrels a day crossing Hormuz, against
  20.7 before the crisis. Industry trackers using satellite imagery estimate about 9.25, roughly half of normal:
  most tankers now sail with their transponders off.
- **Brent jumped 94% at the peak** ($71 to $138 by 7 April) and still carries a premium of about $26 a barrel.
- **Rule of thumb:** each million barrels a day missing from Hormuz is worth about $2.30 on Brent today; a full
  reopening points back toward $68.
- **Since August, Brent has swung between $91 and $124 while visible traffic stayed near zero,** pointing to the risk
  to the remaining export routes as the main price driver.

![Visible Hormuz flow vs Brent](docs/flow-vs-brent.png)

## What this project shows

| Skill | Where |
| --- | --- |
| Pulling and cleaning public data through APIs | `src/hormuz/fetch.py` (IMF PortWatch, FRED) |
| Turning ship data into an oil-flow estimate, calibrated to EIA | `src/hormuz/model.py` |
| Event study, spreads, volatility and a scenario model | `src/hormuz/prices.py` |
| A live dashboard | `app.py` (Streamlit) |
| Automated daily updates and tests | `.github/workflows/update-data.yml`, `tests/` |
| Writing up a market view | [Analyst note](docs/analyst-note-2026-12.md) |

![Dashboard](docs/dashboard.png)

## How it works

1. **Data** (`src/hormuz/fetch.py`)
   - [IMF PortWatch](https://portwatch.imf.org) daily chokepoint data: tanker transits (`n_tanker`) and estimated cargo
     in metric tonnes (`capacity_tanker`), built from satellite and shore AIS ship signals.
   - [FRED DCOILBRENTEU](https://fred.stlouisfed.org/series/DCOILBRENTEU) and [DCOILWTICO](https://fred.stlouisfed.org/series/DCOILWTICO): Brent and WTI spot prices, USD/barrel (EIA data).
2. **Estimate** (`src/hormuz/model.py`)
   - Scale tonnes to barrels so the 2024 average equals EIA's 20.7 mb/d, apply that factor to every day, and take a
     7-day average. The calibrated factor lands near the textbook 7.33 barrels per tonne of crude, which is a useful
     sanity check.
3. **Dashboard** (`app.py`): flow vs baseline, Brent, and tanker counts on separate charts with a shared timeline.
4. **Automation** (`.github/workflows/update-data.yml`): GitHub Actions runs the tests, fetches new data at 08:00
   Jakarta time every day and commits it. Streamlit Community Cloud redeploys on each commit.
5. **Weekly note** (`scripts/weekly_note.py`): drafts the numbers; you write the view.

## Run it on your computer

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m pytest -q                # 12 tests should pass
python scripts/update_data.py      # downloads real data into data/
streamlit run app.py               # opens the dashboard in your browser
python scripts/weekly_note.py      # writes notes/<date>.md
```

No internet yet, or just want to see it? `python scripts/make_sample_data.py` writes made-up data, and the dashboard
shows a yellow SAMPLE DATA banner while it is using it.

## Put it online (free)

1. Push this folder to a GitHub repository.
2. Repository Settings > Actions > General > Workflow permissions: choose **Read and write**, so the daily job can
   commit data.
3. Actions tab > **Update data** > **Run workflow** once to fill `data/` with real numbers.
4. Go to [share.streamlit.io](https://share.streamlit.io), sign in with GitHub, pick the repository and `app.py`.

## Limits of the estimate

- **It is a floor.** Many tankers cross with their AIS transponders off during the crisis, so they are not counted.
- **Mixed cargo.** PortWatch's "tanker" covers crude, refined products and gas carriers together.
- **Modelled cargo.** PortWatch estimates each ship's load from its size and draft; it is not a manifest.
- **Lag.** PortWatch publishes several days behind.
- **Spot vs futures.** Brent spot (physical cargoes) can differ from the front-month futures price quoted in the news.

Cross-check the latest number against public briefs from Kpler, Lloyd's List Intelligence or Windward, and explain
any gap in the weekly note.

## Price impact (`src/hormuz/prices.py`)

- **Event study:** Brent's move from the last close before 28 Feb 2026 to 1, 5, 20, 60 and 120 trading days after.
- **Market stress:** the Brent minus WTI spread (US crude vs seaborne crude) and Brent's 20-day volatility,
  60 days before the closure vs every day since.
- **Scenario slider:** a rule of thumb from today's numbers, dollars of Brent premium per million b/d missing,
  used to ask "what would Brent be if flows recovered to X% of normal?". It is a straight line from one episode,
  not a forecast: stock releases, spare capacity elsewhere and fear of what comes next all move prices too.
- Results are saved to `data/price_analysis.json` on every run.

## Sources

- IMF PortWatch, Daily Chokepoints Data. Sources: UN Global Platform; IMF PortWatch (portwatch.imf.org).
- U.S. EIA, [World Oil Transit Chokepoints](https://www.eia.gov/international/content/analysis/special_topics/World_Oil_Transit_Chokepoints/).
- Federal Reserve Bank of St. Louis, FRED, Crude Oil Prices: Brent - Europe (DCOILBRENTEU).
