"""Streamlit dashboard — Where Can You Actually Afford to Live in Birmingham?

Run:  streamlit run app.py
Needs: data/price_paid_bham_clean.csv  (from src/clean_price_paid.py)
"""
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Afford to Live in Birmingham", layout="wide")
st.title("Where can you actually afford to live in Birmingham?")
st.caption(
    "HM Land Registry Price Paid Data (OGL v3.0) + ONS ASHE 2025. "
    "Resident median full-time pay in Birmingham: £35,989/yr."
)

try:
    df = pd.read_csv("data/price_paid_bham_clean.csv",
                     parse_dates=["date_of_transfer"])
except FileNotFoundError:
    st.warning("No data yet — run `python src/clean_price_paid.py --year 2025` first.")
    st.stop()

df = df[df["ppd_category"] == "A"]  # standard sales only
MEDIAN_PAY = 35_989

budget = st.sidebar.slider("Your max budget (£)", 100_000, 600_000, 250_000, 10_000)
prop_types = st.sidebar.multiselect(
    "Property type", ["D", "S", "T", "F"],
    default=["D", "S", "T", "F"],
    format_func=lambda c: {"D": "Detached", "S": "Semi-detached",
                           "T": "Terraced", "F": "Flat"}[c])
towns = st.sidebar.multiselect("Town / district", sorted(df["town"].dropna().unique()),
                               default=sorted(df["town"].dropna().unique()))

view = df[(df["price"] <= budget)
          & (df["property_type"].isin(prop_types))
          & (df["town"].isin(towns))]

by_area = (view.groupby("postcode_district")["price"]
           .agg(median_price="median", sales="count")
           .reset_index())
by_area["price_to_income"] = (by_area["median_price"] / MEDIAN_PAY).round(2)
by_area = by_area.sort_values("median_price")

col1, col2, col3 = st.columns(3)
col1.metric("Sales in your budget", f"{len(view):,}")
col2.metric("Cheapest district (median)", by_area.iloc[0]["postcode_district"]
            if len(by_area) else "—")
col3.metric("Median price-to-income (cheapest)",
            f"{by_area.iloc[0]['price_to_income']}×" if len(by_area) else "—")

fig = px.bar(by_area, x="postcode_district", y="median_price",
             color="price_to_income",
             title="Median sale price by postcode district (in budget)",
             labels={"median_price": "Median price (£)",
                     "postcode_district": "Postcode district"})
st.plotly_chart(fig, use_container_width=True)
st.dataframe(by_area, use_container_width=True)
st.caption("Ward-level view comes next: map each postcode via the ONS "
           "National Statistics Postcode Lookup, then join to wards in "
           "sql/schema.sql — postcode district is only a rough proxy.")
