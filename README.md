# Hormuz Flow Monitor

How much oil is getting through the Strait of Hormuz since Iran closed it on 28 February 2026, and what does it mean
for oil prices?

This project turns free daily tanker-transit data into an estimate of **million barrels per day (mb/d)** through the
strait, compares it with the pre-crisis level of **20.7 mb/d** (EIA, 2024), and sets it next to the Brent price.
A dashboard updates every day, and a weekly note summarises the numbers in the format a commodities analyst would use.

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
