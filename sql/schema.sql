
-- ============================================================
-- Project: Financial Health & Early Warning System
-- File: schema.sql
-- Database: SQLite
-- Purpose: Create the financial analytics database schema
-- Currency: USD
-- ============================================================

PRAGMA foreign_keys = ON;


-- ============================================================
-- 1. COMPANIES TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS companies (

    ticker TEXT PRIMARY KEY NOT NULL,
    company_name TEXT NOT NULL,
    currency TEXT NOT NULL DEFAULT 'USD',

    CHECK (currency = 'USD')

) STRICT;


-- ============================================================
-- 2. INCOME STATEMENTS TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS income_statements (

    ticker TEXT NOT NULL,
    fiscal_year INTEGER NOT NULL,
    fiscal_year_end TEXT NOT NULL,

    revenue INTEGER NOT NULL,
    cost_of_revenue INTEGER NOT NULL,
    gross_profit INTEGER NOT NULL,
    operating_expenses INTEGER NOT NULL,
    operating_income INTEGER NOT NULL,
    net_income INTEGER NOT NULL,

    PRIMARY KEY (ticker, fiscal_year),

    FOREIGN KEY (ticker)
        REFERENCES companies(ticker),

    CHECK (fiscal_year BETWEEN 1900 AND 2100),
    CHECK (revenue > 0),
    CHECK (cost_of_revenue >= 0)

) STRICT;


-- ============================================================
-- 3. BALANCE SHEETS TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS balance_sheets (

    ticker TEXT NOT NULL,
    fiscal_year INTEGER NOT NULL,
    fiscal_year_end TEXT NOT NULL,

    total_assets INTEGER NOT NULL,
    total_liabilities INTEGER NOT NULL,
    shareholders_equity INTEGER NOT NULL,
    current_assets INTEGER NOT NULL,
    current_liabilities INTEGER NOT NULL,
    cash_and_equivalents INTEGER NOT NULL,
    short_term_debt INTEGER NOT NULL,
    long_term_debt INTEGER NOT NULL,
    retained_earnings INTEGER NOT NULL,

    PRIMARY KEY (ticker, fiscal_year),

    FOREIGN KEY (ticker)
        REFERENCES companies(ticker),

    CHECK (fiscal_year BETWEEN 1900 AND 2100),
    CHECK (total_assets > 0),
    CHECK (total_liabilities >= 0),
    CHECK (current_assets >= 0),
    CHECK (current_liabilities >= 0),
    CHECK (cash_and_equivalents >= 0),
    CHECK (short_term_debt >= 0),
    CHECK (long_term_debt >= 0),
    CHECK (current_assets <= total_assets),
    CHECK (current_liabilities <= total_liabilities),
    CHECK (cash_and_equivalents <= current_assets)

) STRICT;


-- ============================================================
-- 4. CASH FLOW STATEMENTS TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS cash_flow_statements (

    ticker TEXT NOT NULL,
    fiscal_year INTEGER NOT NULL,
    fiscal_year_end TEXT NOT NULL,

    operating_cash_flow INTEGER NOT NULL,
    investing_cash_flow INTEGER NOT NULL,
    financing_cash_flow INTEGER NOT NULL,
    capital_expenditure INTEGER NOT NULL,
    free_cash_flow INTEGER NOT NULL,

    PRIMARY KEY (ticker, fiscal_year),

    FOREIGN KEY (ticker)
        REFERENCES companies(ticker),

    CHECK (fiscal_year BETWEEN 1900 AND 2100),
    CHECK (capital_expenditure >= 0),
    CHECK (
        free_cash_flow =
        operating_cash_flow - capital_expenditure
    )

) STRICT;


-- ============================================================
-- 5. DATA QUALITY NOTES TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS data_quality_notes (

    note_id INTEGER PRIMARY KEY,

    ticker TEXT,
    fiscal_year INTEGER,
    metric TEXT NOT NULL,
    status TEXT NOT NULL,
    note TEXT NOT NULL,
    source TEXT,

    FOREIGN KEY (ticker)
        REFERENCES companies(ticker),

    CHECK (
        fiscal_year IS NULL
        OR fiscal_year BETWEEN 1900 AND 2100
    )

) STRICT;


-- ============================================================
-- 6. VALIDATION RESULTS TABLE
-- ============================================================

CREATE TABLE IF NOT EXISTS validation_results (

    validation_id INTEGER PRIMARY KEY,

    ticker TEXT,
    fiscal_year INTEGER,
    check_name TEXT NOT NULL,
    status TEXT NOT NULL,
    details TEXT,

    FOREIGN KEY (ticker)
        REFERENCES companies(ticker),

    CHECK (status IN ('PASS', 'WARNING', 'FAIL')),

    CHECK (
        fiscal_year IS NULL
        OR fiscal_year BETWEEN 1900 AND 2100
    )

) STRICT;


-- ============================================================
-- 7. DATABASE INDEXES
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_income_fiscal_year
ON income_statements(fiscal_year);

CREATE INDEX IF NOT EXISTS idx_balance_fiscal_year
ON balance_sheets(fiscal_year);

CREATE INDEX IF NOT EXISTS idx_cash_flow_fiscal_year
ON cash_flow_statements(fiscal_year);

CREATE INDEX IF NOT EXISTS idx_quality_ticker_year
ON data_quality_notes(ticker, fiscal_year);

CREATE INDEX IF NOT EXISTS idx_validation_status
ON validation_results(status);

CREATE INDEX IF NOT EXISTS idx_validation_ticker_year
ON validation_results(ticker, fiscal_year);


-- ============================================================
-- END OF DATABASE SCHEMA
-- ============================================================
