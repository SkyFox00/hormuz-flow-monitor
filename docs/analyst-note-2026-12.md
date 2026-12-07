# Hormuz Gone Dark: Oil Flows and Prices After the Closure

*Christopher, 7 December 2026. Data: [Hormuz Flow Monitor](../README.md).*

## Key takeaways

Nine months after Iran closed the Strait of Hormuz on 28 February 2026, about half of normal oil flow is still getting
through, mostly unseen, and Brent carries a premium of about $26 a barrel over its pre-crisis level.

- **The trade has gone dark.** Public ship-tracking data (AIS) shows almost no tankers: about 0.1 million barrels a day
  (mb/d) in November, against 20.7 mb/d before the crisis. Industry trackers using satellite imagery put the real flow
  near 9.25 mb/d, about 54% of normal.
- **Prices reacted hard, then partly adjusted.** Brent rose 70% in the first 20 trading days and peaked at $138 on
  7 April (+94%). It has since averaged about $95 over the last 20 trading days, against $68 before the crisis.
- **Price now tracks risk to the remaining routes more than Hormuz itself.** Visible Hormuz flow was near zero from
  August to November, yet Brent swung from $91 (August average) to $124 (October) and back to $96 (November). The
  swings came while strait traffic barely changed, which points to other drivers such as attacks on ships and bypass
  ports (at least 31 vessels struck since 1 October).

## Flows: what we can see vs what is moving

![Visible Hormuz flow vs Brent](flow-vs-brent.png)

Visible tanker traffic collapsed from about 43 tankers a day in February to under 1 a day by November. Before the
closure, the AIS-based estimate tracked EIA's published baseline closely (calibrated to 20.7 mb/d in 2024).

The gap between the AIS estimate and published trackers is the main finding on flows. Lloyd's List counted 75 tanker
and gas-carrier transits by non-Iran-linked ships in the week of 16 to 22 November, up from 69 the week before, and
Kpler estimated 9.25 mb/d in the week to 24 November. Almost none of these appear in public AIS data, because ships
switch off their transponders to avoid being targeted.

The practical lesson for analysts: free AIS data was a good proxy for Hormuz flows before the crisis and is nearly
useless during it. Satellite imagery and paid tracking services (Kpler, Vortexa, Windward) carry the signal now.

## Price impact

Brent's reaction built over weeks rather than in one jump: +8% on the first trading day, +34% after a week, +70% after
a month. Markets first priced a short disruption, then repriced as the closure held.

| Trading days after closure | Date | Brent spot (USD) | Change vs 27 Feb close of $71.32 |
| --- | --- | --- | --- |
| 1 | 2 Mar 2026 | 77.24 | +8.3% |
| 5 | 6 Mar 2026 | 95.74 | +34.2% |
| 20 | 27 Mar 2026 | 121.47 | +70.3% |
| 60 | 28 May 2026 | 95.47 | +33.9% |
| 120 | 20 Aug 2026 | 94.00 | +31.8% |

| Measure | 60 days before | Since closure | Change |
| --- | --- | --- | --- |
| Brent (USD/bbl) | 68.37 | 102.20 | +33.83 |
| WTI, US crude (USD/bbl) | 61.99 | 92.33 | +30.34 |
| Brent minus WTI (USD/bbl) | 6.36 | 10.35 | +3.99 |
| Brent volatility (% a year) | 33.8 | 72.4 | +38.6 |

The wider Brent–WTI gap shows the shock hit seaborne, internationally traded oil harder than US inland crude.
Volatility more than doubled, which raises hedging costs for airlines, refiners and importers.

## Scenarios: if Hormuz reopens

On today's numbers, each million b/d of missing Hormuz supply is worth about $2.29 a barrel on Brent: a $26.27 premium
(20-day average of $94.64 vs $68.37 before the crisis) divided by an 11.45 mb/d shortfall (20.7 normal minus 9.25
estimated).

| Hormuz flow, % of normal | Implied Brent (USD/bbl) | vs Brent now ($94.64) |
| --- | --- | --- |
| 25% | 103.92 | +9.28 |
| 50% | 92.07 | −2.57 |
| 75% | 80.22 | −14.42 |
| 100% | 68.37 | −26.27 |

Losing about 11% of world supply has lifted Brent about 38%, a ratio of roughly 3.5 to 1. This is a straight line drawn
from one episode, so treat it as a sense-check, not a forecast. A real reopening would likely leave some risk premium
in place for months, because insurers, shipowners and buyers would wait to see it hold.

## View and risks

Brent's $26 premium looks modest for an 11% loss of world supply. That suggests the market is leaning on bypass
pipelines (about 4.7 mb/d of Saudi and UAE capacity), strategic stock releases and dark flows to cover much of the gap.
Risks to that cushion look skewed upward: the cushion depends on a few ports on the Gulf of Oman that are now being
attacked.

| Risk | Direction for Brent | What to watch |
| --- | --- | --- |
| Strikes disable Fujairah or the Saudi East–West pipeline | Up sharply | UKMTO incident reports, port status notices |
| Negotiated reopening of the strait | Down toward $70–80 | Diplomatic headlines, insurer war-risk premiums |
| Strategic stocks run low | Up | IEA and US SPR release announcements, EIA weekly stocks |
| Demand slows as high prices bite | Down | Asian refinery runs, China and India import data |

**Who wins and loses:** Asian importers that depend on Gulf crude (Japan, South Korea, India, and fuel importers such
as Indonesia) face the highest costs. Tanker owners able to operate in the region earn higher rates. US producers gain
from WTI near $90, while US refiners benefit from the wider Brent–WTI gap.

## Method and limits

- **Flows:** IMF PortWatch daily tanker transits and estimated cargo tonnes at Hormuz, scaled so the 2024 average equals
  EIA's 20.7 mb/d (8.28 barrels per tonne, near the textbook 7.33 for crude). PortWatch runs about a week behind;
  data here ends 29 November 2026.
- **Prices:** Brent and WTI daily spot prices from FRED (EIA data), to 1 December 2026. Spot Brent can sit several
  dollars above the front-month futures price quoted in the news.
- **Limits:** AIS misses ships with transponders off, so the AIS estimate is a floor. "Tanker" mixes crude, refined
  products and gas carriers. The scenario rule is linear and based on a single published flow estimate.

## Sources

- [IMF PortWatch, Daily Chokepoints Data](https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Chokepoints_Data/FeatureServer/info/metadata)
- [EIA, World Oil Transit Chokepoints](https://www.eia.gov/international/content/analysis/special_topics/World_Oil_Transit_Chokepoints/)
- [FRED, Brent spot DCOILBRENTEU](https://fred.stlouisfed.org/series/DCOILBRENTEU) and [WTI spot DCOILWTICO](https://fred.stlouisfed.org/series/DCOILWTICO)
- [Lloyd's List Intelligence, Strait of Hormuz brief, 3 Dec 2026](https://www.lloydslistintelligence.com/resources/blog/strait-of-hormuz-brief-03-december-2026)
- [Global Energy Flow, Hormuz status (Kpler flow estimate)](https://global-energy-flow.com/hormuz/)
- [NewsLantern / Straits Daily Brief, 7 Dec 2026](https://newslantern.com/news/26921/2026-12-07/strait-of-hormuz-remains-shut-as-u-s-forces-disable-iran-linked-tanker)
