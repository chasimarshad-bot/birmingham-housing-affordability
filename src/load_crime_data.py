"""Aggregate a Birmingham Police.uk custom CSV download to LSOA/month/type."""
import argparse
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def choose_column(frame: pd.DataFrame, candidates: list[str]) -> str:
    columns = {str(column).strip().lower(): str(column) for column in frame.columns}
    for candidate in candidates:
        if candidate.lower() in columns:
            return columns[candidate.lower()]
    raise ValueError(f"Could not find any of {candidates}. Available columns: {list(frame.columns)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("crime_csv", type=Path, help="Extracted Police.uk custom CSV download")
    parser.add_argument("--lsoa-ward", type=Path, default=ROOT / "data" / "lsoa_ward_bham.csv")
    parser.add_argument("--db", type=Path, default=ROOT / "data" / "birmingham.db")
    args = parser.parse_args()

    header = pd.read_csv(args.crime_csv, nrows=0)
    month_col = choose_column(header, ["Month"])
    type_col = choose_column(header, ["Crime type"])
    lsoa_code_col = choose_column(header, ["LSOA code"])
    lsoa_name_col = choose_column(header, ["LSOA name"])
    crimes = pd.read_csv(
        args.crime_csv, usecols=[lsoa_code_col, lsoa_name_col, month_col, type_col],
        dtype=str, keep_default_na=False, low_memory=False,
    )
    crimes = crimes[[lsoa_code_col, lsoa_name_col, month_col, type_col]].copy()
    crimes.columns = ["lsoa_code", "lsoa_name", "month", "crime_type"]
    crimes = crimes[(crimes["lsoa_code"] != "") & (crimes["month"] != "") & (crimes["crime_type"] != "")]
    crimes = crimes[crimes["month"].str.match(r"^\d{4}-\d{2}$")]

    crosswalk = pd.read_csv(args.lsoa_ward, dtype=str, keep_default_na=False)
    if not {"lsoa_code", "ward_code"}.issubset(crosswalk.columns):
        raise ValueError("The LSOA crosswalk must contain lsoa_code and ward_code columns.")
    crosswalk = crosswalk.drop_duplicates("lsoa_code")
    joined = crimes.merge(crosswalk[["lsoa_code", "ward_code"]], on="lsoa_code", how="left", indicator=True)
    unmatched = int((joined["_merge"] != "both").sum())
    joined = joined[joined["_merge"] == "both"].drop(columns="_merge")
    aggregated = (
        joined.groupby(["lsoa_code", "lsoa_name", "ward_code", "month", "crime_type"], as_index=False)
        .size()
        .rename(columns={"size": "crime_count"})
    )
    if aggregated.empty:
        raise ValueError("No crime rows matched Birmingham LSOAs in the supplied crosswalk.")

    with sqlite3.connect(args.db) as connection:
        connection.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))
        months = aggregated["month"].drop_duplicates().tolist()
        connection.executemany(
            "DELETE FROM crime_monthly WHERE month = ?", ((month,) for month in months)
        )
        connection.executemany(
            "INSERT OR REPLACE INTO crime_monthly "
            "(lsoa_code, lsoa_name, ward_code, month, crime_type, crime_count) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            aggregated.itertuples(index=False, name=None),
        )

    print(f"Loaded {len(aggregated):,} LSOA/month/crime-type totals across {len(months)} months.")
    print(f"Skipped {unmatched:,} crime records outside the supplied Birmingham LSOA crosswalk.")


if __name__ == "__main__":
    main()
