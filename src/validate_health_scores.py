
"""
Project: Financial Health & Early Warning System
File: validate_health_scores.py

Purpose:
    Independently validate normalized financial KPIs,
    financial health scores, category scores,
    weighted contributions, trends and peer rankings.
"""

from pathlib import Path
from decimal import Decimal
from collections import Counter
import csv
import sys

from scoring_config import (
    MODEL_VERSION,
    COMPANIES,
    START_YEAR,
    END_YEAR,
    SCORING_KPIS,
    CATEGORY_WEIGHTS,
    HISTORICAL_SCORING_KPIS,
    MINIMUM_WEIGHT_COVERAGE,
    MINIMUM_CATEGORY_COVERAGE,
    HEALTH_CLASSIFICATIONS,
)

from financial_metrics import FISCAL_YEAR_ENDS


# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

KPI_DIR = BASE_DIR / "data" / "kpi"

SCORING_DIR = BASE_DIR / "data" / "scoring"

OUTPUT_PATH = (
    SCORING_DIR / "health_score_validation_report.csv"
)

TOLERANCE = Decimal("0.00000001")

ZERO = Decimal("0")

HUNDRED = Decimal("100")

FIFTY = Decimal("50")

RESULTS = []

REPORT_FILES = {

    "source": KPI_DIR / "financial_kpis.csv",

    "source_quality": KPI_DIR / "kpi_data_quality.csv",

    "source_validation": (
        KPI_DIR / "kpi_validation_report.csv"
    ),

    "normalized": (
        SCORING_DIR / "normalized_kpi_scores.csv"
    ),

    "coverage": (
        SCORING_DIR / "scoring_coverage_report.csv"
    ),

    "summary": (
        SCORING_DIR / "normalization_summary.csv"
    ),

    "quality": (
        SCORING_DIR / "scoring_data_quality.csv"
    ),

    "health": (
        SCORING_DIR / "financial_health_scores.csv"
    ),

    "categories": (
        SCORING_DIR / "category_health_scores.csv"
    ),

    "contributions": (
        SCORING_DIR / "kpi_score_contributions.csv"
    ),

    "trends": (
        SCORING_DIR / "health_score_trends.csv"
    ),

    "rankings": (
        SCORING_DIR / "health_score_peer_rankings.csv"
    ),
}


# ============================================================
# 2. VALIDATION UTILITIES
# ============================================================

def decimal_value(value):

    if value is None or str(value).strip() == "":
        return None

    number = Decimal(str(value))

    if not number.is_finite():

        raise ValueError(
            f"Non-finite numeric value: {value}"
        )

    return number


def numbers_match(actual, expected):

    actual = decimal_value(actual)

    expected = decimal_value(expected)

    if actual is None or expected is None:

        return actual is None and expected is None

    return abs(actual - expected) <= TOLERANCE


def record_check(
    category,
    ticker,
    fiscal_year,
    check_name,
    passed,
    details,
    warning=False,
):

    status = (
        "WARNING"
        if warning
        else "PASS" if passed else "FAIL"
    )

    RESULTS.append({

        "category": category,

        "ticker": ticker,

        "fiscal_year": fiscal_year,

        "check_name": check_name,

        "status": status,

        "details": details,
    })


def check_number(
    category,
    ticker,
    year,
    check_name,
    actual,
    expected,
):

    record_check(
        category,
        ticker,
        year,
        check_name,
        numbers_match(actual, expected),
        f"Expected: {expected}; Actual: {actual}",
    )


def check_text(
    category,
    ticker,
    year,
    check_name,
    actual,
    expected,
):

    record_check(
        category,
        ticker,
        year,
        check_name,
        str(actual) == str(expected),
        f"Expected: {expected}; Actual: {actual}",
    )


def load_csv(path):

    if not path.is_file():

        raise FileNotFoundError(
            f"Missing report: {path.relative_to(BASE_DIR)}"
        )

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:

        return list(csv.DictReader(file))


def create_lookup(rows, columns):

    lookup = {}

    for row in rows:

        key = tuple(
            row[column]
            for column in columns
        )

        if key in lookup:

            raise ValueError(
                f"Duplicate record: {key}"
            )

        lookup[key] = row

    return lookup


# ============================================================
# 3. INDEPENDENT NORMALIZATION
# ============================================================

def independent_normalization(value, config):

    value = decimal_value(value)

    if value is None:

        return None

    anchors = [

        (
            Decimal(str(config["score_zero"])),
            ZERO,
        ),

        (
            Decimal(str(config["score_fifty"])),
            FIFTY,
        ),

        (
            Decimal(str(config["score_hundred"])),
            HUNDRED,
        ),
    ]

    anchors.sort(
        key=lambda item: item[0]
    )

    if value <= anchors[0][0]:

        return anchors[0][1]

    if value >= anchors[-1][0]:

        return anchors[-1][1]

    for index in range(len(anchors) - 1):

        left_value, left_score = anchors[index]

        right_value, right_score = anchors[index + 1]

        if left_value <= value <= right_value:

            fraction = (
                (value - left_value)
                / (right_value - left_value)
            )

            return (
                left_score
                + fraction * (
                    right_score - left_score
                )
            )

    raise ValueError(
        "Unable to normalize KPI value."
    )


def independent_classification(score):

    if score is None:

        return "Insufficient Data"

    for threshold, label in sorted(
        HEALTH_CLASSIFICATIONS,
        reverse=True,
    ):

        if score >= Decimal(str(threshold)):

            return label

    raise ValueError(
        "Invalid financial health score."
    )


# ============================================================
# 4. VALIDATE REPORT STRUCTURE
# ============================================================

def validate_report_structure(reports):

    company_years = len(COMPANIES) * (
        END_YEAR - START_YEAR + 1
    )

    expected_counts = {

        "source": company_years,

        "normalized": (
            company_years * len(SCORING_KPIS)
        ),

        "coverage": (
            company_years
            * (len(CATEGORY_WEIGHTS) + 1)
        ),

        "summary": len(SCORING_KPIS),

        "health": company_years,

        "categories": (
            company_years * len(CATEGORY_WEIGHTS)
        ),

        "contributions": (
            company_years * len(SCORING_KPIS)
        ),

        "trends": company_years,

        "rankings": company_years,
    }

    for name, expected in expected_counts.items():

        check_number(
            "Report Structure",
            "ALL",
            "ALL",
            f"{name} record count",
            len(reports[name]),
            expected,
        )

    for name in [
        "source_quality",
        "source_validation",
        "quality",
    ]:

        failures = sum(
            row["status"] == "FAIL"
            for row in reports[name]
        )

        check_number(
            "Source Validation",
            "ALL",
            "ALL",
            f"{name} failure count",
            failures,
            0,
        )


# ============================================================
# 5. VALIDATE KPI NORMALIZATION
# ============================================================

def validate_normalized_scores(
    source,
    normalized,
):

    expected_scores = {}

    for ticker in COMPANIES:

        for year in range(
            START_YEAR,
            END_YEAR + 1,
        ):

            year = str(year)

            source_row = source[(ticker, year)]

            check_text(
                "Source Metadata",
                ticker,
                year,
                "Company name",
                source_row["company_name"],
                COMPANIES[ticker],
            )

            check_text(
                "Source Metadata",
                ticker,
                year,
                "Fiscal year end",
                source_row["fiscal_year_end"],
                FISCAL_YEAR_ENDS[ticker][int(year)],
            )

            check_text(
                "Source Metadata",
                ticker,
                year,
                "Currency",
                source_row["currency"],
                "USD",
            )

            for key, config in SCORING_KPIS.items():

                row = normalized[
                    (ticker, year, key)
                ]

                original = decimal_value(
                    source_row[key]
                )

                expected = independent_normalization(
                    original,
                    config,
                )

                weight = Decimal(
                    str(config["weight"])
                )

                historical_missing = (

                    int(year) == START_YEAR

                    and key in HISTORICAL_SCORING_KPIS
                )

                expected_status = (
                    "EXPECTED_NULL"
                    if historical_missing
                    else "PASS"
                )

                record_check(
                    "Missing Data",
                    ticker,
                    year,
                    f"{key}: historical availability",
                    (
                        original is None
                    ) == historical_missing,
                    "Historical missing-value policy.",
                )

                check_number(
                    "Normalization",
                    ticker,
                    year,
                    f"{key}: original value",
                    row["original_value"],
                    original,
                )

                check_number(
                    "Normalization",
                    ticker,
                    year,
                    f"{key}: normalized score",
                    row["normalized_score"],
                    expected,
                )

                check_number(
                    "Normalization",
                    ticker,
                    year,
                    f"{key}: configured weight",
                    row["configured_weight"],
                    weight,
                )

                check_text(
                    "Normalization",
                    ticker,
                    year,
                    f"{key}: category",
                    row["category"],
                    config["category"],
                )

                check_text(
                    "Normalization",
                    ticker,
                    year,
                    f"{key}: direction",
                    row["direction"],
                    config["direction"],
                )

                for threshold in [
                    "score_zero",
                    "score_fifty",
                    "score_hundred",
                ]:

                    check_number(
                        "Threshold Validation",
                        ticker,
                        year,
                        f"{key}: {threshold}",
                        row[threshold],
                        config[threshold],
                    )

                check_text(
                    "Normalization",
                    ticker,
                    year,
                    f"{key}: normalization status",
                    row["normalization_status"],
                    expected_status,
                )

                expected_contribution = (

                    expected * weight / HUNDRED

                    if expected is not None

                    else None
                )

                check_number(
                    "Normalization",
                    ticker,
                    year,
                    f"{key}: weighted contribution",
                    row["weighted_contribution"],
                    expected_contribution,
                )

                check_text(
                    "Model Version",
                    ticker,
                    year,
                    f"{key}: model version",
                    row["model_version"],
                    MODEL_VERSION,
                )

                for field in [
                    "financial_data_status",
                    "debt_data_quality_status",
                    "source_warning_count",
                ]:

                    check_text(
                        "Warning Propagation",
                        ticker,
                        year,
                        f"{key}: {field}",
                        row[field],
                        source_row[field],
                    )

                expected_scores[
                    (ticker, year, key)
                ] = expected

    return expected_scores


# ============================================================
# 6. VALIDATE CATEGORY SCORES AND COVERAGE
# ============================================================

def validate_category_scores(
    expected_scores,
    categories,
    coverage,
):

    expected_categories = {}

    for ticker in COMPANIES:

        for year in range(
            START_YEAR,
            END_YEAR + 1,
        ):

            year = str(year)

            for category, weight in CATEGORY_WEIGHTS.items():

                category_weight = Decimal(
                    str(weight)
                )

                selected = [

                    key

                    for key, config in SCORING_KPIS.items()

                    if config["category"] == category
                ]

                available = [

                    key

                    for key in selected

                    if expected_scores[
                        (ticker, year, key)
                    ] is not None
                ]

                available_weight = sum(

                    (
                        Decimal(
                            str(SCORING_KPIS[key]["weight"])
                        )

                        for key in available
                    ),

                    ZERO,
                )

                coverage_ratio = (
                    available_weight / category_weight
                )

                eligible = (

                    available_weight > ZERO

                    and coverage_ratio >= Decimal(
                        str(MINIMUM_CATEGORY_COVERAGE)
                    )
                )

                if eligible:

                    weighted_sum = sum(

                        (
                            expected_scores[
                                (ticker, year, key)
                            ]

                            * Decimal(
                                str(
                                    SCORING_KPIS[key]["weight"]
                                )
                            )

                            for key in available
                        ),

                        ZERO,
                    )

                    score = (
                        weighted_sum / available_weight
                    )

                    points = (
                        score * category_weight / HUNDRED
                    )

                    status = (

                        "Complete"

                        if coverage_ratio == Decimal("1")

                        else "Partial"
                    )

                else:

                    score = None

                    points = None

                    status = "Insufficient Data"

                row = categories[
                    (ticker, year, category)
                ]

                numeric_checks = {

                    "configured_weight": category_weight,

                    "available_weight": available_weight,

                    "coverage_pct": (
                        coverage_ratio * HUNDRED
                    ),

                    "available_kpis": len(available),

                    "configured_kpis": len(selected),

                    "category_score": score,

                    "weighted_points": points,
                }

                for field, expected in numeric_checks.items():

                    check_number(
                        "Category Scores",
                        ticker,
                        year,
                        f"{category}: {field}",
                        row[field],
                        expected,
                    )

                check_text(
                    "Category Scores",
                    ticker,
                    year,
                    f"{category}: category status",
                    row["category_status"],
                    status,
                )

                coverage_row = coverage[
                    (ticker, year, category)
                ]

                coverage_checks = {

                    "configured_weight": category_weight,

                    "available_weight": available_weight,

                    "missing_weight": (
                        category_weight - available_weight
                    ),

                    "coverage_pct": (
                        coverage_ratio * HUNDRED
                    ),

                    "minimum_required_pct": (
                        Decimal(
                            str(MINIMUM_CATEGORY_COVERAGE)
                        )
                        * HUNDRED
                    ),
                }

                for field, expected in coverage_checks.items():

                    check_number(
                        "Coverage",
                        ticker,
                        year,
                        f"{category}: {field}",
                        coverage_row[field],
                        expected,
                    )

                check_text(
                    "Coverage",
                    ticker,
                    year,
                    f"{category}: eligibility",
                    coverage_row["eligibility"],
                    (
                        "Eligible"
                        if eligible
                        else "Insufficient Data"
                    ),
                )

                expected_categories[
                    (ticker, year, category)
                ] = {

                    "score": score,

                    "points": points,

                    "available_weight": available_weight,

                    "available_kpis": len(available),

                    "configured_weight": category_weight,

                    "status": status,
                }

    return expected_categories


# ============================================================
# 7. VALIDATE OVERALL HEALTH SCORES
# ============================================================

def validate_health_scores(
    source,
    health,
    coverage,
    expected_categories,
):

    expected_health = {}

    for ticker in COMPANIES:

        for year in range(
            START_YEAR,
            END_YEAR + 1,
        ):

            year = str(year)

            category_results = [

                expected_categories[
                    (ticker, year, category)
                ]

                for category in CATEGORY_WEIGHTS
            ]

            available_weight = sum(

                (
                    item["available_weight"]

                    for item in category_results
                ),

                ZERO,
            )

            available_kpis = sum(

                item["available_kpis"]

                for item in category_results
            )

            eligible = (

                available_weight / HUNDRED

                >= Decimal(str(MINIMUM_WEIGHT_COVERAGE))

                and all(

                    item["score"] is not None

                    for item in category_results
                )
            )

            if eligible:

                score = sum(

                    (
                        item["points"]

                        for item in category_results
                    ),

                    ZERO,
                )

                status = (

                    "Complete"

                    if available_weight == HUNDRED

                    else "Partial"
                )

            else:

                score = None

                status = "Insufficient Data"

            classification = (
                independent_classification(score)
            )

            row = health[(ticker, year)]

            numeric_checks = {

                "financial_health_score": score,

                "available_kpis": available_kpis,

                "configured_kpis": len(SCORING_KPIS),

                "available_weight": available_weight,

                "coverage_pct": available_weight,
            }

            for field, expected in numeric_checks.items():

                check_number(
                    "Overall Health Score",
                    ticker,
                    year,
                    field,
                    row[field],
                    expected,
                )

            check_text(
                "Classification",
                ticker,
                year,
                "Health classification",
                row["health_classification"],
                classification,
            )

            check_text(
                "Overall Health Score",
                ticker,
                year,
                "Score status",
                row["score_status"],
                status,
            )

            for category in CATEGORY_WEIGHTS:

                field = (

                    category.lower().replace(" ", "_")

                    + "_score"
                )

                check_number(
                    "Overall Health Score",
                    ticker,
                    year,
                    field,
                    row[field],
                    expected_categories[
                        (ticker, year, category)
                    ]["score"],
                )

            for field in [
                "financial_data_status",
                "debt_data_quality_status",
                "source_warning_count",
            ]:

                check_text(
                    "Warning Propagation",
                    ticker,
                    year,
                    field,
                    row[field],
                    source[(ticker, year)][field],
                )

            coverage_row = coverage[
                (ticker, year, "Overall")
            ]

            check_number(
                "Coverage",
                ticker,
                year,
                "Overall available weight",
                coverage_row["available_weight"],
                available_weight,
            )

            check_number(
                "Coverage",
                ticker,
                year,
                "Overall coverage percentage",
                coverage_row["coverage_pct"],
                available_weight,
            )

            check_number(
                "Coverage",
                ticker,
                year,
                "Overall missing weight",
                coverage_row["missing_weight"],
                HUNDRED - available_weight,
            )

            check_text(
                "Coverage",
                ticker,
                year,
                "Overall eligibility",
                coverage_row["eligibility"],
                (
                    "Eligible"
                    if eligible
                    else "Insufficient Data"
                ),
            )

            expected_health[(ticker, year)] = {

                "score": score,

                "status": status,

                "classification": classification,
            }

    return expected_health


# ============================================================
# 8. VALIDATE KPI CONTRIBUTIONS
# ============================================================

def validate_contributions(
    contributions,
    expected_scores,
    expected_categories,
    expected_health,
):

    for ticker in COMPANIES:

        for year in range(
            START_YEAR,
            END_YEAR + 1,
        ):

            year = str(year)

            overall = expected_health[
                (ticker, year)
            ]["score"]

            actual_points = ZERO

            actual_weights = ZERO

            for key, config in SCORING_KPIS.items():

                row = contributions[
                    (ticker, year, key)
                ]

                normalized = expected_scores[
                    (ticker, year, key)
                ]

                category = expected_categories[
                    (
                        ticker,
                        year,
                        config["category"],
                    )
                ]

                weight = Decimal(
                    str(config["weight"])
                )

                if (
                    normalized is not None
                    and overall is not None
                ):

                    effective_weight = (

                        weight

                        / category["available_weight"]

                        * category["configured_weight"]
                    )

                    points = (

                        normalized

                        * effective_weight

                        / HUNDRED
                    )

                    status = "Included"

                else:

                    effective_weight = None

                    points = None

                    status = (

                        "Missing KPI"

                        if normalized is None

                        else "Overall Score Unavailable"
                    )

                check_number(
                    "KPI Contributions",
                    ticker,
                    year,
                    f"{key}: normalized score",
                    row["normalized_score"],
                    normalized,
                )

                check_number(
                    "KPI Contributions",
                    ticker,
                    year,
                    f"{key}: effective weight",
                    row["effective_weight"],
                    effective_weight,
                )

                check_number(
                    "KPI Contributions",
                    ticker,
                    year,
                    f"{key}: health score contribution",
                    row["health_score_contribution"],
                    points,
                )

                check_text(
                    "KPI Contributions",
                    ticker,
                    year,
                    f"{key}: contribution status",
                    row["contribution_status"],
                    status,
                )

                actual_points += (

                    decimal_value(
                        row["health_score_contribution"]
                    )

                    or ZERO
                )

                actual_weights += (

                    decimal_value(
                        row["effective_weight"]
                    )

                    or ZERO
                )

            check_number(
                "Score Reconciliation",
                ticker,
                year,
                "Total effective weights",
                actual_weights,
                HUNDRED if overall is not None else ZERO,
            )

            check_number(
                "Score Reconciliation",
                ticker,
                year,
                "Total KPI contributions",
                actual_points,
                overall if overall is not None else ZERO,
            )


# ============================================================
# 9. VALIDATE HISTORICAL TRENDS
# ============================================================

def validate_historical_trends(
    trends,
    expected_health,
):

    for ticker in COMPANIES:

        for year in range(
            START_YEAR,
            END_YEAR + 1,
        ):

            current = expected_health[
                (ticker, str(year))
            ]

            previous = expected_health.get(
                (ticker, str(year - 1))
            )

            current_score = current["score"]

            previous_score = (

                previous["score"]

                if previous is not None

                else None
            )

            comparable = (

                current_score is not None

                and previous_score is not None

                and current["status"] == "Complete"

                and previous["status"] == "Complete"
            )

            if comparable:

                change = (
                    current_score - previous_score
                )

                if change > TOLERANCE:

                    trend = "Improving"

                elif change < -TOLERANCE:

                    trend = "Deteriorating"

                else:

                    trend = "Stable"

            else:

                change = None

                trend = "Not Comparable"

            row = trends[
                (ticker, str(year))
            ]

            numeric_checks = {

                "current_health_score": current_score,

                "previous_health_score": previous_score,

                "score_change_points": change,
            }

            for field, expected in numeric_checks.items():

                check_number(
                    "Historical Trends",
                    ticker,
                    year,
                    field,
                    row[field],
                    expected,
                )

            check_text(
                "Historical Trends",
                ticker,
                year,
                "Trend classification",
                row["trend"],
                trend,
            )


# ============================================================
# 10. VALIDATE PEER RANKINGS
# ============================================================

def validate_peer_rankings(
    rankings,
    expected_health,
):

    for year in range(
        START_YEAR,
        END_YEAR + 1,
    ):

        year = str(year)

        eligible = {

            ticker: expected_health[
                (ticker, year)
            ]["score"]

            for ticker in COMPANIES

            if expected_health[
                (ticker, year)
            ]["status"] == "Complete"
        }

        comparable = (
            len(eligible) == len(COMPANIES)
        )

        for ticker in COMPANIES:

            row = rankings[(ticker, year)]

            expected_score = expected_health[
                (ticker, year)
            ]["score"]

            if comparable:

                expected_rank = 1 + sum(

                    score > eligible[ticker]

                    for score in eligible.values()
                )

                group_size = len(eligible)

                status = "Model-Based Comparison"

            else:

                expected_rank = None

                group_size = 0

                status = "Not Comparable"

            check_number(
                "Peer Rankings",
                ticker,
                year,
                "Financial health score",
                row["financial_health_score"],
                expected_score,
            )

            check_number(
                "Peer Rankings",
                ticker,
                year,
                "Peer rank",
                row["peer_rank"],
                expected_rank,
            )

            check_number(
                "Peer Rankings",
                ticker,
                year,
                "Peer group size",
                row["peer_group_size"],
                group_size,
            )

            check_text(
                "Peer Rankings",
                ticker,
                year,
                "Ranking status",
                row["ranking_status"],
                status,
            )


# ============================================================
# 11. VALIDATE NORMALIZATION SUMMARY
# ============================================================

def validate_normalization_summary(
    summary,
    expected_scores,
):

    for key in SCORING_KPIS:

        values = [

            score

            for (_, _, kpi_key), score
            in expected_scores.items()

            if kpi_key == key
        ]

        available = [

            value

            for value in values

            if value is not None
        ]

        missing = len(values) - len(available)

        row = summary[(key,)]

        expected = {

            "total_positions": len(values),

            "normalized_values": len(available),

            "missing_values": missing,

            "expected_null_values": missing,

            "failure_count": 0,

            "minimum_score": min(available),

            "maximum_score": max(available),

            "average_score": (
                sum(available, ZERO) / len(available)
            ),

            "availability_pct": (
                Decimal(len(available))
                / Decimal(len(values))
                * HUNDRED
            ),
        }

        for field, value in expected.items():

            check_number(
                "Normalization Summary",
                "ALL",
                "ALL",
                f"{key}: {field}",
                row[field],
                value,
            )

        check_text(
            "Normalization Summary",
            "ALL",
            "ALL",
            f"{key}: status",
            row["status"],
            "PASS",
        )


# ============================================================
# 12. VALIDATE SOURCE WARNING PRESERVATION
# ============================================================

def validate_source_warnings(reports):

    original = [

        row

        for row in reports["source_quality"]

        if row["status"] == "WARNING"

        and row["kpi_key"] == "SOURCE_DATA"
    ]

    propagated = [

        row

        for row in reports["quality"]

        if row["status"] == "WARNING"

        and row["scope"] == "SOURCE_DATA"
    ]

    def warning_identity(row):

        return (

            row["ticker"],

            row["fiscal_year"],

            row["issue_type"],

            row["details"],
        )

    original_warnings = Counter(
        warning_identity(row)
        for row in original
    )

    propagated_warnings = Counter(
        warning_identity(row)
        for row in propagated
    )

    record_check(
        "Warning Preservation",
        "ALL",
        "ALL",
        "Original source warning reconciliation",
        original_warnings == propagated_warnings,
        (
            f"Original warnings: {len(original)}; "
            f"Propagated warnings: {len(propagated)}"
        ),
    )

    for row in original:

        record_check(
            "Financial Source Quality",
            row["ticker"],
            row["fiscal_year"],
            row["issue_type"],
            True,
            row["details"],
            warning=True,
        )


# ============================================================
# 13. VALIDATE CLASSIFICATION DISTRIBUTION
# ============================================================

def validate_classification_distribution(
    health,
    expected_health,
):

    actual = Counter(

        row["health_classification"]

        for row in health.values()
    )

    expected = Counter(

        row["classification"]

        for row in expected_health.values()
    )

    record_check(
        "Classification",
        "ALL",
        "ALL",
        "Classification distribution",
        actual == expected,
        f"Expected: {dict(expected)}; Actual: {dict(actual)}",
    )


# ============================================================
# 14. EXPORT VALIDATION REPORT
# ============================================================

def export_validation_report():

    SCORING_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    columns = [

        "category",

        "ticker",

        "fiscal_year",

        "check_name",

        "status",

        "details",
    ]

    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns,
        )

        writer.writeheader()

        writer.writerows(RESULTS)


# ============================================================
# 15. MAIN EXECUTION
# ============================================================

def main():

    RESULTS.clear()

    print("=" * 75)

    print("INDEPENDENT FINANCIAL HEALTH SCORE VALIDATION")

    print("=" * 75)

    try:

        reports = {

            name: load_csv(path)

            for name, path in REPORT_FILES.items()
        }

        validate_report_structure(reports)

        source = create_lookup(
            reports["source"],
            ["ticker", "fiscal_year"],
        )

        normalized = create_lookup(
            reports["normalized"],
            ["ticker", "fiscal_year", "kpi_key"],
        )

        coverage = create_lookup(
            reports["coverage"],
            ["ticker", "fiscal_year", "scope"],
        )

        categories = create_lookup(
            reports["categories"],
            ["ticker", "fiscal_year", "category"],
        )

        health = create_lookup(
            reports["health"],
            ["ticker", "fiscal_year"],
        )

        contributions = create_lookup(
            reports["contributions"],
            ["ticker", "fiscal_year", "kpi_key"],
        )

        trends = create_lookup(
            reports["trends"],
            ["ticker", "fiscal_year"],
        )

        rankings = create_lookup(
            reports["rankings"],
            ["ticker", "fiscal_year"],
        )

        summary = create_lookup(
            reports["summary"],
            ["kpi_key"],
        )

        expected_scores = validate_normalized_scores(
            source,
            normalized,
        )

        expected_categories = validate_category_scores(
            expected_scores,
            categories,
            coverage,
        )

        expected_health = validate_health_scores(
            source,
            health,
            coverage,
            expected_categories,
        )

        validate_contributions(
            contributions,
            expected_scores,
            expected_categories,
            expected_health,
        )

        validate_historical_trends(
            trends,
            expected_health,
        )

        validate_peer_rankings(
            rankings,
            expected_health,
        )

        validate_normalization_summary(
            summary,
            expected_scores,
        )

        validate_source_warnings(reports)

        validate_classification_distribution(
            health,
            expected_health,
        )

    except Exception as error:

        record_check(
            "Execution",
            "ALL",
            "ALL",
            "Validation execution",
            False,
            str(error).replace(
                str(BASE_DIR),
                "<PROJECT_ROOT>",
            ),
        )

    export_validation_report()

    counts = Counter(
        row["status"]
        for row in RESULTS
    )

    category_counts = Counter(
        row["category"]
        for row in RESULTS
    )

    print("\nVALIDATION CHECKS BY CATEGORY")

    print("-" * 75)

    for category, count in sorted(
        category_counts.items()
    ):

        print(
            f"{category:<35} {count:>6}"
        )

    passed = counts["PASS"]

    failed = counts["FAIL"]

    warnings = counts["WARNING"]

    evaluated = passed + failed

    pass_rate = (

        passed / evaluated * 100

        if evaluated

        else 0
    )

    print("\nVALIDATION SUMMARY")

    print("-" * 75)

    print(f"Model version           : {MODEL_VERSION}")

    print(f"Total validation checks : {len(RESULTS)}")

    print(f"Passed checks           : {passed}")

    print(f"Failed checks           : {failed}")

    print(f"Source warnings         : {warnings}")

    print(f"Pass rate excl. warnings: {pass_rate:.2f}%")

    print(
        f"Validation report       : "
        f"{OUTPUT_PATH.relative_to(BASE_DIR)}"
    )

    if failed:

        print("\nFAILED VALIDATION CHECKS")

        print("-" * 75)

        for row in RESULTS:

            if row["status"] == "FAIL":

                print(

                    f"{row['ticker']} "

                    f"{row['fiscal_year']} | "

                    f"{row['check_name']} | "

                    f"{row['details']}"
                )

        print("\nOverall validation status: FAILED")

        return 1

    print("\nOverall validation status: PASSED")

    print(

        "Financial source status  : "

        + (

            "CONDITIONAL PASS"

            if warnings

            else "NO RECORDED SOURCE WARNING"
        )
    )

    print("=" * 75)

    return 0


if __name__ == "__main__":

    sys.exit(main())
