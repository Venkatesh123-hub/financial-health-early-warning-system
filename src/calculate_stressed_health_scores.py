
"""
Financial Stress Health Score Impact Engine.

Reuses the existing financial health scoring model
to evaluate hypothetical financial stress scenarios.

Historical financial scores remain unchanged.
"""

from pathlib import Path
from math import isclose, isfinite

import pandas as pd

from stress_config import (
    MODEL_VERSION,
    BASELINE_YEAR,
    COMPANIES,
    STRESS_SCENARIOS,
    EXPECTED_SIMULATION_COUNT,
    classify_health_score_impact,
    validate_stress_configuration,
)

from scoring_config import (
    MODEL_VERSION as SCORING_MODEL_VERSION,
    SCORING_KPIS,
    CATEGORY_WEIGHTS,
    MINIMUM_WEIGHT_COVERAGE,
    MINIMUM_CATEGORY_COVERAGE,
    classify_score,
    validate_scoring_configuration,
)

from normalize_financial_kpis import (
    normalize_kpi,
)


# ==================================================
# 1. FILE CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"

OUTPUT_DIR = DATA_DIR / "stress_testing"

STRESSED_KPI_FILE = (
    OUTPUT_DIR / "stressed_financial_kpis.csv"
)

BASELINE_SCORE_FILE = (
    DATA_DIR / "scoring/financial_health_scores.csv"
)

BASELINE_CATEGORY_FILE = (
    DATA_DIR / "scoring/category_health_scores.csv"
)

VALIDATION_FILE = (
    DATA_DIR / "scoring/health_score_validation_report.csv"
)

RECONCILIATION_FILE = (
    OUTPUT_DIR / "stress_baseline_kpi_reconciliation.csv"
)

TOLERANCE = 1e-7


# ==================================================
# 2. NUMERIC UTILITIES
# ==================================================

def numeric_or_none(value):

    if value is None or pd.isna(value):
        return None

    value = float(value)

    if not isfinite(value):
        raise ValueError(
            "Nonfinite scoring value."
        )

    return value


def values_match(first, second):

    first = numeric_or_none(first)
    second = numeric_or_none(second)

    if first is None or second is None:
        return first is None and second is None

    return isclose(
        first,
        second,
        rel_tol=1e-12,
        abs_tol=TOLERANCE,
    )


# ==================================================
# 3. LOAD AND VALIDATE INPUTS
# ==================================================

def load_inputs():

    for path in (
        STRESSED_KPI_FILE,
        BASELINE_SCORE_FILE,
        BASELINE_CATEGORY_FILE,
        VALIDATION_FILE,
        RECONCILIATION_FILE,
    ):

        if not path.exists():
            raise FileNotFoundError(path.name)

    for path in (
        VALIDATION_FILE,
        RECONCILIATION_FILE,
    ):

        report = pd.read_csv(path)

        if report.empty:
            raise ValueError(
                f"{path.name}: empty validation report."
            )

        if not report["status"].isin(
            ["PASS", "WARNING", "FAIL"]
        ).all():

            raise ValueError(
                f"{path.name}: invalid validation status."
            )

        if report["status"].eq("FAIL").any():

            raise ValueError(
                f"{path.name}: upstream validation failed."
            )

        if path == RECONCILIATION_FILE:

            if (
                len(report) != 90
                or not report["status"].eq("PASS").all()
            ):

                raise ValueError(
                    "Incomplete baseline KPI reconciliation."
                )

    stressed = pd.read_csv(
        STRESSED_KPI_FILE
    )

    historical = pd.read_csv(
        BASELINE_SCORE_FILE
    )

    historical_categories = pd.read_csv(
        BASELINE_CATEGORY_FILE
    )

    if len(stressed) != EXPECTED_SIMULATION_COUNT:

        raise ValueError(
            "Unexpected stressed KPI record count."
        )

    if stressed.duplicated(
        ["ticker", "scenario_id"]
    ).any():

        raise ValueError(
            "Duplicate company-scenario records."
        )

    expected_keys = {
        (ticker, scenario_id)
        for ticker in COMPANIES
        for scenario_id in STRESS_SCENARIOS
    }

    actual_keys = set(
        stressed[
            ["ticker", "scenario_id"]
        ].itertuples(index=False, name=None)
    )

    if actual_keys != expected_keys:

        raise ValueError(
            "Incomplete company-scenario coverage."
        )

    if not stressed["fiscal_year"].eq(
        BASELINE_YEAR
    ).all():

        raise ValueError(
            "Unexpected baseline fiscal year."
        )

    if not stressed["stress_model_version"].eq(
        MODEL_VERSION
    ).all():

        raise ValueError(
            "Stress model version mismatch."
        )

    historical = historical[
        historical["fiscal_year"].eq(BASELINE_YEAR)
    ].copy()

    historical_categories = historical_categories[
        historical_categories["fiscal_year"].eq(
            BASELINE_YEAR
        )
    ].copy()

    if (
        len(historical) != len(COMPANIES)
        or set(historical["ticker"]) != set(COMPANIES)
    ):

        raise ValueError(
            "Incomplete historical score coverage."
        )

    expected_category_keys = {
        (ticker, category)
        for ticker in COMPANIES
        for category in CATEGORY_WEIGHTS
    }

    actual_category_keys = set(
        historical_categories[
            ["ticker", "category"]
        ].itertuples(index=False, name=None)
    )

    if (
        actual_category_keys != expected_category_keys
        or historical_categories.duplicated(
            ["ticker", "category"]
        ).any()
    ):

        raise ValueError(
            "Incomplete historical category coverage."
        )

    for dataset in (
        historical,
        historical_categories,
    ):

        if not dataset["model_version"].eq(
            SCORING_MODEL_VERSION
        ).all():

            raise ValueError(
                "Historical scoring model version mismatch."
            )

    if not historical["score_status"].eq(
        "Complete"
    ).all():

        raise ValueError(
            "Historical baseline scores must be complete."
        )

    return (
        stressed,
        historical,
        historical_categories,
    )


# ==================================================
# 4. COMMON SCENARIO METADATA
# ==================================================

def scenario_metadata(row):

    return {
        "ticker": row["ticker"],
        "company_name": row["company_name"],
        "fiscal_year": int(row["fiscal_year"]),
        "fiscal_year_end": row["fiscal_year_end"],
        "scenario_id": row["scenario_id"],
        "scenario_name": row["scenario_name"],
        "scenario_group": row["scenario_group"],
        "stress_severity": row["stress_severity"],
        "scenario_type": row["scenario_type"],
        "financial_data_status": (
            row["financial_data_status"]
        ),
        "debt_data_quality_status": (
            row["debt_data_quality_status"]
        ),
        "source_warning_count": int(
            row["source_warning_count"]
        ),
        "stress_model_version": MODEL_VERSION,
        "scoring_model_version": SCORING_MODEL_VERSION,
    }


# ==================================================
# 5. NORMALIZE SCENARIO KPIS
# ==================================================

def normalize_scenario_kpis(row):

    records = []

    for kpi, config in SCORING_KPIS.items():

        original = numeric_or_none(
            row[kpi]
        )

        normalized = numeric_or_none(
            normalize_kpi(original, config)
        )

        if normalized is not None:

            if not 0 <= normalized <= 100:

                raise ValueError(
                    f"Invalid normalized score: {kpi}"
                )

        records.append({

            **scenario_metadata(row),

            "category": config["category"],

            "kpi_key": kpi,

            "original_value": original,

            "configured_weight": config["weight"],

            "normalized_score": normalized,

            "normalization_status": (
                "PASS"
                if normalized is not None
                else "Unavailable"
            ),
        })

    return records


# ==================================================
# 6. CALCULATE CATEGORY SCORES
# ==================================================

def calculate_scenario_categories(
    row,
    normalized,
):

    records = []

    for category, configured_weight in (
        CATEGORY_WEIGHTS.items()
    ):

        group = [
            item
            for item in normalized
            if item["category"] == category
        ]

        available = [
            item
            for item in group
            if item["normalized_score"] is not None
        ]

        available_weight = sum(
            item["configured_weight"]
            for item in available
        )

        coverage = (
            available_weight / configured_weight
        )

        eligible = (
            available_weight > 0
            and coverage + TOLERANCE
            >= MINIMUM_CATEGORY_COVERAGE
        )

        if eligible:

            category_score = sum(
                item["normalized_score"]
                * item["configured_weight"]
                for item in available
            ) / available_weight

            weighted_points = (
                category_score
                * configured_weight
                / 100
            )

            status = (
                "Complete"
                if values_match(coverage, 1.0)
                else "Partial"
            )

        else:

            category_score = None

            weighted_points = None

            status = "Insufficient Data"

        records.append({

            **scenario_metadata(row),

            "category": category,

            "configured_weight": configured_weight,

            "available_weight": available_weight,

            "coverage_pct": coverage * 100,

            "configured_kpis": len(group),

            "available_kpis": len(available),

            "category_score": category_score,

            "weighted_points": weighted_points,

            "category_status": status,
        })

    return records


# ==================================================
# 7. CALCULATE OVERALL HEALTH SCORE
# ==================================================

def calculate_scenario_health_score(
    row,
    normalized,
    categories,
):

    available = [
        item
        for item in normalized
        if item["normalized_score"] is not None
    ]

    available_weight = sum(
        item["configured_weight"]
        for item in available
    )

    coverage = available_weight / 100

    eligible = (
        coverage + TOLERANCE
        >= MINIMUM_WEIGHT_COVERAGE
        and all(
            item["category_score"] is not None
            for item in categories
        )
    )

    if eligible:

        score = sum(
            item["weighted_points"]
            for item in categories
        )

        if not -TOLERANCE <= score <= 100 + TOLERANCE:

            raise ValueError(
                "Overall score outside valid range."
            )

        score = min(100.0, max(0.0, score))

        score_status = (
            "Complete"
            if values_match(coverage, 1.0)
            else "Partial"
        )

    else:

        score = None

        score_status = "Insufficient Data"

    record = {

        **scenario_metadata(row),

        "financial_health_score": score,

        "health_classification": classify_score(score),

        "available_kpis": len(available),

        "configured_kpis": len(SCORING_KPIS),

        "available_weight": available_weight,

        "coverage_pct": coverage * 100,

        "score_status": score_status,
    }

    for category in categories:

        key = (
            category["category"]
            .lower()
            .replace(" ", "_")
            + "_score"
        )

        record[key] = category["category_score"]

    return record


# ==================================================
# 8. GENERATE SCORING CONTRIBUTIONS
# ==================================================

def calculate_contributions(
    normalized,
    categories,
    overall,
):

    category_lookup = {
        item["category"]: item
        for item in categories
    }

    records = []

    for item in normalized:

        category = category_lookup[
            item["category"]
        ]

        effective_weight = None

        contribution = None

        if item["normalized_score"] is None:

            status = "Missing KPI"

        elif overall["financial_health_score"] is None:

            status = "Overall Score Unavailable"

        else:

            effective_weight = (
                item["configured_weight"]
                / category["available_weight"]
                * category["configured_weight"]
            )

            contribution = (
                item["normalized_score"]
                * effective_weight
                / 100
            )

            status = "Included"

        records.append({

            **item,

            "effective_weight": effective_weight,

            "health_score_contribution": contribution,

            "contribution_status": status,
        })

    if overall["financial_health_score"] is not None:

        total_weight = sum(
            item["effective_weight"]
            for item in records
            if item["effective_weight"] is not None
        )

        total_contribution = sum(
            item["health_score_contribution"]
            for item in records
            if item["health_score_contribution"] is not None
        )

        if not values_match(total_weight, 100):

            raise ValueError(
                "Effective weights do not sum to 100."
            )

        if not values_match(
            total_contribution,
            overall["financial_health_score"],
        ):

            raise ValueError(
                "Score contribution reconciliation failed."
            )

    return records


# ==================================================
# 9. GENERATE ALL SCENARIO SCORES
# ==================================================

def generate_scenario_scores(stressed):

    normalized_records = []

    category_records = []

    score_records = []

    contribution_records = []

    for row in stressed.to_dict("records"):

        normalized = normalize_scenario_kpis(row)

        categories = calculate_scenario_categories(
            row,
            normalized,
        )

        overall = calculate_scenario_health_score(
            row,
            normalized,
            categories,
        )

        contributions = calculate_contributions(
            normalized,
            categories,
            overall,
        )

        normalized_records.extend(normalized)

        category_records.extend(categories)

        score_records.append(overall)

        contribution_records.extend(contributions)

    return (
        pd.DataFrame(normalized_records),
        pd.DataFrame(category_records),
        pd.DataFrame(score_records),
        pd.DataFrame(contribution_records),
    )


# ==================================================
# 10. BASELINE SCORE RECONCILIATION
# ==================================================

def reconcile_baseline_scores(
    scores,
    categories,
    historical,
    historical_categories,
):

    records = []

    baseline = scores[
        scores["scenario_id"].eq("ST000")
    ]

    baseline_categories = categories[
        categories["scenario_id"].eq("ST000")
    ]

    def add_check(
        ticker,
        metric,
        expected,
        actual,
        numeric=True,
    ):

        passed = (
            values_match(expected, actual)
            if numeric
            else expected == actual
        )

        records.append({

            "ticker": ticker,

            "fiscal_year": BASELINE_YEAR,

            "check_name": metric,

            "historical_value": expected,

            "recalculated_value": actual,

            "status": "PASS" if passed else "FAIL",

            "stress_model_version": MODEL_VERSION,

            "scoring_model_version": (
                SCORING_MODEL_VERSION
            ),
        })

    for ticker in COMPANIES:

        expected = historical[
            historical["ticker"].eq(ticker)
        ].iloc[0]

        actual = baseline[
            baseline["ticker"].eq(ticker)
        ].iloc[0]

        for metric in (
            "financial_health_score",
            "coverage_pct",
            "available_kpis",
            "available_weight",
        ):

            add_check(
                ticker,
                metric,
                expected[metric],
                actual[metric],
            )

        for metric in (
            "health_classification",
            "score_status",
        ):

            add_check(
                ticker,
                metric,
                expected[metric],
                actual[metric],
                numeric=False,
            )

        for category in CATEGORY_WEIGHTS:

            expected_category = historical_categories[
                historical_categories["ticker"].eq(ticker)
                & historical_categories["category"].eq(
                    category
                )
            ].iloc[0]

            actual_category = baseline_categories[
                baseline_categories["ticker"].eq(ticker)
                & baseline_categories["category"].eq(
                    category
                )
            ].iloc[0]

            for metric in (
                "category_score",
                "weighted_points",
                "coverage_pct",
            ):

                add_check(
                    ticker,
                    f"{category}: {metric}",
                    expected_category[metric],
                    actual_category[metric],
                )

    report = pd.DataFrame(records)

    if report["status"].eq("FAIL").any():

        print(
            report[
                report["status"].eq("FAIL")
            ].to_string(index=False)
        )

        raise ValueError(
            "Baseline health score reconciliation failed."
        )

    return report


# ==================================================
# 11. HEALTH SCORE IMPACT ANALYSIS
# ==================================================

def generate_health_score_impact(scores):

    baseline_lookup = {
        row["ticker"]: row
        for row in scores[
            scores["scenario_id"].eq("ST000")
        ].to_dict("records")
    }

    records = []

    for row in scores.to_dict("records"):

        baseline = baseline_lookup[
            row["ticker"]
        ]

        baseline_score = numeric_or_none(
            baseline["financial_health_score"]
        )

        stressed_score = numeric_or_none(
            row["financial_health_score"]
        )

        comparable = (
            baseline_score is not None
            and stressed_score is not None
            and baseline["score_status"] == "Complete"
            and row["score_status"] == "Complete"
        )

        if comparable:

            change = stressed_score - baseline_score

            deterioration = baseline_score - stressed_score

            impact = classify_health_score_impact(
                baseline_score,
                stressed_score,
            )

            classification_changed = (
                baseline["health_classification"]
                != row["health_classification"]
            )

        else:

            change = None

            deterioration = None

            impact = "Insufficient Data"

            classification_changed = None

        record = {

            **scenario_metadata(row),

            "baseline_health_score": baseline_score,

            "stressed_health_score": stressed_score,

            "score_change_points": change,

            "score_deterioration_points": deterioration,

            "baseline_classification": (
                baseline["health_classification"]
            ),

            "stressed_classification": (
                row["health_classification"]
            ),

            "classification_changed": (
                classification_changed
            ),

            "impact_classification": impact,

            "coverage_pct": row["coverage_pct"],

            "score_status": row["score_status"],

            "comparison_status": (
                "Comparable"
                if comparable
                else "Not Comparable"
            ),
        }

        for category in CATEGORY_WEIGHTS:

            key = (
                category.lower().replace(" ", "_")
                + "_score"
            )

            first = numeric_or_none(
                baseline[key]
            )

            second = numeric_or_none(
                row[key]
            )

            record[f"baseline_{key}"] = first

            record[f"stressed_{key}"] = second

            record[f"{key}_change_points"] = (
                second - first
                if comparable
                and first is not None
                and second is not None
                else None
            )

        records.append(record)

    return pd.DataFrame(records)


# ==================================================
# 12. CATEGORY IMPACT ANALYSIS
# ==================================================

def generate_category_impact(categories):

    baseline_lookup = {
        (row["ticker"], row["category"]): row
        for row in categories[
            categories["scenario_id"].eq("ST000")
        ].to_dict("records")
    }

    records = []

    for row in categories.to_dict("records"):

        baseline = baseline_lookup[
            (row["ticker"], row["category"])
        ]

        first = numeric_or_none(
            baseline["category_score"]
        )

        second = numeric_or_none(
            row["category_score"]
        )

        comparable = (
            first is not None
            and second is not None
            and baseline["category_status"] == "Complete"
            and row["category_status"] == "Complete"
        )

        change = (
            second - first
            if comparable
            else None
        )

        records.append({

            **row,

            "baseline_category_score": first,

            "stressed_category_score": second,

            "category_change_points": change,

            "weighted_impact_points": (
                change * row["configured_weight"] / 100
                if change is not None
                else None
            ),

            "impact_classification": (
                classify_health_score_impact(first, second)
                if comparable
                else "Insufficient Data"
            ),

            "comparison_status": (
                "Comparable"
                if comparable
                else "Not Comparable"
            ),
        })

    return pd.DataFrame(records)


# ==================================================
# 13. COMPANY IMPACT SUMMARY
# ==================================================

def generate_company_impact_summary(impact):

    records = []

    for ticker, group in impact.groupby("ticker"):

        stress = group[
            group["scenario_id"].ne("ST000")
        ]

        comparable = stress[
            stress["comparison_status"].eq("Comparable")
        ]

        baseline = group[
            group["scenario_id"].eq("ST000")
        ].iloc[0]

        if comparable.empty:

            minimum = None

            maximum = None

            average = None

            worst_scenario = None

            maximum_deterioration = None

        else:

            minimum = comparable[
                "stressed_health_score"
            ].min()

            maximum = comparable[
                "stressed_health_score"
            ].max()

            average = comparable[
                "stressed_health_score"
            ].mean()

            worst = comparable.sort_values(
                ["stressed_health_score", "scenario_id"]
            ).iloc[0]

            worst_scenario = worst["scenario_id"]

            maximum_deterioration = comparable[
                "score_deterioration_points"
            ].max()

        records.append({

            "ticker": ticker,

            "company_name": baseline["company_name"],

            "fiscal_year": BASELINE_YEAR,

            "baseline_health_score": (
                baseline["baseline_health_score"]
            ),

            "baseline_classification": (
                baseline["baseline_classification"]
            ),

            "stress_scenarios": len(stress),

            "comparable_scenarios": len(comparable),

            "minimum_stressed_score": minimum,

            "maximum_stressed_score": maximum,

            "average_stressed_score": average,

            "maximum_score_deterioration": (
                maximum_deterioration
            ),

            "worst_scenario_id": worst_scenario,

            "deteriorating_scenarios": int(
                (
                    comparable["score_change_points"]
                    < -TOLERANCE
                ).sum()
            ),

            "improving_scenarios": int(
                (
                    comparable["score_change_points"]
                    > TOLERANCE
                ).sum()
            ),

            "stable_scenarios": int(
                (
                    comparable["score_change_points"].abs()
                    <= TOLERANCE
                ).sum()
            ),

            "classification_changes": int(
                comparable[
                    "classification_changed"
                ].eq(True).sum()
            ),

            "financial_data_status": (
                baseline["financial_data_status"]
            ),

            "source_warning_count": (
                baseline["source_warning_count"]
            ),

            "stress_model_version": MODEL_VERSION,

            "scoring_model_version": SCORING_MODEL_VERSION,
        })

    return pd.DataFrame(records)


# ==================================================
# 14. MAIN EXECUTION
# ==================================================

def main():

    print("=" * 65)

    print("FINANCIAL STRESS HEALTH SCORE IMPACT ENGINE")

    print("=" * 65)

    validate_stress_configuration()

    validate_scoring_configuration()

    (
        stressed,
        historical,
        historical_categories,
    ) = load_inputs()

    (
        normalized,
        categories,
        scores,
        contributions,
    ) = generate_scenario_scores(stressed)

    reconciliation = reconcile_baseline_scores(
        scores,
        categories,
        historical,
        historical_categories,
    )

    impact = generate_health_score_impact(scores)

    category_impact = generate_category_impact(
        categories
    )

    summary = generate_company_impact_summary(
        impact
    )

    expected_counts = {

        "normalized": (
            len(stressed) * len(SCORING_KPIS)
        ),

        "categories": (
            len(stressed) * len(CATEGORY_WEIGHTS)
        ),

        "scores": EXPECTED_SIMULATION_COUNT,
    }

    if (
        len(normalized) != expected_counts["normalized"]
        or len(categories) != expected_counts["categories"]
        or len(scores) != expected_counts["scores"]
        or len(contributions) != len(normalized)
        or len(impact) != len(scores)
        or len(category_impact) != len(categories)
        or len(summary) != len(COMPANIES)
        or len(reconciliation) != 72
    ):

        raise ValueError(
            "Unexpected scoring report record counts."
        )

    reports = {

        "stress_normalized_kpi_scores.csv":
            normalized,

        "stress_category_health_scores.csv":
            categories,

        "stressed_financial_health_scores.csv":
            scores,

        "stress_kpi_score_contributions.csv":
            contributions,

        "stress_baseline_score_reconciliation.csv":
            reconciliation,

        "stress_health_score_impact.csv":
            impact,

        "stress_category_score_impact.csv":
            category_impact,

        "stress_company_score_summary.csv":
            summary,
    }

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("\nGENERATED HEALTH SCORE REPORTS")

    print("-" * 65)

    for filename, report in reports.items():

        report.to_csv(
            OUTPUT_DIR / filename,
            index=False,
        )

        print(
            f"{filename:<45}"
            f"{len(report):>6} records"
        )

    print("\nHEALTH SCORE CALCULATION SUMMARY")

    print("-" * 65)

    print(
        f"Company-scenario simulations: {len(scores)}"
    )

    print(
        f"Scoring KPIs per simulation: {len(SCORING_KPIS)}"
    )

    print(
        f"Normalized KPI positions: {len(normalized)}"
    )

    print(
        f"Category score positions: {len(categories)}"
    )

    print(
        "Complete health scores: "
        f"{scores['score_status'].eq('Complete').sum()}"
    )

    print(
        "Partial health scores: "
        f"{scores['score_status'].eq('Partial').sum()}"
    )

    print(
        "Unavailable health scores: "
        f"{scores['financial_health_score'].isna().sum()}"
    )

    print(
        f"Baseline reconciliation checks: "
        f"{len(reconciliation)}"
    )

    print(
        "Baseline reconciliation failures: "
        f"{reconciliation['status'].eq('FAIL').sum()}"
    )

    print("\nHEALTH SCORE IMPACT CLASSIFICATION")

    print("-" * 65)

    print(
        impact["impact_classification"]
        .value_counts()
        .to_string()
    )

    print("\nSEVERE COMBINED STRESS HEALTH SCORES")

    print("-" * 65)

    severe = impact[
        impact["scenario_id"].eq("ST015")
    ][[
        "ticker",
        "baseline_health_score",
        "stressed_health_score",
        "score_change_points",
        "stressed_classification",
        "impact_classification",
    ]]

    print(
        severe.round(2).to_string(index=False)
    )

    print("\nCOMPANY STRESS SCORE SUMMARY")

    print("-" * 65)

    print(
        summary[[
            "ticker",
            "minimum_stressed_score",
            "maximum_score_deterioration",
            "worst_scenario_id",
            "classification_changes",
        ]].round(2).to_string(index=False)
    )

    print("\nBaseline score reconciliation: PASSED")

    print(
        "Financial stress health score analysis: SUCCESSFUL"
    )

    print(
        "Note: Health scores are model-based "
        "sensitivities, not credit ratings."
    )

    print(
        "Historical balance sheet values remain fixed."
    )

    print(
        "Existing source data warnings remain visible."
    )

    print("=" * 65)


if __name__ == "__main__":
    main()
