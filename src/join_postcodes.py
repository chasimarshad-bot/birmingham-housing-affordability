import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
conn = sqlite3.connect(ROOT / "data" / "birmingham.db")
props = pd.read_sql("SELECT * FROM properties", conn)
live = pd.read_csv(ROOT / "data" / "nspl_bham_live.csv")
print(props.shape, live.shape)
joined = props.merge(live, left_on="postcode", right_on="pcds", how="left")
bham_sales = joined[joined["lsoa21cd"].notna()].copy()
print(bham_sales.shape)
by_lsoa = (
    bham_sales.groupby("lsoa21cd")
    .agg(
        median_price=("price", "median"),
        sales=("price", "count"),
        imd_rank=("imd25ind", "first"),
    )
    .reset_index()
)
print(by_lsoa.shape)
print(by_lsoa.head())
print((by_lsoa["sales"] < 5).sum())
print(by_lsoa["sales"].describe())
by_lsoa["low_sales"] = by_lsoa["sales"] < 5
print(by_lsoa["low_sales"].value_counts())
out_path = ROOT / "data" / "lsoa_price_summary.csv"
by_lsoa.to_csv(out_path, index=False)
print(f"Wrote {out_path}")
print(by_lsoa[["median_price", "imd_rank"]].corr())
solid = by_lsoa[~by_lsoa["low_sales"]]
print(solid[["median_price", "imd_rank"]].corr())
print(len(solid))
print(solid.sort_values("imd_rank").tail(5))
odd = bham_sales[bham_sales["lsoa21cd"] == "E01033618"]
print(odd[["price", "property_type", "duration", "postcode"]])
print(bham_sales["property_type"].value_counts())
terraced = bham_sales[bham_sales["property_type"] == "T"]
t_lsoa = terraced.groupby("lsoa21cd").agg(
    median_price=("price", "median"),
    sales=("price", "count"),
    imd_rank=("imd25ind", "first"),
)
t_solid = t_lsoa[t_lsoa["sales"] >= 5]
print(len(t_solid))
print(t_solid[["median_price", "imd_rank"]].corr())
