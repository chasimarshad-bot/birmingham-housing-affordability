# Birmingham Housing Affordability: Revision Guide

*For Asim, written 29 November 2026. Read it once top to bottom, then use section 8 to revise.*

## 1. The project in one minute

**Big picture:** we use free UK open data to find out where in Birmingham people can actually afford to live, and whether cheaper areas are also the more deprived ones.

**Three data sources, three jobs:**

- **Land Registry Price Paid:** every house sale (price, date, postcode, type). This tells us what homes cost.
- **ONS earnings (ASHE):** median pay of Birmingham residents, £35,989. This tells us what people earn.
- **NSPL postcode file:** links each postcode to a small neighbourhood (LSOA) and its deprivation rank. This tells us where each sale happened and how deprived that area is.

**Everyday analogy:** the sales are a list of receipts. The postcode file is the map that tells you which street each receipt came from. The join is putting each receipt on the map.

## 2. Business questions and answers

| Question | Answer | Status |
| --- | --- | --- |
| Which districts are most and least affordable? | City median £235,000 is 6.53 times resident pay. Cheapest: B6 (4.72 times, £170,000). Most expensive: B48 (12.09 times, but it is in Bromsgrove district). | Answered (district level) |
| What can a given budget buy? | £250,000 covers 58.0% of standard sales. £200,000 covers 32.8%. | Answered |
| Are cheaper neighbourhoods more deprived? | Yes, moderately. Correlation 0.58 across 572 neighbourhoods. Terraced houses only: 0.65. | Answered (new work) |
| Where have prices grown fastest since 2019? | Not answered. Only 2025 data is loaded. | Open |
| Is a cheaper area cheaper because of crime? | Not answered. The crime table is empty. | Open |

**Headline sentence for a presentation:** *In Birmingham a typical home costs about 6.5 times local pay, and neighbourhoods that are less deprived tend to have higher prices, though the link is moderate, not perfect.*

## 3. The pipeline, in order

1. **Download and clean** the 2025 sales (`clean_price_paid.py`): keeps Birmingham, removes impossible prices, saves a CSV and a database.
2. **Filter the postcode file** to Birmingham, then to live postcodes only.
3. **Join** sales to postcodes, keep only sales that matched.
4. **Group** by neighbourhood: median price, number of sales, deprivation rank.
5. **Flag** neighbourhoods with fewer than 5 sales.
6. **Test** the link: correlation for all areas, then terraced houses only.
7. **Save** `lsoa_price_summary.csv` (totals only, safe to share).
8. **Visualise** in Power BI (Page 4), later in Streamlit.

The numbers at each step: 1,004,363 sales nationally, 14,143 kept for Birmingham, 2,728,090 postcodes in the UK file, 35,138 in Birmingham, 21,556 live, 12,115 sales matched, 601 neighbourhoods.

## 4. Key ideas and the code behind them

Each idea: what it is, why we used it, the code.

### «FILTER» (keep rows that match a condition)

Why: the postcode file covers the whole UK, but we only need Birmingham. `bham = df[df['lad26cd'] == 'E08000025']` `==` asks a question (is it equal?). A single `=` stores a value.

### «MISSING VALUE» and `.isna()`

Why: a live postcode has an empty closed date. An empty cell is not the text 'NaN', so we ask `.isna()`. `live = bham[bham['doterm'].isna()]`

### Loading only some columns

Why: the postcode file is 964 MB. `usecols=cols` reads only the six columns we need, which saves memory and time.

### «JOIN» (match rows from two tables using a shared column)

Why: sales have a postcode, the postcode file knows the neighbourhood. The shared column is the postcode. `joined = props.merge(live, left_on='postcode', right_on='pcds', how='left')` A **left join** keeps every sale, so the row count stays at 14,143. Unmatched sales get empty values.

### Why 2,028 sales did not match

They were in Solihull, Bromsgrove, Sandwell and similar areas that also use B postcodes. The matched neighbourhood code comes from an official source, so it is safer than the district name in the sales file. We kept only matched sales: 12,115.

### «GROUP BY» and `.agg`

Why: we want one number per neighbourhood, not one per sale. `bham_sales.groupby('lsoa21cd').agg(median_price=('price','median'), sales=('price','count'), imd_rank=('imd25ind','first'))` Every postcode in a neighbourhood shares one deprivation rank, so `'first'` is safe.

### «MEDIAN» instead of average

Why: a few very expensive sales drag an average up. The middle value is steadier.

### «FLAG» (mark rows instead of deleting them)

`by_lsoa['low_sales'] = by_lsoa['sales'] < 5` Why: deleting hides that we had little data. Flagging keeps everything and lets us choose later. 29 neighbourhoods are flagged.

### «CORRELATION» (do two columns move together?)

`by_lsoa[['median_price','imd_rank']].corr()` A number from -1 to +1. Our 0.58 means: higher rank (less deprived) tends to go with a higher price. It shows a tendency, not a cause.

### «OUTLIER» (a point that breaks the pattern)

Neighbourhood E01033618: very low deprivation but a median of only £130,000. All 7 sales were leasehold flats, so it is a flat-heavy area, not an error.

### Comparing like with like

Flats and houses mix in each median, which adds noise. Terraced houses only gave 0.65, stronger than 0.58, across 382 neighbourhoods with at least 5 terraced sales.

### `ROOT = Path(__file__).resolve().parents[1]`

Why: it finds the project folder from where the file sits, so the script works on any computer or folder.

### «DOCSTRING» and step comments

The text at the top of `join_postcodes.py` explains purpose, inputs, steps and output. The numbered step comments must match it, or the reader gets confused.

### Privacy and git

- `birmingham.db` holds full postcodes, so it stays on your computer (`.gitignore`).
- `lsoa_price_summary.csv` holds only neighbourhood totals, so it is safe to publish. We added an exception to `.gitignore` for it.
- `git add` (name files), `git commit` (save snapshot), `git push` (upload), `git pull` (download). Always `git pull` before working if you edited on GitHub's website.

## 5. Decisions and why

| Decision | Reason |
| --- | --- |
| Left join, then keep matched rows | Proves the join did not lose sales, then removes non-Birmingham ones |
| Live postcodes only | A closed postcode cannot match a 2025 sale |
| Median, not average | Resistant to a few very expensive sales |
| Flag fewer than 5 sales | Below that a median is too shaky (a threshold of 10 gave 0.60 but dropped 90 neighbourhoods) |
| Terraced-only test | Largest group, found nearly everywhere, removes flat and house mixing |
| Keep full postcodes out of GitHub | Privacy: aggregate findings only |

## 6. Limitations (say these honestly)

- The neighbourhood analysis uses all sale categories (14,143 rows), while the headline district figures use standard sales only (10,419). The two sets of numbers differ for that reason.
- Correlation is not cause.
- One year of data (2025), so no growth finding.
- City-wide pay is used for every area.
- Pages 1 to 3 of the Power BI report still use the older data.

## 7. Questions you may be asked

**Why median, not average?** A few very expensive sales distort an average. The median is the middle sale.

**Why drop 2,028 sales?** They were outside Birmingham council area but used B postcodes. The official postcode file says so.

**Does 0.58 mean poverty causes low prices?** No. It shows the two move together. Other factors, like property type, also matter, which is why we tested terraced houses separately.

**Why flag fewer than 5 sales?** A median from one or two sales is just those prices. Flagging keeps the data honest.

**Why is the terraced result stronger?** Mixing flats and houses adds noise. Comparing like with like shows the pattern more clearly.

**Why not publish the database?** It holds full postcodes, so it stays local.

**What would you do next?** Filter to standard sales so both analyses agree, add 2019 to 2024 for growth, load crime data, and map to wards.

**How was AI used?** As a coaching and drafting partner. You made and checked every decision, and ran every step yourself.

## 8. Quick revision

1. What is the difference between `=` and `==`?
2. Why do we use `.isna()` instead of comparing to 'NaN'?
3. Why does a left join keep the row count at 14,143?
4. Why is the median safer than the average here?
5. What does a correlation of 0.58 tell us, and what does it not tell us?
6. Why flag low-sales neighbourhoods instead of deleting them?
7. Why does `birmingham.db` stay off GitHub but `lsoa_price_summary.csv` goes on?

**Answers in one line each:** (1) one stores, two asks a question; (2) an empty cell is a special missing value, not text; (3) a left join never adds or drops left-side rows; (4) a few expensive sales cannot drag it; (5) cheaper areas tend to be more deprived, but not that one causes the other; (6) deleting hides thin data; (7) the database has full postcodes, the summary has only totals.

## 9. Next steps

- Tidy Page 4 in Power BI: no data labels, clear axis titles, the `low_sales` filter, a title and the 0.58 note.
- Add a category A filter to `join_postcodes.py`.
- Build the matching Streamlit chart.
- Load earlier years and crime data to answer the two open questions.
