
"""
Project: Financial Health & Early Warning System
File: calculate_financial_kpis.py

Purpose:
    Extract financial statements from SQLite,
    calculate 30 financial KPIs,
    preserve financial data quality warnings,
    and generate reusable analytical datasets.
"""

import sqlite3
import json

from pathlib import Path
from contextlib import closing

import pandas as pd
import numpy as np

from kpi_config import (
    START_YEAR,
    END_YEAR,
    CURRENCY,
    COMPANIES,
    SOURCE_METRICS,
    KPI_DEFINITIONS,
    KPI_COLUMNS,
    KPI_CATEGORIES,
    HISTORICAL_KPIS,
    DEBT_SENSITIVE_KPIS,
    PERIOD_END_KPIS,
    validate_configuration,
)

from financial_metrics import FISCAL_YEAR_ENDS


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = (
    BASE_DIR / "database" / "financial_health.db"
)

OUTPUT_DIR = BASE_DIR / "data" / "kpi"

KPI_OUTPUT_PATH = (
    OUTPUT_DIR / "financial_kpis.csv"
)

DICTIONARY_OUTPUT_PATH = (
    OUTPUT_DIR / "kpi_data_dictionary.csv"
)

SUMMARY_OUTPUT_PATH = (
    OUTPUT_DIR / "kpi_calculation_summary.csv"
)

QUALITY_OUTPUT_PATH = (
    OUTPUT_DIR / "kpi_data_quality.csv"
)


# ============================================================
# 2. FINANCIAL SOURCE QUERY
# ============================================================

FINANCIAL_QUERY = """
SELECT
    c.ticker,
    c.company_name,
    i.fiscal_year,
    i.fiscal_year_end,
    c.currency,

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
    b.retained_earnings,

    f.operating_cash_flow,
    f.investing_cash_flow,
    f.financing_cash_flow,
    f.capital_expenditure,
    f.free_cash_flow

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

ORDER BY
    c.ticker,
    i.fiscal_year
"""


METADATA_COLUMNS = [
    "ticker",
    "company_name",
    "fiscal_year",
    "fiscal_year_end",
    "currency",
]


# ============================================================
# 3. DATABASE EXTRACTION
# ============================================================

def load_financial_data():

    if not DATABASE_PATH.is_file():

        raise FileNotFoundError(
            "Financial database was not found."
        )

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

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        if integrity != "ok":

            raise ValueError(
                f"Database integrity failed: {integrity}"
            )

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if violations:

            raise ValueError(
                "Database foreign key violations detected."
            )

        financial_data = pd.read_sql_query(
            FINANCIAL_QUERY,
            connection
        )

        warnings = pd.read_sql_query(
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
            """,
            connection
        )

        connection.rollback()

    if warnings["status"].eq("FAIL").any():

        raise ValueError(
            "Unresolved database validation failures detected."
        )

    return financial_data, warnings


# ============================================================
# 4. SOURCE DATA VALIDATION
# ============================================================

def validate_source_data(data):

    required_columns = (
        set(METADATA_COLUMNS)
        | set(SOURCE_METRICS)
    )

    missing_columns = (
        required_columns - set(data.columns)
    )

    if missing_columns:

        raise ValueError(
            f"Missing source columns: {missing_columns}"
        )

    expected_keys = {
        (ticker, year)
        for ticker in COMPANIES
        for year in range(START_YEAR, END_YEAR + 1)
    }

    actual_keys = set(
        zip(data["ticker"], data["fiscal_year"])
    )

    if actual_keys != expected_keys:

        raise ValueError(
            "Unexpected company-year coverage."
        )

    if len(data) != len(expected_keys):

        raise ValueError(
            "Unexpected number of financial records."
        )

    if data.duplicated(
        subset=["ticker", "fiscal_year"]
    ).any():

        raise ValueError(
            "Duplicate company-year records detected."
        )

    if not data["currency"].eq(CURRENCY).all():

        raise ValueError(
            "Unexpected currency detected."
        )

    for row in data.itertuples(index=False):

        if row.company_name != COMPANIES[row.ticker]:

            raise ValueError(
                f"Company name mismatch: {row.ticker}"
            )

        expected_date = (
            FISCAL_YEAR_ENDS[row.ticker][row.fiscal_year]
        )

        if row.fiscal_year_end != expected_date:

            raise ValueError(
                f"Fiscal year-end mismatch: "
                f"{row.ticker} {row.fiscal_year}"
            )

    for metric in SOURCE_METRICS:

        data[metric] = pd.to_numeric(
            data[metric],
            errors="raise"
        )

        values = data[metric].to_numpy(
            dtype=float,
            na_value=np.nan
        )

        if np.isinf(values).any():

            raise ValueError(
                f"Infinite source values: {metric}"
            )

    print("Source data validation: PASSED")

    return data.sort_values(
        ["ticker", "fiscal_year"]
    ).reset_index(drop=True)


# ============================================================
# 5. SAFE FINANCIAL CALCULATION FUNCTIONS
# ============================================================

def safe_divide(
    numerator,
    denominator,
    multiplier=1.0
):

    if pd.isna(numerator) or pd.isna(denominator):
        return np.nan

    if denominator <= 0:
        return np.nan

    result = (
        float(numerator)
        / float(denominator)
        * multiplier
    )

    if not np.isfinite(result):
        return np.nan

    return result


def calculate_growth(current, previous):

    if pd.isna(current) or pd.isna(previous):
        return np.nan

    return safe_divide(
        current - previous,
        previous,
        multiplier=100
    )


def calculate_average(current, previous):

    if pd.isna(current) or pd.isna(previous):
        return np.nan

    return (
        float(current) + float(previous)
    ) / 2


def calculate_cagr(
    beginning_value,
    ending_value,
    periods
):

    if (
        pd.isna(beginning_value)
        or pd.isna(ending_value)
        or periods <= 0
        or beginning_value <= 0
        or ending_value <= 0
    ):
        return np.nan

    result = (
        (
            float(ending_value)
            / float(beginning_value)
        ) ** (1 / periods)
        - 1
    ) * 100

    return result if np.isfinite(result) else np.nan


def calculate_free_cash_flow(row):

    if row is None:
        return np.nan

    return (
        row["operating_cash_flow"]
        - row["capital_expenditure"]
    )


# ============================================================
# 6. COMPANY-YEAR KPI CALCULATIONS
# ============================================================

def calculate_company_year_kpis(
    current,
    previous=None,
    beginning=None
):

    revenue = current["revenue"]
    net_income = current["net_income"]
    operating_income = current["operating_income"]

    assets = current["total_assets"]
    liabilities = current["total_liabilities"]
    equity = current["shareholders_equity"]

    current_assets = current["current_assets"]
    current_liabilities = current["current_liabilities"]

    cash = current["cash_and_equivalents"]

    operating_cash_flow = current["operating_cash_flow"]
    capex = current["capital_expenditure"]

    total_debt = (
        current["short_term_debt"]
        + current["long_term_debt"]
    )

    working_capital = (
        current_assets - current_liabilities
    )

    free_cash_flow = calculate_free_cash_flow(
        current
    )

    previous_revenue = np.nan
    previous_net_income = np.nan
    previous_operating_income = np.nan
    previous_assets = np.nan
    previous_equity = np.nan
    previous_fcf = np.nan

    if previous is not None:

        previous_revenue = previous["revenue"]

        previous_net_income = (
            previous["net_income"]
        )

        previous_operating_income = (
            previous["operating_income"]
        )

        previous_assets = previous["total_assets"]

        previous_equity = (
            previous["shareholders_equity"]
        )

        previous_fcf = calculate_free_cash_flow(
            previous
        )

    average_assets = calculate_average(
        assets,
        previous_assets
    )

    average_equity = calculate_average(
        equity,
        previous_equity
    )

    # --------------------------------------------------------
    # Growth KPIs
    # --------------------------------------------------------

    kpis = {

        "revenue_growth_yoy": calculate_growth(
            revenue,
            previous_revenue
        ),

        "net_income_growth_yoy": calculate_growth(
            net_income,
            previous_net_income
        ),

        "operating_income_growth_yoy": calculate_growth(
            operating_income,
            previous_operating_income
        ),

        "revenue_cagr": np.nan,

        "total_assets_growth_yoy": calculate_growth(
            assets,
            previous_assets
        ),
    }

    if (
        int(current["fiscal_year"]) == END_YEAR
        and beginning is not None
    ):

        kpis["revenue_cagr"] = calculate_cagr(
            beginning["revenue"],
            revenue,
            END_YEAR - START_YEAR
        )

    # --------------------------------------------------------
    # Profitability KPIs
    # --------------------------------------------------------

    kpis.update({

        "gross_profit_margin": safe_divide(
            current["gross_profit"],
            revenue,
            100
        ),

        "operating_profit_margin": safe_divide(
            operating_income,
            revenue,
            100
        ),

        "net_profit_margin": safe_divide(
            net_income,
            revenue,
            100
        ),

        "return_on_assets": safe_divide(
            net_income,
            average_assets,
            100
        ),

        "return_on_equity": safe_divide(
            net_income,
            average_equity,
            100
        ),
    })

    # --------------------------------------------------------
    # Liquidity KPIs
    # --------------------------------------------------------

    kpis.update({

        "current_ratio": safe_divide(
            current_assets,
            current_liabilities
        ),

        "cash_ratio": safe_divide(
            cash,
            current_liabilities
        ),

        "working_capital": working_capital,

        "working_capital_to_revenue": safe_divide(
            working_capital,
            revenue,
            100
        ),

        "operating_cash_flow_ratio": safe_divide(
            operating_cash_flow,
            current_liabilities
        ),
    })

    # --------------------------------------------------------
    # Solvency KPIs
    # --------------------------------------------------------

    kpis.update({

        "total_debt": total_debt,

        "debt_to_equity_ratio": safe_divide(
            total_debt,
            equity
        ),

        "debt_to_assets_ratio": safe_divide(
            total_debt,
            assets,
            100
        ),

        "liabilities_to_assets_ratio": safe_divide(
            liabilities,
            assets,
            100
        ),

        "equity_to_assets_ratio": safe_divide(
            equity,
            assets,
            100
        ),
    })

    # --------------------------------------------------------
    # Efficiency KPIs
    # --------------------------------------------------------

    kpis.update({

        "asset_turnover_ratio": safe_divide(
            revenue,
            average_assets
        ),

        "equity_multiplier": (
            safe_divide(
                average_assets,
                average_equity
            )
            if pd.notna(average_assets)
            and average_assets > 0
            else np.nan
        ),

        "operating_expense_ratio": safe_divide(
            current["operating_expenses"],
            revenue,
            100
        ),

        "cost_of_revenue_ratio": safe_divide(
            current["cost_of_revenue"],
            revenue,
            100
        ),
    })

    # --------------------------------------------------------
    # Cash Flow KPIs
    # --------------------------------------------------------

    kpis.update({

        "free_cash_flow": free_cash_flow,

        "free_cash_flow_margin": safe_divide(
            free_cash_flow,
            revenue,
            100
        ),

        "operating_cash_flow_margin": safe_divide(
            operating_cash_flow,
            revenue,
            100
        ),

        "free_cash_flow_growth": calculate_growth(
            free_cash_flow,
            previous_fcf
        ),

        "capital_expenditure_to_revenue": safe_divide(
            capex,
            revenue,
            100
        ),

        "cash_conversion_ratio": safe_divide(
            operating_cash_flow,
            net_income
        ),
    })

    if set(kpis) != set(KPI_COLUMNS):

        raise ValueError(
            "Calculated KPIs do not match configuration."
        )

    return kpis


# ============================================================
# 7. FINANCIAL WARNING PROPAGATION
# ============================================================

def get_applicable_warnings(
    ticker,
    fiscal_year,
    warnings
):

    applicable = warnings[
        (
            warnings["ticker"].isna()
            | warnings["ticker"].eq(ticker)
        )
        &
        (
            warnings["fiscal_year"].isna()
            | warnings["fiscal_year"].eq(fiscal_year)
        )
    ]

    return applicable


def get_debt_quality_status(
    ticker,
    fiscal_year,
    warnings
):

    applicable = get_applicable_warnings(
        ticker,
        fiscal_year,
        warnings
    )

    specific = applicable[
        applicable["check_name"].eq(
            "Debt Source Verification"
        )
    ]

    global_review = applicable[
        applicable["check_name"].eq(
            "Cross-Company Debt Definition Review"
        )
    ]

    if not specific.empty:

        return (
            "Provisional - Source Verification Required"
        )

    if not global_review.empty:

        return "Debt Definition Review Required"

    return "No Recorded Debt Warning"


# ============================================================
# 8. GENERATE FINANCIAL KPI DATASET
# ============================================================

def generate_kpi_dataset(data, warnings):

    source_lookup = {
        (row["ticker"], int(row["fiscal_year"])): row
        for row in data.to_dict(orient="records")
    }

    records = []

    for key in sorted(source_lookup):

        ticker, fiscal_year = key

        current = source_lookup[key]

        previous = source_lookup.get(
            (ticker, fiscal_year - 1)
        )

        beginning = source_lookup.get(
            (ticker, START_YEAR)
        )

        kpis = calculate_company_year_kpis(
            current,
            previous,
            beginning
        )

        applicable = get_applicable_warnings(
            ticker,
            fiscal_year,
            warnings
        )

        record = {
            column: current[column]
            for column in METADATA_COLUMNS
        }

        record.update(kpis)

        record["debt_data_quality_status"] = (
            get_debt_quality_status(
                ticker,
                fiscal_year,
                warnings
            )
        )

        record["source_warning_count"] = len(
            applicable
        )

        record["financial_data_status"] = (
            "Conditional Pass"
            if not applicable.empty
            else "No Recorded Source Warning"
        )

        records.append(record)

    result = pd.DataFrame(records)

    output_columns = (
        METADATA_COLUMNS
        + list(KPI_COLUMNS)
        + [
            "debt_data_quality_status",
            "source_warning_count",
            "financial_data_status",
        ]
    )

    return result[output_columns]


# ============================================================
# 9. KPI DATA DICTIONARY
# ============================================================

def generate_data_dictionary():

    records = []

    for key, definition in KPI_DEFINITIONS.items():

        records.append({

            "kpi_key": key,

            "kpi_name": definition["name"],

            "category": definition["category"],

            "formula": definition["formula"],

            "unit": definition["unit"],

            "dependencies": " | ".join(
                definition["dependencies"]
            ),

            "interpretation": definition["interpretation"],

            "direction": definition["direction"],

            "requires_previous_year":
                definition["requires_previous_year"],

            "debt_sensitive":
                definition["debt_sensitive"],

            "frequency": definition["frequency"],

            "calculation_rule":
                definition["calculation_rule"],
        })

    return pd.DataFrame(records)


# ============================================================
# 10. EXPECTED NULL IDENTIFICATION
# ============================================================

def get_expected_null_reason(
    kpi,
    fiscal_year
):

    if (
        kpi in HISTORICAL_KPIS
        and fiscal_year == START_YEAR
    ):

        return (
            "Previous fiscal year is outside "
            "the project scope."
        )

    if (
        kpi in PERIOD_END_KPIS
        and fiscal_year != END_YEAR
    ):

        return (
            "Full-period KPI is reported "
            "only in the final fiscal year."
        )

    return None


# ============================================================
# 11. KPI CALCULATION SUMMARY
# ============================================================

def generate_calculation_summary(data):

    records = []

    for key in KPI_COLUMNS:

        definition = KPI_DEFINITIONS[key]

        total = len(data)

        populated = int(
            data[key].notna().sum()
        )

        missing = total - populated

        expected_mask = data["fiscal_year"].map(
            lambda year: get_expected_null_reason(
                key,
                int(year)
            ) is not None
        )

        expected_nulls = int(
            expected_mask.sum()
        )

        unexpected_nulls = int(
            (
                data[key].isna()
                & ~expected_mask
            ).sum()
        )

        unexpected_populated = int(
            (
                data[key].notna()
                & expected_mask
            ).sum()
        )

        status = (
            "PASS"
            if unexpected_nulls == 0
            and unexpected_populated == 0
            else "FAIL"
        )

        records.append({

            "kpi_key": key,

            "kpi_name": definition["name"],

            "category": definition["category"],

            "unit": definition["unit"],

            "total_positions": total,

            "calculated_values": populated,

            "null_values": missing,

            "expected_null_values": expected_nulls,

            "unexpected_null_values": unexpected_nulls,

            "unexpected_populated_values":
                unexpected_populated,

            "availability_pct":
                populated / total * 100,

            "calculation_status": status,
        })

    return pd.DataFrame(records)


# ============================================================
# 12. KPI DATA QUALITY REPORT
# ============================================================

def generate_quality_report(data, warnings):

    records = []

    for row in data.to_dict(orient="records"):

        ticker = row["ticker"]

        fiscal_year = int(row["fiscal_year"])

        for key in KPI_COLUMNS:

            if pd.isna(row[key]):

                reason = get_expected_null_reason(
                    key,
                    fiscal_year
                )

                records.append({

                    "ticker": ticker,

                    "fiscal_year": fiscal_year,

                    "kpi_key": key,

                    "issue_type": (
                        "Expected Historical NULL"
                        if reason
                        else "Unexpected NULL"
                    ),

                    "status": (
                        "EXPECTED_NULL"
                        if reason
                        else "FAIL"
                    ),

                    "details": (
                        reason
                        or "Required source value or "
                           "valid denominator is unavailable."
                    ),
                })

        applicable = get_applicable_warnings(
            ticker,
            fiscal_year,
            warnings
        )

        debt_warnings = applicable[
            applicable["check_name"].isin([
                "Debt Source Verification",
                "Cross-Company Debt Definition Review",
            ])
        ]

        if not debt_warnings.empty:

            details = " | ".join(
                debt_warnings["check_name"].astype(str)
                + ": "
                + debt_warnings["details"].fillna("")
            )

            for key in DEBT_SENSITIVE_KPIS:

                records.append({

                    "ticker": ticker,

                    "fiscal_year": fiscal_year,

                    "kpi_key": key,

                    "issue_type": "Debt Source Warning",

                    "status": "WARNING",

                    "details": details,
                })

    # Preserve the original source warning records.

    for warning in warnings.to_dict(orient="records"):

        ticker = (
            "ALL"
            if pd.isna(warning["ticker"])
            else warning["ticker"]
        )

        fiscal_year = (
            "ALL"
            if pd.isna(warning["fiscal_year"])
            else int(warning["fiscal_year"])
        )

        records.append({

            "ticker": ticker,

            "fiscal_year": fiscal_year,

            "kpi_key": "SOURCE_DATA",

            "issue_type": warning["check_name"],

            "status": warning["status"],

            "details": warning["details"],
        })

    return pd.DataFrame(
        records,
        columns=[
            "ticker",
            "fiscal_year",
            "kpi_key",
            "issue_type",
            "status",
            "details",
        ]
    )


# ============================================================
# 13. KPI OUTPUT VALIDATION
# ============================================================

def validate_kpi_output(
    data,
    summary,
    quality
):

    expected_rows = (
        len(COMPANIES)
        * (END_YEAR - START_YEAR + 1)
    )

    if len(data) != expected_rows:

        raise ValueError(
            "Unexpected KPI dataset row count."
        )

    if data.duplicated(
        ["ticker", "fiscal_year"]
    ).any():

        raise ValueError(
            "Duplicate KPI records detected."
        )

    if len(summary) != len(KPI_COLUMNS):

        raise ValueError(
            "KPI summary coverage is incomplete."
        )

    if summary["calculation_status"].eq("FAIL").any():

        failed = summary[
            summary["calculation_status"].eq("FAIL")
        ]

        raise ValueError(
            "KPI completeness validation failed:\n"
            + failed.to_string(index=False)
        )

    if quality["status"].eq("FAIL").any():

        raise ValueError(
            "Unexpected KPI quality failures detected."
        )

    numeric_values = data[
        list(KPI_COLUMNS)
    ].to_numpy(
        dtype=float,
        na_value=np.nan
    )

    if np.isinf(numeric_values).any():

        raise ValueError(
            "Infinite KPI values detected."
        )

    expected_nulls = (
        len(COMPANIES) * len(HISTORICAL_KPIS)
        + len(COMPANIES)
        * (END_YEAR - START_YEAR)
        * len(PERIOD_END_KPIS)
    )

    actual_nulls = int(
        data[list(KPI_COLUMNS)]
        .isna()
        .sum()
        .sum()
    )

    if actual_nulls != expected_nulls:

        raise ValueError(
            f"Expected {expected_nulls} NULL values; "
            f"found {actual_nulls}."
        )

    print("KPI output validation: PASSED")


# ============================================================
# 14. EXPORT KPI REPORTS
# ============================================================

def export_reports(
    data,
    dictionary,
    summary,
    quality
):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    data.to_csv(
        KPI_OUTPUT_PATH,
        index=False,
        encoding="utf-8",
        na_rep=""
    )

    dictionary.to_csv(
        DICTIONARY_OUTPUT_PATH,
        index=False,
        encoding="utf-8"
    )

    summary.to_csv(
        SUMMARY_OUTPUT_PATH,
        index=False,
        encoding="utf-8"
    )

    quality.to_csv(
        QUALITY_OUTPUT_PATH,
        index=False,
        encoding="utf-8"
    )

    print("\nGENERATED KPI REPORTS")
    print("-" * 70)

    for path in (
        KPI_OUTPUT_PATH,
        DICTIONARY_OUTPUT_PATH,
        SUMMARY_OUTPUT_PATH,
        QUALITY_OUTPUT_PATH,
    ):

        print(
            path.relative_to(BASE_DIR).as_posix()
        )


# ============================================================
# 15. DISPLAY FINANCIAL INSIGHTS
# ============================================================

def display_latest_year_insights(data):

    latest = data[
        data["fiscal_year"].eq(END_YEAR)
    ].copy()

    columns = [
        "ticker",
        "revenue_growth_yoy",
        "revenue_cagr",
        "net_profit_margin",
        "current_ratio",
        "return_on_assets",
        "return_on_equity",
        "free_cash_flow_margin",
    ]

    print(
        f"\nFISCAL YEAR {END_YEAR} KPI OVERVIEW"
    )

    print("-" * 70)

    print(
        latest[columns]
        .round(2)
        .to_string(index=False)
    )

    print(
        "\nNote: Percentage KPIs are expressed "
        "as percentage points, not decimal fractions."
    )

    print(
        "Debt-sensitive KPIs retain source warnings."
    )


# ============================================================
# 16. MAIN KPI PIPELINE
# ============================================================

def main():

    print("=" * 70)
    print("FINANCIAL KPI CALCULATION ENGINE")
    print("=" * 70)

    print("\n1. Validating KPI configuration...")

    validate_configuration()

    print("KPI configuration: PASSED")

    print("\n2. Loading financial data from SQLite...")

    financial_data, warnings = load_financial_data()

    print(
        f"Financial records loaded: "
        f"{len(financial_data)}"
    )

    print(
        f"Original source warnings: "
        f"{len(warnings)}"
    )

    print("\n3. Validating financial source data...")

    financial_data = validate_source_data(
        financial_data
    )

    print("\n4. Calculating financial KPIs...")

    kpi_data = generate_kpi_dataset(
        financial_data,
        warnings
    )

    print("\n5. Generating KPI data dictionary...")

    dictionary = generate_data_dictionary()

    print("\n6. Generating calculation summary...")

    summary = generate_calculation_summary(
        kpi_data
    )

    print("\n7. Generating KPI quality report...")

    quality = generate_quality_report(
        kpi_data,
        warnings
    )

    print("\n8. Validating calculated KPI output...")

    validate_kpi_output(
        kpi_data,
        summary,
        quality
    )

    print("\n9. Exporting financial KPI reports...")

    export_reports(
        kpi_data,
        dictionary,
        summary,
        quality
    )

    display_latest_year_insights(
        kpi_data
    )

    total_positions = int(
        summary["total_positions"].sum()
    )

    calculated_values = int(
        summary["calculated_values"].sum()
    )

    null_values = int(
        summary["null_values"].sum()
    )

    expected_nulls = int(
        summary["expected_null_values"].sum()
    )

    unexpected_nulls = int(
        summary["unexpected_null_values"].sum()
    )

    availability = (
        calculated_values
        / total_positions
        * 100
    )

    print("\nFINAL KPI CALCULATION SUMMARY")
    print("-" * 70)

    print(
        f"Companies               : "
        f"{kpi_data['ticker'].nunique()}"
    )

    print(
        f"Fiscal years            : "
        f"{START_YEAR}-{END_YEAR}"
    )

    print(
        f"Financial records       : "
        f"{len(kpi_data)}"
    )

    print(
        f"Financial categories    : "
        f"{len(KPI_CATEGORIES)}"
    )

    print(
        f"Financial KPIs          : "
        f"{len(KPI_COLUMNS)}"
    )

    print(
        f"Dataset columns         : "
        f"{len(kpi_data.columns)}"
    )

    print(
        f"Total KPI positions     : "
        f"{total_positions}"
    )

    print(
        f"Calculated KPI values   : "
        f"{calculated_values}"
    )

    print(
        f"NULL values             : "
        f"{null_values}"
    )

    print(
        f"Expected NULL values    : "
        f"{expected_nulls}"
    )

    print(
        f"Unexpected NULL values  : "
        f"{unexpected_nulls}"
    )

    print(
        f"KPI availability        : "
        f"{availability:.2f}%"
    )

    print(
        f"Original source warnings: "
        f"{len(warnings)}"
    )

    print(
        f"Quality report records  : "
        f"{len(quality)}"
    )

    print("Database access         : READ ONLY")
    print("KPI calculation status  : SUCCESS")

    if not warnings.empty:

        print(
            "Financial data status   : CONDITIONAL PASS"
        )

    else:

        print(
            "Financial data status   : "
            "NO RECORDED WARNINGS"
        )

    print("=" * 70)


# ============================================================
# 17. SCRIPT EXECUTION
# ============================================================

if __name__ == "__main__":

    main()
