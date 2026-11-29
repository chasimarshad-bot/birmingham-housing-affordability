"""Download and clean HM Land Registry Price Paid Data for Birmingham.

Usage:
    python src/clean_price_paid.py --year 2025

Downloads the yearly file (2025: ~129 MB) from
https://price-paid-data.publicdata.landregistry.gov.uk/pp-<year>.csv
keeps Birmingham postcodes (outward codes B1-B48, plus B90+ Solihull edge
cases are EXCLUDED unless town == 'BIRMINGHAM') and retains both Price Paid
categories in its outputs. The CSV contains analysis fields only. Headline
analysis uses standard sales (`ppd_category = 'A'`) unless stated otherwise.
The script writes:
    data/price_paid_bham_clean.csv  (analysis fields only; no full address fields)
    data/birmingham.db  (tables from sql/schema.sql)

Price Paid has NO header row. Column order (gov.uk yearly file):
    transaction_id, price, date_of_transfer, postcode, property_type,
    new_build, duration, paon, saon, street, locality, town, district,
    county, ppd_category, record_status
Attribution: Contains HM Land Registry data (c) Crown copyright and
database right 2021, Open Government Licence v3.0.
"""

import argparse
import sqlite3
from pathlib import Path

import pandas as pd

COLS = [
    "transaction_id",
    "price",
    "date_of_transfer",
    "postcode",
    "property_type",
    "new_build",
    "duration",
    "paon",
    "saon",
    "street",
    "locality",
    "town",
    "district",
    "county",
    "ppd_category",
    "record_status",
]
ROOT = Path(__file__).resolve().parents[1]
BIRMINGHAM_OUTWARD = {f"B{i}" for i in range(1, 49)}  # B1-B48


def main(year: int) -> None:
    url = f"https://price-paid-data.publicdata.landregistry.gov.uk/pp-{year}.csv"
    print(f"Downloading {url} ... (about 130 MB for a full year)")
    df = pd.read_csv(
        url,
        header=None,
        names=COLS,
        low_memory=False,
        dtype={"postcode": str, "transaction_id": str},
    )
    print(f"Rows in full file: {len(df):,}")

    df["date_of_transfer"] = pd.to_datetime(df["date_of_transfer"], errors="coerce")
    df = df.dropna(subset=["date_of_transfer", "price", "postcode"])
    df["postcode"] = df["postcode"].str.strip().str.upper()
    df["outward"] = df["postcode"].str.split().str[0]
    df["town"] = df["town"].str.strip().str.upper()

    bham = df[
        (df["outward"].isin(BIRMINGHAM_OUTWARD)) | (df["town"] == "BIRMINGHAM")
    ].copy()
    print(f"Birmingham rows (postcode or town match): {len(bham):,}")

    # Retain both sale categories; downstream analysis filters to category A.
    # Drop duplicates, impossible prices, and future-dated transfers.
    bham = bham.drop_duplicates(subset=["transaction_id"])
    bham = bham[(bham["price"] > 10_000) & (bham["price"] < 5_000_000)]
    bham = bham[bham["date_of_transfer"].dt.year == year]
    bham["postcode_district"] = bham["outward"]

    # Keep the committed dashboard file useful while omitting transaction
    # identifiers and full postcode/address fields. The local SQLite table
    # retains postcode for future postcode-to-ward mapping.
    public_cols = [
        "price",
        "date_of_transfer",
        "property_type",
        "new_build",
        "duration",
        "town",
        "district",
        "county",
        "ppd_category",
        "postcode_district",
    ]
    if year == 2025:
        out_csv = ROOT / "data" / "price_paid_bham_clean.csv"
        bham[public_cols].to_csv(out_csv, index=False)
        print(f"Wrote {out_csv} ({len(bham):,} rows)")

    db_path = ROOT / "data" / "birmingham.db"
    schema = (ROOT / "sql" / "schema.sql").read_text()
    conn = sqlite3.connect(db_path)
    conn.executescript(schema)
    cols = [
        "transaction_id",
        "price",
        "date_of_transfer",
        "postcode",
        "postcode_district",
        "property_type",
        "new_build",
        "duration",
        "town",
        "district",
        "ppd_category",
    ]
    rows = bham[cols].copy()
    rows["date_of_transfer"] = rows["date_of_transfer"].dt.strftime("%Y-%m-%d")
    insert_sql = """INSERT OR REPLACE INTO properties
        (transaction_id, price, date_of_transfer, postcode,
         postcode_district, property_type, new_build, duration,
         town, district, ppd_category)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
    conn.executemany(insert_sql, rows.itertuples(index=False, name=None))
    conn.execute(
        "INSERT OR IGNORE INTO earnings VALUES "
        "('Birmingham', 'resident', 2025, 35989, 'ONS ASHE Table 8.7a'),"
        "('Birmingham', 'workplace', 2025, 38556, 'ONS ASHE Table 7.7a')"
    )
    conn.commit()
    conn.close()
    print(f"Wrote {db_path}")
    print("Next: sqlite3 data/birmingham.db < sql/analysis_queries.sql")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--year", type=int, default=2025)
    main(parser.parse_args().year)
