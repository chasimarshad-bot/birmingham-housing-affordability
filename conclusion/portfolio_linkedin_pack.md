# Portfolio and LinkedIn instructions
Prepared 2026-11-27 and organized under `conclusion/` on 2026-11-28. This file contains copy-ready text and a publishing checklist. The Power BI report and PDF exist in `powerbi/`, but they predate the privacy-minimized CSV and should be rebuilt and inspected before redistribution; see `powerbi_instructions.md`.

Repo: https://github.com/chasimarshad-bot/birmingham-housing-affordability
Portfolio: https://asim-arshad.lovable.app/
LinkedIn: https://www.linkedin.com/in/asim-arshad-2baa8729

## 1. Portfolio site — project 5 (paste into Lovable / add as a project card)

**Title:** Where Can You Actually Afford to Live in Birmingham?

**Date:** November 2026

**Description (use as written):**
Analysed 14,143 Birmingham house sales in 2025 from HM Land Registry Price Paid Data, using Python, SQL and Streamlit, with a Power BI version of the same analysis. The city-wide median for standard sales was £235,000 — 6.53× Birmingham residents' median pay (£35,989). A £250,000 budget covered 58.0% of standard sales. Cheapest postcode districts with enough sales were B6 (£170,000), B18 (£173,250) and B21 (£180,000); the most expensive Birmingham district was B17 (£335,000).

**Skills / tags (matching the other cards on the site):**
Python · pandas · SQL · SQLite · Streamlit · Power BI · DAX · Plotly

**Links to add:**
- GitHub: https://github.com/chasimarshad-bot/birmingham-housing-affordability
- Live Streamlit app: https://birmingham-housing-affordability-z3wedcwguk6hcnqvdrayjk.streamlit.app
- Power BI: [paste PDF / screenshots here once exported from Power BI Desktop]

**If Lovable asks for a prompt instead of fields, paste this:**
"Add a fifth project, 'Where Can You Actually Afford to Live in Birmingham?' (November 2026), after RetainWise. Description: [use the description above]. Skills: Python, pandas, SQL, SQLite, Streamlit, Power BI, DAX, Plotly. Link the GitHub repo https://github.com/chasimarshad-bot/birmingham-housing-affordability and the live Streamlit app https://birmingham-housing-affordability-z3wedcwguk6hcnqvdrayjk.streamlit.app. Keep the same card style as the other four projects."

## 2. LinkedIn — Projects entry (Add section > Projects)

**Title:** Where Can You Actually Afford to Live in Birmingham?

**Project URL:** https://github.com/chasimarshad-bot/birmingham-housing-affordability

**Start date:** November 2026 (leave end date blank / mark as current if still adding Power BI)

**Description (copy-paste):**
Analysed 14,143 Birmingham house sales in 2025 from HM Land Registry Price Paid Data using Python, SQL and Streamlit, with a Power BI build of the same analysis. City-wide median for standard sales was £235,000 — 6.53× Birmingham resident median pay (£35,989). Cheapest districts were B6 (£170,000), B18 (£173,250) and B21 (£180,000); most expensive Birmingham district was B17 (£335,000). Built an interactive Streamlit dashboard (budget, property-type and district filters) and a Power BI report with DAX measures for median price and affordability ratio.

**Associated with:** Aston University (optional — only if LinkedIn offers it and it matches how the other projects are listed; the housing project itself is a portfolio project, not a university assignment)

## 3. LinkedIn — Featured (optional, same link)

Add section > Recommended > Add featured, paste the same GitHub URL. No extra text is needed — the repo README carries the findings. Once the Streamlit app is live, feature that URL instead, as recruiters can try it without reading code.

## 4. Do NOT claim — these would be wrong on a portfolio / LinkedIn

- **Do not say "wards".** The findings so far are by **postcode district**, not ward. Ward mapping (ONS NSPL) has not run yet; ward queries return no results until it is loaded.
- **Do not use £230,000 as the headline median.** That is the median across all 14,143 rows, including category-B sales. The headline, standard-sales-only figure is **£235,000** (n = 10,419).
- **Do not rank B2 (£142,750) or B19 (£162,500) as cheapest.** B2 has only 4 standard sales and B19 only 34. Use n ≥ 50: B6, B18, B21.
- **Do not present B48 (£435,000) / B47 (£375,000) as Birmingham's most expensive.** Their district is Bromsgrove, not Birmingham, although their postal town is Birmingham. The most expensive Birmingham district in the table is B17 (£335,000).
- **Do not claim price growth since 2019, a YoY chart, or a crime trade-off.** The data is 2025 only, the Power BI YoY measure returns blank, and no crime data is loaded yet.

## 5. Publish checklist (in order)

1. [ ] Deploy Streamlit Cloud from `chasimarshad-bot/birmingham-housing-affordability`, branch `main`, `app.py`; check the default £250k view shows 6,043 sales.
2. [ ] Rebuild the Power BI report in Power BI Desktop using `powerbi/` and `powerbi_instructions.md`; check median £235,000 and affordability 6.53 with no filters; save the `.pbix` and export PDF + screenshots of pages 1–2.
3. [ ] Paste the two live links into sections 1–2 above, then add project 5 to the portfolio site and to LinkedIn Projects / Featured.
4. [ ] Optional next step (not needed to publish): run `src/map_postcodes_to_wards.py` with the local NSPL file, then re-run SQL Q1–Q4 before adding any ward claim.
