# Where Can You Actually Afford to Live in Birmingham?

A portfolio data-analysis project for a Birmingham-based Data Analyst job search.
It answers, with real UK open data: **which Birmingham wards are most and
least affordable, where prices have grown fastest since 2019, and what you
trade off for a cheaper ward?**

Stack: Python (pandas, Plotly) · SQL (SQLite / PostgreSQL) · Streamlit · Power BI

## The business questions

1. Which wards are most / least affordable, comparing median house price to
   local median earnings (price-to-income ratio)?
2. Where have prices grown fastest since 2019, and where have they stalled?
3. What is the trade-off is a cheaper ward cheaper because of higher crime,
   longer commutes, or fewer good schools?
4. Where is the best value for a first-time buyer or renter on a given budget?

## Data — all free, all real, all Open Government Licence

| Dataset | What it gives | Source (checked 2026-11-27) |
|---|---|---|
| HM Land Registry Price Paid Data, yearly file | Every sale in England & Wales: price, date, postcode, property type, new-build, tenure | https://www.gov.uk/government/statistical-data-sets/price-paid-data-yearly-file — 2025 file 129 MB, 2024 file 157 MB; direct file pattern `https://price-paid-data.publicdata.landregistry.gov.uk/pp-2025.csv` |
| ONS Annual Survey of Hours and Earnings (ASHE) 2025, provisional | Median full-time pay | Birmingham **residents**: £35,989/yr (April 2025). People **working in** Birmingham: £38,556/yr. Use the resident figure for affordability it is the pay of people who live there. Source: https://www.birmingham.gov.uk/download/downloads/id/2867/average_earnings_2023.pdf (Birmingham City Council summary of ASHE 2025) and ONS ASHE Table 8.7a (residents) / 7.7a (workplace) |
| ONS Census 2021 / Index of Multiple Deprivation | Income, tenure, deprivation by ward / LSOA | Via ONS / GOV.UK — add the exact download link when you pull it |
| Police.uk — Crime and ASB, monthly | Crime type, month, LSOA code/name, anonymised lat/lon | https://data.police.uk/about/ — monthly archives at `https://data.police.uk/data/archive/[year]-[month].zip`, Oct 2023–Sep 2026 at time of checking. Use the Custom CSV Download for West Midlands Police only — do not download the 19m-row national dump |
| ONS National Statistics Postcode Lookup (NSPL) | Postcode → ward / LSOA / local authority | Download the latest quarterly CSV from [ONS postcode products](https://www.ons.gov.uk/methodology/geography/geographicalproducts/postcodeproducts); use it to map postcodes to wards. Do not guess ward from postcode district alone |

Attribution (required): "Contains HM Land Registry data © Crown copyright
and database right 2021. This data is licensed under the Open Government
Licence v3.0." Keep full addresses out of published outputs; aggregate
findings by postcode district or ward.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. Download + clean Price Paid (downloads the 2025 yearly file, ~129 MB,
#    keeps Birmingham postcodes only, writes data/price_paid_bham_clean.csv
#    and data/birmingham.db)
python src/clean_price_paid.py --year 2025

# 2. Add local historical years for growth analysis (database only; does not
#    replace the committed 2025 dashboard CSV)
for year in 2019 2020 2021 2022 2023 2024; do
  python src/clean_price_paid.py --year "$year"
done
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. Download + clean Price Paid (downloads the 2025 yearly file, ~129 MB,
#    keeps Birmingham postcodes only, writes data/price_paid_bham_clean.csv
#    and data/birmingham.db)
python src/clean_price_paid.py --year 2025

# 2. Add local historical years for growth analysis (database only; does not
#    replace the committed 2025 dashboard CSV)
for year in 2019 2020 2021 2022 2023 2024; do
  python src/clean_price_paid.py --year "$year"
done

# 3. Map full postcodes to wards and create the local LSOA-to-ward crosswalk
python src/map_postcodes_to_wards.py /path/to/NSPL.csv

# 4. Download a Birmingham-only Police.uk custom CSV, extract it, and load it
python src/load_crime_data.py /path/to/birmingham_crime.csv

# 5. Run the analysis queries
sqlite3 data/birmingham.db < sql/analysis_queries.sql

# 6. Launch the dashboard
streamlit run app.py

# 3. Map full postcodes to wards and create the local LSOA-to-ward crosswalk
python src/map_postcodes_to_wards.py /path/to/NSPL.csv

# 4. Download a Birmingham-only Police.uk custom CSV, extract it, and load it
python src/load_crime_data.py /path/to/birmingham_crime.csv

# 5. Run the analysis queries
sqlite3 data/birmingham.db < sql/analysis_queries.sql

# 6. Launch the dashboard
streamlit run app.py
```

The NSPL and crime source files stay local and are not committed. The mapper
recognizes common NSPL field names and reports how many sale rows remain
unmapped (for example, a postcode may have ended before the current lookup).
It also writes `data/lsoa_ward_bham.csv`, used by the crime loader. For
crime, use the [Police.uk custom download](https://data.police.uk/data/) to
select West Midlands Police and the desired months; do not download the
multi-gigabyte national archive for this project. Police.uk recommends its
custom download for subsets of the data.

Power BI second: rebuild the same measures in `powerbi/` with Power Query
and DAX — `Affordability ratio = Median price / Median annual pay` and
`Price growth YoY`. That is the version most Birmingham employers use daily.

## Repo layout

```
README.md                  — question, sources, findings template
requirements.txt           — pandas, plotly, streamlit
app.py                     — Streamlit dashboard (budget / ward / property-type filters)
src/clean_price_paid.py    — download + clean Land Registry data into CSV + SQLite
src/join_postcodes.py      — join sales to NSPL postcodes, summarise by LSOA, test price vs deprivation
data/lsoa_price_summary.csv — one row per LSOA: median price, sales count, IMD rank (totals only, safe to share)
src/map_postcodes_to_wards.py — apply local ONS NSPL lookup to property rows
src/load_crime_data.py     — aggregate local Police.uk CSV to ward-ready totals
sql/schema.sql             — properties, wards, earnings, crime tables
sql/analysis_queries.sql   — 8 analytical queries (CTEs, window functions, ranking)
notebooks/01_eda.md        — EDA plan: what to check before you trust any chart
notebooks/01_eda.ipynb     — the executed Jupyter notebook for that EDA plan
                           (19 cells, run 2026-11-28, no errors; reproduces
                           the £235,000 / 6.53× headline and the district table)
notebooks/findings_2025_district.md — written-up district findings
conclusion/                — project brief, presentation, Power BI guide, portfolio pack
powerbi/                   — report exports, data summaries, earnings, and DAX measures
data/                      — generated files only; raw downloads are NOT committed
```

## Findings (verified 2026-11-27 — see `notebooks/findings_2025_district.md`)

District level and ward mapping (NSPL) has been run , so
ward finding can be stated. Standard sales only (`ppd_category = 'A'`,
n = 10,419 of 14,143 rows; the £230,000 figure quoted earlier was the
all-rows median, including category B).
## Neighbourhood (LSOA) findings (added 2026-11-29)

Sales were joined to the ONS NSPL (August 2026) on full postcode. Only live
postcodes inside Birmingham were kept, which removed 2,028 sales from
neighbouring areas (e.g. Solihull, Sandwell) that use B postcodes.

- 12,115 sales matched; 601 LSOAs have at least one sale.
- 29 LSOAs have fewer than 5 sales and are flagged `low_sales`, not deleted.
- Deprivation (IMD rank, low = more deprived) and median price are
  positively correlated: 0.55 with all LSOAs, 0.58 excluding low-sales ones.
- Comparing terraced houses only (382 LSOAs with 5+ sales) gives 0.65,
  because mixing flats and houses adds noise.
- Outlier: E01033618 (IMD rank 29,438, median £130,000). All 7 sales are
  leasehold flats, so it is a flat-heavy area, not an error.

Limitation: correlation shows a tendency, not cause. This LSOA analysis
uses all sale categories, so its figures differ from the standard-sales
(category A) headline above.

- City-wide median (standard sales): **£235,000** — **6.53×** Birmingham
  resident median pay (£35,989).
- Cheapest districts (n ≥ 50): B6 £170,000 (4.72×), B18 £173,250, B21
  £180,000 (5.00×). Most expensive: B48 £435,000 (12.09×, Bromsgrove
  district), B47 £375,000, B17 £335,000.
- By type (median): flats £154,000, terraced £215,000, semi-detached
  £260,000, detached £405,000. New-build median £292,000 vs £232,000
  existing (+25.9%).
- A £250,000 budget covers 58.0% of standard sales; £200,000 covers 32.8%.
- March 2025 volume spiked (1,556 standard sales) then fell to 482 in
  April — do not read March as a price trend.
- Not yet answerable: fastest price growth since 2019 (no pre-2025 data
  in the DB), and the crime trade-off (crime table empty).

Main limitation: postcode district is a rough proxy for ward, and
city-wide pay is used for every district.

## Power BI dashboard

Built in Power BI Desktop, 2026-11-29 — 4 pages:

- Page 1 — Affordability overview: Median Price £235,000, Affordability Ratio 6.53×, Sales Count 10,419, % Under £250k 58.0%
- Page 2 — Districts ranked: table by Median Price, plus a scatter chart (Median Price vs % Under £250k, sized by Sales Count)
- Page 3 — Property type & monthly trend: median price by property type, and sales volume by month (March 2025 spike: 1,556 sales, April: 482)
- Page 4 - District level and ward mapping (NSPL)

Files:

- [Power BI report (PDF, 4 pages)](powerbi/birmingham-housing-affordability.pdf)
- [Power BI report (.pbix)](powerbi/birmingham-housing-affordability.pbix) — open in Power BI Desktop

## AI use and privacy

**How this project was made:** in collaboration with Muse (Baz, the AI assistant). AI was used in planning, analysis and deployment.

**Who decided what:** the structure was laid down by Asim, inspected by Asim, and the final go-ahead was Asim's. AI proposed and drafted; Asim was the final arbiter on every finding, figure, and publication decision.

**Privacy:** this project uses public HM Land Registry Price Paid data and ONS earnings data under the Open Government Licence. The committed dashboard CSV omits transaction identifiers, full postcodes, and property address fields; it retains postcode district and transaction attributes for analysis. Charts and findings are aggregated by area. The local, git-ignored SQLite database retains full postcodes for future ward mapping. No private data was shared with the AI assistant. The committed Power BI PDF and `.pbix` predate this CSV cleanup and have not been rebuilt; review and refresh them before redistribution.

## Status

Scaffolded 2026-11-27 by Asim and Baz. Data downloaded 2026-11-27: 2025 Price Paid
file (1,004,363 sales nationally), 14,143 Birmingham sales kept in
`data/price_paid_bham_clean.csv` and `data/birmingham.db`
(2025-01-01 to 2025-12-23, 44 postcode districts, median price £230,000
across all rows / £235,000 for standard sales only).
First findings written 2026-11-27 in
`notebooks/findings_2025_district.md` — district level only; the ward
queries (Q1–Q5) return no ward rows because `ward_code` is NULL on every
row, and Q8 is empty because no crime data is loaded yet.
The ward, historical-year, and crime loaders are now available. Run them
with the local ONS and Police.uk source files above, then re-run the queries.
The cleaning script retains both Price Paid categories; the dashboard and
analysis queries filter to category A for headline findings.
Jupyter notebook added 2026-11-28: `notebooks/01_eda.ipynb` (executed,
reproduces the headline figures). `data/birmingham.db` (3.0 MB) is local
only and git-ignored — it is a SQLite copy of the committed CSV, so it
can be rebuilt with `python src/clean_price_paid.py --year 2025`.
