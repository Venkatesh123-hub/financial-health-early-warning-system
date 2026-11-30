
-- ============================================================
-- Project: Financial Health & Early Warning System
-- File: analytical_queries.sql
-- Database: SQLite
-- Purpose: Financial analysis and peer benchmarking
-- Financial period: 2021-2025
-- Currency: USD
-- ============================================================


-- ============================================================
-- QUERY 01: COMPANY FINANCIAL OVERVIEW
-- ============================================================

SELECT
    c.ticker,
    c.company_name,
    i.fiscal_year,
    i.fiscal_year_end,
    c.currency,
    ROUND(i.revenue / 1000000000.0, 2)
        AS revenue_billions,
    ROUND(i.net_income / 1000000000.0, 2)
        AS net_income_billions
FROM companies AS c
JOIN income_statements AS i
    ON c.ticker = i.ticker
ORDER BY c.ticker, i.fiscal_year;


-- ============================================================
-- QUERY 02: ANNUAL REVENUE TRENDS
-- ============================================================

SELECT
    ticker,
    fiscal_year,
    ROUND(revenue / 1000000000.0, 2)
        AS revenue_billions
FROM income_statements
ORDER BY ticker, fiscal_year;


-- ============================================================
-- QUERY 03: YEAR-OVER-YEAR REVENUE GROWTH
-- ============================================================

WITH revenue_history AS (

    SELECT
        ticker,
        fiscal_year,
        revenue,

        LAG(revenue) OVER (
            PARTITION BY ticker
            ORDER BY fiscal_year
        ) AS previous_revenue

    FROM income_statements

)

SELECT
    ticker,
    fiscal_year,

    ROUND(revenue / 1000000000.0, 2)
        AS revenue_billions,

    ROUND(previous_revenue / 1000000000.0, 2)
        AS previous_revenue_billions,

    ROUND(
        100.0 * (revenue - previous_revenue)
        / NULLIF(previous_revenue, 0),
        2
    ) AS revenue_growth_pct

FROM revenue_history
ORDER BY ticker, fiscal_year;


-- ============================================================
-- QUERY 04: COMPOUND ANNUAL GROWTH RATE (CAGR)
-- ============================================================

WITH revenue_period AS (

    SELECT
        ticker,

        MAX(
            CASE WHEN fiscal_year = 2021
            THEN revenue END
        ) AS starting_revenue,

        MAX(
            CASE WHEN fiscal_year = 2025
            THEN revenue END
        ) AS ending_revenue

    FROM income_statements
    GROUP BY ticker

)

SELECT
    ticker,

    ROUND(starting_revenue / 1000000000.0, 2)
        AS starting_revenue_billions,

    ROUND(ending_revenue / 1000000000.0, 2)
        AS ending_revenue_billions,

    ROUND(
        (
            POWER(
                1.0 * ending_revenue
                / NULLIF(starting_revenue, 0),
                1.0 / 4
            ) - 1
        ) * 100,
        2
    ) AS revenue_cagr_pct

FROM revenue_period
ORDER BY revenue_cagr_pct DESC;


-- ============================================================
-- QUERY 05: GROSS PROFIT MARGIN
-- ============================================================

SELECT
    ticker,
    fiscal_year,

    ROUND(gross_profit / 1000000000.0, 2)
        AS gross_profit_billions,

    ROUND(
        100.0 * gross_profit
        / NULLIF(revenue, 0),
        2
    ) AS gross_profit_margin_pct

FROM income_statements
ORDER BY ticker, fiscal_year;


-- ============================================================
-- QUERY 06: OPERATING PROFIT MARGIN
-- ============================================================

SELECT
    ticker,
    fiscal_year,

    ROUND(operating_income / 1000000000.0, 2)
        AS operating_income_billions,

    ROUND(
        100.0 * operating_income
        / NULLIF(revenue, 0),
        2
    ) AS operating_margin_pct

FROM income_statements
ORDER BY ticker, fiscal_year;


-- ============================================================
-- QUERY 07: NET PROFIT MARGIN
-- ============================================================

SELECT
    ticker,
    fiscal_year,

    ROUND(net_income / 1000000000.0, 2)
        AS net_income_billions,

    ROUND(
        100.0 * net_income
        / NULLIF(revenue, 0),
        2
    ) AS net_profit_margin_pct

FROM income_statements
ORDER BY ticker, fiscal_year;


-- ============================================================
-- QUERY 08: CURRENT RATIO
-- ============================================================

SELECT
    c.company_name,
    b.ticker,
    b.fiscal_year,

    ROUND(
        1.0 * b.current_assets
        / NULLIF(b.current_liabilities, 0),
        2
    ) AS current_ratio

FROM balance_sheets AS b

JOIN companies AS c
    ON b.ticker = c.ticker

ORDER BY b.ticker, b.fiscal_year;


-- ============================================================
-- QUERY 09: WORKING CAPITAL ANALYSIS
-- ============================================================

SELECT
    ticker,
    fiscal_year,

    ROUND(current_assets / 1000000000.0, 2)
        AS current_assets_billions,

    ROUND(current_liabilities / 1000000000.0, 2)
        AS current_liabilities_billions,

    ROUND(
        (current_assets - current_liabilities)
        / 1000000000.0,
        2
    ) AS working_capital_billions,

    CASE
        WHEN current_assets > current_liabilities
            THEN 'Positive Working Capital'

        WHEN current_assets = current_liabilities
            THEN 'Neutral Working Capital'

        ELSE 'Negative Working Capital'

    END AS working_capital_status

FROM balance_sheets
ORDER BY ticker, fiscal_year;


-- ============================================================
-- QUERY 10: DEBT-TO-EQUITY RATIO
-- Debt definition excludes finance leases.
-- Results remain provisional pending source review.
-- ============================================================

SELECT
    b.ticker,
    c.company_name,
    b.fiscal_year,

    ROUND(
        (b.short_term_debt + b.long_term_debt)
        / 1000000000.0,
        2
    ) AS total_debt_billions,

    ROUND(
        b.shareholders_equity / 1000000000.0,
        2
    ) AS equity_billions,

    CASE
        WHEN b.shareholders_equity > 0

        THEN ROUND(
            1.0 * (
                b.short_term_debt
                + b.long_term_debt
            ) / b.shareholders_equity,
            2
        )

        ELSE NULL

    END AS debt_to_equity_ratio,

    CASE

        WHEN EXISTS (
            SELECT 1
            FROM validation_results AS v
            WHERE v.ticker = b.ticker
              AND v.fiscal_year = b.fiscal_year
              AND v.status = 'WARNING'
              AND v.check_name = 'Debt Source Verification'
        )
            THEN 'Provisional - Source Verification Required'

        WHEN EXISTS (
            SELECT 1
            FROM validation_results AS v
            WHERE v.status = 'WARNING'
              AND v.check_name =
                  'Cross-Company Debt Definition Review'
        )
            THEN 'Debt Definition Review Required'

        ELSE 'No Recorded Debt Warning'

    END AS data_quality_status

FROM balance_sheets AS b

JOIN companies AS c
    ON b.ticker = c.ticker

ORDER BY b.ticker, b.fiscal_year;


-- ============================================================
-- QUERY 11: DEBT-TO-ASSETS RATIO
-- ============================================================

SELECT
    b.ticker,
    b.fiscal_year,

    ROUND(
        100.0 * (
            b.short_term_debt
            + b.long_term_debt
        ) / NULLIF(b.total_assets, 0),
        2
    ) AS debt_to_assets_pct,

    CASE

        WHEN EXISTS (
            SELECT 1
            FROM validation_results AS v
            WHERE v.ticker = b.ticker
              AND v.fiscal_year = b.fiscal_year
              AND v.status = 'WARNING'
              AND v.check_name = 'Debt Source Verification'
        )
            THEN 'Provisional - Source Verification Required'

        WHEN EXISTS (
            SELECT 1
            FROM validation_results AS v
            WHERE v.status = 'WARNING'
              AND v.check_name =
                  'Cross-Company Debt Definition Review'
        )
            THEN 'Debt Definition Review Required'

        ELSE 'No Recorded Debt Warning'

    END AS data_quality_status

FROM balance_sheets AS b
ORDER BY b.ticker, b.fiscal_year;


-- ============================================================
-- QUERY 12: RETURN ON ASSETS (ROA)
-- Uses average beginning and ending total assets.
-- ============================================================

WITH asset_history AS (

    SELECT
        ticker,
        fiscal_year,
        total_assets,

        LAG(total_assets) OVER (
            PARTITION BY ticker
            ORDER BY fiscal_year
        ) AS previous_assets

    FROM balance_sheets

)

SELECT
    i.ticker,
    i.fiscal_year,

    ROUND(
        (a.total_assets + a.previous_assets)
        / 2.0 / 1000000000.0,
        2
    ) AS average_assets_billions,

    ROUND(
        100.0 * i.net_income
        / NULLIF(
            (a.total_assets + a.previous_assets)
            / 2.0,
            0
        ),
        2
    ) AS return_on_assets_pct

FROM income_statements AS i

JOIN asset_history AS a
    ON i.ticker = a.ticker
    AND i.fiscal_year = a.fiscal_year

ORDER BY i.ticker, i.fiscal_year;


-- ============================================================
-- QUERY 13: RETURN ON EQUITY (ROE)
-- Uses average beginning and ending shareholders' equity.
-- ============================================================

WITH equity_history AS (

    SELECT
        ticker,
        fiscal_year,
        shareholders_equity,

        LAG(shareholders_equity) OVER (
            PARTITION BY ticker
            ORDER BY fiscal_year
        ) AS previous_equity

    FROM balance_sheets

)

SELECT
    i.ticker,
    i.fiscal_year,

    ROUND(
        (
            e.shareholders_equity
            + e.previous_equity
        ) / 2.0 / 1000000000.0,
        2
    ) AS average_equity_billions,

    CASE

        WHEN (
            e.shareholders_equity
            + e.previous_equity
        ) / 2.0 > 0

        THEN ROUND(
            100.0 * i.net_income
            / (
                (
                    e.shareholders_equity
                    + e.previous_equity
                ) / 2.0
            ),
            2
        )

        ELSE NULL

    END AS return_on_equity_pct

FROM income_statements AS i

JOIN equity_history AS e
    ON i.ticker = e.ticker
    AND i.fiscal_year = e.fiscal_year

ORDER BY i.ticker, i.fiscal_year;


-- ============================================================
-- QUERY 14: FREE CASH FLOW ANALYSIS
-- ============================================================

SELECT
    ticker,
    fiscal_year,

    ROUND(
        operating_cash_flow / 1000000000.0,
        2
    ) AS operating_cash_flow_billions,

    ROUND(
        capital_expenditure / 1000000000.0,
        2
    ) AS capital_expenditure_billions,

    ROUND(
        free_cash_flow / 1000000000.0,
        2
    ) AS free_cash_flow_billions,

    CASE

        WHEN free_cash_flow > 0
            THEN 'Positive Free Cash Flow'

        WHEN free_cash_flow = 0
            THEN 'Neutral Free Cash Flow'

        ELSE 'Negative Free Cash Flow'

    END AS cash_flow_status

FROM cash_flow_statements
ORDER BY ticker, fiscal_year;


-- ============================================================
-- QUERY 15: FREE CASH FLOW GROWTH
-- Growth percentage is reported only for positive prior FCF.
-- ============================================================

WITH cash_flow_history AS (

    SELECT
        ticker,
        fiscal_year,
        free_cash_flow,

        LAG(free_cash_flow) OVER (
            PARTITION BY ticker
            ORDER BY fiscal_year
        ) AS previous_free_cash_flow

    FROM cash_flow_statements

)

SELECT
    ticker,
    fiscal_year,

    ROUND(free_cash_flow / 1000000000.0, 2)
        AS free_cash_flow_billions,

    ROUND(
        previous_free_cash_flow / 1000000000.0,
        2
    ) AS previous_fcf_billions,

    CASE

        WHEN previous_free_cash_flow > 0

        THEN ROUND(
            100.0 * (
                free_cash_flow
                - previous_free_cash_flow
            ) / previous_free_cash_flow,
            2
        )

        ELSE NULL

    END AS fcf_growth_pct

FROM cash_flow_history
ORDER BY ticker, fiscal_year;


-- ============================================================
-- QUERY 16: PEER BENCHMARKING
-- Rank companies within each fiscal year.
-- Fiscal year-end dates differ between companies.
-- ============================================================

SELECT
    ticker,
    fiscal_year,
    fiscal_year_end,

    ROUND(revenue / 1000000000.0, 2)
        AS revenue_billions,

    ROUND(
        100.0 * net_income
        / NULLIF(revenue, 0),
        2
    ) AS net_profit_margin_pct,

    RANK() OVER (
        PARTITION BY fiscal_year
        ORDER BY revenue DESC
    ) AS revenue_rank,

    RANK() OVER (
        PARTITION BY fiscal_year
        ORDER BY
            1.0 * net_income
            / NULLIF(revenue, 0) DESC
    ) AS profitability_rank

FROM income_statements

ORDER BY fiscal_year, revenue_rank;


-- ============================================================
-- QUERY 17: CONSOLIDATED FINANCIAL PERFORMANCE
-- Combines all three financial statements.
-- ============================================================

SELECT
    c.ticker,
    c.company_name,
    i.fiscal_year,
    i.fiscal_year_end,

    ROUND(i.revenue / 1000000000.0, 2)
        AS revenue_billions,

    ROUND(i.net_income / 1000000000.0, 2)
        AS net_income_billions,

    ROUND(b.total_assets / 1000000000.0, 2)
        AS total_assets_billions,

    ROUND(
        b.shareholders_equity / 1000000000.0,
        2
    ) AS equity_billions,

    ROUND(
        f.operating_cash_flow / 1000000000.0,
        2
    ) AS operating_cash_flow_billions,

    ROUND(f.free_cash_flow / 1000000000.0, 2)
        AS free_cash_flow_billions,

    ROUND(
        100.0 * i.net_income
        / NULLIF(i.revenue, 0),
        2
    ) AS net_profit_margin_pct,

    ROUND(
        1.0 * b.current_assets
        / NULLIF(b.current_liabilities, 0),
        2
    ) AS current_ratio

FROM companies AS c

JOIN income_statements AS i
    ON c.ticker = i.ticker

JOIN balance_sheets AS b
    ON i.ticker = b.ticker
    AND i.fiscal_year = b.fiscal_year
    AND i.fiscal_year_end = b.fiscal_year_end

JOIN cash_flow_statements AS f
    ON i.ticker = f.ticker
    AND i.fiscal_year = f.fiscal_year
    AND i.fiscal_year_end = f.fiscal_year_end

ORDER BY c.ticker, i.fiscal_year;


-- ============================================================
-- QUERY 18: DATA QUALITY AND VERIFICATION WARNINGS
-- ============================================================

SELECT
    COALESCE(ticker, 'ALL') AS ticker,

    COALESCE(
        CAST(fiscal_year AS TEXT),
        'ALL'
    ) AS fiscal_year,

    check_name AS warning_type,

    status,
    details,

    CASE

        WHEN check_name = 'Debt Source Verification'
            THEN 'Review Original Financial Statements'

        WHEN check_name =
            'Cross-Company Debt Definition Review'
            THEN 'Verify Consistent Debt Definitions'

        ELSE 'Investigate Data Quality Issue'

    END AS recommended_action

FROM validation_results

WHERE status IN ('WARNING', 'FAIL')

ORDER BY ticker, fiscal_year;


-- ============================================================
-- END OF FINANCIAL ANALYTICAL QUERIES
-- ============================================================
