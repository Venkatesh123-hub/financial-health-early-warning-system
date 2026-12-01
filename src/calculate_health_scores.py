
"""
Project: Financial Health & Early Warning System
File: calculate_health_scores.py

Purpose:
    Calculate weighted financial health scores,
    category scores, historical trends and peer rankings.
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
    CATEGORY_WEIGHTS,
    MINIMUM_WEIGHT_COVERAGE,
    MINIMUM_CATEGORY_COVERAGE,
    classify_score,
    validate_scoring_configuration,
)

from normalize_financial_kpis import (
    normalize_kpi,
    get_expected_missing_reason,
)

from financial_metrics import FISCAL_YEAR_ENDS


# ============================================================
# 1. FILE PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

SCORING_DIR = BASE_DIR / "data" / "scoring"

NORMALIZED_INPUT = (
    SCORING_DIR / "normalized_kpi_scores.csv"
)

COVERAGE_INPUT = (
    SCORING_DIR / "scoring_coverage_report.csv"
)

QUALITY_INPUT = (
    SCORING_DIR / "scoring_data_quality.csv"
)

HEALTH_SCORE_OUTPUT = (
    SCORING_DIR / "financial_health_scores.csv"
)

CATEGORY_SCORE_OUTPUT = (
    SCORING_DIR / "category_health_scores.csv"
)

CONTRIBUTION_OUTPUT = (
    SCORING_DIR / "kpi_score_contributions.csv"
)

TREND_OUTPUT = (
    SCORING_DIR / "health_score_trends.csv"
)

PEER_OUTPUT = (
    SCORING_DIR / "health_score_peer_rankings.csv"
)

TOLERANCE = 1e-8


# ============================================================
# 2. LOAD INPUT REPORTS
# ============================================================

def load_input_reports():

    paths = [
        NORMALIZED_INPUT,
        COVERAGE_INPUT,
        QUALITY_INPUT,
    ]

    for path in paths:

        if not path.is_file():

            raise FileNotFoundError(
                f"Missing input: "
                f"{path.relative_to(BASE_DIR)}"
            )

    normalized = pd.read_csv(NORMALIZED_INPUT)

    coverage = pd.read_csv(COVERAGE_INPUT)

    quality = pd.read_csv(QUALITY_INPUT)

    if quality["status"].eq("FAIL").any():

        raise ValueError(
            "Source data quality failures detected."
        )

    return normalized, coverage, quality


# ============================================================
# 3. VALIDATE NORMALIZED INPUT
# ============================================================

def validate_normalized_input(data, coverage):

    required_columns = {
        "ticker",
        "company_name",
        "fiscal_year",
        "fiscal_year_end",
        "currency",
        "category",
        "kpi_key",
        "original_value",
        "configured_weight",
        "normalized_score",
        "weighted_contribution",
        "normalization_status",
        "financial_data_status",
        "debt_data_quality_status",
        "source_warning_count",
        "model_version",
    }

    missing = required_columns - set(data.columns)

    if missing:

        raise ValueError(
            f"Missing columns: {sorted(missing)}"
        )

    expected_keys = {
        (ticker, year, key)
        for ticker in COMPANIES
        for year in range(
            START_YEAR,
            END_YEAR + 1,
        )
        for key in SCORING_KPIS
    }

    actual_keys = set(
        zip(
            data["ticker"],
            data["fiscal_year"],
            data["kpi_key"],
        )
    )

    if (
        actual_keys != expected_keys
        or len(data) != len(expected_keys)
    ):

        raise ValueError(
            "Invalid normalized KPI coverage."
        )

    if not data["model_version"].eq(
        MODEL_VERSION
    ).all():

        raise ValueError(
            "Scoring model version mismatch."
        )

    if not data["currency"].eq("USD").all():

        raise ValueError(
            "Unexpected financial currency."
        )

    for row in data.itertuples(index=False):

        config = SCORING_KPIS[row.kpi_key]

        if row.company_name != COMPANIES[row.ticker]:

            raise ValueError(
                "Company metadata mismatch."
            )

        expected_date = FISCAL_YEAR_ENDS[
            row.ticker
        ][int(row.fiscal_year)]

        if row.fiscal_year_end != expected_date:

            raise ValueError(
                "Fiscal year-end mismatch."
            )

        if row.category != config["category"]:

            raise ValueError(
                f"Category mismatch: {row.kpi_key}"
            )

        if not math.isclose(
            row.configured_weight,
            config["weight"],
            rel_tol=0,
            abs_tol=TOLERANCE,
        ):

            raise ValueError(
                f"Weight mismatch: {row.kpi_key}"
            )

        expected_score = normalize_kpi(
            row.original_value,
            config,
        )

        expected_missing = get_expected_missing_reason(
            row.kpi_key,
            int(row.fiscal_year),
        )

        if pd.isna(expected_score):

            if (
                not expected_missing
                or row.normalization_status != "EXPECTED_NULL"
                or not pd.isna(row.normalized_score)
                or not pd.isna(row.weighted_contribution)
            ):

                raise ValueError(
                    f"Invalid missing score: {row.kpi_key}"
                )

        else:

            if expected_missing:

                raise ValueError(
                    "Unexpected historical KPI value."
                )

            if row.normalization_status != "PASS":

                raise ValueError(
                    "Invalid normalization status."
                )

            if not math.isclose(
                row.normalized_score,
                expected_score,
                rel_tol=0,
                abs_tol=TOLERANCE,
            ):

                raise ValueError(
                    f"Normalization mismatch: {row.kpi_key}"
                )

            expected_contribution = (
                expected_score
                * config["weight"]
                / 100
            )

            if not math.isclose(
                row.weighted_contribution,
                expected_contribution,
                rel_tol=0,
                abs_tol=TOLERANCE,
            ):

                raise ValueError(
                    "Weighted contribution mismatch."
                )

    expected_coverage_keys = {
        (ticker, year, scope)
        for ticker in COMPANIES
        for year in range(
            START_YEAR,
            END_YEAR + 1,
        )
        for scope in [
            *CATEGORY_WEIGHTS,
            "Overall",
        ]
    }

    actual_coverage_keys = set(
        zip(
            coverage["ticker"],
            coverage["fiscal_year"],
            coverage["scope"],
        )
    )

    if (
        actual_coverage_keys != expected_coverage_keys
        or len(coverage) != len(expected_coverage_keys)
    ):

        raise ValueError(
            "Invalid scoring coverage report."
        )


# ============================================================
# 4. CALCULATE CATEGORY SCORES
# ============================================================

def calculate_category_score(group, category):

    configured_weight = CATEGORY_WEIGHTS[
        category
    ]

    available = group.dropna(
        subset=["normalized_score"]
    )

    available_weight = float(
        available["configured_weight"].sum()
    )

    coverage = (
        available_weight / configured_weight
    )

    eligible = (
        available_weight > 0
        and coverage >= MINIMUM_CATEGORY_COVERAGE
    )

    if eligible:

        category_score = float(
            (
                available["normalized_score"]
                * available["configured_weight"]
            ).sum()
            / available_weight
        )

        weighted_points = (
            category_score
            * configured_weight
            / 100
        )

        status = (
            "Complete"
            if math.isclose(coverage, 1.0)
            else "Partial"
        )

    else:

        category_score = np.nan

        weighted_points = np.nan

        status = "Insufficient Data"

    return {
        "category": category,
        "configured_weight": configured_weight,
        "available_weight": available_weight,
        "coverage_pct": coverage * 100,
        "available_kpis": len(available),
        "configured_kpis": len(group),
        "category_score": category_score,
        "weighted_points": weighted_points,
        "category_status": status,
    }


# ============================================================
# 5. GENERATE CATEGORY SCORE DATASET
# ============================================================

def generate_category_scores(normalized):

    records = []

    for (ticker, year), group in normalized.groupby(
        ["ticker", "fiscal_year"],
        sort=True,
    ):

        for category in CATEGORY_WEIGHTS:

            category_group = group[
                group["category"] == category
            ]

            result = calculate_category_score(
                category_group,
                category,
            )

            records.append({
                "ticker": ticker,
                "company_name": COMPANIES[ticker],
                "fiscal_year": int(year),
                **result,
                "model_version": MODEL_VERSION,
            })

    return pd.DataFrame(records)


# ============================================================
# 6. GENERATE OVERALL HEALTH SCORES
# ============================================================

def generate_health_scores(
    normalized,
    categories,
    coverage,
):

    records = []

    for (ticker, year), group in normalized.groupby(
        ["ticker", "fiscal_year"],
        sort=True,
    ):

        category_data = categories[
            categories["ticker"].eq(ticker)
            & categories["fiscal_year"].eq(year)
        ]

        available = group.dropna(
            subset=["normalized_score"]
        )

        available_weight = float(
            available["configured_weight"].sum()
        )

        coverage_ratio = (
            available_weight / 100
        )

        eligible = (

            coverage_ratio >= MINIMUM_WEIGHT_COVERAGE

            and not category_data[
                "category_status"
            ].eq("Insufficient Data").any()
        )

        source_coverage = coverage[
            coverage["ticker"].eq(ticker)
            & coverage["fiscal_year"].eq(year)
            & coverage["scope"].eq("Overall")
        ].iloc[0]

        expected_eligibility = (
            "Eligible"
            if eligible
            else "Insufficient Data"
        )

        if source_coverage["eligibility"] != (
            expected_eligibility
        ):

            raise ValueError(
                "Overall coverage eligibility mismatch."
            )

        if not math.isclose(
            source_coverage["coverage_pct"],
            coverage_ratio * 100,
            rel_tol=0,
            abs_tol=TOLERANCE,
        ):

            raise ValueError(
                "Overall coverage percentage mismatch."
            )

        if eligible:

            health_score = float(
                category_data["weighted_points"].sum()
            )

            if not -TOLERANCE <= health_score <= (
                100 + TOLERANCE
            ):

                raise ValueError(
                    "Health score outside valid range."
                )

            health_score = min(
                100.0,
                max(0.0, health_score),
            )

            score_status = (
                "Complete"
                if math.isclose(coverage_ratio, 1.0)
                else "Partial"
            )

        else:

            health_score = np.nan

            score_status = "Insufficient Data"

        first = group.iloc[0]

        for column in [
            "financial_data_status",
            "debt_data_quality_status",
            "source_warning_count",
        ]:

            if group[column].nunique(
                dropna=False
            ) != 1 or group[column].isna().any():

                raise ValueError(
                    f"Inconsistent source status: {column}"
                )

        result = {

            "ticker": ticker,

            "company_name": COMPANIES[ticker],

            "fiscal_year": int(year),

            "fiscal_year_end": first[
                "fiscal_year_end"
            ],

            "financial_health_score": health_score,

            "health_classification": classify_score(
                health_score
            ),

            "available_kpis": len(available),

            "configured_kpis": len(SCORING_KPIS),

            "available_weight": available_weight,

            "coverage_pct": coverage_ratio * 100,

            "score_status": score_status,

            "financial_data_status": first[
                "financial_data_status"
            ],

            "debt_data_quality_status": first[
                "debt_data_quality_status"
            ],

            "source_warning_count": first[
                "source_warning_count"
            ],

            "model_version": MODEL_VERSION,
        }

        for _, row in category_data.iterrows():

            column_name = (
                row["category"]
                .lower()
                .replace(" ", "_")
                + "_score"
            )

            result[column_name] = row[
                "category_score"
            ]

        records.append(result)

    return pd.DataFrame(records)


# ============================================================
# 7. GENERATE KPI CONTRIBUTION REPORT
# ============================================================

def generate_contribution_report(
    normalized,
    categories,
    health_scores,
):

    category_lookup = {

        (
            row.ticker,
            row.fiscal_year,
            row.category,
        ): row

        for row in categories.itertuples(
            index=False
        )
    }

    health_lookup = {

        (
            row.ticker,
            row.fiscal_year,
        ): row

        for row in health_scores.itertuples(
            index=False
        )
    }

    records = []

    for row in normalized.itertuples(index=False):

        category = category_lookup[
            (
                row.ticker,
                row.fiscal_year,
                row.category,
            )
        ]

        health = health_lookup[
            (
                row.ticker,
                row.fiscal_year,
            )
        ]

        if (
            pd.notna(row.normalized_score)
            and pd.notna(health.financial_health_score)
        ):

            effective_weight = (
                row.configured_weight
                / category.available_weight
                * category.configured_weight
            )

            contribution = (
                row.normalized_score
                * effective_weight
                / 100
            )

            status = "Included"

        else:

            effective_weight = np.nan

            contribution = np.nan

            status = (
                "Missing KPI"
                if pd.isna(row.normalized_score)
                else "Overall Score Unavailable"
            )

        records.append({

            "ticker": row.ticker,

            "fiscal_year": row.fiscal_year,

            "category": row.category,

            "kpi_key": row.kpi_key,

            "original_value": row.original_value,

            "normalized_score": row.normalized_score,

            "configured_weight": row.configured_weight,

            "effective_weight": effective_weight,

            "health_score_contribution": contribution,

            "contribution_status": status,

            "model_version": MODEL_VERSION,
        })

    return pd.DataFrame(records)


# ============================================================
# 8. GENERATE HISTORICAL SCORE TRENDS
# ============================================================

def generate_score_trends(health_scores):

    records = []

    lookup = {

        (
            row.ticker,
            row.fiscal_year,
        ): row

        for row in health_scores.itertuples(
            index=False
        )
    }

    for row in health_scores.itertuples(index=False):

        previous = lookup.get(
            (
                row.ticker,
                row.fiscal_year - 1,
            )
        )

        current_score = row.financial_health_score

        previous_score = (
            previous.financial_health_score
            if previous is not None
            else np.nan
        )

        comparable = (

            pd.notna(current_score)

            and pd.notna(previous_score)

            and row.score_status == "Complete"

            and previous.score_status == "Complete"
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

            change = np.nan

            trend = "Not Comparable"

        records.append({

            "ticker": row.ticker,

            "company_name": row.company_name,

            "fiscal_year": row.fiscal_year,

            "current_health_score": current_score,

            "previous_health_score": previous_score,

            "score_change_points": change,

            "trend": trend,

            "health_classification": (
                row.health_classification
            ),

            "score_status": row.score_status,

            "financial_data_status": (
                row.financial_data_status
            ),

            "model_version": MODEL_VERSION,
        })

    return pd.DataFrame(records)


# ============================================================
# 9. GENERATE PEER RANKINGS
# ============================================================

def generate_peer_rankings(health_scores):

    rankings = health_scores[[
        "ticker",
        "company_name",
        "fiscal_year",
        "fiscal_year_end",
        "financial_health_score",
        "health_classification",
        "coverage_pct",
        "score_status",
        "financial_data_status",
        "model_version",
    ]].copy()

    rankings["peer_rank"] = np.nan

    rankings["peer_group_size"] = 0

    rankings["ranking_status"] = (
        "Not Comparable"
    )

    for year, group in rankings.groupby(
        "fiscal_year"
    ):

        eligible = group[
            group["score_status"].eq("Complete")
            & group["financial_health_score"].notna()
        ]

        if len(eligible) != len(COMPANIES):

            continue

        ranks = eligible[
            "financial_health_score"
        ].rank(
            method="min",
            ascending=False,
        )

        rankings.loc[
            eligible.index,
            "peer_rank",
        ] = ranks

        rankings.loc[
            eligible.index,
            "peer_group_size",
        ] = len(eligible)

        rankings.loc[
            eligible.index,
            "ranking_status",
        ] = "Model-Based Comparison"

    return rankings.sort_values(
        ["fiscal_year", "peer_rank", "ticker"],
        na_position="last",
    ).reset_index(drop=True)


# ============================================================
# 10. VALIDATE SCORING OUTPUT
# ============================================================

def validate_scoring_output(
    health,
    categories,
    contributions,
    trends,
    rankings,
):

    company_years = len(COMPANIES) * (
        END_YEAR - START_YEAR + 1
    )

    expected_sizes = [

        (health, company_years),

        (
            categories,
            company_years * len(CATEGORY_WEIGHTS),
        ),

        (
            contributions,
            company_years * len(SCORING_KPIS),
        ),

        (trends, company_years),

        (rankings, company_years),
    ]

    for report, expected in expected_sizes:

        if len(report) != expected:

            raise ValueError(
                "Unexpected scoring report size."
            )

    first_year = health[
        health["fiscal_year"].eq(START_YEAR)
    ]

    if first_year[
        "financial_health_score"
    ].notna().any():

        raise ValueError(
            "First-year score must remain unavailable."
        )

    later_years = health[
        health["fiscal_year"].gt(START_YEAR)
    ]

    if not later_years[
        "score_status"
    ].eq("Complete").all():

        raise ValueError(
            "Unexpected incomplete historical scores."
        )

    available = health.dropna(
        subset=["financial_health_score"]
    )

    if not available[
        "financial_health_score"
    ].between(0, 100).all():

        raise ValueError(
            "Invalid overall health score."
        )

    category_values = categories[
        "category_score"
    ].dropna()

    if not category_values.between(
        0, 100
    ).all():

        raise ValueError(
            "Invalid category score."
        )

    for row in health.itertuples(index=False):

        group = contributions[
            contributions["ticker"].eq(row.ticker)
            & contributions["fiscal_year"].eq(
                row.fiscal_year
            )
        ]

        if pd.isna(row.financial_health_score):

            if group[
                "health_score_contribution"
            ].notna().any():

                raise ValueError(
                    "Ineligible record has score contributions."
                )

            continue

        total = group[
            "health_score_contribution"
        ].sum()

        total_weight = group[
            "effective_weight"
        ].sum()

        if not math.isclose(
            total,
            row.financial_health_score,
            rel_tol=0,
            abs_tol=TOLERANCE,
        ):

            raise ValueError(
                "Contribution reconciliation failed."
            )

        if not math.isclose(
            total_weight,
            100,
            rel_tol=0,
            abs_tol=TOLERANCE,
        ):

            raise ValueError(
                "Effective weights do not total 100."
            )

        if row.health_classification != classify_score(
            row.financial_health_score
        ):

            raise ValueError(
                "Classification mismatch."
            )

    expected_scores = len(COMPANIES) * (
        END_YEAR - START_YEAR
    )

    if len(available) != expected_scores:

        raise ValueError(
            "Unexpected number of health scores."
        )

    expected_trends = len(COMPANIES) * (
        END_YEAR - START_YEAR - 1
    )

    if trends[
        "score_change_points"
    ].notna().sum() != expected_trends:

        raise ValueError(
            "Unexpected historical trend count."
        )

    if rankings[
        "peer_rank"
    ].notna().sum() != expected_scores:

        raise ValueError(
            "Unexpected peer ranking count."
        )


# ============================================================
# 11. EXPORT REPORTS
# ============================================================

def export_reports(
    health,
    categories,
    contributions,
    trends,
    rankings,
):

    SCORING_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    reports = [

        (health, HEALTH_SCORE_OUTPUT),

        (categories, CATEGORY_SCORE_OUTPUT),

        (contributions, CONTRIBUTION_OUTPUT),

        (trends, TREND_OUTPUT),

        (rankings, PEER_OUTPUT),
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
# 12. DISPLAY LATEST YEAR RESULTS
# ============================================================

def display_latest_results(
    health,
    categories,
    rankings,
):

    latest = rankings[
        rankings["fiscal_year"].eq(END_YEAR)
    ]

    columns = [
        "ticker",
        "financial_health_score",
        "health_classification",
        "coverage_pct",
        "peer_rank",
    ]

    print("\nLATEST YEAR FINANCIAL HEALTH SCORES")

    print("-" * 75)

    print(
        latest[columns]
        .round(2)
        .to_string(index=False)
    )

    latest_categories = categories[
        categories["fiscal_year"].eq(END_YEAR)
    ]

    comparison = latest_categories.pivot(
        index="category",
        columns="ticker",
        values="category_score",
    )

    comparison = comparison.reindex(
        list(CATEGORY_WEIGHTS)
    )

    print("\nLATEST YEAR CATEGORY SCORES")

    print("-" * 75)

    print(
        comparison.round(2).to_string()
    )

    history = health.pivot(
        index="fiscal_year",
        columns="ticker",
        values="financial_health_score",
    )

    print("\nHISTORICAL FINANCIAL HEALTH SCORES")

    print("-" * 75)

    print(
        history.round(2).to_string(
            na_rep="N/A"
        )
    )


# ============================================================
# 13. MAIN EXECUTION
# ============================================================

def main():

    print("=" * 75)

    print("FINANCIAL HEALTH SCORING ENGINE")

    print("=" * 75)

    validate_scoring_configuration()

    normalized, coverage, quality = (
        load_input_reports()
    )

    validate_normalized_input(
        normalized,
        coverage,
    )

    categories = generate_category_scores(
        normalized
    )

    health = generate_health_scores(
        normalized,
        categories,
        coverage,
    )

    contributions = generate_contribution_report(
        normalized,
        categories,
        health,
    )

    trends = generate_score_trends(
        health
    )

    rankings = generate_peer_rankings(
        health
    )

    validate_scoring_output(
        health,
        categories,
        contributions,
        trends,
        rankings,
    )

    export_reports(
        health,
        categories,
        contributions,
        trends,
        rankings,
    )

    display_latest_results(
        health,
        categories,
        rankings,
    )

    source_warnings = int(
        (
            quality["scope"].eq("SOURCE_DATA")
            & quality["status"].eq("WARNING")
        ).sum()
    )

    print("\nSCORING SUMMARY")

    print("-" * 75)

    print(f"Model name              : {MODEL_NAME}")

    print(f"Model version           : {MODEL_VERSION}")

    print(f"Companies               : {len(COMPANIES)}")

    print(f"Company-year records    : {len(health)}")

    print(
        f"Calculated health scores: "
        f"{health['financial_health_score'].notna().sum()}"
    )

    print(
        f"Unavailable scores      : "
        f"{health['financial_health_score'].isna().sum()}"
    )

    print(f"Category score records  : {len(categories)}")

    print(f"KPI contribution records: {len(contributions)}")

    print(f"Historical trend records: {len(trends)}")

    print(
        f"Comparable score changes: "
        f"{trends['score_change_points'].notna().sum()}"
    )

    print(f"Peer ranking records    : {len(rankings)}")

    print(
        f"Assigned peer rankings  : "
        f"{rankings['peer_rank'].notna().sum()}"
    )

    print(f"Original source warnings: {source_warnings}")

    print("\nHEALTH CLASSIFICATION DISTRIBUTION")

    print("-" * 75)

    print(
        health["health_classification"]
        .value_counts()
        .to_string()
    )

    print("\nScoring validation      : PASSED")

    print("Overall execution status: SUCCESS")

    print(
        "Financial source status : "
        + (
            "CONDITIONAL PASS"
            if source_warnings
            else "NO RECORDED SOURCE WARNING"
        )
    )

    print(
        "\nDisclaimer: Educational financial scoring model. "
        "Not an official credit rating or investment advice."
    )

    print("=" * 75)


if __name__ == "__main__":

    main()
