
"""
Project: Financial Health & Early Warning System
File: analyze_score_sensitivity.py

Purpose:
    Evaluate the sensitivity of financial health scores
    to alternative financial category weight allocations.
"""

import math
from pathlib import Path

import pandas as pd
import numpy as np

from scoring_config import (
    MODEL_VERSION,
    COMPANIES,
    START_YEAR,
    END_YEAR,
    CATEGORY_WEIGHTS,
    classify_score,
    validate_scoring_configuration,
)


# ============================================================
# 1. FILE PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

SCORING_DIR = BASE_DIR / "data" / "scoring"

HEALTH_INPUT = (
    SCORING_DIR / "financial_health_scores.csv"
)

CATEGORY_INPUT = (
    SCORING_DIR / "category_health_scores.csv"
)

VALIDATION_INPUT = (
    SCORING_DIR / "health_score_validation_report.csv"
)

SCENARIO_OUTPUT = (
    SCORING_DIR / "sensitivity_scenario_weights.csv"
)

RESULTS_OUTPUT = (
    SCORING_DIR / "score_sensitivity_results.csv"
)

SUMMARY_OUTPUT = (
    SCORING_DIR / "score_sensitivity_summary.csv"
)

RANKING_OUTPUT = (
    SCORING_DIR / "sensitivity_peer_rankings.csv"
)

TOLERANCE = 1e-8


# ============================================================
# 2. SCENARIO CONFIGURATION
# ============================================================

SCENARIOS = {

    "Baseline": dict(CATEGORY_WEIGHTS),

    "Growth Focused": {
        "Growth": 30,
        "Profitability": 20,
        "Liquidity": 10,
        "Solvency": 10,
        "Efficiency": 15,
        "Cash Flow": 15,
    },

    "Profitability Focused": {
        "Growth": 10,
        "Profitability": 35,
        "Liquidity": 15,
        "Solvency": 10,
        "Efficiency": 15,
        "Cash Flow": 15,
    },

    "Risk Focused": {
        "Growth": 10,
        "Profitability": 15,
        "Liquidity": 30,
        "Solvency": 30,
        "Efficiency": 5,
        "Cash Flow": 10,
    },

    "Cash Flow Focused": {
        "Growth": 10,
        "Profitability": 15,
        "Liquidity": 15,
        "Solvency": 15,
        "Efficiency": 10,
        "Cash Flow": 35,
    },
}


SCENARIO_DESCRIPTIONS = {

    "Baseline":
        "Original financial health scoring model.",

    "Growth Focused":
        "Prioritizes growth and business expansion.",

    "Profitability Focused":
        "Prioritizes profitability and operating performance.",

    "Risk Focused":
        "Prioritizes liquidity and balance sheet solvency.",

    "Cash Flow Focused":
        "Prioritizes cash generation and cash flow performance.",
}


# ============================================================
# 3. VALIDATE SCENARIO CONFIGURATION
# ============================================================

def validate_scenarios():

    validate_scoring_configuration()

    expected_categories = set(CATEGORY_WEIGHTS)

    for scenario, weights in SCENARIOS.items():

        if set(weights) != expected_categories:

            raise ValueError(
                f"Invalid categories: {scenario}"
            )

        for category, weight in weights.items():

            if not math.isfinite(weight) or weight <= 0:

                raise ValueError(
                    f"Invalid weight: {scenario}, {category}"
                )

        if not math.isclose(
            sum(weights.values()),
            100,
            rel_tol=0,
            abs_tol=TOLERANCE,
        ):

            raise ValueError(
                f"Weights do not total 100: {scenario}"
            )


# ============================================================
# 4. LOAD INPUT DATA
# ============================================================

def load_inputs():

    for path in [
        HEALTH_INPUT,
        CATEGORY_INPUT,
        VALIDATION_INPUT,
    ]:

        if not path.is_file():

            raise FileNotFoundError(
                f"Missing file: {path.relative_to(BASE_DIR)}"
            )

    health = pd.read_csv(HEALTH_INPUT)

    categories = pd.read_csv(CATEGORY_INPUT)

    validation = pd.read_csv(VALIDATION_INPUT)

    if validation.empty:

        raise ValueError(
            "Validation report is empty."
        )

    if not validation["status"].isin(
        ["PASS", "FAIL", "WARNING"]
    ).all():

        raise ValueError(
            "Unexpected validation status."
        )

    if validation["status"].eq("FAIL").any():

        raise ValueError(
            "Financial score validation failures detected."
        )

    return health, categories, validation


# ============================================================
# 5. VALIDATE INPUT DATA
# ============================================================

def validate_inputs(health, categories):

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
            health["ticker"],
            health["fiscal_year"],
        )
    )

    if (
        actual_keys != expected_keys
        or len(health) != len(expected_keys)
    ):

        raise ValueError(
            "Invalid company-year coverage."
        )

    expected_category_keys = {
        (ticker, year, category)
        for ticker, year in expected_keys
        for category in CATEGORY_WEIGHTS
    }

    actual_category_keys = set(
        zip(
            categories["ticker"],
            categories["fiscal_year"],
            categories["category"],
        )
    )

    if (
        actual_category_keys != expected_category_keys
        or len(categories) != len(expected_category_keys)
    ):

        raise ValueError(
            "Invalid category score coverage."
        )

    for data in [health, categories]:

        if not data["model_version"].eq(
            MODEL_VERSION
        ).all():

            raise ValueError(
                "Model version mismatch."
            )

    for row in health.itertuples(index=False):

        group = categories[
            categories["ticker"].eq(row.ticker)
            & categories["fiscal_year"].eq(
                row.fiscal_year
            )
        ]

        if row.fiscal_year == START_YEAR:

            if (
                pd.notna(row.financial_health_score)
                or row.score_status != "Insufficient Data"
            ):

                raise ValueError(
                    "Unexpected first-year score."
                )

        else:

            if row.score_status != "Complete":

                raise ValueError(
                    "Sensitivity analysis requires "
                    "complete baseline scores."
                )

            if not group["category_status"].eq(
                "Complete"
            ).all():

                raise ValueError(
                    "Incomplete category scores."
                )

            if not group["category_score"].between(
                0, 100
            ).all():

                raise ValueError(
                    "Invalid category score."
                )

            baseline = sum(
                item.category_score
                * CATEGORY_WEIGHTS[item.category]
                / 100
                for item in group.itertuples(index=False)
            )

            if not math.isclose(
                baseline,
                row.financial_health_score,
                rel_tol=0,
                abs_tol=TOLERANCE,
            ):

                raise ValueError(
                    "Baseline score reconciliation failed."
                )


# ============================================================
# 6. GENERATE SCENARIO WEIGHT REPORT
# ============================================================

def generate_scenario_weights():

    records = []

    for scenario, weights in SCENARIOS.items():

        for category, weight in weights.items():

            records.append({
                "scenario": scenario,
                "category": category,
                "weight_pct": weight,
                "baseline_weight_pct":
                    CATEGORY_WEIGHTS[category],
                "weight_change_points":
                    weight - CATEGORY_WEIGHTS[category],
                "description":
                    SCENARIO_DESCRIPTIONS[scenario],
                "model_version": MODEL_VERSION,
            })

    return pd.DataFrame(records)


# ============================================================
# 7. CALCULATE SCENARIO SCORES
# ============================================================

def calculate_scenario_score(category_scores, weights):

    if set(category_scores) != set(weights):

        raise ValueError(
            "Scenario category mismatch."
        )

    if any(
        pd.isna(value)
        for value in category_scores.values()
    ):

        return np.nan

    if any(
        not math.isfinite(value)
        or not 0 <= value <= 100
        for value in category_scores.values()
    ):

        raise ValueError(
            "Invalid category score."
        )

    return sum(
        category_scores[category] * weight / 100
        for category, weight in weights.items()
    )


def generate_sensitivity_results(health, categories):

    records = []

    for row in health.itertuples(index=False):

        group = categories[
            categories["ticker"].eq(row.ticker)
            & categories["fiscal_year"].eq(
                row.fiscal_year
            )
        ]

        category_scores = dict(
            zip(
                group["category"],
                group["category_score"],
            )
        )

        for scenario, weights in SCENARIOS.items():

            if row.score_status == "Complete":

                score = calculate_scenario_score(
                    category_scores,
                    weights,
                )

                change = (
                    score - row.financial_health_score
                )

                if abs(change) <= TOLERANCE:
                    change = 0.0

                classification = classify_score(score)

                classification_changed = (
                    classification
                    != row.health_classification
                )

                status = "Calculated"

            else:

                score = np.nan
                change = np.nan

                classification = "Insufficient Data"

                classification_changed = None

                status = "Insufficient Data"

            records.append({

                "ticker": row.ticker,

                "company_name": row.company_name,

                "fiscal_year": row.fiscal_year,

                "fiscal_year_end": row.fiscal_year_end,

                "scenario": scenario,

                "baseline_score":
                    row.financial_health_score,

                "scenario_score": score,

                "score_change_points": change,

                "baseline_classification":
                    row.health_classification,

                "scenario_classification":
                    classification,

                "classification_changed":
                    classification_changed,

                "scenario_status": status,

                "financial_data_status":
                    row.financial_data_status,

                "debt_data_quality_status":
                    row.debt_data_quality_status,

                "source_warning_count":
                    row.source_warning_count,

                "model_version": MODEL_VERSION,
            })

    return pd.DataFrame(records)


# ============================================================
# 8. GENERATE SCENARIO PEER RANKINGS
# ============================================================

def generate_sensitivity_rankings(results):

    rankings = results[[
        "ticker",
        "company_name",
        "fiscal_year",
        "fiscal_year_end",
        "scenario",
        "scenario_score",
        "scenario_classification",
        "financial_data_status",
        "model_version",
    ]].copy()

    rankings["scenario_rank"] = np.nan

    rankings["baseline_rank"] = np.nan

    rankings["rank_change"] = np.nan

    rankings["ranking_status"] = "Not Comparable"

    for (year, scenario), group in rankings.groupby(
        ["fiscal_year", "scenario"],
        sort=True,
    ):

        eligible = group[
            group["scenario_score"].notna()
        ]

        if len(eligible) != len(COMPANIES):

            continue

        ranks = eligible["scenario_score"].rank(
            ascending=False,
            method="min",
        )

        rankings.loc[
            eligible.index,
            "scenario_rank",
        ] = ranks

        rankings.loc[
            eligible.index,
            "ranking_status",
        ] = "Model-Based Comparison"

    baseline = rankings[
        rankings["scenario"].eq("Baseline")
    ]

    baseline_lookup = {
        (row.ticker, row.fiscal_year):
            row.scenario_rank
        for row in baseline.itertuples(index=False)
    }

    for index, row in rankings.iterrows():

        baseline_rank = baseline_lookup[
            (row["ticker"], row["fiscal_year"])
        ]

        rankings.at[
            index,
            "baseline_rank",
        ] = baseline_rank

        if (
            pd.notna(baseline_rank)
            and pd.notna(row["scenario_rank"])
        ):

            rankings.at[
                index,
                "rank_change",
            ] = (
                baseline_rank - row["scenario_rank"]
            )

    return rankings.sort_values(
        [
            "fiscal_year",
            "scenario",
            "scenario_rank",
            "ticker",
        ],
        na_position="last",
    ).reset_index(drop=True)


# ============================================================
# 9. GENERATE SENSITIVITY SUMMARY
# ============================================================

def generate_sensitivity_summary(results, rankings):

    records = []

    for (ticker, year), group in results.groupby(
        ["ticker", "fiscal_year"],
        sort=True,
    ):

        available = group[
            group["scenario_score"].notna()
        ]

        if available.empty:

            records.append({
                "ticker": ticker,
                "fiscal_year": year,
                "baseline_score": np.nan,
                "minimum_scenario_score": np.nan,
                "maximum_scenario_score": np.nan,
                "average_scenario_score": np.nan,
                "score_range_points": np.nan,
                "maximum_absolute_change": np.nan,
                "classification_changes": np.nan,
                "ranking_changes": np.nan,
                "sensitivity_level": "Insufficient Data",
                "best_scenario": None,
                "worst_scenario": None,
                "model_version": MODEL_VERSION,
            })

            continue

        minimum = available["scenario_score"].min()

        maximum = available["scenario_score"].max()

        score_range = maximum - minimum

        if score_range < 5:

            sensitivity = "Low"

        elif score_range < 10:

            sensitivity = "Moderate"

        else:

            sensitivity = "High"

        best = available.loc[
            available["scenario_score"].idxmax()
        ]

        worst = available.loc[
            available["scenario_score"].idxmin()
        ]

        peer_group = rankings[
            rankings["ticker"].eq(ticker)
            & rankings["fiscal_year"].eq(year)
        ]

        records.append({

            "ticker": ticker,

            "fiscal_year": year,

            "baseline_score":
                available["baseline_score"].iloc[0],

            "minimum_scenario_score": minimum,

            "maximum_scenario_score": maximum,

            "average_scenario_score":
                available["scenario_score"].mean(),

            "score_range_points": score_range,

            "maximum_absolute_change":
                available["score_change_points"].abs().max(),

            "classification_changes":
                int(
                    available[
                        "classification_changed"
                    ].eq(True).sum()
                ),

            "ranking_changes":
                int(
                    peer_group["rank_change"]
                    .dropna()
                    .ne(0)
                    .sum()
                ),

            "sensitivity_level": sensitivity,

            "best_scenario": best["scenario"],

            "worst_scenario": worst["scenario"],

            "model_version": MODEL_VERSION,
        })

    return pd.DataFrame(records)


# ============================================================
# 10. VALIDATE OUTPUT REPORTS
# ============================================================

def validate_outputs(
    weights,
    results,
    rankings,
    summary,
):

    company_years = len(COMPANIES) * (
        END_YEAR - START_YEAR + 1
    )

    expected_results = (
        company_years * len(SCENARIOS)
    )

    expected_calculated = (
        len(COMPANIES)
        * (END_YEAR - START_YEAR)
        * len(SCENARIOS)
    )

    if len(weights) != (
        len(SCENARIOS) * len(CATEGORY_WEIGHTS)
    ):

        raise ValueError(
            "Invalid scenario weight report size."
        )

    if len(results) != expected_results:

        raise ValueError(
            "Invalid scenario result count."
        )

    if len(rankings) != expected_results:

        raise ValueError(
            "Invalid ranking result count."
        )

    if len(summary) != company_years:

        raise ValueError(
            "Invalid sensitivity summary count."
        )

    for data in [results, rankings]:

        if data.duplicated(
            ["ticker", "fiscal_year", "scenario"]
        ).any():

            raise ValueError(
                "Duplicate sensitivity records."
            )

    calculated = results[
        results["scenario_score"].notna()
    ]

    if len(calculated) != expected_calculated:

        raise ValueError(
            "Unexpected calculated scenario count."
        )

    if not calculated["scenario_score"].between(
        -TOLERANCE,
        100 + TOLERANCE,
    ).all():

        raise ValueError(
            "Scenario score outside valid range."
        )

    baseline = calculated[
        calculated["scenario"].eq("Baseline")
    ]

    if not baseline["score_change_points"].abs().le(
        TOLERANCE
    ).all():

        raise ValueError(
            "Baseline scenario reconciliation failed."
        )

    first_year = results[
        results["fiscal_year"].eq(START_YEAR)
    ]

    if first_year["scenario_score"].notna().any():

        raise ValueError(
            "First-year scenario scores must be unavailable."
        )

    if not first_year["scenario_status"].eq(
        "Insufficient Data"
    ).all():

        raise ValueError(
            "Invalid first-year scenario status."
        )

    if rankings["scenario_rank"].notna().sum() != (
        expected_calculated
    ):

        raise ValueError(
            "Unexpected scenario ranking count."
        )

    for row in calculated.itertuples(index=False):

        if row.scenario_classification != classify_score(
            row.scenario_score
        ):

            raise ValueError(
                "Scenario classification mismatch."
            )

    print("Sensitivity output validation: PASSED")


# ============================================================
# 11. EXPORT REPORTS
# ============================================================

def export_reports(
    weights,
    results,
    rankings,
    summary,
):

    SCORING_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    reports = [

        (weights, SCENARIO_OUTPUT),

        (results, RESULTS_OUTPUT),

        (rankings, RANKING_OUTPUT),

        (summary, SUMMARY_OUTPUT),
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
# 12. DISPLAY RESULTS
# ============================================================

def display_results(results, rankings, summary):

    latest = results[
        results["fiscal_year"].eq(END_YEAR)
    ]

    comparison = latest.pivot(
        index="scenario",
        columns="ticker",
        values="scenario_score",
    ).reindex(list(SCENARIOS))

    print("\nLATEST YEAR SCENARIO SCORES")

    print("-" * 75)

    print(
        comparison.round(2).to_string()
    )

    latest_rankings = rankings[
        rankings["fiscal_year"].eq(END_YEAR)
    ]

    rank_comparison = latest_rankings.pivot(
        index="scenario",
        columns="ticker",
        values="scenario_rank",
    ).reindex(list(SCENARIOS))

    print("\nLATEST YEAR SCENARIO PEER RANKINGS")

    print("-" * 75)

    print(
        rank_comparison.to_string()
    )

    latest_summary = summary[
        summary["fiscal_year"].eq(END_YEAR)
    ]

    columns = [

        "ticker",

        "baseline_score",

        "minimum_scenario_score",

        "maximum_scenario_score",

        "score_range_points",

        "classification_changes",

        "ranking_changes",

        "sensitivity_level",
    ]

    print("\nLATEST YEAR SENSITIVITY SUMMARY")

    print("-" * 75)

    print(
        latest_summary[columns]
        .round(2)
        .to_string(index=False)
    )


# ============================================================
# 13. MAIN EXECUTION
# ============================================================

def main():

    print("=" * 75)

    print("FINANCIAL HEALTH SCORE SENSITIVITY ANALYSIS")

    print("=" * 75)

    validate_scenarios()

    health, categories, validation = load_inputs()

    validate_inputs(
        health,
        categories,
    )

    weights = generate_scenario_weights()

    results = generate_sensitivity_results(
        health,
        categories,
    )

    rankings = generate_sensitivity_rankings(
        results
    )

    summary = generate_sensitivity_summary(
        results,
        rankings,
    )

    validate_outputs(
        weights,
        results,
        rankings,
        summary,
    )

    export_reports(
        weights,
        results,
        rankings,
        summary,
    )

    display_results(
        results,
        rankings,
        summary,
    )

    warnings = int(
        validation["status"].eq("WARNING").sum()
    )

    print("\nSENSITIVITY ANALYSIS SUMMARY")

    print("-" * 75)

    print(f"Model version           : {MODEL_VERSION}")

    print(f"Companies               : {len(COMPANIES)}")

    print(f"Scoring scenarios       : {len(SCENARIOS)}")

    print(f"Scenario weight records : {len(weights)}")

    print(f"Total scenario records  : {len(results)}")

    print(
        "Calculated scenario scores: "
        f"{results['scenario_score'].notna().sum()}"
    )

    print(
        "Unavailable scenario scores: "
        f"{results['scenario_score'].isna().sum()}"
    )

    print(f"Scenario ranking records: {len(rankings)}")

    print(
        "Assigned scenario rankings: "
        f"{rankings['scenario_rank'].notna().sum()}"
    )

    print(f"Sensitivity summaries   : {len(summary)}")

    print(f"Original source warnings: {warnings}")

    print("\nSENSITIVITY LEVEL DISTRIBUTION")

    print("-" * 75)

    print(
        summary["sensitivity_level"]
        .value_counts()
        .to_string()
    )

    print("\nSensitivity validation  : PASSED")

    print("Overall execution status: SUCCESS")

    print(
        "Financial source status : "
        + (
            "CONDITIONAL PASS"
            if warnings
            else "NO RECORDED SOURCE WARNING"
        )
    )

    print(
        "\nDisclaimer: Scenario weights and sensitivity "
        "thresholds are illustrative. Results are not "
        "predictions or investment recommendations."
    )

    print("=" * 75)


if __name__ == "__main__":

    main()
