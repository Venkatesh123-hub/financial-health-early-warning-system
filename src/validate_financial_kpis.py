
"""
Project: Financial Health & Early Warning System
File: validate_financial_kpis.py

Purpose:
    Independently validate financial KPI calculations,
    reconcile Python results against SQL reports,
    verify historical NULL values and financial relationships,
    and preserve financial source warnings.
"""

import csv
import math
import sqlite3

from collections import Counter
from contextlib import closing
from decimal import Decimal, localcontext
from pathlib import Path

from kpi_config import (
    START_YEAR,
    END_YEAR,
    CURRENCY,
    COMPANIES,
    KPI_COLUMNS,
    KPI_DEFINITIONS,
    HISTORICAL_KPIS,
    PERIOD_END_KPIS,
    DEBT_SENSITIVE_KPIS,
    SQL_VALIDATION_MAP,
    SQL_BILLION_SCALE_KPIS,
    ROUNDING_TOLERANCE,
    validate_configuration,
)

from financial_metrics import FISCAL_YEAR_ENDS


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = (
    BASE_DIR / "database" / "financial_health.db"
)

KPI_DIR = BASE_DIR / "data" / "kpi"

ANALYTICS_DIR = BASE_DIR / "data" / "analytics"

KPI_PATH = KPI_DIR / "financial_kpis.csv"

DICTIONARY_PATH = KPI_DIR / "kpi_data_dictionary.csv"

SUMMARY_PATH = KPI_DIR / "kpi_calculation_summary.csv"

QUALITY_PATH = KPI_DIR / "kpi_data_quality.csv"

VALIDATION_PATH = KPI_DIR / "kpi_validation_report.csv"

EXPECTED_KEYS = {
    (ticker, year)
    for ticker in COMPANIES
    for year in range(START_YEAR, END_YEAR + 1)
}

EXPECTED_WARNING_KEYS = {
    ("MSFT", 2021, "Debt Source Verification"),
    ("MSFT", 2022, "Debt Source Verification"),
    ("GOOGL", 2021, "Debt Source Verification"),
    ("GOOGL", 2022, "Debt Source Verification"),
    (None, None, "Cross-Company Debt Definition Review"),
}

EXPECTED_COLUMNS = [
    "ticker",
    "company_name",
    "fiscal_year",
    "fiscal_year_end",
    "currency",
    *KPI_COLUMNS,
    "debt_data_quality_status",
    "source_warning_count",
    "financial_data_status",
]

RESULTS = []


# ============================================================
# 2. VALIDATION REPORT HELPER
# ============================================================

def record_check(
    category,
    check_name,
    passed,
    details="",
    ticker="ALL",
    fiscal_year="ALL",
):

    RESULTS.append({
        "category": category,
        "ticker": ticker,
        "fiscal_year": fiscal_year,
        "check_name": check_name,
        "status": "PASS" if passed else "FAIL",
        "details": details,
    })


def record_warning(
    check_name,
    details,
    ticker="ALL",
    fiscal_year="ALL",
):

    RESULTS.append({
        "category": "Financial Source Warnings",
        "ticker": ticker,
        "fiscal_year": fiscal_year,
        "check_name": check_name,
        "status": "WARNING",
        "details": details,
    })


# ============================================================
# 3. CSV AND NUMERIC HELPERS
# ============================================================

def read_csv(path):

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        rows = list(reader)

        columns = reader.fieldnames or []

    return rows, columns


def decimal_value(value):

    if value is None:
        return None

    if str(value).strip() == "":
        return None

    result = Decimal(str(value))

    if not result.is_finite():

        raise ValueError(
            f"Non-finite numeric value: {value}"
        )

    return result


def compare_values(
    actual,
    expected,
    tolerance=Decimal("0.00000001"),
):

    actual = decimal_value(actual)

    expected = decimal_value(expected)

    if actual is None or expected is None:

        return actual is None and expected is None

    return abs(actual - expected) <= tolerance


def ratio(numerator, denominator, percentage=False):

    if numerator is None or denominator is None:
        return None

    if denominator <= 0:
        return None

    result = numerator / denominator

    if percentage:
        result *= Decimal(100)

    return result


def growth(current, previous):

    if current is None or previous is None:
        return None

    if previous <= 0:
        return None

    return (
        current / previous - Decimal(1)
    ) * Decimal(100)


def average(current, previous):

    if current is None or previous is None:
        return None

    return (current + previous) / Decimal(2)


def row_key(row):

    return (
        row["ticker"],
        int(row["fiscal_year"])
    )


# ============================================================
# 4. REQUIRED FILE VALIDATION
# ============================================================

def validate_required_files():

    paths = [
        DATABASE_PATH,
        KPI_PATH,
        DICTIONARY_PATH,
        SUMMARY_PATH,
        QUALITY_PATH,
    ]

    paths.extend(
        ANALYTICS_DIR / filename
        for filename in sorted({
            mapping[0]
            for mapping in SQL_VALIDATION_MAP.values()
        })
    )

    missing = []

    for path in paths:

        exists = path.is_file()

        relative_path = (
            path.relative_to(BASE_DIR).as_posix()
        )

        record_check(
            "Project Files",
            "Required File Exists",
            exists,
            relative_path,
        )

        if not exists:
            missing.append(relative_path)

    if missing:

        raise FileNotFoundError(
            "Missing required files: "
            + ", ".join(missing)
        )


# ============================================================
# 5. INDEPENDENT DATABASE EXTRACTION
# ============================================================

def load_database_data():

    uri = (
        DATABASE_PATH.resolve().as_uri()
        + "?mode=ro"
    )

    with closing(
        sqlite3.connect(uri, uri=True)
    ) as connection:

        connection.row_factory = sqlite3.Row

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        connection.execute(
            "PRAGMA query_only = ON"
        )

        connection.execute("BEGIN")

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        record_check(
            "Database Integrity",
            "SQLite Integrity",
            integrity == "ok",
            integrity,
        )

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        record_check(
            "Database Integrity",
            "Foreign Key Integrity",
            not violations,
            f"Violations: {len(violations)}",
        )

        financial_rows = connection.execute(
            """
            SELECT
                c.ticker,
                c.company_name,
                c.currency,
                i.fiscal_year,
                i.fiscal_year_end,

                i.revenue,
                i.cost_of_revenue,
                i.gross_profit,
                i.operating_expenses,
                i.operating_income,
                i.net_income,

                b.total_assets,
                b.total_liabilities,
                b.shareholders_equity,
                b.current_assets,
                b.current_liabilities,
                b.cash_and_equivalents,
                b.short_term_debt,
                b.long_term_debt,

                f.operating_cash_flow,
                f.capital_expenditure,
                f.free_cash_flow

            FROM companies c

            JOIN income_statements i
                ON c.ticker = i.ticker

            JOIN balance_sheets b
                ON i.ticker = b.ticker
                AND i.fiscal_year = b.fiscal_year
                AND i.fiscal_year_end = b.fiscal_year_end

            JOIN cash_flow_statements f
                ON i.ticker = f.ticker
                AND i.fiscal_year = f.fiscal_year
                AND i.fiscal_year_end = f.fiscal_year_end

            ORDER BY c.ticker, i.fiscal_year
            """
        ).fetchall()

        warnings = connection.execute(
            """
            SELECT
                ticker,
                fiscal_year,
                check_name,
                status,
                details
            FROM validation_results
            WHERE status IN ('WARNING', 'FAIL')
            ORDER BY validation_id
            """
        ).fetchall()

        connection.rollback()

    source = {
        (row["ticker"], row["fiscal_year"]): dict(row)
        for row in financial_rows
    }

    record_check(
        "Database Integrity",
        "Source Company-Year Coverage",
        set(source) == EXPECTED_KEYS
        and len(financial_rows) == len(EXPECTED_KEYS),
        f"Source records: {len(financial_rows)}",
    )

    warnings = [dict(row) for row in warnings]

    record_check(
        "Database Integrity",
        "No Source Validation Failures",
        not any(
            row["status"] == "FAIL"
            for row in warnings
        ),
    )

    return source, warnings


# ============================================================
# 6. KPI DATASET STRUCTURE
# ============================================================

def validate_dataset_structure(rows, columns):

    record_check(
        "Dataset Structure",
        "Column Structure",
        columns == EXPECTED_COLUMNS,
        f"Actual columns: {len(columns)}",
    )

    record_check(
        "Dataset Structure",
        "Record Count",
        len(rows) == len(EXPECTED_KEYS),
        f"Actual records: {len(rows)}",
    )

    keys = [row_key(row) for row in rows]

    record_check(
        "Dataset Structure",
        "Unique Company-Year Records",
        len(keys) == len(set(keys)),
    )

    record_check(
        "Dataset Structure",
        "Complete Company-Year Coverage",
        set(keys) == EXPECTED_KEYS,
    )

    for row in rows:

        ticker, year = row_key(row)

        metadata_valid = (
            row["company_name"] == COMPANIES[ticker]
            and row["currency"] == CURRENCY
            and row["fiscal_year_end"]
            == FISCAL_YEAR_ENDS[ticker][year]
        )

        record_check(
            "Dataset Structure",
            "Company-Year Metadata",
            metadata_valid,
            ticker=ticker,
            fiscal_year=year,
        )

    return {
        row_key(row): row
        for row in rows
    }


# ============================================================
# 7. INDEPENDENT FINANCIAL FORMULAS
# ============================================================

def independently_calculate(
    current,
    previous,
    beginning,
    year,
):

    def value(row, metric):

        if row is None:
            return None

        return decimal_value(row[metric])

    revenue = value(current, "revenue")

    net_income = value(current, "net_income")

    operating_income = value(
        current,
        "operating_income"
    )

    assets = value(current, "total_assets")

    equity = value(current, "shareholders_equity")

    liabilities = value(
        current,
        "total_liabilities"
    )

    current_assets = value(
        current,
        "current_assets"
    )

    current_liabilities = value(
        current,
        "current_liabilities"
    )

    operating_cash_flow = value(
        current,
        "operating_cash_flow"
    )

    capex = value(
        current,
        "capital_expenditure"
    )

    debt = (
        value(current, "short_term_debt")
        + value(current, "long_term_debt")
    )

    working_capital = (
        current_assets - current_liabilities
    )

    free_cash_flow = operating_cash_flow - capex

    previous_fcf = None

    if previous is not None:

        previous_fcf = (
            value(previous, "operating_cash_flow")
            - value(previous, "capital_expenditure")
        )

    average_assets = average(
        assets,
        value(previous, "total_assets")
    )

    average_equity = average(
        equity,
        value(previous, "shareholders_equity")
    )

    revenue_cagr = None

    if year == END_YEAR:

        initial_revenue = value(
            beginning,
            "revenue"
        )

        if (
            initial_revenue is not None
            and initial_revenue > 0
            and revenue > 0
        ):

            periods = Decimal(
                END_YEAR - START_YEAR
            )

            with localcontext() as context:

                context.prec = 40

                revenue_cagr = (
                    (
                        revenue / initial_revenue
                    ) ** (Decimal(1) / periods)
                    - Decimal(1)
                ) * Decimal(100)

    return {

        # Growth

        "revenue_growth_yoy": growth(
            revenue,
            value(previous, "revenue")
        ),

        "net_income_growth_yoy": growth(
            net_income,
            value(previous, "net_income")
        ),

        "operating_income_growth_yoy": growth(
            operating_income,
            value(previous, "operating_income")
        ),

        "revenue_cagr": revenue_cagr,

        "total_assets_growth_yoy": growth(
            assets,
            value(previous, "total_assets")
        ),

        # Profitability

        "gross_profit_margin": ratio(
            value(current, "gross_profit"),
            revenue,
            True
        ),

        "operating_profit_margin": ratio(
            operating_income,
            revenue,
            True
        ),

        "net_profit_margin": ratio(
            net_income,
            revenue,
            True
        ),

        "return_on_assets": ratio(
            net_income,
            average_assets,
            True
        ),

        "return_on_equity": ratio(
            net_income,
            average_equity,
            True
        ),

        # Liquidity

        "current_ratio": ratio(
            current_assets,
            current_liabilities
        ),

        "cash_ratio": ratio(
            value(current, "cash_and_equivalents"),
            current_liabilities
        ),

        "working_capital": working_capital,

        "working_capital_to_revenue": ratio(
            working_capital,
            revenue,
            True
        ),

        "operating_cash_flow_ratio": ratio(
            operating_cash_flow,
            current_liabilities
        ),

        # Solvency

        "total_debt": debt,

        "debt_to_equity_ratio": ratio(
            debt,
            equity
        ),

        "debt_to_assets_ratio": ratio(
            debt,
            assets,
            True
        ),

        "liabilities_to_assets_ratio": ratio(
            liabilities,
            assets,
            True
        ),

        "equity_to_assets_ratio": ratio(
            equity,
            assets,
            True
        ),

        # Efficiency

        "asset_turnover_ratio": ratio(
            revenue,
            average_assets
        ),

        "equity_multiplier": (
            ratio(average_assets, average_equity)
            if average_assets is not None
            and average_assets > 0
            else None
        ),

        "operating_expense_ratio": ratio(
            value(current, "operating_expenses"),
            revenue,
            True
        ),

        "cost_of_revenue_ratio": ratio(
            value(current, "cost_of_revenue"),
            revenue,
            True
        ),

        # Cash Flow

        "free_cash_flow": free_cash_flow,

        "free_cash_flow_margin": ratio(
            free_cash_flow,
            revenue,
            True
        ),

        "operating_cash_flow_margin": ratio(
            operating_cash_flow,
            revenue,
            True
        ),

        "free_cash_flow_growth": growth(
            free_cash_flow,
            previous_fcf
        ),

        "capital_expenditure_to_revenue": ratio(
            capex,
            revenue,
            True
        ),

        "cash_conversion_ratio": ratio(
            operating_cash_flow,
            net_income
        ),
    }


def validate_financial_formulas(dataset, source):

    comparisons = 0

    for ticker, year in sorted(EXPECTED_KEYS):

        current = source[(ticker, year)]

        previous = source.get(
            (ticker, year - 1)
        )

        beginning = source.get(
            (ticker, START_YEAR)
        )

        expected = independently_calculate(
            current,
            previous,
            beginning,
            year
        )

        actual = dataset[(ticker, year)]

        for kpi in KPI_COLUMNS:

            tolerance = (
                Decimal(0)
                if KPI_DEFINITIONS[kpi]["unit"] == "USD"
                else Decimal("0.00000001")
            )

            passed = compare_values(
                actual[kpi],
                expected[kpi],
                tolerance
            )

            record_check(
                "Independent Financial Formulas",
                kpi,
                passed,
                (
                    f"Actual: {actual[kpi] or 'NULL'}; "
                    f"Expected: {expected[kpi]}"
                ),
                ticker,
                year,
            )

            comparisons += 1

    print(
        f"Independent KPI positions checked: "
        f"{comparisons}"
    )


# ============================================================
# 8. SQL CROSS-VALIDATION
# ============================================================

def validate_sql_reports(dataset):

    comparisons = 0

    tolerance = Decimal(
        str(ROUNDING_TOLERANCE)
    )

    for kpi, mapping in SQL_VALIDATION_MAP.items():

        filename, sql_column = mapping

        rows, columns = read_csv(
            ANALYTICS_DIR / filename
        )

        required_columns = {
            "ticker",
            sql_column
        }

        if kpi not in PERIOD_END_KPIS:

            required_columns.add("fiscal_year")

        record_check(
            "SQL Cross-Validation",
            f"{kpi}: Required SQL Columns",
            required_columns.issubset(columns),
            filename,
        )

        sql_lookup = {}

        for row in rows:

            year = (
                END_YEAR
                if kpi in PERIOD_END_KPIS
                else int(row["fiscal_year"])
            )

            key = (row["ticker"], year)

            if key in sql_lookup:

                raise ValueError(
                    f"Duplicate SQL key in {filename}"
                )

            sql_lookup[key] = row[sql_column]

        expected_keys = (
            {
                (ticker, END_YEAR)
                for ticker in COMPANIES
            }
            if kpi in PERIOD_END_KPIS
            else EXPECTED_KEYS
        )

        record_check(
            "SQL Cross-Validation",
            f"{kpi}: SQL Coverage",
            set(sql_lookup) == expected_keys,
            f"SQL records: {len(rows)}",
        )

        for key in sorted(expected_keys):

            ticker, year = key

            actual = decimal_value(
                dataset[key][kpi]
            )

            if (
                kpi in SQL_BILLION_SCALE_KPIS
                and actual is not None
            ):

                actual /= Decimal(1_000_000_000)

            expected = sql_lookup[key]

            passed = compare_values(
                actual,
                expected,
                tolerance
            )

            record_check(
                "SQL Cross-Validation",
                kpi,
                passed,
                (
                    f"Python: {actual}; "
                    f"SQL: {expected or 'NULL'}"
                ),
                ticker,
                year,
            )

            comparisons += 1

    print(f"SQL-mapped KPIs: {len(SQL_VALIDATION_MAP)}")

    print(f"SQL value comparisons: {comparisons}")


# ============================================================
# 9. HISTORICAL NULL VALIDATION
# ============================================================

def expected_null(kpi, year):

    return (
        (
            kpi in HISTORICAL_KPIS
            and year == START_YEAR
        )
        or
        (
            kpi in PERIOD_END_KPIS
            and year != END_YEAR
        )
    )


def validate_missing_values(dataset):

    null_count = 0

    expected_count = 0

    for (ticker, year), row in dataset.items():

        for kpi in KPI_COLUMNS:

            actual_null = (
                decimal_value(row[kpi]) is None
            )

            should_be_null = expected_null(
                kpi,
                year
            )

            null_count += int(actual_null)

            expected_count += int(should_be_null)

            record_check(
                "Historical NULL Validation",
                kpi,
                actual_null == should_be_null,
                (
                    f"Actual NULL: {actual_null}; "
                    f"Expected NULL: {should_be_null}"
                ),
                ticker,
                year,
            )

    record_check(
        "Historical NULL Validation",
        "Total Expected NULL Count",
        null_count == expected_count == 39,
        (
            f"Actual: {null_count}; "
            f"Expected: {expected_count}"
        ),
    )

    print(f"Expected NULL positions: {expected_count}")

    print(f"Actual NULL positions: {null_count}")


# ============================================================
# 10. FINANCIAL RELATIONSHIP CHECKS
# ============================================================

def validate_financial_relationships(dataset):

    tolerance = Decimal("0.000001")

    for (ticker, year), row in dataset.items():

        def kpi(name):

            return decimal_value(row[name])

        checks = [

            (
                "Gross Margin and Cost Ratio",
                kpi("gross_profit_margin")
                + kpi("cost_of_revenue_ratio"),
                Decimal(100),
            ),

            (
                "Operating Margin Reconciliation",
                kpi("gross_profit_margin")
                - kpi("operating_expense_ratio"),
                kpi("operating_profit_margin"),
            ),

            (
                "Free Cash Flow Margin Reconciliation",
                kpi("operating_cash_flow_margin")
                - kpi("capital_expenditure_to_revenue"),
                kpi("free_cash_flow_margin"),
            ),
        ]

        for name, actual, expected in checks:

            record_check(
                "Financial Relationships",
                name,
                compare_values(
                    actual,
                    expected,
                    tolerance
                ),
                f"Actual: {actual}; Expected: {expected}",
                ticker,
                year,
            )

        # The source accounting equation allows a
        # USD 1 million reconciliation tolerance.

        asset_composition = (
            kpi("liabilities_to_assets_ratio")
            + kpi("equity_to_assets_ratio")
        )

        record_check(
            "Financial Relationships",
            "Asset Financing Composition",
            compare_values(
                asset_composition,
                Decimal(100),
                Decimal("0.001")
            ),
            f"Combined percentage: {asset_composition}",
            ticker,
            year,
        )

        if year > START_YEAR:

            roa = kpi("return_on_assets")

            roe = kpi("return_on_equity")

            multiplier = kpi("equity_multiplier")

            turnover = kpi("asset_turnover_ratio")

            net_margin = kpi("net_profit_margin")

            if all(
                value is not None
                for value in (
                    roa,
                    roe,
                    multiplier,
                    turnover,
                    net_margin
                )
            ):

                record_check(
                    "Financial Relationships",
                    "DuPont Return on Assets",
                    compare_values(
                        net_margin * turnover,
                        roa,
                        tolerance
                    ),
                    ticker=ticker,
                    fiscal_year=year,
                )

                record_check(
                    "Financial Relationships",
                    "DuPont Return on Equity",
                    compare_values(
                        net_margin
                        * turnover
                        * multiplier,
                        roe,
                        tolerance
                    ),
                    ticker=ticker,
                    fiscal_year=year,
                )


# ============================================================
# 11. KPI DATA DICTIONARY VALIDATION
# ============================================================

def validate_dictionary():

    rows, _ = read_csv(DICTIONARY_PATH)

    keys = [row["kpi_key"] for row in rows]

    record_check(
        "KPI Data Dictionary",
        "Dictionary Coverage",
        len(rows) == len(KPI_COLUMNS)
        and set(keys) == set(KPI_COLUMNS),
        f"Dictionary rows: {len(rows)}",
    )

    for row in rows:

        key = row["kpi_key"]

        definition = KPI_DEFINITIONS[key]

        expected = {

            "kpi_name": definition["name"],

            "category": definition["category"],

            "formula": definition["formula"],

            "unit": definition["unit"],

            "dependencies": " | ".join(
                definition["dependencies"]
            ),

            "interpretation":
                definition["interpretation"],

            "direction": definition["direction"],

            "requires_previous_year":
                str(definition["requires_previous_year"]),

            "debt_sensitive":
                str(definition["debt_sensitive"]),

            "frequency": definition["frequency"],

            "calculation_rule":
                definition["calculation_rule"],
        }

        passed = all(
            row[field] == value
            for field, value in expected.items()
        )

        record_check(
            "KPI Data Dictionary",
            key,
            passed,
            "Dictionary metadata compared with configuration.",
        )


# ============================================================
# 12. KPI SUMMARY VALIDATION
# ============================================================

def validate_calculation_summary(dataset):

    rows, _ = read_csv(SUMMARY_PATH)

    keys = [row["kpi_key"] for row in rows]

    record_check(
        "Calculation Summary",
        "Summary Coverage",
        len(rows) == len(KPI_COLUMNS)
        and set(keys) == set(KPI_COLUMNS),
        f"Summary rows: {len(rows)}",
    )

    for row in rows:

        kpi = row["kpi_key"]

        total = len(dataset)

        populated = sum(
            decimal_value(record[kpi]) is not None
            for record in dataset.values()
        )

        expected_nulls = sum(
            expected_null(kpi, year)
            for _, year in dataset
        )

        unexpected_nulls = sum(
            decimal_value(record[kpi]) is None
            and not expected_null(kpi, year)
            for (_, year), record in dataset.items()
        )

        unexpected_populated = sum(
            decimal_value(record[kpi]) is not None
            and expected_null(kpi, year)
            for (_, year), record in dataset.items()
        )

        passed = (

            int(row["total_positions"]) == total

            and int(row["calculated_values"])
            == populated

            and int(row["null_values"])
            == total - populated

            and int(row["expected_null_values"])
            == expected_nulls

            and int(row["unexpected_null_values"])
            == unexpected_nulls

            and int(row["unexpected_populated_values"])
            == unexpected_populated

            and row["calculation_status"] == "PASS"

            and compare_values(
                row["availability_pct"],
                Decimal(populated)
                / Decimal(total)
                * Decimal(100)
            )
        )

        record_check(
            "Calculation Summary",
            kpi,
            passed,
            f"Calculated: {populated}; Total: {total}",
        )


# ============================================================
# 13. FINANCIAL WARNING VALIDATION
# ============================================================

def validate_warning_propagation(dataset, warnings):

    actual_warning_keys = {

        (
            warning["ticker"],
            warning["fiscal_year"],
            warning["check_name"],
        )

        for warning in warnings

        if warning["status"] == "WARNING"
    }

    record_check(
        "Warning Propagation",
        "Original Source Warning Coverage",
        actual_warning_keys == EXPECTED_WARNING_KEYS
        and len(warnings) == 5,
        f"Original warnings: {len(warnings)}",
    )

    quality_rows, _ = read_csv(QUALITY_PATH)

    status_counts = Counter(
        row["status"]
        for row in quality_rows
    )

    record_check(
        "Warning Propagation",
        "Quality Report Status Counts",
        status_counts == Counter({
            "EXPECTED_NULL": 39,
            "WARNING": 50,
        }),
        str(dict(status_counts)),
    )

    record_check(
        "Warning Propagation",
        "Quality Report Record Count",
        len(quality_rows) == 89,
        f"Actual rows: {len(quality_rows)}",
    )

    expected_null_keys = {

        (ticker, str(year), kpi)

        for ticker, year in EXPECTED_KEYS

        for kpi in KPI_COLUMNS

        if expected_null(kpi, year)
    }

    actual_null_keys = [

        (
            row["ticker"],
            row["fiscal_year"],
            row["kpi_key"],
        )

        for row in quality_rows

        if row["status"] == "EXPECTED_NULL"
    ]

    record_check(
        "Warning Propagation",
        "Expected NULL Quality Coverage",
        set(actual_null_keys) == expected_null_keys
        and len(actual_null_keys)
        == len(expected_null_keys),
    )

    expected_debt_keys = {

        (ticker, str(year), kpi)

        for ticker, year in EXPECTED_KEYS

        for kpi in DEBT_SENSITIVE_KPIS
    }

    actual_debt_keys = [

        (
            row["ticker"],
            row["fiscal_year"],
            row["kpi_key"],
        )

        for row in quality_rows

        if row["issue_type"] == "Debt Source Warning"
        and row["status"] == "WARNING"
    ]

    record_check(
        "Warning Propagation",
        "Debt KPI Warning Coverage",
        set(actual_debt_keys) == expected_debt_keys
        and len(actual_debt_keys)
        == len(expected_debt_keys),
        f"Debt KPI warnings: {len(actual_debt_keys)}",
    )

    for (ticker, year), row in dataset.items():

        applicable = [

            warning

            for warning in warnings

            if warning["ticker"] in (None, ticker)

            and warning["fiscal_year"] in (None, year)
        ]

        specific = any(
            warning["check_name"]
            == "Debt Source Verification"
            for warning in applicable
        )

        expected_status = (
            "Provisional - Source Verification Required"
            if specific
            else "Debt Definition Review Required"
        )

        passed = (

            row["debt_data_quality_status"]
            == expected_status

            and int(row["source_warning_count"])
            == len(applicable)

            and row["financial_data_status"]
            == "Conditional Pass"
        )

        record_check(
            "Warning Propagation",
            "Company-Year Warning Status",
            passed,
            expected_status,
            ticker,
            year,
        )

    original_quality = Counter(

        (
            row["ticker"],
            row["fiscal_year"],
            row["issue_type"],
            row["status"],
            row["details"],
        )

        for row in quality_rows

        if row["kpi_key"] == "SOURCE_DATA"
    )

    expected_original_quality = Counter(

        (
            warning["ticker"] or "ALL",

            str(warning["fiscal_year"])
            if warning["fiscal_year"] is not None
            else "ALL",

            warning["check_name"],

            warning["status"],

            warning["details"] or "",
        )

        for warning in warnings
    )

    record_check(
        "Warning Propagation",
        "Original Warning Content Reconciliation",
        original_quality == expected_original_quality,
    )

    for warning in warnings:

        if warning["status"] == "WARNING":

            record_warning(
                warning["check_name"],
                warning["details"],
                warning["ticker"] or "ALL",
                warning["fiscal_year"]
                if warning["fiscal_year"] is not None
                else "ALL",
            )

    print(f"Original source warnings preserved: {len(warnings)}")

    print(f"Debt KPI warning positions: {len(actual_debt_keys)}")


# ============================================================
# 14. EXPORT VALIDATION REPORT
# ============================================================

def export_validation_report():

    KPI_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    columns = [
        "category",
        "ticker",
        "fiscal_year",
        "check_name",
        "status",
        "details",
    ]

    with VALIDATION_PATH.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        writer.writeheader()

        writer.writerows(RESULTS)


# ============================================================
# 15. VALIDATION SUMMARY
# ============================================================

def display_summary():

    categories = sorted({
        row["category"]
        for row in RESULTS
    })

    print("\nVALIDATION RESULTS BY CATEGORY")

    print("-" * 75)

    for category in categories:

        counts = Counter(

            row["status"]

            for row in RESULTS

            if row["category"] == category
        )

        print(
            f"{category:<34}"
            f"PASS: {counts['PASS']:>4} "
            f"FAIL: {counts['FAIL']:>3} "
            f"WARN: {counts['WARNING']:>3}"
        )

    totals = Counter(
        row["status"]
        for row in RESULTS
    )

    passed = totals["PASS"]

    failed = totals["FAIL"]

    warnings = totals["WARNING"]

    executed_tests = passed + failed

    pass_rate = (
        passed / executed_tests * 100
        if executed_tests
        else 0
    )

    print("\nFINAL KPI VALIDATION SUMMARY")

    print("-" * 75)

    print(f"Total checks          : {len(RESULTS)}")

    print(f"Passed checks         : {passed}")

    print(f"Failed checks         : {failed}")

    print(f"Source warnings       : {warnings}")

    print(f"Test pass rate        : {pass_rate:.2f}%")

    print(
        "KPI validation status : "
        + ("PASSED" if failed == 0 else "FAILED")
    )

    financial_status = (

        "FAILED"

        if failed

        else "CONDITIONAL PASS"

        if warnings

        else "NO RECORDED WARNINGS"
    )

    print(f"Financial data status : {financial_status}")

    print("Database access       : READ ONLY")

    print(
        "Validation report     : "
        + VALIDATION_PATH.relative_to(
            BASE_DIR
        ).as_posix()
    )

    print("=" * 75)

    return failed


# ============================================================
# 16. MAIN VALIDATION PIPELINE
# ============================================================

def main():

    RESULTS.clear()

    print("=" * 75)

    print("INDEPENDENT FINANCIAL KPI VALIDATION")

    print("=" * 75)

    try:

        validate_configuration()

        print("\n1. Validating required project files...")

        validate_required_files()

        print("\n2. Loading original database values...")

        source, warnings = load_database_data()

        print("\n3. Validating KPI dataset structure...")

        rows, columns = read_csv(KPI_PATH)

        dataset = validate_dataset_structure(
            rows,
            columns
        )

        print("\n4. Independently recalculating financial KPIs...")

        validate_financial_formulas(
            dataset,
            source
        )

        print("\n5. Comparing Python and SQL results...")

        validate_sql_reports(dataset)

        print("\n6. Validating historical NULL positions...")

        validate_missing_values(dataset)

        print("\n7. Checking financial relationships...")

        validate_financial_relationships(dataset)

        print("\n8. Validating KPI data dictionary...")

        validate_dictionary()

        print("\n9. Validating KPI calculation summary...")

        validate_calculation_summary(dataset)

        print("\n10. Validating financial warning propagation...")

        validate_warning_propagation(
            dataset,
            warnings
        )

    except Exception as error:

        record_check(
            "Validation Execution",
            "Pipeline Execution",
            False,
            f"{type(error).__name__}: {error}",
        )

        print(
            f"\nValidation error: "
            f"{type(error).__name__}: {error}"
        )

    export_validation_report()

    failed = display_summary()

    return 1 if failed else 0


if __name__ == "__main__":

    raise SystemExit(main())
