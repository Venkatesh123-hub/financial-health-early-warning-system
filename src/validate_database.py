
"""
Project: Financial Health & Early Warning System
File: validate_database.py
Purpose: Validate database records and financial analytical results.
"""

import csv
import math
import sqlite3

from pathlib import Path
from decimal import Decimal
from collections import Counter
from contextlib import closing

from financial_metrics import FISCAL_YEAR_ENDS


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = (
    BASE_DIR / "database" / "financial_health.db"
)

SOURCE_PATH = (
    BASE_DIR / "data" / "processed"
    / "annual_financial_data.csv"
)

QUALITY_PATH = (
    BASE_DIR / "data" / "processed"
    / "financial_data_quality_notes.csv"
)

VALIDATION_PATH = (
    BASE_DIR / "data" / "processed"
    / "financial_validation_report.csv"
)

ANALYTICS_DIR = BASE_DIR / "data" / "analytics"

REPORT_PATH = (
    ANALYTICS_DIR / "database_validation_report.csv"
)


# ============================================================
# 2. VALIDATION CONFIGURATION
# ============================================================

EXPECTED_COUNTS = {
    "companies": 3,
    "income_statements": 15,
    "balance_sheets": 15,
    "cash_flow_statements": 15,
    "data_quality_notes": 6,
    "validation_results": 209,
}

EXPECTED_COMPANIES = {
    "AAPL": "Apple",
    "GOOGL": "Alphabet",
    "MSFT": "Microsoft",
}

EXPECTED_YEARS = set(range(2021, 2026))

STATEMENT_METRICS = {
    "income_statements": [
        "revenue",
        "cost_of_revenue",
        "gross_profit",
        "operating_expenses",
        "operating_income",
        "net_income",
    ],
    "balance_sheets": [
        "total_assets",
        "total_liabilities",
        "shareholders_equity",
        "current_assets",
        "current_liabilities",
        "cash_and_equivalents",
        "short_term_debt",
        "long_term_debt",
        "retained_earnings",
    ],
    "cash_flow_statements": [
        "operating_cash_flow",
        "investing_cash_flow",
        "financing_cash_flow",
        "capital_expenditure",
        "free_cash_flow",
    ],
}

REPORT_NAMES = {
    1: "company_financial_overview",
    2: "annual_revenue_trends",
    3: "revenue_growth_yoy",
    4: "revenue_cagr",
    5: "gross_profit_margin",
    6: "operating_profit_margin",
    7: "net_profit_margin",
    8: "current_ratio",
    9: "working_capital",
    10: "debt_to_equity_ratio",
    11: "debt_to_assets_ratio",
    12: "return_on_assets",
    13: "return_on_equity",
    14: "free_cash_flow",
    15: "free_cash_flow_growth",
    16: "peer_benchmarking",
    17: "consolidated_financial_performance",
    18: "data_quality_warnings",
}

ACCOUNTING_TOLERANCE = 1_000_000
ROUNDING_TOLERANCE = 0.0050001

validation_results = []


# ============================================================
# 3. VALIDATION UTILITIES
# ============================================================

def record_check(
    category,
    check_name,
    passed,
    details="",
    ticker="ALL",
    fiscal_year="ALL"
):

    validation_results.append({
        "category": category,
        "ticker": ticker,
        "fiscal_year": fiscal_year,
        "check_name": check_name,
        "status": "PASS" if passed else "FAIL",
        "details": details,
    })


def record_warning(check_name, details):

    validation_results.append({
        "category": "Financial Data Quality",
        "ticker": "ALL",
        "fiscal_year": "ALL",
        "check_name": check_name,
        "status": "WARNING",
        "details": details,
    })


def read_csv(path):

    with path.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


def optional_ticker(value):

    value = value.strip()

    if value.upper() in ("", "ALL", "N/A", "NONE"):
        return None

    return value


def optional_year(value):

    value = value.strip()

    if value.upper() in ("", "ALL", "N/A", "NONE"):
        return None

    return int(value)


def approximately_equal(actual, expected):

    if expected is None:
        return actual in ("", None)

    try:
        return math.isclose(
            float(actual),
            float(expected),
            rel_tol=0,
            abs_tol=ROUNDING_TOLERANCE
        )

    except (ValueError, TypeError):
        return False


def verify_calculation(
    report_name,
    row,
    column,
    expected
):

    actual = row[column]

    record_check(
        "Analytical Calculations",
        f"{report_name}: {column}",
        approximately_equal(actual, expected),
        f"Expected: {expected}; Actual: {actual}",
        row["ticker"],
        row.get("fiscal_year", "2021-2025")
    )


# ============================================================
# 4. VERIFY REQUIRED FILES
# ============================================================

def validate_required_files():

    required_files = [
        DATABASE_PATH,
        SOURCE_PATH,
        QUALITY_PATH,
        VALIDATION_PATH,
        ANALYTICS_DIR / "analytical_query_summary.csv",
    ]

    for path in required_files:

        record_check(
            "Project Files",
            path.name,
            path.is_file(),
            path.relative_to(BASE_DIR).as_posix()
        )

    missing = [
        path for path in required_files
        if not path.is_file()
    ]

    if missing:
        raise FileNotFoundError(
            f"Missing required files: {missing}"
        )


# ============================================================
# 5. DATABASE STRUCTURE VALIDATION
# ============================================================

def validate_database_structure(connection):

    integrity = connection.execute(
        "PRAGMA integrity_check"
    ).fetchall()

    record_check(
        "Database Structure",
        "Database integrity",
        integrity == [("ok",)],
        str(integrity)
    )

    foreign_keys = connection.execute(
        "PRAGMA foreign_keys"
    ).fetchone()[0]

    record_check(
        "Database Structure",
        "Foreign key enforcement",
        foreign_keys == 1
    )

    violations = connection.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    record_check(
        "Database Structure",
        "Foreign key violations",
        len(violations) == 0,
        str(violations)
    )

    tables = {
        row[0]
        for row in connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            """
        )
    }

    record_check(
        "Database Structure",
        "Expected database tables",
        tables == set(EXPECTED_COUNTS),
        str(sorted(tables))
    )

    total_records = 0

    for table, expected in EXPECTED_COUNTS.items():

        actual = connection.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        total_records += actual

        record_check(
            "Database Record Counts",
            table,
            actual == expected,
            f"Expected: {expected}; Actual: {actual}"
        )

    record_check(
        "Database Record Counts",
        "Total database records",
        total_records == 263,
        f"Actual: {total_records}"
    )

    companies = {
        ticker: (name, currency)
        for ticker, name, currency in connection.execute(
            """
            SELECT ticker, company_name, currency
            FROM companies
            """
        )
    }

    expected_companies = {
        ticker: (name, "USD")
        for ticker, name in EXPECTED_COMPANIES.items()
    }

    record_check(
        "Database Structure",
        "Company metadata",
        companies == expected_companies
    )


# ============================================================
# 6. SOURCE-TO-DATABASE RECONCILIATION
# ============================================================

def validate_source_reconciliation(
    connection,
    source_rows
):

    source_keys = [
        (row["ticker"], int(row["fiscal_year"]))
        for row in source_rows
    ]

    expected_keys = {
        (ticker, year)
        for ticker in EXPECTED_COMPANIES
        for year in EXPECTED_YEARS
    }

    record_check(
        "Source Reconciliation",
        "Source company-year coverage",
        len(source_keys) == 15
        and set(source_keys) == expected_keys
        and len(source_keys) == len(set(source_keys))
    )

    compared_values = 0

    for table, metrics in STATEMENT_METRICS.items():

        columns = ", ".join(metrics)

        database_rows = connection.execute(
            f"""
            SELECT ticker,
                   fiscal_year,
                   fiscal_year_end,
                   {columns}
            FROM {table}
            """
        ).fetchall()

        database_lookup = {
            (row[0], row[1]): row[2:]
            for row in database_rows
        }

        record_check(
            "Source Reconciliation",
            f"{table}: company-year coverage",
            set(database_lookup) == expected_keys
        )

        record_check(
            "Source Reconciliation",
            f"{table}: duplicate detection",
            len(database_rows) == len(database_lookup)
        )

        for source in source_rows:

            ticker = source["ticker"]
            year = int(source["fiscal_year"])
            key = (ticker, year)

            database_row = database_lookup.get(key)

            if database_row is None:

                record_check(
                    "Source Reconciliation",
                    f"{table}: missing record",
                    False,
                    ticker=ticker,
                    fiscal_year=year
                )

                continue

            record_check(
                "Source Reconciliation",
                f"{table}: fiscal year-end",
                database_row[0]
                == source["fiscal_year_end"]
                == FISCAL_YEAR_ENDS[ticker][year],
                ticker=ticker,
                fiscal_year=year
            )

            for index, metric in enumerate(metrics):

                expected = Decimal(source[metric])

                actual = database_row[index + 1]

                record_check(
                    "Source Reconciliation",
                    metric,
                    Decimal(actual) == expected,
                    f"Source: {expected}; DB: {actual}",
                    ticker,
                    year
                )

                compared_values += 1

    record_check(
        "Source Reconciliation",
        "Financial values compared",
        compared_values == 300,
        f"Compared: {compared_values}"
    )

    for row in source_rows:

        ticker = row["ticker"]

        record_check(
            "Source Reconciliation",
            "Source company and currency",
            row["company"] == EXPECTED_COMPANIES[ticker]
            and row["currency"] == "USD",
            ticker=ticker,
            fiscal_year=row["fiscal_year"]
        )

    print(
        f"Financial values reconciled: {compared_values}"
    )


# ============================================================
# 7. AUDIT RECORD RECONCILIATION
# ============================================================

def validate_audit_records(connection):

    source_quality = Counter(
        (
            optional_ticker(row["ticker"]),
            optional_year(row["fiscal_year"]),
            row["metric"],
            row["status"],
            row["details"],
            row["source"] or None,
        )
        for row in read_csv(QUALITY_PATH)
    )

    database_quality = Counter(
        connection.execute(
            """
            SELECT ticker, fiscal_year, metric,
                   status, note, source
            FROM data_quality_notes
            """
        ).fetchall()
    )

    record_check(
        "Audit Reconciliation",
        "Data quality notes match source",
        source_quality == database_quality
    )

    source_validation = Counter(
        (
            optional_ticker(row["ticker"]),
            optional_year(row["fiscal_year"]),
            row["validation_check"],
            row["status"].upper(),
            row["details"],
        )
        for row in read_csv(VALIDATION_PATH)
    )

    database_validation = Counter(
        connection.execute(
            """
            SELECT ticker, fiscal_year, check_name,
                   status, details
            FROM validation_results
            """
        ).fetchall()
    )

    record_check(
        "Audit Reconciliation",
        "Validation records match source",
        source_validation == database_validation
    )


# ============================================================
# 8. FINANCIAL ACCOUNTING VALIDATION
# ============================================================

def validate_financial_equations(connection):

    rows = connection.execute(
        """
        SELECT
            i.ticker,
            i.fiscal_year,
            i.revenue,
            i.cost_of_revenue,
            i.gross_profit,
            i.operating_expenses,
            i.operating_income,
            b.total_assets,
            b.total_liabilities,
            b.shareholders_equity,
            f.operating_cash_flow,
            f.capital_expenditure,
            f.free_cash_flow
        FROM income_statements AS i
        JOIN balance_sheets AS b
          ON i.ticker = b.ticker
         AND i.fiscal_year = b.fiscal_year
         AND i.fiscal_year_end = b.fiscal_year_end
        JOIN cash_flow_statements AS f
          ON i.ticker = f.ticker
         AND i.fiscal_year = f.fiscal_year
         AND i.fiscal_year_end = f.fiscal_year_end
        """
    ).fetchall()

    record_check(
        "Financial Equations",
        "Financial statement relationships",
        len(rows) == 15,
        f"Joined records: {len(rows)}"
    )

    for row in rows:

        (
            ticker, year,
            revenue, cost, gross_profit,
            expenses, operating_income,
            assets, liabilities, equity,
            operating_cash, capex, free_cash
        ) = row

        equations = {
            "Balance sheet equation":
                assets - liabilities - equity,

            "Gross profit equation":
                revenue - cost - gross_profit,

            "Operating income equation":
                gross_profit - expenses - operating_income,

            "Free cash flow equation":
                operating_cash - capex - free_cash,
        }

        for name, difference in equations.items():

            tolerance = (
                0 if name == "Free cash flow equation"
                else ACCOUNTING_TOLERANCE
            )

            record_check(
                "Financial Equations",
                name,
                abs(difference) <= tolerance,
                f"Difference: {difference} USD",
                ticker,
                year
            )


# ============================================================
# 9. ANALYTICAL REPORT COMPLETENESS
# ============================================================

def validate_analytical_reports():

    summary = read_csv(
        ANALYTICS_DIR / "analytical_query_summary.csv"
    )

    record_check(
        "Analytical Reports",
        "Execution summary coverage",
        len(summary) == 18
        and {
            int(row["query_number"])
            for row in summary
        } == set(REPORT_NAMES)
    )

    summary_lookup = {
        int(row["query_number"]): row
        for row in summary
    }

    reports = {}
    total_rows = 0
    total_nulls = 0

    expected_keys = {
        (ticker, year)
        for ticker in EXPECTED_COMPANIES
        for year in EXPECTED_YEARS
    }

    for number, name in REPORT_NAMES.items():

        filename = f"{number:02d}_{name}.csv"
        path = ANALYTICS_DIR / filename

        record_check(
            "Analytical Reports",
            f"{filename}: file exists",
            path.is_file()
        )

        if not path.is_file():
            continue

        rows = read_csv(path)
        reports[number] = rows

        expected_count = (
            3 if number == 4
            else 5 if number == 18
            else 15
        )

        record_check(
            "Analytical Reports",
            f"{name}: row count",
            len(rows) == expected_count,
            f"Expected: {expected_count}; Actual: {len(rows)}"
        )

        total_rows += len(rows)

        null_count = sum(
            value in ("", None)
            for row in rows
            for value in row.values()
        )

        total_nulls += null_count

        expected_nulls = (
            6 if number in (3, 12, 13, 15)
            else 0
        )

        record_check(
            "Analytical Reports",
            f"{name}: NULL count",
            null_count == expected_nulls,
            f"Expected: {expected_nulls}; Actual: {null_count}"
        )

        if number not in (4, 18):

            keys = {
                (row["ticker"], int(row["fiscal_year"]))
                for row in rows
            }

            record_check(
                "Analytical Reports",
                f"{name}: company-year coverage",
                keys == expected_keys
                and len(rows) == len(keys)
            )

        if number == 4:

            record_check(
                "Analytical Reports",
                "CAGR company coverage",
                {row["ticker"] for row in rows}
                == set(EXPECTED_COMPANIES)
            )

        summary_row = summary_lookup.get(number, {})

        record_check(
            "Analytical Reports",
            f"{name}: execution summary agreement",
            summary_row.get("execution_status") == "PASS"
            and summary_row.get("report_name") == name
            and summary_row.get("output_file") == filename
            and int(summary_row.get("actual_rows", -1))
                == len(rows)
            and int(summary_row.get("expected_rows", -1))
                == expected_count
            and int(summary_row.get("null_values", -1))
                == null_count
        )

    record_check(
        "Analytical Reports",
        "Total analytical result rows",
        total_rows == 248,
        f"Actual: {total_rows}"
    )

    record_check(
        "Analytical Reports",
        "Total expected NULL values",
        total_nulls == 24,
        f"Actual: {total_nulls}"
    )

    print(f"Analytical reports checked: {len(reports)}")
    print(f"Analytical result rows: {total_rows}")
    print(f"Analytical NULL values: {total_nulls}")

    return reports


# ============================================================
# 10. INDEPENDENT FINANCIAL CALCULATIONS
# ============================================================

def validate_analytical_calculations(
    reports,
    source_rows
):

    source = {
        (row["ticker"], int(row["fiscal_year"])): row
        for row in source_rows
    }

    def value(row, metric):
        return float(row[metric])

    def ratio(numerator, denominator, multiplier=1):

        if denominator == 0:
            return None

        return multiplier * numerator / denominator

    for number, rows in reports.items():

        if number == 18:
            continue

        name = REPORT_NAMES[number]

        for row in rows:

            ticker = row["ticker"]

            if number == 4:

                first = source[(ticker, 2021)]
                last = source[(ticker, 2025)]

                starting = value(first, "revenue")
                ending = value(last, "revenue")

                expected = (
                    (ending / starting) ** (1 / 4) - 1
                ) * 100

                verify_calculation(
                    name, row,
                    "revenue_cagr_pct",
                    expected
                )

                verify_calculation(
                    name, row,
                    "starting_revenue_billions",
                    starting / 1e9
                )

                verify_calculation(
                    name, row,
                    "ending_revenue_billions",
                    ending / 1e9
                )

                continue

            year = int(row["fiscal_year"])

            current = source[(ticker, year)]
            previous = source.get((ticker, year - 1))

            revenue = value(current, "revenue")
            net_income = value(current, "net_income")
            assets = value(current, "total_assets")
            equity = value(current, "shareholders_equity")
            current_assets = value(current, "current_assets")
            current_liabilities = value(
                current, "current_liabilities"
            )

            debt = (
                value(current, "short_term_debt")
                + value(current, "long_term_debt")
            )

            fcf = value(current, "free_cash_flow")

            expected_values = {}

            if number in (1, 2):

                expected_values["revenue_billions"] = (
                    revenue / 1e9
                )

                if number == 1:

                    expected_values["net_income_billions"] = (
                        net_income / 1e9
                    )

            elif number == 3:

                prior_revenue = (
                    value(previous, "revenue")
                    if previous else None
                )

                expected_values = {
                    "revenue_billions": revenue / 1e9,
                    "previous_revenue_billions":
                        prior_revenue / 1e9
                        if previous else None,
                    "revenue_growth_pct":
                        ratio(
                            revenue - prior_revenue,
                            prior_revenue,
                            100
                        ) if previous else None,
                }

            elif number == 5:

                gross_profit = value(current, "gross_profit")

                expected_values = {
                    "gross_profit_billions":
                        gross_profit / 1e9,
                    "gross_profit_margin_pct":
                        ratio(gross_profit, revenue, 100),
                }

            elif number == 6:

                operating_income = value(
                    current, "operating_income"
                )

                expected_values = {
                    "operating_income_billions":
                        operating_income / 1e9,
                    "operating_margin_pct":
                        ratio(operating_income, revenue, 100),
                }

            elif number == 7:

                expected_values = {
                    "net_income_billions": net_income / 1e9,
                    "net_profit_margin_pct":
                        ratio(net_income, revenue, 100),
                }

            elif number == 8:

                expected_values["current_ratio"] = ratio(
                    current_assets, current_liabilities
                )

            elif number == 9:

                expected_values = {
                    "current_assets_billions":
                        current_assets / 1e9,
                    "current_liabilities_billions":
                        current_liabilities / 1e9,
                    "working_capital_billions":
                        (current_assets - current_liabilities)
                        / 1e9,
                }

            elif number == 10:

                expected_values = {
                    "total_debt_billions": debt / 1e9,
                    "equity_billions": equity / 1e9,
                    "debt_to_equity_ratio":
                        debt / equity if equity > 0 else None,
                }

            elif number == 11:

                expected_values["debt_to_assets_pct"] = ratio(
                    debt, assets, 100
                )

            elif number == 12:

                average_assets = (
                    (assets + value(previous, "total_assets"))
                    / 2 if previous else None
                )

                expected_values = {
                    "average_assets_billions":
                        average_assets / 1e9
                        if previous else None,
                    "return_on_assets_pct":
                        ratio(net_income, average_assets, 100)
                        if previous else None,
                }

            elif number == 13:

                average_equity = (
                    (
                        equity
                        + value(previous, "shareholders_equity")
                    ) / 2 if previous else None
                )

                expected_values = {
                    "average_equity_billions":
                        average_equity / 1e9
                        if previous else None,
                    "return_on_equity_pct":
                        100 * net_income / average_equity
                        if average_equity is not None
                        and average_equity > 0 else None,
                }

            elif number == 14:

                expected_values = {
                    "operating_cash_flow_billions":
                        value(current, "operating_cash_flow")
                        / 1e9,
                    "capital_expenditure_billions":
                        value(current, "capital_expenditure")
                        / 1e9,
                    "free_cash_flow_billions": fcf / 1e9,
                }

            elif number == 15:

                prior_fcf = (
                    value(previous, "free_cash_flow")
                    if previous else None
                )

                expected_values = {
                    "free_cash_flow_billions": fcf / 1e9,
                    "previous_fcf_billions":
                        prior_fcf / 1e9
                        if previous else None,
                    "fcf_growth_pct":
                        100 * (fcf - prior_fcf) / prior_fcf
                        if prior_fcf is not None
                        and prior_fcf > 0 else None,
                }

            elif number == 16:

                peers = [
                    source[(peer, year)]
                    for peer in EXPECTED_COMPANIES
                ]

                margin = net_income / revenue

                revenue_rank = 1 + sum(
                    value(peer, "revenue") > revenue
                    for peer in peers
                )

                profitability_rank = 1 + sum(
                    value(peer, "net_income")
                    / value(peer, "revenue") > margin
                    for peer in peers
                )

                expected_values = {
                    "revenue_billions": revenue / 1e9,
                    "net_profit_margin_pct": margin * 100,
                    "revenue_rank": revenue_rank,
                    "profitability_rank": profitability_rank,
                }

            elif number == 17:

                expected_values = {
                    "revenue_billions": revenue / 1e9,
                    "net_income_billions": net_income / 1e9,
                    "total_assets_billions": assets / 1e9,
                    "equity_billions": equity / 1e9,
                    "operating_cash_flow_billions":
                        value(current, "operating_cash_flow")
                        / 1e9,
                    "free_cash_flow_billions": fcf / 1e9,
                    "net_profit_margin_pct":
                        ratio(net_income, revenue, 100),
                    "current_ratio":
                        ratio(current_assets, current_liabilities),
                }

            for column, expected in expected_values.items():

                verify_calculation(
                    name,
                    row,
                    column,
                    expected
                )

    print("Independent financial calculations checked.")


# ============================================================
# 11. FINANCIAL WARNING VALIDATION
# ============================================================

def validate_financial_warnings(connection, reports):

    status_counts = dict(
        connection.execute(
            """
            SELECT status, COUNT(*)
            FROM validation_results
            GROUP BY status
            """
        ).fetchall()
    )

    record_check(
        "Financial Data Quality",
        "Original validation results preserved",
        status_counts.get("PASS", 0) == 204
        and status_counts.get("WARNING", 0) == 5
        and status_counts.get("FAIL", 0) == 0,
        str(status_counts)
    )

    expected_warnings = {
        ("MSFT", 2021, "Debt Source Verification"),
        ("MSFT", 2022, "Debt Source Verification"),
        ("GOOGL", 2021, "Debt Source Verification"),
        ("GOOGL", 2022, "Debt Source Verification"),
        (None, None, "Cross-Company Debt Definition Review"),
    }

    actual_warnings = set(
        connection.execute(
            """
            SELECT ticker, fiscal_year, check_name
            FROM validation_results
            WHERE status = 'WARNING'
            """
        ).fetchall()
    )

    record_check(
        "Financial Data Quality",
        "Expected warning identities",
        actual_warnings == expected_warnings
    )

    exported_warnings = {
        (
            optional_ticker(row["ticker"]),
            optional_year(row["fiscal_year"]),
            row["warning_type"]
        )
        for row in reports.get(18, [])
        if row["status"] == "WARNING"
    }

    record_check(
        "Financial Data Quality",
        "Exported warning preservation",
        exported_warnings == expected_warnings
    )

    for number in (10, 11):

        for row in reports.get(number, []):

            key = (
                row["ticker"],
                int(row["fiscal_year"]),
                "Debt Source Verification"
            )

            expected_status = (
                "Provisional - Source Verification Required"
                if key in expected_warnings
                else "Debt Definition Review Required"
            )

            record_check(
                "Financial Data Quality",
                f"Report {number}: debt warning label",
                row["data_quality_status"] == expected_status,
                row["data_quality_status"],
                row["ticker"],
                row["fiscal_year"]
            )

    for ticker, year, name in sorted(
        actual_warnings,
        key=lambda item: (
            item[0] or "",
            item[1] or 0
        )
    ):

        record_warning(
            name,
            f"Unresolved source review: "
            f"{ticker or 'ALL'} / {year or 'ALL'}"
        )


# ============================================================
# 12. EXPORT VALIDATION REPORT
# ============================================================

def export_validation_report():

    ANALYTICS_DIR.mkdir(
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

    with REPORT_PATH.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        writer.writeheader()
        writer.writerows(validation_results)


# ============================================================
# 13. MAIN VALIDATION PIPELINE
# ============================================================

def main():

    validation_results.clear()

    print("=" * 70)
    print("FINANCIAL HEALTH DATABASE VALIDATION")
    print("=" * 70)

    try:

        validate_required_files()

        source_rows = read_csv(SOURCE_PATH)

        database_uri = (
            DATABASE_PATH.resolve().as_uri()
            + "?mode=ro"
        )

        with closing(
            sqlite3.connect(database_uri, uri=True)
        ) as connection:

            connection.execute(
                "PRAGMA foreign_keys = ON"
            )

            connection.execute(
                "PRAGMA query_only = ON"
            )

            connection.execute("BEGIN")

            print("\n1. Validating database structure...")
            validate_database_structure(connection)

            print("\n2. Reconciling source financial values...")
            validate_source_reconciliation(
                connection, source_rows
            )

            print("\n3. Reconciling audit records...")
            validate_audit_records(connection)

            print("\n4. Validating financial equations...")
            validate_financial_equations(connection)

            print("\n5. Validating analytical reports...")
            reports = validate_analytical_reports()

            print("\n6. Checking financial calculations...")
            validate_analytical_calculations(
                reports, source_rows
            )

            print("\n7. Checking financial warnings...")
            validate_financial_warnings(
                connection, reports
            )

            connection.rollback()

    except Exception as error:

        record_check(
            "Pipeline Execution",
            "Unexpected validation error",
            False,
            str(error)
        )

        print(f"\nValidation error: {error}")

    export_validation_report()

    counts = Counter(
        row["status"]
        for row in validation_results
    )

    passed = counts.get("PASS", 0)
    failed = counts.get("FAIL", 0)
    warnings = counts.get("WARNING", 0)

    print("\nVALIDATION RESULTS BY CATEGORY")
    print("-" * 70)

    categories = sorted({
        row["category"]
        for row in validation_results
    })

    for category in categories:

        category_counts = Counter(
            row["status"]
            for row in validation_results
            if row["category"] == category
        )

        print(
            f"{category:<28} "
            f"PASS: {category_counts.get('PASS', 0):>4} "
            f"FAIL: {category_counts.get('FAIL', 0):>3} "
            f"WARN: {category_counts.get('WARNING', 0):>3}"
        )

    print("\nFINAL DATABASE VALIDATION SUMMARY")
    print("-" * 70)

    print(f"Total checks     : {len(validation_results)}")
    print(f"Passed checks    : {passed}")
    print(f"Failed checks    : {failed}")
    print(f"Warnings         : {warnings}")

    if passed + failed:

        pass_rate = (
            100 * passed / (passed + failed)
        )

        print(f"Test pass rate   : {pass_rate:.2f}%")

    if failed:

        print("Database status  : FAILED")

        print("\nFAILED VALIDATION CHECKS")
        print("-" * 70)

        for row in validation_results:

            if row["status"] == "FAIL":

                print(
                    f"{row['ticker']} | "
                    f"{row['fiscal_year']} | "
                    f"{row['check_name']} | "
                    f"{row['details']}"
                )

    elif warnings:

        print("Database status  : PASSED")
        print("Financial status : CONDITIONAL PASS")

    else:

        print("Database status  : PASSED")
        print("Financial status : NO RECORDED WARNINGS")

    print("Database access  : READ ONLY")
    print(f"\nReport saved: {REPORT_PATH}")
    print("=" * 70)

    return 1 if failed else 0


# ============================================================
# 14. SCRIPT EXECUTION
# ============================================================

if __name__ == "__main__":

    raise SystemExit(main())
