# Power BI build — Birmingham housing affordability

The repository contains the Power BI report and a three-page PDF export.
Rebuild the report in **Power BI Desktop on Windows** after changing its
source data or measures. Allow about 30 minutes for the full row-level
version, or 5 minutes for the quick version in Step 8.

## What you need

- Power BI Desktop (free, Windows) — already installed on Asim's PC
- These files from this repo:
  - `data/price_paid_bham_clean.csv` — 14,143 Birmingham sales, 2025;
    includes analysis fields and postcode districts, but no full postcodes
    or property address fields
  - `powerbi/district_summary.csv` — 44 districts, standard sales only,
    pre-aggregated (median price, price-to-income, % under £250k/£200k,
    median by property type)
  - `powerbi/earnings.csv` — ONS ASHE 2025 median pay (resident £35,989,
    workplace £38,556)
  - `powerbi/dax_measures.dax` — copy-paste DAX measures for this guide
  -  `data/lsoa_price_summary.csv` — 601 neighbourhoods (LSOAs): median price, sales count, IMD rank and a `low_sales` flag; totals only, no postcodes (used for Page 4)

Verified headline numbers to check against (standard sales only,
`ppd_category = "A"`, n = 10,419): city-wide median **£235,000**,
price-to-income **6.53×** vs resident pay £35,989. Cheapest districts
(n ≥ 50): B6 £170,000, B18 £173,250, B21 £180,000. Most expensive:
B48 £435,000, B47 £375,000, B17 £335,000.

## Step 1 — Get Data (full row-level version)

1. Power BI Desktop > Home > **Get Data > Text/CSV**.
2. Choose `data/price_paid_bham_clean.csv` > Open.
3. In the preview, check the delimiter is a comma and the header row is
   detected, then click **Transform Data** (not Load — we clean first).
4. In Power Query, right-click the query in the left pane and rename it
   to **`properties`**. The DAX in `dax_measures.dax` uses this name.

## Step 2 — Power Query cleaning

In the Power Query Editor, on the `properties` query:

1. **Filter to standard sales only:** click the dropdown on
   `ppd_category`, untick `B`, keep `A` only. This drops 3,724 rows,
   leaving 10,419. Check the row count at the bottom left.
2. **Date type:** select `date_of_transfer` > Transform > Data Type >
   **Date**. It should parse as e.g. 26/09/2025.
3. **Price type:** select `price` > Data Type > **Whole Number**.
4. **Property type labels (optional, for readable charts):** select
   `property_type` > Transform > Replace Values: D → Detached,
   S → Semi-detached, T → Terraced, F → Flat. Or add a conditional
   column instead, and keep the original code.
5. **Check `postcode_district`:** it is already in the CSV. Do not
   re-derive it from a full postcode; the committed CSV intentionally
   does not contain full postcodes.
6. The committed dashboard CSV already omits transaction identifiers,
   full postcodes, and address fields. Keep the available analysis fields,
   including `town`, `district`, `county`, `new_build`, and `duration`.
7. Home > **Close & Apply**.

## Step 3 — Load the earnings table

1. Home > Get Data > Text/CSV > choose `powerbi/earnings.csv`.
2. Click **Load** (no cleaning needed). Rename the query to **`earnings`**.
3. Check it has 2 rows: resident £35,989 and workplace £38,556, year 2025.
4. Do **not** create a relationship between `earnings` and `properties`
   — the DAX measure reads it with a filter instead.

## Step 4 — Date table

Do not use `date_of_transfer` directly as a chart axis.

1. Modelling > **New table**, paste:
   `Date = CALENDAR ( DATE ( 2025, 1, 1 ), DATE ( 2025, 12, 31 ) )`
2. On the `Date` table, add calculated columns (New column):
   - `Year = YEAR ( 'Date'[Date] )`
   - `Month Number = MONTH ( 'Date'[Date] )`
   - `Month Name = FORMAT ( 'Date'[Date], "mmm yyyy" )`
   - `Quarter = "Q" & FORMAT ( 'Date'[Date], "Q" )`
3. Model view: drag `'Date'[Date]` onto
   `properties[date_of_transfer]` to create a single-direction,
   many-to-one relationship. Mark `Date` as a date table
   (Table tools > Mark as date table > Date).

## Step 5 — Relationships (Model view)

- `'Date'[Date]` → `properties[date_of_transfer]` (many-to-one, single)
- No relationship for `earnings` (see Step 3).
- If you also load `district_summary.csv`, do **not** relate it to
  `properties` — it is a separate, pre-aggregated table for the quick
  version (Step 8). Use it on its own page, or not at all in the
  row-level report.

## Step 6 — Measures

Open `powerbi/dax_measures.dax`, and for each measure:
Home > New measure, paste it, and rename it to the name before `=`.

Start with these four, in this order:
`Sales Count`, `Median Price`, `Resident Median Pay`,
`Affordability Ratio`. Check they return 10,419 / £235,000 /
£35,989 / 6.53 with no filters on.

Then add `% Under £250k` and `New-build Premium %`.

**Budget slicer (optional):** Modelling > New parameter > Numeric
range, name `Budget`, 100,000–600,000, increment 10,000, default
250,000. This creates a `Budget` table and a `[Budget Value]` measure.
Then add the `% in Budget` measure from the DAX file, and add
`Budget[Budget]` as a slicer.

## Step 7 — Build the report (4 pages)

### Page 1 — Affordability overview
- Cards: `Median Price`, `Affordability Ratio`, `Sales Count`,
  `% Under £250k`
- Bar chart: `postcode_district` (x-axis) by `Median Price`,
  colour by `Affordability Ratio`, sorted ascending. Add a note:
  "Postcode district is a rough proxy for ward."
- Slicers: property type, `new_build`, town.

### Page 2 — Districts ranked
- Table: `postcode_district`, `Sales Count`, `Median Price`,
  `Affordability Ratio`, `% Under £250k`, sorted by `Median Price`.
- Add a filter on the table: `Sales Count >= 50`, so tiny districts
  do not top the ranking (see Limitations).
- Optional: a filled map is **not** recommended — postcode districts
  are not wards, and Power BI's map will place them imprecisely.
  Use the bar/table instead.

### Page 3 — Property type & monthly trend
- Clustered column / bar: median price by property type
  (flats £154,000, terraced £215,000, semi-detached £260,000,
  detached £405,000 — check yours matches).
- Line chart: `Sales Count` by `'Date'[Month Name]`, to show the
  March 2025 volume spike (1,556 sales) then April (482).
  Label it as a **volume** story, not a price trend.
- Card: `New-build Premium %` (expect about +25.9%).

### Page 4 — Price vs deprivation by neighbourhood (LSOA)

Data: `data/lsoa_price_summary.csv` (601 rows, one per LSOA). Load it with
Get Data > Text/CSV. It is a separate small table, so no relationship to the
sales table is needed.

1. Insert a **Scatter chart**.
2. X-axis: `imd_rank` (low = more deprived, high = less deprived).
3. Y-axis: `median_price` (set to Median, not Sum).
4. Details: `lsoa21cd`, so each dot is one neighbourhood.
5. Size: `sales`, so well-evidenced areas show as bigger dots.
6. Add a slicer on `low_sales` and set it to False to hide thin areas.
7. Add a text box: "Correlation 0.58 (572 LSOAs with 5+ sales). A tendency, not a cause."

Format all money as £ with 0 decimals, ratios as 1 decimal with ×
in the title (Power BI has no × format — put it in the visual title).

## Step 8 — Quick version (5 minutes, no row-level data)

If you only want a dashboard to show quickly:

1. Get Data > Text/CSV > `powerbi/district_summary.csv` > Load.
2. Rename the query to `district_summary`.
3. Build Page 1 and Page 2 from Step 7 using its columns directly:
   `median_price`, `price_to_income`, `sales`, `pct_under_250k`.
   Do **not** apply MEDIAN() to these columns — they are already medians.
4. This version cannot be filtered by property type or budget, and has
   no monthly trend. Use the full version (Steps 1–7) for the portfolio.

## Step 9 — Export for the portfolio

The committed `.pbix` and PDF are the existing 2026-11-28 exports. They
predate the privacy-minimized CSV and may retain the previous source columns.
Rebuild and inspect the embedded model from the current CSV before replacing
or redistributing these artifacts.

1. File > Export > **Export to PDF** — save as
   `powerbi/birmingham-housing-affordability.pdf`.
2. Take screenshots of Page 1 and Page 2 (use the camera icon, or
   Windows Snipping Tool) and save them in `powerbi/`.
3. Add the updated PDF/screenshots to the main `../README.md` findings
   section, and link the `.pbix` filename.
4. Save the updated report as `powerbi/birmingham-housing-affordability.pbix`.

## Limitations — say these honestly on the dashboard

- **District ≠ ward.** Postcode districts cross ward boundaries.
  B47/B48 are Bromsgrove-district sales kept in because their postal
  town is Birmingham. Ward-level analysis needs the ONS NSPL
  postcode → ward mapping, which has not run yet.
- **Small districts:** B2 has only 4 standard sales (£142,750 median)
  and B7 only 16 — do not rank them as "cheapest". Use n ≥ 50.
- **No growth since 2019 yet:** the data is 2025 only. The
  `Price Growth YoY` measure in the DAX file will return blank until
  2019–2024 data is added. Do not show a YoY chart from this data.
- **No crime trade-off yet:** no Police.uk data is loaded, so the
  trade-off page is not built. The SQL `crime_monthly` table is empty.
- **Pay is city-wide:** £35,989 is used for every district. Ward-level
  earnings are not published, so district ratios overstate precision.
- **2025 covers 1 Jan–23 Dec only**, and late-December registrations
  may still lag.
  - Page 4 mixes flats and houses in each LSOA median. Terraced-only gives a
  stronger link (0.65), so the page understates the pattern.

## Troubleshooting

- **Median Price is blank:** check Step 2 — `price` must be Whole
  Number, and `ppd_category` must be filtered to `A`.
- **Affordability Ratio is blank:** check `earnings` loaded with
  `geography = "resident"`, `year = 2025`, and the value 35989.
- **YoY is blank:** expected — see Limitations. Add earlier years first.
- **Date slicer shows nothing:** check the `Date` relationship in
  Step 4, and that `date_of_transfer` is a Date type, not Text.
- **File too large to share:** the `.pbix` with 10,419 rows should be
  a few MB. If it is large, check you did not load the raw 129 MB file.
