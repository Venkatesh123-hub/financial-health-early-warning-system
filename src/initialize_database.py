
"""
Project: Financial Health & Early Warning System
File: initialize_database.py
Purpose: Initialize the SQLite financial database.
"""

import sqlite3
from pathlib import Path


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_DIR = BASE_DIR / "database"

DATABASE_PATH = DATABASE_DIR / "financial_health.db"

SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"


# ============================================================
# 2. EXPECTED DATABASE TABLES
# ============================================================

EXPECTED_TABLES = {
    "companies",
    "income_statements",
    "balance_sheets",
    "cash_flow_statements",
    "data_quality_notes",
    "validation_results",
}


# ============================================================
# 3. INITIALIZE DATABASE
# ============================================================

def initialize_database():

    print("=" * 65)
    print("FINANCIAL HEALTH DATABASE INITIALIZATION")
    print("=" * 65)

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Schema file not found: {SCHEMA_PATH}"
        )

    DATABASE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    schema_sql = SCHEMA_PATH.read_text(
        encoding="utf-8-sig"
    )

    connection = None

    try:

        connection = sqlite3.connect(DATABASE_PATH)

        connection.execute("PRAGMA foreign_keys = ON")

        connection.executescript(schema_sql)

        connection.commit()

        print("\nDatabase initialized successfully.")
        print(f"Database path: {DATABASE_PATH}")
        print(f"SQLite version: {sqlite3.sqlite_version}")

        # ====================================================
        # 4. VERIFY DATABASE TABLES
        # ====================================================

        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        ).fetchall()

        actual_tables = {
            table[0] for table in tables
        }

        print("\nDATABASE TABLES")
        print("-" * 65)

        for number, table in enumerate(
            sorted(actual_tables), start=1
        ):
            print(f"{number}. {table}")

        missing_tables = EXPECTED_TABLES - actual_tables

        if missing_tables:
            raise RuntimeError(
                f"Missing database tables: {missing_tables}"
            )

        # ====================================================
        # 5. VERIFY DATABASE INDEXES
        # ====================================================

        indexes = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'index'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        ).fetchall()

        print("\nDATABASE INDEXES")
        print("-" * 65)

        for number, index in enumerate(indexes, start=1):
            print(f"{number}. {index[0]}")

        # ====================================================
        # 6. VERIFY FOREIGN KEY ENFORCEMENT
        # ====================================================

        foreign_keys = connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0]

        if foreign_keys != 1:
            raise RuntimeError(
                "Foreign key enforcement is disabled."
            )

        # ====================================================
        # 7. DATABASE INTEGRITY CHECK
        # ====================================================

        integrity_result = connection.execute(
            "PRAGMA integrity_check"
        ).fetchall()

        if integrity_result != [("ok",)]:
            raise RuntimeError(
                f"Database integrity check failed: "
                f"{integrity_result}"
            )

        foreign_key_violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if foreign_key_violations:
            raise RuntimeError(
                f"Foreign key violations: "
                f"{foreign_key_violations}"
            )

        # ====================================================
        # 8. DATABASE SUMMARY
        # ====================================================

        database_size = (
            DATABASE_PATH.stat().st_size / 1024
        )

        print("\nDATABASE INITIALIZATION SUMMARY")
        print("-" * 65)

        print(f"Total tables          : {len(tables)}")
        print(f"Total explicit indexes: {len(indexes)}")
        print("Foreign keys          : ENABLED")
        print("Integrity check       : PASSED")
        print("Foreign key check     : PASSED")
        print(f"Database size         : {database_size:.2f} KB")
        print("Initialization status : SUCCESS")

        print("=" * 65)

    except Exception as error:

        if connection is not None:
            connection.rollback()

        print(f"\nDatabase initialization failed: {error}")

        raise

    finally:

        if connection is not None:
            connection.close()

            print("Database connection closed.")


# ============================================================
# 9. MAIN EXECUTION
# ============================================================

if __name__ == "__main__":

    initialize_database()
