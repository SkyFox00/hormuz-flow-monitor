"""Settings in one place, so the numbers behind the estimate are easy to find and change."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"

# IMF PortWatch daily chokepoint transits (free ArcGIS REST API, no key needed).
# Fields we use: date, portname, n_tanker (tanker transits), capacity_tanker (estimated cargo, metric tonnes).
PORTWATCH_URL = (
    "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/"
    "Daily_Chokepoints_Data/FeatureServer/0/query"
)
CHOKEPOINT_NAME = "Strait of Hormuz"
PORTWATCH_START = "2019-01-01"

# Brent spot price, USD per barrel, published by EIA and mirrored on FRED (no key needed for the CSV).
FRED_BRENT_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILBRENTEU"

# Calibration: EIA says 20.7 million barrels/day of oil passed through Hormuz in 2024
# (14.6 crude + 6.1 products). We scale PortWatch tonnes so the 2024 average matches it.
# Source: https://www.eia.gov/international/content/analysis/special_topics/World_Oil_Transit_Chokepoints/
CALIBRATION_START = "2024-01-01"
CALIBRATION_END = "2024-12-31"
BASELINE_MBD = 20.7

# Physical rule of thumb, shown only as a cross-check: one metric tonne of crude is about 7.33 barrels.
BARRELS_PER_TONNE_CRUDE = 7.33

# Key event marked on the charts.
CLOSURE_DATE = "2026-02-28"

ROLLING_DAYS = 7
