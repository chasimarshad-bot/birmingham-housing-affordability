-- Birmingham housing affordability — 8 analytical queries
-- Run against data/birmingham.db (SQLite). All use standard sales only
-- (ppd_category = 'A') unless stated. Median is computed with a
-- window-function percentile trick because SQLite has no MEDIAN().

-- Q1. Median sale price by ward, latest full year
WITH ranked AS (
    SELECT ward_code, price,
           ROW_NUMBER() OVER (PARTITION BY ward_code ORDER BY price) AS rn,
           COUNT(*) OVER (PARTITION BY ward_code) AS n
    FROM properties
    WHERE ppd_category = 'A'
      AND ward_code IS NOT NULL
      AND strftime('%Y', date_of_transfer) = '2025'
)
SELECT ward_code, AVG(price) AS median_price_2025, MAX(n) AS sales
FROM ranked
WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY ward_code
ORDER BY median_price_2025 DESC;

-- Q2. Affordability: median price / resident median pay (£35,989, ASHE 2025)
--     Join Q1's result in practice; here as a standalone ratio per ward.
WITH med AS (
    SELECT ward_code, price,
           ROW_NUMBER() OVER (PARTITION BY ward_code ORDER BY price) AS rn,
           COUNT(*) OVER (PARTITION BY ward_code) AS n
    FROM properties
    WHERE ppd_category = 'A'
      AND ward_code IS NOT NULL
      AND strftime('%Y', date_of_transfer) = '2025'
)
SELECT ward_code,
       AVG(price) AS median_price,
       MAX(n) AS sales,
       ROUND(AVG(price) * 1.0 / 35989, 2) AS price_to_income_ratio,
       ROUND(AVG(price) * 1.0 / 38556, 2) AS ratio_if_workplace_pay_used
FROM med
WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY ward_code
ORDER BY price_to_income_ratio ASC;

-- Q3. Year-on-year median price growth by ward, 2019–2025
WITH yearly AS (
    SELECT ward_code, strftime('%Y', date_of_transfer) AS yr, price,
           ROW_NUMBER() OVER (PARTITION BY ward_code, strftime('%Y', date_of_transfer) ORDER BY price) AS rn,
           COUNT(*) OVER (PARTITION BY ward_code, strftime('%Y', date_of_transfer)) AS n
    FROM properties
    WHERE ppd_category = 'A'
      AND ward_code IS NOT NULL
)
, medians AS (
    SELECT ward_code, yr, AVG(price) AS median_price
    FROM yearly
    WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
    GROUP BY ward_code, yr
)
SELECT ward_code, yr, median_price,
       LAG(median_price) OVER (PARTITION BY ward_code ORDER BY yr) AS prev_year_median,
       ROUND(100.0 * (median_price - LAG(median_price) OVER (PARTITION BY ward_code ORDER BY yr))
             / LAG(median_price) OVER (PARTITION BY ward_code ORDER BY yr), 1) AS yoy_pct
FROM medians
ORDER BY ward_code, yr;

-- Q4. Total growth since 2019, ranked — where prices grew fastest / stalled
WITH yearly AS (
    SELECT ward_code, strftime('%Y', date_of_transfer) AS yr, price,
           ROW_NUMBER() OVER (PARTITION BY ward_code, strftime('%Y', date_of_transfer) ORDER BY price) AS rn,
           COUNT(*) OVER (PARTITION BY ward_code, strftime('%Y', date_of_transfer)) AS n
    FROM properties
    WHERE ppd_category = 'A'
      AND ward_code IS NOT NULL
      AND strftime('%Y', date_of_transfer) IN ('2019', '2025')
)
, medians AS (
    SELECT ward_code, yr, AVG(price) AS median_price
    FROM yearly
    WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
    GROUP BY ward_code, yr
)
SELECT ward_code,
       MAX(CASE WHEN yr = '2019' THEN median_price END) AS median_2019,
       MAX(CASE WHEN yr = '2025' THEN median_price END) AS median_2025,
       ROUND(100.0 * (MAX(CASE WHEN yr = '2025' THEN median_price END)
                      - MAX(CASE WHEN yr = '2019' THEN median_price END))
             / MAX(CASE WHEN yr = '2019' THEN median_price END), 1) AS growth_since_2019_pct,
       RANK() OVER (ORDER BY 100.0 * (MAX(CASE WHEN yr = '2025' THEN median_price END)
                      - MAX(CASE WHEN yr = '2019' THEN median_price END))
             / MAX(CASE WHEN yr = '2019' THEN median_price END) DESC) AS growth_rank
FROM medians
GROUP BY ward_code
ORDER BY growth_since_2019_pct DESC;

-- Q5. Mean price by property type within each ward (2025)
SELECT ward_code, property_type, COUNT(*) AS sales,
       AVG(price) AS mean_price
FROM properties
WHERE ppd_category = 'A'
  AND ward_code IS NOT NULL
  AND strftime('%Y', date_of_transfer) = '2025'
GROUP BY ward_code, property_type
ORDER BY ward_code, mean_price DESC;

-- Q6. Mean new-build vs existing price, city-wide by year
SELECT strftime('%Y', date_of_transfer) AS yr, new_build, COUNT(*) AS sales,
       AVG(price) AS mean_price
FROM properties
WHERE ppd_category = 'A'
GROUP BY yr, new_build
ORDER BY yr, new_build;

-- Q7. Sales volume by month — spot seasonality and the registration lag
--     (the most recent 1–2 months are always incomplete in Price Paid)
SELECT strftime('%Y-%m', date_of_transfer) AS month, COUNT(*) AS sales
FROM properties
WHERE ppd_category = 'A'
GROUP BY month
ORDER BY month DESC
LIMIT 24;

-- Q8. Crime trade-off: crimes per ward in the latest 12 months in the
--     crime_monthly table, to join to Q2's affordability ranking
SELECT ward_code, COUNT(*) AS crime_rows, SUM(crime_count) AS total_crimes
FROM crime_monthly
WHERE ward_code IS NOT NULL
  AND month >= strftime('%Y-%m', date('now', 'start of month', '-11 months'))
GROUP BY ward_code
ORDER BY total_crimes DESC;
