"""Hormuz Flow Monitor: Streamlit dashboard.

    streamlit run app.py
"""

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).parent
DATA = ROOT / "data"

BASELINE_MBD = 20.7
CLOSURE_DATE = "2026-02-28"

FLOW_COLOR = "#257de0"   # blue: oil flow
PRICE_COLOR = "#f47230"  # orange: Brent
REF_COLOR = "#8a8a8a"    # gray: reference lines
BENCH_COLOR = "#6a4ce2"  # violet: published estimates from industry sources
GRID = "rgba(128,128,128,0.15)"

st.set_page_config(page_title="Hormuz Flow Monitor", layout="wide")


def data_version() -> str:
    """Changes whenever any data file changes, so the cache below never serves stale numbers."""
    return "|".join(f"{f.name}:{f.stat().st_mtime_ns}:{f.stat().st_size}" for f in sorted(DATA.glob("*")) if f.is_file())


@st.cache_data
def load(version: str):
    table = pd.read_csv(DATA / "hormuz_flows.csv", parse_dates=["date"])
    summary = json.loads((DATA / "summary.json").read_text())
    bench_path = DATA / "benchmarks.csv"
    bench = pd.read_csv(bench_path, parse_dates=["date"]) if bench_path.exists() else pd.DataFrame()
    prices = pd.read_csv(DATA / "prices.csv", parse_dates=["date"]) if (DATA / "prices.csv").exists() else None
    pa_path = DATA / "price_analysis.json"
    analysis = json.loads(pa_path.read_text()) if pa_path.exists() else None
    return table, summary, bench, prices, analysis


def base_layout(fig: go.Figure, title: str, y_title: str, height: int = 320) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, x=0, font=dict(size=16)),
        height=height,
        margin=dict(l=10, r=10, t=50, b=10),
        hovermode="x unified",
        showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_yaxes(title=y_title, gridcolor=GRID, zeroline=False, rangemode="tozero")
    fig.update_xaxes(gridcolor=GRID, showspikes=True, spikemode="across", spikethickness=1, spikecolor=REF_COLOR)
    fig.add_vline(x=pd.Timestamp(CLOSURE_DATE).timestamp() * 1000, line=dict(color=REF_COLOR, width=1, dash="dot"))
    return fig


if not (DATA / "hormuz_flows.csv").exists():
    st.error("No data yet. Run `python scripts/update_data.py` (live) or `python scripts/make_sample_data.py` (sample).")
    st.stop()

table, s, bench, prices, pa = load(data_version())

st.title("Hormuz Flow Monitor")
st.caption(
    "Estimated oil flowing through the Strait of Hormuz, from daily tanker transits (IMF PortWatch), "
    f"compared with the pre-crisis level of {BASELINE_MBD} million barrels a day (EIA, 2024). "
    f"Data to {s['as_of']}."
)
if s.get("source") == "sample":
    st.warning("SAMPLE DATA: these numbers are made up for testing. Run `python scripts/update_data.py` for real data.")

st.info(
    "**Read this first.** The blue line counts only tankers that keep their AIS transponders on. Since the closure "
    "most tankers cross 'dark', so the AIS-visible flow is far below what industry trackers report (violet points, "
    "from satellite imagery and other sources). The gap between the two is itself the story: how much of the trade "
    "has gone dark."
)

# Date range filter, one row above the charts.
ranges = {"Since 2023": "2023-01-01", "2026 crisis": "2026-01-01", "Last 90 days": None}
choice = st.radio("Range", list(ranges), index=1, horizontal=True, label_visibility="collapsed")
start = pd.Timestamp(ranges[choice]) if ranges[choice] else table["date"].max() - pd.Timedelta(days=90)
view = table[table["date"] >= start]

# Headline numbers.
c1, c2, c3, c4 = st.columns(4)
c1.metric("AIS-visible flow, 7-day avg", f"{s['flow_mbd_7d']:.1f} mb/d", f"{s['flow_change_wow']:+.1f} vs last week")
c2.metric("AIS-visible share of normal", f"{s['pct_of_normal']:.0f}%")
c3.metric("Not visible on AIS", f"{s['shortfall_mbd']:.1f} mb/d")
if "brent_usd" in s:
    c4.metric("Brent spot", f"${s['brent_usd']:.2f}", f"{s['brent_change_wow']:+.2f} vs last week", delta_color="off")

# Chart 1: flow vs baseline.
fig = go.Figure()
fig.add_trace(go.Scatter(x=view["date"], y=view["flow_mbd"], mode="lines", name="Daily",
                         line=dict(color=FLOW_COLOR, width=1), opacity=0.25,
                         hovertemplate="Daily: %{y:.1f} mb/d<extra></extra>"))
fig.add_trace(go.Scatter(x=view["date"], y=view["flow_mbd_7d"], mode="lines", name="7-day average",
                         line=dict(color=FLOW_COLOR, width=2),
                         hovertemplate="7-day avg: %{y:.1f} mb/d<extra></extra>"))
if not bench.empty:
    b = bench[bench["date"] >= start]
    fig.add_trace(go.Scatter(x=b["date"], y=b["flow_mbd"], mode="markers", name="Published estimate",
                             marker=dict(color=BENCH_COLOR, size=10, symbol="diamond"),
                             customdata=b[["source", "note"]],
                             hovertemplate="%{customdata[0]}: %{y:.2f} mb/d<br>%{customdata[1]}<extra></extra>"))
fig.add_hline(y=BASELINE_MBD, line=dict(color=REF_COLOR, width=1, dash="dash"),
              annotation_text=f"Pre-crisis {BASELINE_MBD} mb/d", annotation_position="top right")
base_layout(fig, "Oil flow through Hormuz: AIS-visible estimate (blue) vs published estimates (violet), million barrels/day", "mb/d", 380)
st.plotly_chart(fig, width="stretch")

# Chart 2: Brent, its own axis (never a dual-axis chart). Uses the full price file, so it runs past PortWatch's lag.
pview = prices[prices["date"] >= start] if prices is not None else view
if "brent_usd" in pview.columns:
    fig2 = go.Figure(go.Scatter(x=pview["date"], y=pview["brent_usd"], mode="lines",
                                line=dict(color=PRICE_COLOR, width=2),
                                hovertemplate="Brent: $%{y:.2f}<extra></extra>"))
    base_layout(fig2, "Brent crude spot price (USD/barrel)", "USD/bbl")
    fig2.update_yaxes(rangemode="normal")
    st.plotly_chart(fig2, width="stretch")

# Chart 3: tanker count, the raw input behind the estimate.
fig3 = go.Figure(go.Scatter(x=view["date"], y=view["tankers_7d"], mode="lines",
                            line=dict(color=FLOW_COLOR, width=2),
                            hovertemplate="Tankers/day: %{y:.0f}<extra></extra>"))
base_layout(fig3, "Tanker transits per day (7-day average)", "tankers/day", 280)
st.plotly_chart(fig3, width="stretch")

st.caption("Dotted vertical line: Iran closes the strait, 28 Feb 2026.")

# ---------------------------------------------------------------------------------------------------------------
st.header("Price impact")
if pa is None or prices is None:
    st.info("The price analysis appears after the daily data update has run once (GitHub Actions > Update data).")
else:
    ev, sens = pa["event"], pa["sensitivity"]
    st.markdown(
        f"Brent closed at **${ev['base_brent_usd']:.2f}** on {ev['base_date']}, the last trading day before the "
        f"closure. It peaked at **${ev['peak_brent_usd']:.2f}** on {ev['peak_date']} "
        f"(**{ev['peak_change_pct']:+.0f}%**). Today's price premium over the pre-crisis level is "
        f"**${sens['premium_usd']:.0f}** a barrel, with about **{sens['shortfall_mbd']:.1f} million b/d** "
        f"({sens['shortfall_pct_world']:.0f}% of world supply) still missing."
    )

    left, right = st.columns(2)
    with left:
        st.subheader("Event study")
        st.caption("Brent's move from the last close before the closure.")
        et = pd.DataFrame(pa["event_study"]).rename(columns={
            "trading_days_after": "Trading days after", "date": "Date", "brent_usd": "Brent (USD)",
            "change_usd": "Change (USD)", "change_pct": "Change (%)"})
        st.dataframe(et, hide_index=True, width="stretch")
    with right:
        st.subheader("Before vs since the closure")
        st.caption("60 days before vs every day since.")
        names = {"brent_usd": "Brent (USD)", "wti_usd": "WTI (USD)", "spread_usd": "Brent minus WTI (USD)",
                 "brent_vol_20d": "Brent volatility (% a year)"}
        ba = pd.DataFrame(pa["before_after"]).replace({"measure": names}).rename(columns={
            "measure": "Measure", "before": "Before", "since_closure": "Since closure", "change": "Change"})
        st.dataframe(ba, hide_index=True, width="stretch")

    if "spread_usd" in prices.columns:
        sp = prices[prices["date"] >= start]
        sp = sp.dropna(subset=["spread_usd"])  # Brent and WTI have different holidays
        fig4 = go.Figure(go.Scatter(x=sp["date"], y=sp["spread_usd"], mode="lines",
                                    line=dict(color=PRICE_COLOR, width=2),
                                    hovertemplate="Brent minus WTI: $%{y:.2f}<extra></extra>"))
        base_layout(fig4, "Brent minus WTI (USD/barrel): a wider gap means the shock hits seaborne, non-US oil harder",
                    "USD/bbl", 280)
        fig4.update_yaxes(rangemode="normal")
        st.plotly_chart(fig4, width="stretch")

    fig5 = go.Figure(go.Scatter(x=pview["date"], y=pview["brent_vol_20d"], mode="lines",
                                line=dict(color=PRICE_COLOR, width=2),
                                hovertemplate="Volatility: %{y:.0f}%<extra></extra>"))
    base_layout(fig5, "Brent volatility (20-day, annualised %): how nervous the market is", "% a year", 260)
    st.plotly_chart(fig5, width="stretch")

    st.subheader("Scenario: what if Hormuz flows recover?")
    st.caption(
        f"Rule of thumb from today's numbers: each million b/d missing adds about ${sens['usd_per_mbd']:.2f} to Brent "
        f"(current flow {sens['current_flow_mbd']} mb/d from {sens['current_flow_source']}). "
        "A straight line from one episode, not a forecast."
    )
    pre, now = sens["pre_crisis_brent_usd"], sens["current_brent_usd_20d"]
    per_mbd = sens["premium_usd"] / sens["shortfall_mbd"]  # unrounded, so the two sliders agree to the cent
    max_price = pre + per_mbd * BASELINE_MBD  # implied Brent if Hormuz flow fell to zero

    def flow_to_price(pct: float) -> float:
        return pre + per_mbd * BASELINE_MBD * (1 - pct / 100)

    def price_to_flow(price: float) -> float:
        return 100 * (1 - (price - pre) / (per_mbd * BASELINE_MBD))

    left_col, right_col = st.columns(2)
    with left_col:
        st.markdown("**Start from flow:** what Brent price does it imply?")
        pct = st.slider("Hormuz flow, % of normal", 0.0, 100.0,
                        round(100 * sens["current_flow_mbd"] / BASELINE_MBD, 1), 0.5, format="%.1f%%")
        implied = flow_to_price(pct)
        m1, m2 = st.columns(2)
        m1.metric("Implied Brent", f"${implied:,.2f}")
        m2.metric("vs Brent now", f"{implied - now:+,.2f} USD", delta_color="off")
        st.caption(f"{BASELINE_MBD * pct / 100:.2f} million b/d flowing, {BASELINE_MBD * (1 - pct / 100):.2f} missing.")
    with right_col:
        st.markdown("**Start from price:** what Hormuz flow is the market pricing?")
        price = st.slider("Brent price, USD per barrel", round(pre, 2), round(max_price, 2), round(now, 2), 0.25,
                          format="$%.2f")
        flow_pct = price_to_flow(price)
        m3, m4 = st.columns(2)
        m3.metric("Implied Hormuz flow", f"{flow_pct:.2f}% of normal")
        m4.metric("Million b/d", f"{BASELINE_MBD * flow_pct / 100:.2f}")
        st.caption(f"Range: ${pre:,.2f} (fully open) to ${max_price:,.2f} (fully shut).")

    st.caption(
        f"Pre-crisis Brent ${pre:,.2f} · Brent now (20-day average) ${now:,.2f} · "
        f"${per_mbd:.2f} per million b/d missing."
    )


with st.expander("Method and caveats"):
    st.markdown(
        f"""
- **Input.** IMF PortWatch counts tankers crossing the strait each day and estimates the cargo each carries, in
  metric tonnes, from ship size and draft.
- **Conversion.** Tonnes are scaled so the 2024 average equals EIA's {BASELINE_MBD} mb/d. The calibrated factor is
  {s.get('barrels_per_tonne_calibrated', 'n/a')} barrels per tonne (textbook crude is about 7.33).
- **It is a floor, and since March 2026 a very low one.** Most tankers now cross with AIS off, so PortWatch sees almost
  none of them. Published estimates (Kpler, Lloyd's List, Windward) use satellite imagery and other sources and are
  kept by hand in `data/benchmarks.csv`; add a row each week.
- **Mixed cargo.** "Tanker" includes crude, refined products and gas carriers.
- **Lag.** PortWatch publishes with a delay of several days.
- **Spot vs futures.** The price is Brent spot (FRED series DCOILBRENTEU), not the front-month futures quoted in news.

Sources: [IMF PortWatch](https://portwatch.imf.org), [EIA World Oil Transit Chokepoints](https://www.eia.gov/international/content/analysis/special_topics/World_Oil_Transit_Chokepoints/),
[FRED Brent](https://fred.stlouisfed.org/series/DCOILBRENTEU).
"""
    )

with st.expander("Data table"):
    cols = ["date", "n_tanker", "capacity_tanker", "flow_mbd", "flow_mbd_7d", "pct_of_normal", "brent_usd"]
    st.dataframe(view[[c for c in cols if c in view.columns]].sort_values("date", ascending=False).round(2),
                 width="stretch", hide_index=True)
