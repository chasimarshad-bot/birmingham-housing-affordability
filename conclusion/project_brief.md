# Birmingham Housing Affordability

## Project brief

### Purpose

This portfolio project examines how Birmingham house-sale prices compare with residents' earnings. It asks which areas appear more affordable and what further data is needed to explain differences between places.

### Data and method

- HM Land Registry Price Paid sales for 2025
- ONS ASHE resident median full-time annual pay: £35,989
- Standard sales only (`ppd_category = 'A'`) for headline results
- Affordability ratio: median sale price divided by resident median annual pay
- Current geography: postcode district, a rough proxy that does not equal a ward

### 2025 findings

- 10,419 standard sales were analysed.
- Median sale price: **£235,000**.
- Median price to resident pay: **6.53×**.
- **58.0%** of standard sales were priced at or below £250,000.
- Among districts with at least 50 standard sales, B6 had the lowest median (£170,000), followed by B18 (£173,250) and B21 (£180,000).

### What the results mean

The 6.53× ratio compares a city-wide median sale price with residents' median full-time annual pay. It is a market-level indicator. It does not estimate what a particular household can borrow or afford, and it does not account for deposits, mortgage rates, other household income, or borrowing costs.

The results are district-level. Ward mapping has not been run, the local database contains only 2025 sales, and the crime table is empty. The project therefore cannot yet state ward rankings, price growth since 2019, or crime trade-offs.

### Next steps

1. Apply the ONS postcode lookup to map sales to wards.
2. Load 2019–2024 Price Paid data into the local database for growth analysis.
3. Load a Birmingham-area Police.uk custom download and aggregate crime by ward.

The repository includes loaders for these steps. The ONS and Police.uk source files remain local and are not committed.

## Short presentation script

“I built a data analysis project to examine how Birmingham house prices compare with local pay. I used 2025 Land Registry sales, kept standard sales, and compared the median sale price with Birmingham residents’ median full-time pay.

The city-wide median was £235,000, or 6.53 times median annual pay. About 58% of standard sales were £250,000 or less. Among postcode districts with at least 50 sales, B6 had the lowest median at £170,000.

These are district-level comparisons, not household mortgage advice or ward rankings. The next step is to load the ONS postcode lookup, earlier sale years, and Birmingham crime data so I can answer the ward and trend questions.”

## Critical questions and answers

**Does 6.53× prove a typical buyer cannot afford a home?**  
No. It compares median sale price with median full-time annual pay. It does not model deposits, mortgage rates, household income, or borrowing costs.

**Can we identify Birmingham's most affordable ward from this analysis?**  
Not yet. The current results use postcode districts, and ward mapping has not been run.

**What would make the next analysis stronger?**  
Map sales to wards with the [ONS postcode products](https://www.ons.gov.uk/methodology/geography/geographicalproducts/postcodeproducts), add 2019–2024 sales, and use a Birmingham-area [Police.uk custom download](https://data.police.uk/data/) to examine crime patterns.

## Sources

- [Repository findings](../notebooks/findings_2025_district.md)
- [Repository README](../README.md)
- [ONS postcode products](https://www.ons.gov.uk/methodology/geography/geographicalproducts/postcodeproducts)
- [Police.uk data downloads](https://data.police.uk/data/)
