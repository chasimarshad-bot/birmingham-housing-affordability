# Power BI build (do this second, after Streamlit works)

1. Get Data → the same `data/price_paid_bham_clean.csv` (or the SQLite DB
   via ODBC). In Power Query: keep standard sales (`ppd_category = "A"`),
   parse `date_of_transfer` as Date, split postcode into district.
2. Load the ASHE earnings as a small table (resident £35,989, workplace
   £38,556, April 2025 provisional) — do not hard-code pay inside a measure
   without naming the source.
3. DAX measures:
   - `Median Price = MEDIAN(properties[price])`
   - `Affordability Ratio = [Median Price] / 35989`
   - `Price Growth YoY = DIVIDE([Median Price] - CALCULATE([Median Price], SAMEPERIODLASTYEAR('Date'[Date])), CALCULATE([Median Price], SAMEPERIODLASTYEAR('Date'[Date])))`
   - Build a proper Date table first — don't use the raw transfer date as the axis.
4. Pages: (1) Affordability map/table by ward, (2) Growth since 2019,
   (3) Trade-offs — crime by ward from Police.uk, joined on ward/LSOA.
5. Export a PDF + screenshots for the portfolio; link them from the main README.
