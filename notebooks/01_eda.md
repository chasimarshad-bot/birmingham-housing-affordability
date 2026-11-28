Final edit by asim on 26-11-26
# 01 — EDA: check before you trust any chart

Work through this in a Jupyter notebook against
`data/price_paid_bham_clean.csv` before building the dashboard.

1. **Shape & coverage** — rows per year, per postcode district, per property
   type. Is 2025 complete? Price Paid lags registrations, so the last 1–2
   months are always incomplete — say so in the README findings.
2. **Price distribution** — histogram + boxplot by property type. Where are
   the £1 / £10,000 outliers? The cleaning script already drops
   price <= £10,000 and >= £5m — justify or change those cut-offs with
   evidence, don't just keep them.
3. **Missingness** — which columns are blank, and does it vary by year?
   (e.g. `locality`, `saon` are often empty — that's normal.)
4. **Duplicates** — same `transaction_id` twice? Same address + date +
   price with different IDs?
5. **Birmingham boundary check** — how many rows matched on town =
   BIRMINGHAM but have a non-B postcode, and vice versa? Those edge cases
   are your data-quality story for the README.
6. **Median vs mean** — show one ward where the mean is pulled up by a few
   very expensive sales. That's why the SQL uses medians.
7. **Time trend** — monthly median price, 2019–2025, with a note on the
   incomplete tail. Then the ward growth ranking in
   `sql/analysis_queries.sql` Q3–Q4.
8. **First finding to write up** — one sentence per question in the README,
   with the exact query / chart that produced it. No finding without a query.
