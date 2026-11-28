"""Map local Price Paid postcodes to Birmingham wards using an ONS NSPL CSV.

The source lookup is intentionally supplied locally: it is a large, quarterly
ONS download and should not be committed to this repository. The script also
writes a minimal LSOA-to-ward crosswalk for the crime-data loader.
"""
import argparse
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BIRMINGHAM_LAD_CODE = "E08000025"


def choose_column(frame: pd.DataFrame, requested: str | None, candidates: list[str]) -> str:
    columns = {str(column).strip().upper(): str(column) for column in frame.columns}
    if requested:
        match = columns.get(requested.strip().upper())
        if match is None:
            raise ValueError(f"Column {requested!r} not found. Available columns: {list(frame.columns)}")
        return match
    for candidate in candidates:
        if candidate.upper() in columns:
            return columns[candidate.upper()]
    raise ValueError(
        f"Could not find any of {candidates}. Pass the correct field with the matching --*column option."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nspl_csv", type=Path, help="Local ONS NSPL CSV file")
    parser.add_argument("--db", type=Path, default=ROOT / "data" / "birmingham.db")
    parser.add_argument("--lad-code", default=BIRMINGHAM_LAD_CODE)
    parser.add_argument("--postcode-column")
    parser.add_argument("--ward-code-column")
    parser.add_argument("--ward-name-column")
    parser.add_argument("--lad-code-column")
    parser.add_argument("--lsoa-column")
    parser.add_argument(
        "--lsoa-ward-output", type=Path,
        default=ROOT / "data" / "lsoa_ward_bham.csv",
        help="Minimal local crosswalk for the Police.uk loader (git-ignored)",
    )
    args = parser.parse_args()

    header = pd.read_csv(args.nspl_csv, nrows=0)
    postcode_col = choose_column(header, args.postcode_column, ["PCDS", "PCD7", "POSTCODE"])
    ward_code_col = choose_column(
        header, args.ward_code_column,
        ["WD26CD", "WD25CD", "WD24CD", "WD23CD", "WD22CD", "WD21CD", "WARD_CODE"],
    )
    ward_name_col = choose_column(
        header, args.ward_name_column,
        ["WD26NM", "WD25NM", "WD24NM", "WD23NM", "WD22NM", "WD21NM", "WARD_NAME"],
    )
    lad_code_col = choose_column(
        header, args.lad_code_column,
        ["LAD26CD", "LAD25CD", "LAD24CD", "LAD23CD", "LAD22CD", "LAD21CD", "LAD_CODE"],
    )
    lsoa_col = choose_column(
        header, args.lsoa_column, ["LSOA21CD", "LSOA11CD", "LSOA_CODE"],
    )

    source = pd.read_csv(
        args.nspl_csv, usecols=[postcode_col, ward_code_col, ward_name_col, lad_code_col, lsoa_col],
        dtype=str, keep_default_na=False, low_memory=False,
    )
    lookup = source[[postcode_col, ward_code_col, ward_name_col, lad_code_col, lsoa_col]].copy()
    lookup.columns = ["postcode", "ward_code", "ward_name", "lad_code", "lsoa_code"]
    lookup = lookup[lookup["lad_code"].str.upper() == args.lad_code.upper()]
    lookup["postcode"] = lookup["postcode"].str.upper().str.replace(r"\s+", "", regex=True)
    lookup = lookup[(lookup["postcode"] != "") & (lookup["ward_code"] != "")]
    lookup = lookup.drop_duplicates("postcode", keep="last")
    if lookup.empty:
        raise ValueError(f"No postcode-to-ward rows found for local authority {args.lad_code}.")

    wards = lookup[["ward_code", "ward_name"]].drop_duplicates("ward_code")
    lsoa_wards = lookup[["lsoa_code", "ward_code"]]
    lsoa_wards = lsoa_wards[(lsoa_wards["lsoa_code"] != "")].drop_duplicates()
    ambiguous = lsoa_wards.groupby("lsoa_code")["ward_code"].nunique()
    if (ambiguous > 1).any():
        examples = ambiguous[ambiguous > 1].index[:5].tolist()
        raise ValueError(f"Some LSOAs map to multiple wards; inspect the NSPL release. Examples: {examples}")

    args.db.parent.mkdir(parents=True, exist_ok=True)
    args.lsoa_ward_output.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(args.db) as connection:
        connection.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))
        connection.executemany(
            "INSERT INTO wards (ward_code, ward_name, local_authority) VALUES (?, ?, 'Birmingham') "
            "ON CONFLICT(ward_code) DO UPDATE SET ward_name = excluded.ward_name, "
            "local_authority = excluded.local_authority",
            wards.itertuples(index=False, name=None),
        )
        connection.execute(
            "CREATE TEMP TABLE postcode_ward (postcode TEXT PRIMARY KEY, ward_code TEXT NOT NULL)"
        )
        connection.executemany(
            "INSERT OR REPLACE INTO postcode_ward (postcode, ward_code) VALUES (?, ?)",
            ((row.postcode, row.ward_code) for row in lookup.itertuples(index=False)),
        )
        connection.execute("UPDATE properties SET ward_code = NULL")
        connection.execute(
            "UPDATE properties SET ward_code = ("
            "SELECT ward_code FROM postcode_ward "
            "WHERE postcode_ward.postcode = UPPER(REPLACE(properties.postcode, ' ', ''))"
            ") WHERE EXISTS ("
            "SELECT 1 FROM postcode_ward "
            "WHERE postcode_ward.postcode = UPPER(REPLACE(properties.postcode, ' ', ''))"
            ")"
        )
        mapped = connection.execute(
            "SELECT COUNT(*) FROM properties WHERE ward_code IS NOT NULL"
        ).fetchone()[0]
        total = connection.execute("SELECT COUNT(*) FROM properties").fetchone()[0]

    args.lsoa_ward_output.parent.mkdir(parents=True, exist_ok=True)
    lsoa_wards.to_csv(args.lsoa_ward_output, index=False)
    percentage = mapped / total if total else 0
    print(f"Mapped {mapped:,} of {total:,} property rows ({percentage:.1%}).")
    print(f"Wrote {len(wards):,} Birmingham wards and {len(lsoa_wards):,} LSOA mappings.")
    print(f"Local crime crosswalk: {args.lsoa_ward_output}")


if __name__ == "__main__":
    main()
