-- Birmingham housing affordability — schema
-- Works in SQLite (default, for the portfolio) and, with types adjusted,
-- in PostgreSQL. Run once, then load with src/clean_price_paid.py.
-- Price Paid columns (no header in the raw file — see clean_price_paid.py):
--   transaction_id, price, date_of_transfer, postcode, property_type,
--   new_build, duration, paon, saon, street, locality, town, district,
--   county, ppd_category, record_status

CREATE TABLE IF NOT EXISTS wards (
    ward_code       TEXT PRIMARY KEY,
    ward_name       TEXT NOT NULL,
    local_authority TEXT NOT NULL DEFAULT 'Birmingham'
);

CREATE TABLE IF NOT EXISTS properties (
    transaction_id   TEXT PRIMARY KEY,
    price            INTEGER NOT NULL CHECK (price > 0),
    date_of_transfer DATE NOT NULL,
    postcode         TEXT NOT NULL,
    postcode_district TEXT,
    ward_code        TEXT REFERENCES wards (ward_code),
    property_type    TEXT CHECK (property_type IN ('D', 'S', 'T', 'F', 'O')),
    -- D detached, S semi-detached, T terraced, F flat/maisonette, O other
    new_build        TEXT CHECK (new_build IN ('Y', 'N')),
    duration         TEXT CHECK (duration IN ('F', 'L')),
    -- F freehold, L leasehold
    town             TEXT,
    district         TEXT,
    ppd_category     TEXT CHECK (ppd_category IN ('A', 'B'))
    -- A standard sale, B additional (e.g. repossession) — analyse A only by default
);

CREATE INDEX IF NOT EXISTS idx_properties_postcode
    ON properties (postcode);
CREATE INDEX IF NOT EXISTS idx_properties_date_ward
    ON properties (date_of_transfer, ward_code);
CREATE INDEX IF NOT EXISTS idx_properties_ward_price
    ON properties (ward_code, price);

CREATE TABLE IF NOT EXISTS earnings (
    area            TEXT NOT NULL,   -- e.g. 'Birmingham (residents)'
    geography       TEXT NOT NULL,   -- 'resident' or 'workplace'
    year            INTEGER NOT NULL,
    median_full_time_annual_pay_gbp INTEGER NOT NULL,
    source          TEXT NOT NULL DEFAULT 'ONS ASHE',
    PRIMARY KEY (area, geography, year)
);
-- Seed with the verified 2025 figures (April 2025, provisional):
-- INSERT INTO earnings VALUES ('Birmingham', 'resident', 2025, 35989, 'ONS ASHE Table 8.7a');
-- INSERT INTO earnings VALUES ('Birmingham', 'workplace', 2025, 38556, 'ONS ASHE Table 7.7a');

CREATE TABLE IF NOT EXISTS crime_monthly (
    lsoa_code   TEXT NOT NULL,
    lsoa_name   TEXT,
    ward_code   TEXT REFERENCES wards (ward_code),
    month       TEXT NOT NULL,       -- YYYY-MM
    crime_type  TEXT NOT NULL,
    crime_count INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (lsoa_code, month, crime_type)
);

CREATE INDEX IF NOT EXISTS idx_crime_ward_month
    ON crime_monthly (ward_code, month);
