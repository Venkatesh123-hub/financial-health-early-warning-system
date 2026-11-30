
"""
Project: Financial Health & Early Warning System
File: load_financial_data.py
Purpose: Import processed financial data into SQLite.
"""

import csv
import sqlite3

from pathlib import Path
from decimal import Decimal
from datetime import date
from contextlib import closing


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "data" / "processed"

DATABASE_PATH = (
    BASE_DIR / "database" / "financial_health.db"
)

FINANCIAL_DATA_PATH = (
    PROCESSED_DIR / "annual_financial_data.csv"
)

QUALITY_NOTES_PATH = (
    PROCESSED_DIR / "financial_data_quality_notes.csv"
)

VALIDATION_REPORT_PATH = (
    PROCESSED_DIR / "financial_validation_report.csv"
)


# ============================================================
# 2. FINANCIAL COLUMN CONFIGURATION
# ============================================================

INCOME_COLUMNS = [
    "revenue",
    "cost_of_revenue",
    "gross_profit",
    "operating_expenses",
    "operating_income",
    "net_income",
]

BALANCE_COLUMNS = [
    "total_assets",
    "total_liabilities",
    "shareholders_equity",
    "current_assets",
    "current_liabilities",
    "cash_and_equivalents",
    "short_term_debt",
    "long_term_debt",
    "retained_earnings",
]

CASH_FLOW_COLUMNS = [
    "operating_cash_flow",
    "investing_cash_flow",
    "financing_cash_flow",
    "capital_expenditure",
    "free_cash_flow",
]

METADATA_COLUMNS = [
    "ticker",
    "company",
    "fiscal_year",
    "fiscal_year_end",
    "currency",
]

FINANCIAL_COLUMNS = (
    INCOME_COLUMNS
    + BALANCE_COLUMNS
    + CASH_FLOW_COLUMNS
)

EXPECTED_COMPANIES = {
    "MSFT": "Microsoft",
    "AAPL": "Apple",
    "GOOGL": "Alphabet",
}

EXPECTED_YEARS = set(range(2021, 2026))

EXPECTED_COUNTS = {
    "companies": 3,
    "income_statements": 15,
    "balance_sheets": 15,
    "cash_flow_statements": 15,
    "data_quality_notes": 6,
    "validation_results": 209,
}


# ============================================================
# 3. READ CSV FILES
# ============================================================

def read_csv_file(file_path, required_columns):

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Required file not found: {file_path}"
        )

    with file_path.open(
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        actual_columns = set(reader.fieldnames or [])

        missing_columns = (
            set(required_columns) - actual_columns
        )

        if missing_columns:
            raise ValueError(
                f"Missing columns in {file_path.name}: "
                f"{missing_columns}"
            )

        rows = list(reader)

    print(
        f"Loaded {file_path.name}: "
        f"{len(rows)} records"
    )

    return rows


# ============================================================
# 4. SAFE DATA TYPE CONVERSION
# ============================================================

def to_integer(value):

    if value is None or str(value).strip() == "":
        raise ValueError("Missing numeric value.")

    number = Decimal(str(value).strip())

    if not number.is_finite():
        raise ValueError(
            f"Invalid numeric value: {value}"
        )

    if number != number.to_integral_value():
        raise ValueError(
            f"Non-integer financial value: {value}"
        )

    result = int(number)

    if not -(2**63) <= result <= 2**63 - 1:
        raise OverflowError(
            f"Value exceeds SQLite integer range: {value}"
        )

    return result


def optional_ticker(value):

    if value is None:
        return None

    value = str(value).strip().upper()

    if value in {"", "ALL", "N/A", "NONE"}:
        return None

    if value not in EXPECTED_COMPANIES:
        raise ValueError(
            f"Unknown ticker: {value}"
        )

    return value


def optional_year(value):

    if value is None:
        return None

    value = str(value).strip().upper()

    if value in {"", "ALL", "N/A", "NONE"}:
        return None

    year = to_integer(value)

    if year not in EXPECTED_YEARS:
        raise ValueError(
            f"Unexpected fiscal year: {year}"
        )

    return year


# ============================================================
# 5. VALIDATE FINANCIAL SOURCE DATA
# ============================================================

def validate_source_data(rows):

    observed_keys = set()

    expected_keys = {
        (ticker, year)
        for ticker in EXPECTED_COMPANIES
        for year in EXPECTED_YEARS
    }

    for row in rows:

        ticker = row["ticker"].strip()
        company = row["company"].strip()

        fiscal_year = to_integer(
            row["fiscal_year"]
        )

        fiscal_year_end = date.fromisoformat(
            row["fiscal_year_end"]
        )

        if ticker not in EXPECTED_COMPANIES:
            raise ValueError(
                f"Unexpected company ticker: {ticker}"
            )

        if company != EXPECTED_COMPANIES[ticker]:
            raise ValueError(
                f"Company name mismatch: {ticker}"
            )

        if row["currency"] != "USD":
            raise ValueError(
                f"Unexpected currency: {ticker}"
            )

        if fiscal_year_end.year != fiscal_year:
            raise ValueError(
                f"Fiscal date mismatch: "
                f"{ticker}, {fiscal_year}"
            )

        key = (ticker, fiscal_year)

        if key in observed_keys:
            raise ValueError(
                f"Duplicate financial record: {key}"
            )

        observed_keys.add(key)

        for column in FINANCIAL_COLUMNS:
            to_integer(row[column])

    if observed_keys != expected_keys:
        raise ValueError(
            f"Unexpected company-year coverage. "
            f"Missing: {expected_keys - observed_keys}. "
            f"Extra: {observed_keys - expected_keys}."
        )

    print("\nSource financial data validation: PASSED")


# ============================================================
# 6. INSERT COMPANY INFORMATION
# ============================================================

def load_companies(connection, rows):

    companies = sorted({
        (
            row["ticker"],
            row["company"],
            row["currency"]
        )
        for row in rows
    })

    connection.executemany(
        """
        INSERT INTO companies (
            ticker,
            company_name,
            currency
        )
        VALUES (?, ?, ?)
        """,
        companies
    )

    print(f"Companies imported: {len(companies)}")


# ============================================================
# 7. INSERT FINANCIAL STATEMENTS
# ============================================================

def load_statement(
    connection,
    table_name,
    financial_columns,
    rows
):

    allowed_tables = {
        "income_statements",
        "balance_sheets",
        "cash_flow_statements",
    }

    if table_name not in allowed_tables:
        raise ValueError(
            f"Invalid table name: {table_name}"
        )

    columns = [
        "ticker",
        "fiscal_year",
        "fiscal_year_end",
    ] + financial_columns

    placeholders = ", ".join(
        ["?"] * len(columns)
    )

    column_names = ", ".join(columns)

    insert_sql = f"""
        INSERT INTO {table_name} (
            {column_names}
        )
        VALUES ({placeholders})
    """

    records = []

    for row in rows:

        record = [
            row["ticker"],
            to_integer(row["fiscal_year"]),
            row["fiscal_year_end"],
        ]

        record.extend(
            to_integer(row[column])
            for column in financial_columns
        )

        records.append(tuple(record))

    connection.executemany(
        insert_sql,
        records
    )

    print(
        f"{table_name} imported: "
        f"{len(records)}"
    )


# ============================================================
# 8. INSERT DATA QUALITY NOTES
# ============================================================

def load_quality_notes(connection, rows):

    records = []

    for row in rows:

        records.append((
            optional_ticker(row["ticker"]),
            optional_year(row["fiscal_year"]),
            row["metric"],
            row["status"],
            row["details"],
            row["source"] or None,
        ))

    connection.executemany(
        """
        INSERT INTO data_quality_notes (
            ticker,
            fiscal_year,
            metric,
            status,
            note,
            source
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        records
    )

    print(
        f"Data quality notes imported: "
        f"{len(records)}"
    )


# ============================================================
# 9. INSERT VALIDATION RESULTS
# ============================================================

def load_validation_results(connection, rows):

    records = []

    for row in rows:

        status = row["status"].strip().upper()

        if status not in {
            "PASS", "WARNING", "FAIL"
        }:
            raise ValueError(
                f"Invalid validation status: {status}"
            )

        if status == "FAIL":
            raise ValueError(
                "Source validation report contains "
                "failed checks. Import blocked."
            )

        records.append((
            optional_ticker(row["ticker"]),
            optional_year(row["fiscal_year"]),
            row["validation_check"],
            status,
            row["details"],
        ))

    connection.executemany(
        """
        INSERT INTO validation_results (
            ticker,
            fiscal_year,
            check_name,
            status,
            details
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        records
    )

    print(
        f"Validation results imported: "
        f"{len(records)}"
    )


# ============================================================
# 10. CLEAR EXISTING RECORDS
# ============================================================

def clear_existing_data(connection):

    # Delete child records before parent records.
    # All deletions occur inside the transaction.

    tables = [
        "validation_results",
        "data_quality_notes",
        "cash_flow_statements",
        "balance_sheets",
        "income_statements",
        "companies",
    ]

    for table in tables:
        connection.execute(
            f"DELETE FROM {table}"
        )

    print(
        "\nExisting records cleared "
        "inside transaction."
    )


# ============================================================
# 11. VERIFY DATABASE RECORD COUNTS
# ============================================================

def verify_record_counts(connection):

    print("\nDATABASE RECORD COUNTS")
    print("-" * 65)

    total_records = 0

    for table, expected in EXPECTED_COUNTS.items():

        actual = connection.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        print(
            f"{table:<25} "
            f"Expected: {expected:>3} "
            f"Actual: {actual:>3}"
        )

        if actual != expected:
            raise RuntimeError(
                f"Record count mismatch: {table}"
            )

        total_records += actual

    print("-" * 65)
    print(f"Total database records: {total_records}")

    return total_records


# ============================================================
# 12. VERIFY DATABASE INTEGRITY
# ============================================================

def verify_database_integrity(connection):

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

    print("\nDatabase integrity check: PASSED")
    print("Foreign key check: PASSED")


# ============================================================
# 13. VALIDATION STATUS SUMMARY
# ============================================================

def get_validation_summary(connection):

    results = connection.execute(
        """
        SELECT status, COUNT(*)
        FROM validation_results
        GROUP BY status
        """
    ).fetchall()

    summary = {
        "PASS": 0,
        "WARNING": 0,
        "FAIL": 0,
    }

    summary.update(dict(results))

    print("\nFINANCIAL VALIDATION SUMMARY")
    print("-" * 65)

    for status, count in summary.items():
        print(f"{status:<10}: {count}")

    if summary["FAIL"] > 0:
        raise RuntimeError(
            "Failed financial validation checks found."
        )

    return summary


# ============================================================
# 14. MAIN DATA LOADING PIPELINE
# ============================================================

def load_financial_data():

    print("=" * 65)
    print("FINANCIAL HEALTH DATABASE DATA IMPORT")
    print("=" * 65)

    if not DATABASE_PATH.is_file():
        raise FileNotFoundError(
            "Database not found. Run "
            "src/initialize_database.py first."
        )

    print("\nREADING SOURCE FILES")
    print("-" * 65)

    financial_rows = read_csv_file(
        FINANCIAL_DATA_PATH,
        METADATA_COLUMNS + FINANCIAL_COLUMNS
    )

    quality_rows = read_csv_file(
        QUALITY_NOTES_PATH,
        [
            "ticker",
            "fiscal_year",
            "metric",
            "status",
            "details",
            "source",
        ]
    )

    validation_rows = read_csv_file(
        VALIDATION_REPORT_PATH,
        [
            "ticker",
            "fiscal_year",
            "validation_check",
            "status",
            "details",
        ]
    )

    validate_source_data(financial_rows)

    with closing(
        sqlite3.connect(DATABASE_PATH)
    ) as connection:

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        if connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0] != 1:
            raise RuntimeError(
                "Foreign key enforcement is disabled."
            )

        try:

            connection.execute("BEGIN IMMEDIATE")

            clear_existing_data(connection)

            print("\nIMPORTING DATABASE RECORDS")
            print("-" * 65)

            load_companies(
                connection,
                financial_rows
            )

            load_statement(
                connection,
                "income_statements",
                INCOME_COLUMNS,
                financial_rows
            )

            load_statement(
                connection,
                "balance_sheets",
                BALANCE_COLUMNS,
                financial_rows
            )

            load_statement(
                connection,
                "cash_flow_statements",
                CASH_FLOW_COLUMNS,
                financial_rows
            )

            load_quality_notes(
                connection,
                quality_rows
            )

            load_validation_results(
                connection,
                validation_rows
            )

            total_records = verify_record_counts(
                connection
            )

            verify_database_integrity(connection)

            summary = get_validation_summary(
                connection
            )

            connection.commit()

        except Exception as error:

            connection.rollback()

            print("\nDATA IMPORT FAILED")
            print(f"Error: {error}")
            print("Database transaction rolled back.")

            raise

    print("\nFINAL IMPORT SUMMARY")
    print("-" * 65)

    print("Companies              : 3")
    print("Fiscal years           : 2021-2025")
    print("Company-year records   : 15")
    print("Financial metrics      : 20")
    print("Financial values       : 300")
    print(f"Total database records : {total_records}")
    print("Database transaction   : COMMITTED")
    print("Import status          : SUCCESS")

    if summary["WARNING"] > 0:

        print(
            "Financial data status  : CONDITIONAL PASS"
        )

        print(
            f"Outstanding warnings   : "
            f"{summary['WARNING']}"
        )

        print(
            "Financial source verification "
            "is still required."
        )

    else:

        print(
            "Financial validation status: PASS"
        )

    print(f"\nDatabase path: {DATABASE_PATH}")

    print("=" * 65)


# ============================================================
# 15. MAIN EXECUTION
# ============================================================

if __name__ == "__main__":

    load_financial_data()
