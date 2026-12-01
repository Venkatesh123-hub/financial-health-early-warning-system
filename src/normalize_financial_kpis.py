
"""
Project: Financial Health & Early Warning System
File: normalize_financial_kpis.py

Purpose:
    Normalize selected financial KPIs into scores
    between 0 and 100 using fixed scoring thresholds.
"""

import math
from pathlib import Path

import numpy as np
import pandas as pd

from scoring_config import (
    MODEL_NAME,
    MODEL_VERSION,
    COMPANIES,
    START_YEAR,
    END_YEAR,
    SCORING_KPIS,
    SCORING_KPI_COLUMNS,
    HISTORICAL_SCORING_KPIS,
    CATEGORY_WEIGHTS,
    MIN_SCORE,
    MAX_SCORE,
    MINIMUM_WEIGHT_COVERAGE,
    MINIMUM_CATEGORY_COVERAGE,
    validate_scoring_configuration,
)

from financial_metrics import FISCAL_YEAR_ENDS


# ============================================================
# 1. FILE PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

KPI_DIR = BASE_DIR / "data" / "kpi"

OUTPUT_DIR = BASE_DIR / "data" / "scoring"

KPI_INPUT_PATH = KPI_DIR / "financial_kpis.csv"

VALIDATION_INPUT_PATH = (
    KPI_DIR / "kpi_validation_report.csv"
)

QUALITY_INPUT_PATH = (
    KPI_DIR / "kpi_data_quality.csv"
)

NORMALIZED_OUTPUT_PATH = (
    OUTPUT_DIR / "normalized_kpi_scores.csv"
)

COVERAGE_OUTPUT_PATH = (
    OUTPUT_DIR / "scoring_coverage_report.csv"
)

SUMMARY_OUTPUT_PATH = (
    OUTPUT_DIR / "normalization_summary.csv"
)

QUALITY_OUTPUT_PATH = (
    OUTPUT_DIR / "scoring_data_quality.csv"
)

METADATA_COLUMNS = [
    "ticker",
    "company_name",
    "fiscal_year",
    "fiscal_year_end",
    "currency",
]


# ============================================================
# 2. NORMALIZATION FUNCTIONS
# ============================================================

def normalize_kpi(value, config):

    if value is None or pd.isna(value):
        return np.nan

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(
            "KPI value must be finite."
        )

    zero = config["score_zero"]
    fifty = config["score_fifty"]
    hundred = config["score_hundred"]

    direction = config["direction"]

    if direction == "lower":

        value = -value
        zero = -zero
        fifty = -fifty
        hundred = -hundred

    elif direction != "higher":

        raise ValueError(
            f"Invalid scoring direction: {direction}"
        )

    if not zero < fifty < hundred:

        raise ValueError(
            "Invalid normalization thresholds."
        )

    if value <= zero:

        return MIN_SCORE

    if value >= hundred:

        return MAX_SCORE

    if value <= fifty:

        score = (
            (value - zero)
            / (fifty - zero)
            * 50
        )

    else:

        score = (
            50
            + (
                (value - fifty)
                / (hundred - fifty)
                * 50
            )
        )

    return float(
        max(
            MIN_SCORE,
            min(MAX_SCORE, score)
        )
    )


def calculate_weighted_contribution(
    normalized_score,
    weight,
):

    if pd.isna(normalized_score):

        return np.nan

    return float(
        normalized_score * weight / 100
    )


def get_expected_missing_reason(
    kpi_key,
    fiscal_year,
):

    if (
        kpi_key in HISTORICAL_SCORING_KPIS
        and fiscal_year == START_YEAR
    ):

        return (
            "Previous fiscal year is outside "
            "the project scope."
        )

    return None


# ============================================================
# 3. LOAD INPUT DATA
# ============================================================

def load_input_data():

    required_files = [
        KPI_INPUT_PATH,
        VALIDATION_INPUT_PATH,
        QUALITY_INPUT_PATH,
    ]

    for path in required_files:

        if not path.is_file():

            raise FileNotFoundError(
                f"Required file not found: "
                f"{path.relative_to(BASE_DIR)}"
            )

    data = pd.read_csv(KPI_INPUT_PATH)

    validation = pd.read_csv(
        VALIDATION_INPUT_PATH
    )

    quality = pd.read_csv(
        QUALITY_INPUT_PATH
    )

    for name, report in [
        ("Validation", validation),
        ("Data quality", quality),
    ]:

        if "status" not in report.columns:

            raise ValueError(
                f"{name} report has no status column."
            )

        if report.empty:

            raise ValueError(
                f"{name} report is empty."
            )

        allowed = (
            {"PASS", "WARNING", "FAIL"}
            if name == "Validation"
            else {"EXPECTED_NULL", "WARNING", "FAIL"}
        )

        if (
            report["status"].isna().any()
            or not set(report["status"]).issubset(allowed)
        ):

            raise ValueError(
                f"Invalid status in {name} report."
            )

        if report["status"].eq("FAIL").any():

            raise ValueError(
                f"{name} failures detected. "
                "Normalization stopped."
            )

    return data, validation, quality


# ============================================================
# 4. VALIDATE SOURCE DATA
# ============================================================

def validate_source_data(data):

    required_columns = (
        METADATA_COLUMNS
        + list(SCORING_KPI_COLUMNS)
        + [
            "financial_data_status",
            "debt_data_quality_status",
            "source_warning_count",
        ]
    )

    missing_columns = (
        set(required_columns)
        - set(data.columns)
    )

    if missing_columns:

        raise ValueError(
            f"Missing required columns: "
            f"{sorted(missing_columns)}"
        )

    expected_records = len(COMPANIES) * (
        END_YEAR - START_YEAR + 1
    )

    if len(data) != expected_records:

        raise ValueError(
            f"Expected {expected_records} records, "
            f"found {len(data)}."
        )

    if data[METADATA_COLUMNS].isna().any().any():

        raise ValueError(
            "Missing financial metadata."
        )

    if data.duplicated(
        ["ticker", "fiscal_year"]
    ).any():

        raise ValueError(
            "Duplicate company-year records."
        )

    expected_keys = {
        (ticker, year)
        for ticker in COMPANIES
        for year in range(
            START_YEAR,
            END_YEAR + 1,
        )
    }

    actual_keys = set(
        zip(
            data["ticker"],
            data["fiscal_year"],
        )
    )

    if actual_keys != expected_keys:

        raise ValueError(
            "Unexpected company-year coverage."
        )

    if not data["currency"].eq("USD").all():

        raise ValueError(
            "Unexpected financial currency."
        )

    for row in data.itertuples(index=False):

        if row.company_name != COMPANIES[row.ticker]:

            raise ValueError(
                f"Company name mismatch: {row.ticker}"
            )

        expected_date = FISCAL_YEAR_ENDS[
            row.ticker
        ][int(row.fiscal_year)]

        if str(row.fiscal_year_end) != expected_date:

            raise ValueError(
                f"Fiscal year-end mismatch: "
                f"{row.ticker} {row.fiscal_year}"
            )

    for key in SCORING_KPI_COLUMNS:

        data[key] = pd.to_numeric(
            data[key],
            errors="raise",
        )

        if np.isinf(data[key]).any():

            raise ValueError(
                f"Infinite KPI values: {key}"
            )

    return data.sort_values(
        ["ticker", "fiscal_year"]
    ).reset_index(drop=True)


# ============================================================
# 5. GENERATE NORMALIZED KPI SCORES
# ============================================================

def generate_normalized_scores(data):

    records = []

    for _, row in data.iterrows():

        for key, config in SCORING_KPIS.items():

            value = row[key]

            fiscal_year = int(
                row["fiscal_year"]
            )

            expected_reason = (
                get_expected_missing_reason(
                    key,
                    fiscal_year,
                )
            )

            score = normalize_kpi(
                value,
                config,
            )

            contribution = (
                calculate_weighted_contribution(
                    score,
                    config["weight"],
                )
            )

            if pd.isna(score):

                if expected_reason:

                    status = "EXPECTED_NULL"
                    details = expected_reason

                else:

                    status = "FAIL"

                    details = (
                        "Unexpected missing KPI value."
                    )

            elif expected_reason:

                status = "FAIL"

                details = (
                    "Historical KPI unexpectedly "
                    "populated without prior-year data."
                )

            else:

                status = "PASS"

                details = (
                    "KPI normalized successfully."
                )

            records.append({

                "ticker": row["ticker"],

                "company_name": row["company_name"],

                "fiscal_year": fiscal_year,

                "fiscal_year_end": row[
                    "fiscal_year_end"
                ],

                "currency": row["currency"],

                "category": config["category"],

                "kpi_key": key,

                "original_value": value,

                "direction": config["direction"],

                "score_zero": config["score_zero"],

                "score_fifty": config["score_fifty"],

                "score_hundred": config[
                    "score_hundred"
                ],

                "configured_weight": config["weight"],

                "normalized_score": score,

                "weighted_contribution": contribution,

                "normalization_status": status,

                "details": details,

                "financial_data_status": row[
                    "financial_data_status"
                ],

                "debt_data_quality_status": row[
                    "debt_data_quality_status"
                ],

                "source_warning_count": row[
                    "source_warning_count"
                ],

                "model_version": MODEL_VERSION,
            })

    return pd.DataFrame(records)


# ============================================================
# 6. GENERATE SCORING COVERAGE REPORT
# ============================================================

def generate_coverage_report(normalized):

    records = []

    grouped = normalized.groupby(
        ["ticker", "fiscal_year"],
        sort=True,
    )

    for (ticker, year), group in grouped:

        available = group[
            group["normalized_score"].notna()
        ]

        available_weight = float(
            available["configured_weight"].sum()
        )

        total_weight = float(
            group["configured_weight"].sum()
        )

        overall_coverage = (
            available_weight / total_weight
        )

        category_coverages = []

        for category, weight in CATEGORY_WEIGHTS.items():

            category_data = group[
                group["category"] == category
            ]

            category_available = category_data[
                category_data[
                    "normalized_score"
                ].notna()
            ]

            category_available_weight = float(
                category_available[
                    "configured_weight"
                ].sum()
            )

            coverage = (
                category_available_weight / weight
            )

            category_coverages.append(coverage)

            records.append({

                "ticker": ticker,

                "fiscal_year": int(year),

                "scope": category,

                "configured_weight": weight,

                "available_weight": (
                    category_available_weight
                ),

                "missing_weight": (
                    weight - category_available_weight
                ),

                "coverage_pct": coverage * 100,

                "minimum_required_pct": (
                    MINIMUM_CATEGORY_COVERAGE * 100
                ),

                "eligibility": (
                    "Eligible"
                    if coverage >= MINIMUM_CATEGORY_COVERAGE
                    else "Insufficient Data"
                ),
            })

        eligible = (

            overall_coverage
            >= MINIMUM_WEIGHT_COVERAGE

            and all(
                coverage >= MINIMUM_CATEGORY_COVERAGE
                for coverage in category_coverages
            )
        )

        records.append({

            "ticker": ticker,

            "fiscal_year": int(year),

            "scope": "Overall",

            "configured_weight": total_weight,

            "available_weight": available_weight,

            "missing_weight": (
                total_weight - available_weight
            ),

            "coverage_pct": overall_coverage * 100,

            "minimum_required_pct": (
                MINIMUM_WEIGHT_COVERAGE * 100
            ),

            "eligibility": (
                "Eligible"
                if eligible
                else "Insufficient Data"
            ),
        })

    return pd.DataFrame(records)


# ============================================================
# 7. GENERATE NORMALIZATION SUMMARY
# ============================================================

def generate_normalization_summary(normalized):

    records = []

    for key in SCORING_KPI_COLUMNS:

        group = normalized[
            normalized["kpi_key"] == key
        ]

        scores = group["normalized_score"]

        available = int(
            scores.notna().sum()
        )

        expected_null = int(
            group["normalization_status"]
            .eq("EXPECTED_NULL")
            .sum()
        )

        failures = int(
            group["normalization_status"]
            .eq("FAIL")
            .sum()
        )

        records.append({

            "kpi_key": key,

            "category": SCORING_KPIS[key][
                "category"
            ],

            "configured_weight": SCORING_KPIS[key][
                "weight"
            ],

            "total_positions": len(group),

            "normalized_values": available,

            "missing_values": int(
                scores.isna().sum()
            ),

            "expected_null_values": expected_null,

            "failure_count": failures,

            "minimum_score": scores.min(),

            "maximum_score": scores.max(),

            "average_score": scores.mean(),

            "availability_pct": (
                available / len(group) * 100
            ),

            "status": (
                "PASS"
                if failures == 0
                else "FAIL"
            ),
        })

    return pd.DataFrame(records)


# ============================================================
# 8. GENERATE DATA QUALITY REPORT
# ============================================================

def generate_quality_report(
    normalized,
    coverage,
    source_quality,
):

    records = []

    for _, row in normalized.iterrows():

        if row["normalization_status"] != "PASS":

            records.append({

                "ticker": row["ticker"],

                "fiscal_year": row["fiscal_year"],

                "scope": row["kpi_key"],

                "issue_type": "Normalization Coverage",

                "status": row[
                    "normalization_status"
                ],

                "details": row["details"],
            })

    insufficient = coverage[
        coverage["eligibility"]
        == "Insufficient Data"
    ]

    for _, row in insufficient.iterrows():

        records.append({

            "ticker": row["ticker"],

            "fiscal_year": row["fiscal_year"],

            "scope": row["scope"],

            "issue_type": "Insufficient Weight Coverage",

            "status": "WARNING",

            "details": (
                f"Available coverage: "
                f"{row['coverage_pct']:.2f}%. "
                f"Eligibility: Insufficient Data."
            ),
        })

    original_warnings = source_quality[
        source_quality["status"].eq("WARNING")
        & source_quality["kpi_key"].eq("SOURCE_DATA")
    ]

    for _, row in original_warnings.iterrows():

        records.append({

            "ticker": row["ticker"],

            "fiscal_year": row["fiscal_year"],

            "scope": "SOURCE_DATA",

            "issue_type": row["issue_type"],

            "status": "WARNING",

            "details": row["details"],
        })

    return pd.DataFrame(records)


# ============================================================
# 9. VALIDATE NORMALIZATION OUTPUT
# ============================================================

def validate_normalization_output(
    normalized,
    coverage,
    summary,
    quality,
):

    expected_company_years = len(COMPANIES) * (
        END_YEAR - START_YEAR + 1
    )

    expected_positions = (
        expected_company_years
        * len(SCORING_KPIS)
    )

    expected_nulls = (
        len(COMPANIES)
        * len(HISTORICAL_SCORING_KPIS)
    )

    if len(normalized) != expected_positions:

        raise ValueError(
            "Unexpected normalized dataset size."
        )

    if normalized.duplicated(
        ["ticker", "fiscal_year", "kpi_key"]
    ).any():

        raise ValueError(
            "Duplicate normalized KPI records."
        )

    if normalized[
        "normalization_status"
    ].eq("FAIL").any():

        raise ValueError(
            "Normalization failures detected."
        )

    actual_nulls = int(
        normalized["normalized_score"]
        .isna()
        .sum()
    )

    if actual_nulls != expected_nulls:

        raise ValueError(
            f"Expected {expected_nulls} NULL scores, "
            f"found {actual_nulls}."
        )

    available = normalized.dropna(
        subset=["normalized_score"]
    )

    if not available["normalized_score"].between(
        MIN_SCORE,
        MAX_SCORE,
    ).all():

        raise ValueError(
            "Normalized scores outside valid range."
        )

    if not (
        available["weighted_contribution"] >= 0
    ).all():

        raise ValueError(
            "Negative weighted contributions."
        )

    if not (
        available["weighted_contribution"]
        <= available["configured_weight"] + 1e-9
    ).all():

        raise ValueError(
            "Weighted contribution exceeds KPI weight."
        )

    expected_coverage_rows = (
        expected_company_years
        * (len(CATEGORY_WEIGHTS) + 1)
    )

    if len(coverage) != expected_coverage_rows:

        raise ValueError(
            "Unexpected coverage report size."
        )

    if not coverage["coverage_pct"].between(
        0,
        100,
    ).all():

        raise ValueError(
            "Invalid coverage percentage."
        )

    if len(summary) != len(SCORING_KPIS):

        raise ValueError(
            "Unexpected normalization summary size."
        )

    if summary["status"].eq("FAIL").any():

        raise ValueError(
            "Normalization summary contains failures."
        )

    if quality["status"].eq("FAIL").any():

        raise ValueError(
            "Data quality report contains failures."
        )

    overall = coverage[
        coverage["scope"] == "Overall"
    ]

    first_year = overall[
        overall["fiscal_year"] == START_YEAR
    ]

    if not first_year["eligibility"].eq(
        "Insufficient Data"
    ).all():

        raise ValueError(
            "First-year coverage rule failed."
        )

    later_years = overall[
        overall["fiscal_year"] > START_YEAR
    ]

    if not later_years["eligibility"].eq(
        "Eligible"
    ).all():

        raise ValueError(
            "Unexpected scoring ineligibility."
        )


# ============================================================
# 10. EXPORT REPORTS
# ============================================================

def export_reports(
    normalized,
    coverage,
    summary,
    quality,
):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    reports = [

        (normalized, NORMALIZED_OUTPUT_PATH),

        (coverage, COVERAGE_OUTPUT_PATH),

        (summary, SUMMARY_OUTPUT_PATH),

        (quality, QUALITY_OUTPUT_PATH),
    ]

    for report, path in reports:

        report.to_csv(
            path,
            index=False,
            encoding="utf-8",
            na_rep="",
        )

        print(
            f"Saved: {path.relative_to(BASE_DIR)}"
        )


# ============================================================
# 11. DISPLAY LATEST YEAR RESULTS
# ============================================================

def display_latest_year_scores(normalized):

    latest = normalized[
        normalized["fiscal_year"] == END_YEAR
    ]

    comparison = latest.pivot(
        index="kpi_key",
        columns="ticker",
        values="normalized_score",
    )

    comparison = comparison.reindex(
        SCORING_KPI_COLUMNS
    )

    print("\nLATEST YEAR NORMALIZED KPI SCORES")

    print("-" * 75)

    print(
        comparison.round(2).to_string()
    )


# ============================================================
# 12. MAIN EXECUTION
# ============================================================

def main():

    print("=" * 75)

    print("FINANCIAL KPI NORMALIZATION ENGINE")

    print("=" * 75)

    validate_scoring_configuration()

    data, validation, source_quality = (
        load_input_data()
    )

    data = validate_source_data(data)

    normalized = generate_normalized_scores(
        data
    )

    coverage = generate_coverage_report(
        normalized
    )

    summary = generate_normalization_summary(
        normalized
    )

    quality = generate_quality_report(
        normalized,
        coverage,
        source_quality,
    )

    validate_normalization_output(
        normalized,
        coverage,
        summary,
        quality,
    )

    export_reports(
        normalized,
        coverage,
        summary,
        quality,
    )

    display_latest_year_scores(normalized)

    overall = coverage[
        coverage["scope"] == "Overall"
    ]

    eligible = int(
        overall["eligibility"]
        .eq("Eligible")
        .sum()
    )

    insufficient = int(
        overall["eligibility"]
        .eq("Insufficient Data")
        .sum()
    )

    calculated = int(
        normalized["normalized_score"]
        .notna()
        .sum()
    )

    expected_nulls = int(
        normalized["normalization_status"]
        .eq("EXPECTED_NULL")
        .sum()
    )

    source_warnings = int(
        quality["scope"]
        .eq("SOURCE_DATA")
        .sum()
    )

    print("\nNORMALIZATION SUMMARY")

    print("-" * 75)

    print(f"Model name              : {MODEL_NAME}")

    print(f"Model version           : {MODEL_VERSION}")

    print(f"Companies               : {len(COMPANIES)}")

    print(f"Financial records       : {len(data)}")

    print(f"Selected scoring KPIs   : {len(SCORING_KPIS)}")

    print(f"Total KPI positions     : {len(normalized)}")

    print(f"Normalized scores       : {calculated}")

    print(f"Expected NULL scores    : {expected_nulls}")

    print(
        f"Unexpected NULL scores  : "
        f"{len(normalized) - calculated - expected_nulls}"
    )

    print(
        f"Normalization coverage  : "
        f"{calculated / len(normalized):.2%}"
    )

    print(f"Eligible company-years  : {eligible}")

    print(f"Insufficient data years : {insufficient}")

    print(f"Coverage report records : {len(coverage)}")

    print(f"Summary report records  : {len(summary)}")

    print(f"Original source warnings: {source_warnings}")

    print(f"Quality report records  : {len(quality)}")

    print("\nNormalization validation: PASSED")

    print("Overall execution status: SUCCESS")

    print(
        "Financial source status : "
        + (
            "CONDITIONAL PASS"
            if source_warnings
            else "NO RECORDED SOURCE WARNING"
        )
    )

    print("=" * 75)


if __name__ == "__main__":

    main()
