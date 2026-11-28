# Findings — 2025 Price Paid, district level (not ward level yet)

Checked 2026-11-27 by Asim, from `data/birmingham.db` /
`data/price_paid_bham_clean.csv`.

## What the SQL actually did

Running `sqlite3 data/birmingham.db < sql/analysis_queries.sql` does **not**
give ward findings yet:

- **Q1–Q4 collapse to one blank row.** Every row has `ward_code IS NULL`
  (0 of 14,143 rows mapped to a ward), so the "ward" median is just the
  city-wide median, £235,000.
- **Q3–Q4 (growth since 2019) cannot run meaningfully.** The database holds
  2025 only (1 Jan–23 Dec 2025). There is no 2019 data in it.
- **Q8 returns nothing.** `crime_monthly` is empty (0 rows) and `wards` is
  empty — no Police.uk data has been loaded yet.
- **Q5–Q6 report means, not medians**, despite the file's framing. Use the
  medians below instead for the headline numbers.
- **Q7 works** and is the most useful query as written.

## Correction to the earlier headline

The README said "median price £230,000". That is the median across **all**
14,143 rows, including 3,724 category-B sales. For **standard sales only
(`ppd_category = 'A'`, n = 10,419)** — the basis the queries and the
dashboard claim to use — the median is **£235,000** (mean £261,890).

Note the cleaning script's docstring says "standard sales only", but the
code keeps category B in the file/DB and only the queries/app filter it out.
That filter needs adding to `src/clean_price_paid.py` (or the docstring
correcting) before the next download, so the CSV and the analysis agree.

## Headline findings (standard sales only, 2025)

- City-wide median: **£235,000**; price-to-income vs Birmingham resident
  median pay (£35,989, ONS ASHE 2025): **6.53×**. Using workplace pay
  (£38,556) would give 6.10× — the resident figure is the honest one.
- A £250,000 budget covers **58.0%** of standard sales; £200,000 covers
  32.8%; £150,000 covers 13.2%.
- By property type (median): flats **£154,000 (4.28×)**, terraced
  **£215,000 (5.97×)**, semi-detached **£260,000 (7.22×)**, detached
  **£405,000 (11.25×)**. Flats are the only type with a median under 5×
  local pay.
- New-build premium (median): new-build **£292,000** vs existing
  **£232,000** — **+£60,000 (+25.9%)**, on only 525 new-build standard
  sales vs 9,894 existing.
- Monthly volume (standard sales): a sharp spike in **March 2025
  (1,556 sales)** then a drop in **April (482)** — do not read March as a
  price trend without checking what drove the volume; monthly medians
  otherwise sat at £220,000–£247,475. December (785 sales to 23 Dec) looks
  in line with other months, but late-December registrations may still lag.

## Cheapest / most expensive postcode districts (median, standard sales)

Postcode district is a **rough proxy, not a ward** — districts cross ward
boundaries, and B47/B48 have district = BROMSGROVE, not Birmingham.

Cheapest, n ≥ 50: B6 £170,000 (4.72×, n=50), B18 £173,250 (4.81×, n=78),
B21 £180,000 (5.00×, n=125), B8 £185,000 (5.14×, n=129),
B11 £192,500 (5.35×, n=214). B19 is lower (£162,500, 4.52×) but on only
34 sales, and B2 (£142,750) on just 4 — do not rank those.

Most expensive, n ≥ 50: B48 £435,000 (12.09×, n=74 — Bromsgrove district),
B47 £375,000 (10.42×, n=149 — Bromsgrove district), B17 £335,000
(9.31×, n=296), B28 £315,000 (8.75×, n=403), B4 £295,000 (8.20×, n=93).

Full district table (n ≥ 50):

| District | Sales (A) | Median price | Price-to-income |
|---|---|---|---|
| B6 | 50 | £170,000 | 4.72× |
| B18 | 78 | £173,250 | 4.81× |
| B21 | 125 | £180,000 | 5.00× |
| B8 | 129 | £185,000 | 5.14× |
| B11 | 214 | £192,500 | 5.35× |
| B9 | 108 | £195,500 | 5.43× |
| B3 | 70 | £199,975 | 5.56× |
| B23 | 445 | £200,000 | 5.56× |
| B10 | 77 | £200,000 | 5.56× |
| B35 | 69 | £200,000 | 5.56× |
| B44 | 440 | £206,500 | 5.74× |
| B37 | 322 | £208,500 | 5.79× |
| B33 | 263 | £210,000 | 5.84× |
| B25 | 125 | £210,000 | 5.84× |
| B34 | 205 | £213,000 | 5.92× |
| B27 | 222 | £218,000 | 6.06× |
| B42 | 330 | £220,000 | 6.11× |
| B16 | 122 | £227,250 | 6.31× |
| B5 | 130 | £228,250 | 6.34× |
| B12 | 156 | £230,672 | 6.41× |
| B32 | 335 | £233,000 | 6.47× |
| B31 | 769 | £235,000 | 6.53× |
| B1 | 184 | £239,997 | 6.67× |
| B20 | 166 | £240,000 | 6.67× |
| B38 | 257 | £242,700 | 6.74× |
| B26 | 520 | £244,000 | 6.78× |
| B24 | 311 | £245,000 | 6.81× |
| B29 | 297 | £250,000 | 6.95× |
| B36 | 353 | £250,000 | 6.95× |
| B43 | 435 | £255,000 | 7.09× |
| B14 | 495 | £255,000 | 7.09× |
| B13 | 345 | £260,000 | 7.22× |
| B45 | 441 | £267,000 | 7.42× |
| B30 | 389 | £275,000 | 7.64× |
| B46 | 234 | £277,500 | 7.71× |
| B15 | 139 | £280,000 | 7.78× |
| B4 | 93 | £295,000 | 8.20× |
| B28 | 403 | £315,000 | 8.75× |
| B17 | 296 | £335,000 | 9.31× |
| B47 | 149 | £375,000 | 10.42× |
| B48 | 74 | £435,000 | 12.09× |

## What is still missing for the ward story

1. **NSPL postcode → ward mapping** — the step the README already flags.
   Until that runs, no ward finding can be stated.
2. **Earlier years (e.g. 2019)** — needed for any growth-since-2019 claim.
3. **Police.uk crime data** — needed for the trade-off question (Q8).
4. Fix the category-B discrepancy in `clean_price_paid.py` (see above).

## Limitations to keep in the README

- Postcode district ≠ ward; B47/B48 are Bromsgrove-district sales kept in
  because their postal town is Birmingham.
- City-wide resident median pay is used for every district — ward-level
  earnings are not published, so district ratios overstate precision.
- 2025 covers 1 Jan–23 Dec only; category-B sales are excluded from the
  headline figures above (n = 10,419 of 14,143 rows).
