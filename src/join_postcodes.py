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
    .agg(median_price=("price", "median"), sales=("price", "count"))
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
