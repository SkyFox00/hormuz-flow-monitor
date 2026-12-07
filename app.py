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


@st.cache_data(ttl=3600)
def load():
    table = pd.read_csv(DATA / "hormuz_flows.csv", parse_dates=["date"])
    summary = json.loads((DATA / "summary.json").read_text())
    bench_path = DATA / "benchmarks.csv"
    bench = pd.read_csv(bench_path, parse_dates=["date"]) if bench_path.exists() else pd.DataFrame()
    return table, summary, bench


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

table, s, bench = load()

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
st.plotly_chart(fig, use_container_width=True)

# Chart 2: Brent, its own axis (never a dual-axis chart).
if "brent_usd" in view.columns:
    fig2 = go.Figure(go.Scatter(x=view["date"], y=view["brent_usd"], mode="lines",
                                line=dict(color=PRICE_COLOR, width=2),
                                hovertemplate="Brent: $%{y:.2f}<extra></extra>"))
    base_layout(fig2, "Brent crude spot price (USD/barrel)", "USD/bbl")
    fig2.update_yaxes(rangemode="normal")
    st.plotly_chart(fig2, use_container_width=True)

# Chart 3: tanker count, the raw input behind the estimate.
fig3 = go.Figure(go.Scatter(x=view["date"], y=view["tankers_7d"], mode="lines",
                            line=dict(color=FLOW_COLOR, width=2),
                            hovertemplate="Tankers/day: %{y:.0f}<extra></extra>"))
base_layout(fig3, "Tanker transits per day (7-day average)", "tankers/day", 280)
st.plotly_chart(fig3, use_container_width=True)

st.caption("Dotted vertical line: Iran closes the strait, 28 Feb 2026.")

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
                 use_container_width=True, hide_index=True)
