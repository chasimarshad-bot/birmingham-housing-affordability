"""Streamlit dashboard — Where Can You Actually Afford to Live in Birmingham?

Run:  streamlit run app.py
Needs: data/price_paid_bham_clean.csv  (from src/clean_price_paid.py)

Data for Streamlit Cloud
-------------------------
The cleaned CSV (about 14,000 rows) is committed to the repo at
data/price_paid_bham_clean.csv, so Streamlit Cloud can read it from the
repo checkout. It omits transaction identifiers, full postcodes and
property address fields. That is the intended setup — see .gitignore, which
ignores data/*.csv EXCEPT this file.

Why commit it? HM Land Registry Price Paid Data is public data published
under the Open Government Licence v3.0. The 129 MB yearly source file is
far too large to download on every Cloud start, and the cleaned file is
small enough to serve efficiently from the repository.

Fallback: if the local file is missing (e.g. a fresh clone without the
data file), the app tries the same file from the GitHub raw URL
(https://raw.githubusercontent.com/chasimarshad-bot/birmingham-housing-affordability/main/data/price_paid_bham_clean.csv).
If that also fails, it stops with a clear message instead of crashing.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

BASE_DIR = Path(__file__).parent
DATA_LOCAL = BASE_DIR / "data" / "price_paid_bham_clean.csv"
DATA_URL = (
    "https://raw.githubusercontent.com/chasimarshad-bot/"
    "birmingham-housing-affordability/main/data/price_paid_bham_clean.csv"
)
MEDIAN_PAY = 35_989  # Birmingham resident median full-time pay, ONS ASHE 2025
MIN_SALES = 50  # districts with fewer standard sales are too small to rank


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load the cleaned Price Paid file, locally first, then from GitHub."""
    if DATA_LOCAL.exists():
        return pd.read_csv(DATA_LOCAL, parse_dates=["date_of_transfer"])
    try:
        return pd.read_csv(DATA_URL, parse_dates=["date_of_transfer"])
    except Exception as exc:  # noqa: BLE001 — show a friendly message, not a traceback
        st.warning(
            "No data yet — run `python src/clean_price_paid.py --year 2025` "
            "first, or check that data/price_paid_bham_clean.csv is in the repo."
        )
        st.caption(f"Data load failed: {exc}")
        st.stop()


st.set_page_config(page_title="Afford to Live in Birmingham", layout="wide")
st.title("Where can you actually afford to live in Birmingham?")
st.caption(
    "HM Land Registry Price Paid Data (OGL v3.0) + ONS ASHE 2025. "
    "Resident median full-time pay in Birmingham: £35,989/yr."
)

df = load_data()
df = df[df["ppd_category"] == "A"]  # standard sales only

budget = st.sidebar.slider("Your max budget (£)", 100_000, 600_000, 250_000, 10_000)
prop_types = st.sidebar.multiselect(
    "Property type",
    ["D", "S", "T", "F"],
    default=["D", "S", "T", "F"],
    format_func=lambda c: {
        "D": "Detached",
        "S": "Semi-detached",
        "T": "Terraced",
        "F": "Flat",
    }[c],
)
towns = st.sidebar.multiselect(
    "Town / district",
    sorted(df["town"].dropna().unique()),
    default=sorted(df["town"].dropna().unique()),
)

selected = df[(df["property_type"].isin(prop_types)) & (df["town"].isin(towns))]

# District medians use all selected sales (not just those in budget), and only
# districts with at least MIN_SALES standard sales are ranked.
district_stats = (
    selected.groupby("postcode_district")["price"]
    .agg(median_price="median", sales="count")
    .reset_index()
)
district_stats = district_stats[district_stats["sales"] >= MIN_SALES]
district_stats["price_to_income"] = (district_stats["median_price"] / MEDIAN_PAY).round(
    2
)
district_stats = district_stats.sort_values("median_price")

view = selected[
    (selected["price"] <= budget)
    & (selected["postcode_district"].isin(district_stats["postcode_district"]))
]
by_area = district_stats[district_stats["median_price"] <= budget]

col1, col2, col3 = st.columns(3)
col1.metric("Sales in your budget", f"{len(view):,}")
if len(by_area):
    cheapest = by_area.iloc[0]
    col2.metric(
        "Cheapest district (median)",
        f"{cheapest['postcode_district']} · £{cheapest['median_price']:,.0f}",
    )
    col3.metric("Median price-to-income (cheapest)", f"{cheapest['price_to_income']}×")
else:
    col2.metric("Cheapest district (median)", "—")
    col3.metric("Median price-to-income (cheapest)", "—")

if view.empty or by_area.empty:
    st.info(
        "No sales match those filters — try raising your budget, "
        "or selecting more property types / towns."
    )
    st.stop()

fig = px.bar(
    by_area,
    x="postcode_district",
    y="median_price",
    color="price_to_income",
    title=f"Districts whose median price is within your budget ({MIN_SALES}+ sales)",
    labels={
        "median_price": "Median price (£)",
        "postcode_district": "Postcode district",
    },
)
st.plotly_chart(fig, width="stretch")
st.dataframe(by_area, width="stretch")
st.caption(
    f"Only postcode districts with at least {MIN_SALES} standard sales are "
    "ranked; smaller districts are left out so a handful of sales "
    "cannot make an area look cheapest."
)
st.caption(
    "Ward-level view comes next: map each postcode via the ONS "
    "National Statistics Postcode Lookup, then join to wards in "
    "sql/schema.sql — postcode district is only a rough proxy."
)
st.divider()
st.header("Price vs deprivation by neighbourhood")

lsoa = pd.read_csv(Path(__file__).parent / "data" / "lsoa_price_summary.csv")
hide_thin = st.checkbox("Hide neighbourhoods with fewer than 5 sales", value=True)
if hide_thin:
    lsoa = lsoa[~lsoa["low_sales"]]
