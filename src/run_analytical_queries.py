
"""
Project: Financial Health & Early Warning System
File: run_analytical_queries.py
Purpose: Execute financial SQL queries and export analytical reports.
"""

import csv
import re
import sqlite3

from pathlib import Path
from contextlib import closing


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = (
    BASE_DIR / "database" / "financial_health.db"
)

SQL_PATH = (
    BASE_DIR / "sql" / "analytical_queries.sql"
)

OUTPUT_DIR = (
    BASE_DIR / "data" / "analytics"
)

SUMMARY_PATH = (
    OUTPUT_DIR / "analytical_query_summary.csv"
)


# ============================================================
# 2. QUERY CONFIGURATION
# ============================================================

QUERY_CONFIG = {
    1: ("company_financial_overview", 15),
    2: ("annual_revenue_trends", 15),
    3: ("revenue_growth_yoy", 15),
    4: ("revenue_cagr", 3),
    5: ("gross_profit_margin", 15),
    6: ("operating_profit_margin", 15),
    7: ("net_profit_margin", 15),
    8: ("current_ratio", 15),
    9: ("working_capital", 15),
    10: ("debt_to_equity_ratio", 15),
    11: ("debt_to_assets_ratio", 15),
    12: ("return_on_assets", 15),
    13: ("return_on_equity", 15),
    14: ("free_cash_flow", 15),
    15: ("free_cash_flow_growth", 15),
    16: ("peer_benchmarking", 15),
    17: ("consolidated_financial_performance", 15),
    18: ("data_quality_warnings", 5),
}


# ============================================================
# 3. VALIDATE REQUIRED FILES
# ============================================================

def validate_required_files():

    required_files = [
        DATABASE_PATH,
        SQL_PATH,
    ]

    for file_path in required_files:

        if not file_path.is_file():

            raise FileNotFoundError(
                f"Required file not found: {file_path}"
            )

        print(f"Verified: {file_path.name}")


# ============================================================
# 4. EXTRACT SQL QUERIES
# ============================================================

def extract_sql_queries():

    sql_content = SQL_PATH.read_text(
        encoding="utf-8-sig"
    )

    pattern = re.compile(
        r"^--\s*QUERY\s+(\d{2}):[^\n]*",
        re.MULTILINE
    )

    matches = list(
        pattern.finditer(sql_content)
    )

    queries = {}

    for index, match in enumerate(matches):

        query_number = int(match.group(1))

        start = match.end()

        if index + 1 < len(matches):

            end = matches[index + 1].start()

        else:

            end = len(sql_content)

        query_section = sql_content[start:end]

        # Remove standalone SQL comment lines.

        query_lines = [
            line
            for line in query_section.splitlines()
            if not line.strip().startswith("--")
        ]

        query = "\n".join(
            query_lines
        ).strip()

        if not query:

            raise ValueError(
                f"Query {query_number} is empty."
            )

        if query_number in queries:

            raise ValueError(
                f"Duplicate query number: "
                f"{query_number}"
            )

        if not sqlite3.complete_statement(query):

            raise ValueError(
                f"Incomplete SQL statement: "
                f"Query {query_number}"
            )

        queries[query_number] = query

    if set(queries) != set(QUERY_CONFIG):

        raise ValueError(
            "SQL query numbers do not match "
            "the expected query configuration."
        )

    print(
        f"\nSQL queries extracted: {len(queries)}"
    )

    return queries


# ============================================================
# 5. VERIFY DATABASE
# ============================================================

def verify_database(connection):

    integrity = connection.execute(
        "PRAGMA integrity_check"
    ).fetchall()

    if integrity != [("ok",)]:

        raise RuntimeError(
            f"Database integrity failure: {integrity}"
        )

    violations = connection.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    if violations:

        raise RuntimeError(
            f"Foreign key violations: {violations}"
        )

    failed_checks = connection.execute(
        """
        SELECT COUNT(*)
        FROM validation_results
        WHERE status = 'FAIL'
        """
    ).fetchone()[0]

    if failed_checks > 0:

        raise RuntimeError(
            "Financial validation failures detected."
        )

    print("Database integrity: PASSED")
    print("Foreign key validation: PASSED")
    print("Financial failure checks: PASSED")


# ============================================================
# 6. EXECUTE INDIVIDUAL QUERY
# ============================================================

def execute_query(
    connection,
    query_number,
    query
):

    report_name, expected_rows = (
        QUERY_CONFIG[query_number]
    )

    cursor = connection.execute(query)

    if cursor.description is None:

        raise RuntimeError(
            f"Query {query_number} "
            "did not return a result set."
        )

    columns = [
        column[0]
        for column in cursor.description
    ]

    rows = cursor.fetchall()

    actual_rows = len(rows)

    if actual_rows != expected_rows:

        raise RuntimeError(
            f"Query {query_number} row count mismatch. "
            f"Expected: {expected_rows}, "
            f"Actual: {actual_rows}"
        )

    null_values = sum(
        value is None
        for row in rows
        for value in row
    )

    return {
        "query_number": query_number,
        "report_name": report_name,
        "expected_rows": expected_rows,
        "actual_rows": actual_rows,
        "column_count": len(columns),
        "null_values": null_values,
        "columns": columns,
        "rows": rows,
    }


# ============================================================
# 7. EXPORT INDIVIDUAL CSV REPORT
# ============================================================

def export_report(result):

    query_number = result["query_number"]

    report_name = result["report_name"]

    filename = (
        f"{query_number:02d}_{report_name}.csv"
    )

    output_path = OUTPUT_DIR / filename

    with output_path.open(
        mode="w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow(
            result["columns"]
        )

        writer.writerows(
            result["rows"]
        )

    return output_path


# ============================================================
# 8. EXPORT QUERY EXECUTION SUMMARY
# ============================================================

def export_summary(summary_rows):

    fieldnames = [
        "query_number",
        "report_name",
        "expected_rows",
        "actual_rows",
        "column_count",
        "null_values",
        "execution_status",
        "output_file",
    ]

    with SUMMARY_PATH.open(
        mode="w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(summary_rows)

    print(
        f"\nExecution summary saved: "
        f"{SUMMARY_PATH.name}"
    )


# ============================================================
# 9. DISPLAY SELECTED BUSINESS INSIGHTS
# ============================================================

def display_business_insights(connection):

    print("\n2025 FINANCIAL PERFORMANCE")
    print("-" * 75)

    results = connection.execute(
        """
        SELECT
            i.ticker,

            ROUND(
                i.revenue / 1000000000.0,
                2
            ) AS revenue_billions,

            ROUND(
                100.0 * i.net_income
                / NULLIF(i.revenue, 0),
                2
            ) AS net_margin_pct,

            ROUND(
                1.0 * b.current_assets
                / NULLIF(b.current_liabilities, 0),
                2
            ) AS current_ratio,

            ROUND(
                f.free_cash_flow / 1000000000.0,
                2
            ) AS fcf_billions

        FROM income_statements AS i

        JOIN balance_sheets AS b
            ON i.ticker = b.ticker
            AND i.fiscal_year = b.fiscal_year
            AND i.fiscal_year_end = b.fiscal_year_end

        JOIN cash_flow_statements AS f
            ON i.ticker = f.ticker
            AND i.fiscal_year = f.fiscal_year
            AND i.fiscal_year_end = f.fiscal_year_end

        WHERE i.fiscal_year = 2025

        ORDER BY i.revenue DESC
        """
    ).fetchall()

    print(
        f"{'Ticker':<10}"
        f"{'Revenue $B':>15}"
        f"{'Net Margin %':>16}"
        f"{'Current Ratio':>16}"
        f"{'FCF $B':>15}"
    )

    print("-" * 75)

    for ticker, revenue, margin, ratio, fcf in results:

        print(
            f"{ticker:<10}"
            f"{revenue:>15.2f}"
            f"{margin:>16.2f}"
            f"{ratio:>16.2f}"
            f"{fcf:>15.2f}"
        )

    print("-" * 75)

    print(
        "Note: Companies have different "
        "fiscal year-end dates."
    )


# ============================================================
# 10. MAIN ANALYTICAL PIPELINE
# ============================================================

def run_analytical_queries():

    print("=" * 75)
    print("FINANCIAL SQL ANALYTICAL QUERY EXECUTION")
    print("=" * 75)

    print("\nVERIFYING PROJECT FILES")
    print("-" * 75)

    validate_required_files()

    queries = extract_sql_queries()

    results = []

    # Open database in read-only mode.

    database_uri = (
        DATABASE_PATH.resolve().as_uri()
        + "?mode=ro"
    )

    with closing(
        sqlite3.connect(
            database_uri,
            uri=True
        )
    ) as connection:

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        connection.execute(
            "PRAGMA query_only = ON"
        )

        connection.execute("BEGIN")

        print("\nDATABASE VERIFICATION")
        print("-" * 75)

        verify_database(connection)

        print("\nEXECUTING FINANCIAL QUERIES")
        print("-" * 75)

        for query_number in sorted(queries):

            result = execute_query(
                connection,
                query_number,
                queries[query_number]
            )

            results.append(result)

            print(
                f"Query {query_number:02d} | "
                f"{result['report_name']:<35} | "
                f"Rows: {result['actual_rows']:>2} | "
                f"PASS"
            )

        display_business_insights(connection)

        warning_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM validation_results
            WHERE status = 'WARNING'
            """
        ).fetchone()[0]

        connection.rollback()

    # Export only after all SQL queries pass.

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    summary_rows = []

    total_result_rows = 0

    total_null_values = 0

    print("\nEXPORTING ANALYTICAL REPORTS")
    print("-" * 75)

    for result in results:

        output_path = export_report(result)

        total_result_rows += (
            result["actual_rows"]
        )

        total_null_values += (
            result["null_values"]
        )

        summary_rows.append({
            "query_number":
                result["query_number"],

            "report_name":
                result["report_name"],

            "expected_rows":
                result["expected_rows"],

            "actual_rows":
                result["actual_rows"],

            "column_count":
                result["column_count"],

            "null_values":
                result["null_values"],

            "execution_status":
                "PASS",

            "output_file":
                output_path.name,
        })

        print(f"Exported: {output_path.name}")

    export_summary(summary_rows)

    print("\nFINAL ANALYTICAL EXECUTION SUMMARY")
    print("-" * 75)

    print(
        f"Total SQL queries      : {len(queries)}"
    )

    print(
        f"Successful queries     : {len(results)}"
    )

    print("Failed queries         : 0")

    print(
        f"Total result rows      : {total_result_rows}"
    )

    print(
        f"Analytical CSV reports : {len(results)}"
    )

    print("Execution summary CSV  : 1")

    print(
        f"Total CSV files        : {len(results) + 1}"
    )

    print(
        f"NULL result values     : {total_null_values}"
    )

    print(
        f"Financial warnings     : {warning_count}"
    )

    print("Database access        : READ ONLY")

    print("Execution status       : SUCCESS")

    if warning_count > 0:

        print(
            "Financial data status  : CONDITIONAL PASS"
        )

        print(
            "Debt-related results remain subject "
            "to source verification."
        )

    print(f"\nOutput directory: {OUTPUT_DIR}")

    print("=" * 75)


# ============================================================
# 11. MAIN EXECUTION
# ============================================================

if __name__ == "__main__":

    run_analytical_queries()
