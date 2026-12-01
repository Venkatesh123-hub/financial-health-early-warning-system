
"""
Financial Resilience and Peer Comparison Engine.

Combines financial health, warning exposure,
operating break-even and free cash flow resilience.

The composite resilience score is an illustrative
analytical model, not a certified risk rating.
"""

from pathlib import Path
from math import isfinite, isclose

import pandas as pd

from stress_config import (
    MODEL_VERSION,
    BASELINE_YEAR,
    COMPANIES,
    STRESS_SCENARIOS,
    EXPECTED_SIMULATION_COUNT,
    validate_stress_configuration,
)

from warning_config import WARNING_RULES


# ==================================================
# 1. CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_DIR = BASE_DIR / "data" / "stress_testing"

RESILIENCE_MODEL_VERSION = "1.0.0"

TOLERANCE = 1e-7

KEYS = ["ticker", "scenario_id"]

RESILIENCE_WEIGHTS = {
    "financial_strength_score": 25.0,
    "health_retention_score": 20.0,
    "risk_resistance_score": 20.0,
    "operating_resilience_score": 20.0,
    "cash_flow_resilience_score": 15.0,
}

SEVERITY_WEIGHTS = {
    "Critical": 4,
    "High": 3,
    "Medium": 2,
    "Low": 1,
}

VALIDATION_FILES = {
    "stress_baseline_kpi_reconciliation.csv": 90,
    "stress_baseline_score_reconciliation.csv": 72,
    "stress_baseline_warning_reconciliation.csv": 357,
    "stress_baseline_risk_reconciliation.csv": 42,
    "stress_break_even_internal_validation.csv": 336,
}


# ==================================================
# 2. NUMERIC UTILITIES
# ==================================================

def numeric_or_none(value):

    if value is None or pd.isna(value):
        return None

    value = float(value)

    if not isfinite(value):
        raise ValueError(
            "Nonfinite resilience input."
        )

    return value


def clip_score(value):

    value = numeric_or_none(value)

    if value is None:
        return None

    return min(100.0, max(0.0, value))


def retention_percentage(current, baseline):

    current = numeric_or_none(current)

    baseline = numeric_or_none(baseline)

    if (
        current is None
        or baseline is None
        or baseline <= 0
    ):
        return None

    return current / baseline * 100


def classify_resilience(score):

    score = numeric_or_none(score)

    if score is None:
        return "Insufficient Data"

    if not 0 <= score <= 100:
        raise ValueError(
            "Resilience score outside valid range."
        )

    if score >= 85:
        return "Very High"

    if score >= 70:
        return "High"

    if score >= 55:
        return "Moderate"

    if score >= 40:
        return "Low"

    return "Very Low"


# ==================================================
# 3. CONFIGURATION VALIDATION
# ==================================================

def validate_configuration():

    if len(RESILIENCE_WEIGHTS) != 5:

        raise ValueError(
            "Unexpected resilience dimension count."
        )

    for weight in RESILIENCE_WEIGHTS.values():

        if not isfinite(weight) or weight <= 0:

            raise ValueError(
                "Invalid resilience weight."
            )

    if not isclose(
        sum(RESILIENCE_WEIGHTS.values()),
        100.0,
        abs_tol=TOLERANCE,
    ):

        raise ValueError(
            "Resilience weights must total 100."
        )


def validate_upstream_reports():

    for filename, expected_count in (
        VALIDATION_FILES.items()
    ):

        path = OUTPUT_DIR / filename

        if not path.exists():
            raise FileNotFoundError(filename)

        report = pd.read_csv(path)

        if (
            len(report) != expected_count
            or not report["status"].eq("PASS").all()
        ):

            raise ValueError(
                f"{filename}: validation failed."
            )


# ==================================================
# 4. LOAD AND VALIDATE INPUTS
# ==================================================

def load_scenario_report(filename):

    path = OUTPUT_DIR / filename

    if not path.exists():
        raise FileNotFoundError(filename)

    data = pd.read_csv(path)

    if len(data) != EXPECTED_SIMULATION_COUNT:

        raise ValueError(
            f"{filename}: unexpected record count."
        )

    if data.duplicated(KEYS).any():

        raise ValueError(
            f"{filename}: duplicate scenario keys."
        )

    expected_keys = {
        (ticker, scenario_id)
        for ticker in COMPANIES
        for scenario_id in STRESS_SCENARIOS
    }

    actual_keys = set(
        data[KEYS].itertuples(
            index=False,
            name=None,
        )
    )

    if actual_keys != expected_keys:

        raise ValueError(
            f"{filename}: incomplete scenario coverage."
        )

    if not data["fiscal_year"].eq(
        BASELINE_YEAR
    ).all():

        raise ValueError(
            f"{filename}: invalid fiscal year."
        )

    if not data["stress_model_version"].eq(
        MODEL_VERSION
    ).all():

        raise ValueError(
            f"{filename}: model version mismatch."
        )

    return data


def load_inputs():

    financial = load_scenario_report(
        "stressed_financial_statements.csv"
    )

    health = load_scenario_report(
        "stress_health_score_impact.csv"
    )

    risk = load_scenario_report(
        "stress_risk_impact.csv"
    )

    break_even = load_scenario_report(
        "stress_break_even_impact.csv"
    )

    health_columns = KEYS + [
        "baseline_health_score",
        "stressed_health_score",
        "score_change_points",
        "score_deterioration_points",
        "baseline_classification",
        "stressed_classification",
        "score_status",
        "coverage_pct",
    ]

    risk_columns = KEYS + [
        "baseline_risk_level",
        "stressed_risk_level",
        "baseline_warning_count",
        "stressed_warning_count",
        "newly_triggered_warnings",
        "critical_warnings",
        "high_warnings",
        "medium_warnings",
        "low_warnings",
        "total_rules",
        "evaluated_rules",
        "coverage_status",
        "risk_impact_status",
    ]

    break_even_columns = KEYS + [
        "break_even_revenue",
        "margin_of_safety",
        "margin_of_safety_pct",
        "baseline_margin_of_safety_pct",
        "margin_of_safety_change_points",
        "degree_of_operating_leverage",
        "operating_status",
        "calculation_status",
    ]

    data = financial.merge(
        health[health_columns],
        on=KEYS,
        how="inner",
        validate="one_to_one",
    )

    data = data.merge(
        risk[risk_columns],
        on=KEYS,
        how="inner",
        validate="one_to_one",
    )

    data = data.merge(
        break_even[break_even_columns],
        on=KEYS,
        how="inner",
        validate="one_to_one",
    )

    if len(data) != EXPECTED_SIMULATION_COUNT:

        raise ValueError(
            "Unexpected merged scenario count."
        )

    baseline = financial[
        financial["scenario_id"].eq("ST000")
    ][[
        "ticker",
        "revenue",
        "operating_income",
        "net_income",
        "free_cash_flow",
    ]].rename(columns={
        "revenue": "baseline_revenue",
        "operating_income": (
            "baseline_operating_income"
        ),
        "net_income": "baseline_net_income",
        "free_cash_flow": (
            "baseline_free_cash_flow"
        ),
    })

    data = data.merge(
        baseline,
        on="ticker",
        how="left",
        validate="many_to_one",
    )

    return data.sort_values(
        KEYS
    ).reset_index(drop=True)


# ==================================================
# 5. WARNING RESISTANCE SCORE
# ==================================================

def calculate_risk_resistance(row):

    if row["coverage_status"] != "Complete":
        return None

    total_rules = int(row["total_rules"])

    if total_rules != len(WARNING_RULES):
        raise ValueError(
            "Unexpected warning rule count."
        )

    if int(row["evaluated_rules"]) != total_rules:
        return None

    counts = {
        "Critical": row["critical_warnings"],
        "High": row["high_warnings"],
        "Medium": row["medium_warnings"],
        "Low": row["low_warnings"],
    }

    for value in counts.values():

        value = numeric_or_none(value)

        if (
            value is None
            or value < 0
            or not value.is_integer()
        ):

            raise ValueError(
                "Invalid warning severity count."
            )

    if sum(counts.values()) != row[
        "stressed_warning_count"
    ]:

        raise ValueError(
            "Warning count reconciliation failed."
        )

    if sum(counts.values()) > total_rules:

        raise ValueError(
            "Triggered warnings exceed rule count."
        )

    weighted_burden = sum(
        counts[severity] * weight
        for severity, weight
        in SEVERITY_WEIGHTS.items()
    )

    maximum_burden = sum(
        SEVERITY_WEIGHTS[rule["severity"]]
        for rule in WARNING_RULES.values()
    )

    if weighted_burden > maximum_burden:

        raise ValueError(
            "Warning burden exceeds configured maximum."
        )

    return clip_score(
        100 * (
            1 - weighted_burden / maximum_burden
        )
    )


# ==================================================
# 6. CALCULATE RESILIENCE DIMENSIONS
# ==================================================

def calculate_resilience_dimensions(row):

    health_score = None

    health_retention = None

    if row["score_status"] == "Complete":

        health_score = numeric_or_none(
            row["stressed_health_score"]
        )

        if (
            health_score is not None
            and not 0 <= health_score <= 100
        ):

            raise ValueError(
                "Invalid financial health score."
            )

        health_retention = retention_percentage(
            health_score,
            row["baseline_health_score"],
        )

    fcf_retention = retention_percentage(
        row["free_cash_flow"],
        row["baseline_free_cash_flow"],
    )

    operating_resilience = None

    if row["calculation_status"] == "Complete":

        operating_resilience = clip_score(
            row["margin_of_safety_pct"]
        )

    return {
        "financial_strength_score": health_score,

        "health_retention_score": clip_score(
            health_retention
        ),

        "risk_resistance_score": (
            calculate_risk_resistance(row)
        ),

        "operating_resilience_score": (
            operating_resilience
        ),

        "cash_flow_resilience_score": clip_score(
            fcf_retention
        ),

        "health_score_retention_pct": (
            health_retention
        ),

        "free_cash_flow_retention_pct": (
            fcf_retention
        ),
    }


# ==================================================
# 7. COMPOSITE RESILIENCE SCORE
# ==================================================

def calculate_composite_score(dimensions):

    available = [
        key
        for key in RESILIENCE_WEIGHTS
        if numeric_or_none(dimensions[key])
        is not None
    ]

    available_weight = sum(
        RESILIENCE_WEIGHTS[key]
        for key in available
    )

    if len(available) != len(
        RESILIENCE_WEIGHTS
    ):

        return {
            "financial_resilience_score": None,
            "resilience_classification": (
                "Insufficient Data"
            ),
            "available_dimensions": len(available),
            "resilience_coverage_pct": (
                available_weight
            ),
            "resilience_score_status": (
                "Insufficient Data"
            ),
        }

    for key in RESILIENCE_WEIGHTS:

        if not 0 <= dimensions[key] <= 100:

            raise ValueError(
                f"Invalid dimension score: {key}"
            )

    score = sum(
        dimensions[key] * weight / 100
        for key, weight
        in RESILIENCE_WEIGHTS.items()
    )

    return {
        "financial_resilience_score": score,
        "resilience_classification": (
            classify_resilience(score)
        ),
        "available_dimensions": len(available),
        "resilience_coverage_pct": (
            available_weight
        ),
        "resilience_score_status": "Complete",
    }


# ==================================================
# 8. SCENARIO RESILIENCE RESULTS
# ==================================================

def generate_resilience_results(data):

    records = []

    for row in data.to_dict("records"):

        dimensions = (
            calculate_resilience_dimensions(row)
        )

        composite = calculate_composite_score(
            dimensions
        )

        record = {
            **row,
            **dimensions,
            **composite,
            "resilience_model_version": (
                RESILIENCE_MODEL_VERSION
            ),
        }

        for key, weight in (
            RESILIENCE_WEIGHTS.items()
        ):

            value = dimensions[key]

            record[f"{key}_weighted_points"] = (
                value * weight / 100
                if value is not None
                else None
            )

        records.append(record)

    return pd.DataFrame(records)


# ==================================================
# 9. BASELINE RESILIENCE IMPACT
# ==================================================

def generate_resilience_impact(results):

    baseline_lookup = {
        row["ticker"]: row
        for row in results[
            results["scenario_id"].eq("ST000")
        ].to_dict("records")
    }

    records = []

    for row in results.to_dict("records"):

        baseline = baseline_lookup[
            row["ticker"]
        ]

        first = numeric_or_none(
            baseline["financial_resilience_score"]
        )

        second = numeric_or_none(
            row["financial_resilience_score"]
        )

        if first is None or second is None:

            change = None

            impact = "Not Comparable"

        else:

            change = second - first

            if abs(change) <= TOLERANCE:

                impact = "Stable"

            elif change < 0:

                impact = "Deteriorated"

            else:

                impact = "Improved"

        records.append({
            **row,
            "baseline_resilience_score": first,
            "resilience_score_change_points": change,
            "baseline_resilience_classification": (
                baseline["resilience_classification"]
            ),
            "resilience_impact_status": impact,
        })

    return pd.DataFrame(records)


# ==================================================
# 10. PEER RANKING
# ==================================================

def generate_peer_rankings(impact):

    records = []

    for scenario_id, group in impact.groupby(
        "scenario_id"
    ):

        group = group.copy()

        complete = (
            len(group) == len(COMPANIES)
            and group[
                "resilience_score_status"
            ].eq("Complete").all()
        )

        if complete:

            group["resilience_peer_rank"] = (
                group["financial_resilience_score"]
                .round(8)
                .rank(
                    ascending=False,
                    method="min",
                )
                .astype("Int64")
            )

            group["ranking_status"] = "Complete"

        else:

            group["resilience_peer_rank"] = pd.NA

            group["ranking_status"] = (
                "Insufficient Data"
            )

        records.extend(
            group.to_dict("records")
        )

    rankings = pd.DataFrame(records)

    baseline_ranks = rankings[
        rankings["scenario_id"].eq("ST000")
    ][[
        "ticker",
        "resilience_peer_rank",
    ]].rename(columns={
        "resilience_peer_rank": "baseline_peer_rank"
    })

    rankings = rankings.merge(
        baseline_ranks,
        on="ticker",
        how="left",
        validate="many_to_one",
    )

    rankings["peer_rank_change"] = (
        rankings["baseline_peer_rank"]
        - rankings["resilience_peer_rank"]
    )

    return rankings.sort_values([
        "scenario_id",
        "resilience_peer_rank",
        "ticker",
    ]).reset_index(drop=True)


# ==================================================
# 11. COMPANY RESILIENCE SUMMARY
# ==================================================

def generate_company_summary(rankings):

    records = []

    for ticker, group in rankings.groupby(
        "ticker"
    ):

        baseline = group[
            group["scenario_id"].eq("ST000")
        ].iloc[0]

        stress = group[
            group["scenario_id"].ne("ST000")
        ]

        complete = stress[
            stress["resilience_score_status"]
            .eq("Complete")
        ]

        if complete.empty:

            minimum_score = None
            maximum_score = None
            average_score = None
            worst_scenario = None

        else:

            worst = complete.sort_values([
                "financial_resilience_score",
                "scenario_id",
            ]).iloc[0]

            minimum_score = worst[
                "financial_resilience_score"
            ]

            maximum_score = complete[
                "financial_resilience_score"
            ].max()

            average_score = complete[
                "financial_resilience_score"
            ].mean()

            worst_scenario = worst["scenario_id"]

        records.append({
            "ticker": ticker,

            "company_name": baseline[
                "company_name"
            ],

            "fiscal_year": BASELINE_YEAR,

            "baseline_resilience_score": baseline[
                "financial_resilience_score"
            ],

            "baseline_peer_rank": baseline[
                "resilience_peer_rank"
            ],

            "stress_scenarios": len(stress),

            "complete_stress_scores": len(complete),

            "minimum_resilience_score": (
                minimum_score
            ),

            "maximum_resilience_score": (
                maximum_score
            ),

            "average_resilience_score": (
                average_score
            ),

            "worst_scenario_id": worst_scenario,

            "maximum_resilience_deterioration": (
                baseline["financial_resilience_score"]
                - minimum_score
                if minimum_score is not None
                and pd.notna(
                    baseline[
                        "financial_resilience_score"
                    ]
                )
                else None
            ),

            "first_rank_scenarios": int(
                stress["resilience_peer_rank"]
                .eq(1).sum()
            ),

            "second_rank_scenarios": int(
                stress["resilience_peer_rank"]
                .eq(2).sum()
            ),

            "third_rank_scenarios": int(
                stress["resilience_peer_rank"]
                .eq(3).sum()
            ),

            "deteriorating_scenarios": int(
                stress["resilience_impact_status"]
                .eq("Deteriorated").sum()
            ),

            "stable_scenarios": int(
                stress["resilience_impact_status"]
                .eq("Stable").sum()
            ),

            "improving_scenarios": int(
                stress["resilience_impact_status"]
                .eq("Improved").sum()
            ),

            "financial_data_status": baseline[
                "financial_data_status"
            ],

            "debt_data_quality_status": baseline[
                "debt_data_quality_status"
            ],

            "source_warning_count": baseline[
                "source_warning_count"
            ],

            "stress_model_version": MODEL_VERSION,

            "resilience_model_version": (
                RESILIENCE_MODEL_VERSION
            ),
        })

    return pd.DataFrame(records)


# ==================================================
# 12. DIMENSION CONTRIBUTIONS
# ==================================================

def generate_dimension_contributions(results):

    records = []

    for row in results.to_dict("records"):

        for dimension, weight in (
            RESILIENCE_WEIGHTS.items()
        ):

            records.append({
                "ticker": row["ticker"],

                "company_name": row["company_name"],

                "fiscal_year": BASELINE_YEAR,

                "scenario_id": row["scenario_id"],

                "scenario_name": row["scenario_name"],

                "dimension": dimension,

                "configured_weight": weight,

                "dimension_score": row[dimension],

                "weighted_points": row[
                    f"{dimension}_weighted_points"
                ],

                "resilience_score_status": row[
                    "resilience_score_status"
                ],

                "resilience_model_version": (
                    RESILIENCE_MODEL_VERSION
                ),
            })

    return pd.DataFrame(records)


# ==================================================
# 13. MODEL METHODOLOGY
# ==================================================

def generate_methodology():

    descriptions = {
        "financial_strength_score": (
            "Existing stressed financial health score."
        ),

        "health_retention_score": (
            "Stressed health score divided by baseline "
            "health score, multiplied by 100 and "
            "clipped to the 0-100 range."
        ),

        "risk_resistance_score": (
            "100 multiplied by one minus the ratio "
            "of triggered severity-weighted warning "
            "burden to maximum configured burden."
        ),

        "operating_resilience_score": (
            "Operating margin of safety percentage "
            "clipped to the 0-100 range."
        ),

        "cash_flow_resilience_score": (
            "Stressed free cash flow divided by "
            "baseline free cash flow, multiplied "
            "by 100 and clipped to the 0-100 range."
        ),
    }

    return pd.DataFrame([
        {
            "dimension": dimension,
            "weight_pct": weight,
            "calculation_method": (
                descriptions[dimension]
            ),
            "model_status": (
                "Illustrative analytical model"
            ),
            "resilience_model_version": (
                RESILIENCE_MODEL_VERSION
            ),
        }
        for dimension, weight
        in RESILIENCE_WEIGHTS.items()
    ])


# ==================================================
# 14. INTERNAL VALIDATION
# ==================================================

def validate_results(
    results,
    impact,
    rankings,
    contributions,
    summary,
):

    if (
        len(results) != EXPECTED_SIMULATION_COUNT
        or len(impact) != EXPECTED_SIMULATION_COUNT
        or len(rankings) != EXPECTED_SIMULATION_COUNT
        or len(contributions) != (
            EXPECTED_SIMULATION_COUNT
            * len(RESILIENCE_WEIGHTS)
        )
        or len(summary) != len(COMPANIES)
    ):

        raise ValueError(
            "Unexpected resilience report counts."
        )

    for dataset in (
        results,
        impact,
        rankings,
    ):

        if dataset.duplicated(KEYS).any():

            raise ValueError(
                "Duplicate resilience scenario keys."
            )

    if contributions.duplicated(
        KEYS + ["dimension"]
    ).any():

        raise ValueError(
            "Duplicate dimension contributions."
        )

    records = []

    def add_check(row, name, passed):

        records.append({
            "ticker": row["ticker"],
            "scenario_id": row["scenario_id"],
            "check_name": name,
            "status": "PASS" if passed else "FAIL",
            "resilience_model_version": (
                RESILIENCE_MODEL_VERSION
            ),
        })

    for row in results.to_dict("records"):

        complete = (
            row["resilience_score_status"]
            == "Complete"
        )

        for dimension in RESILIENCE_WEIGHTS:

            value = numeric_or_none(
                row[dimension]
            )

            add_check(
                row,
                f"{dimension}: valid range",
                (
                    value is not None
                    and 0 <= value <= 100
                )
                if complete
                else (
                    value is None
                    or 0 <= value <= 100
                ),
            )

        score = numeric_or_none(
            row["financial_resilience_score"]
        )

        if complete:

            expected = sum(
                row[f"{key}_weighted_points"]
                for key in RESILIENCE_WEIGHTS
            )

            add_check(
                row,
                "Composite score reconciliation",
                score is not None
                and isclose(
                    score,
                    expected,
                    abs_tol=TOLERANCE,
                ),
            )

            add_check(
                row,
                "Complete dimension coverage",
                row["available_dimensions"] == 5
                and isclose(
                    row["resilience_coverage_pct"],
                    100,
                    abs_tol=TOLERANCE,
                ),
            )

            add_check(
                row,
                "Resilience classification",
                row["resilience_classification"]
                == classify_resilience(score),
            )

        else:

            add_check(
                row,
                "Unavailable score handling",
                score is None,
            )

    for row in impact[
        impact["scenario_id"].eq("ST000")
    ].to_dict("records"):

        add_check(
            row,
            "Baseline resilience impact",
            pd.notna(
                row["resilience_score_change_points"]
            )
            and abs(
                row["resilience_score_change_points"]
            ) <= TOLERANCE,
        )

        add_check(
            row,
            "Baseline health retention",
            pd.notna(
                row["health_score_retention_pct"]
            )
            and isclose(
                row["health_score_retention_pct"],
                100,
                abs_tol=TOLERANCE,
            ),
        )

        add_check(
            row,
            "Baseline free cash flow retention",
            pd.notna(
                row["free_cash_flow_retention_pct"]
            )
            and isclose(
                row["free_cash_flow_retention_pct"],
                100,
                abs_tol=TOLERANCE,
            ),
        )

    for scenario_id, group in rankings.groupby(
        "scenario_id"
    ):

        complete = group[
            "ranking_status"
        ].eq("Complete").all()

        if complete:

            for row in group.to_dict("records"):

                expected_rank = 1 + int(
                    (
                        group[
                            "financial_resilience_score"
                        ].round(8)
                        > round(
                            row[
                                "financial_resilience_score"
                            ],
                            8,
                        )
                    ).sum()
                )

                add_check(
                    row,
                    "Peer rank reconciliation",
                    row["resilience_peer_rank"]
                    == expected_rank,
                )

    report = pd.DataFrame(records)

    if report["status"].eq("FAIL").any():

        print(
            report[
                report["status"].eq("FAIL")
            ].to_string(index=False)
        )

        raise ValueError(
            "Resilience internal validation failed."
        )

    return report


# ==================================================
# 15. MAIN EXECUTION
# ==================================================

def main():

    print("=" * 70)

    print(
        "FINANCIAL RESILIENCE AND PEER COMPARISON ENGINE"
    )

    print("=" * 70)

    validate_stress_configuration()

    validate_configuration()

    validate_upstream_reports()

    data = load_inputs()

    results = generate_resilience_results(data)

    impact = generate_resilience_impact(results)

    rankings = generate_peer_rankings(impact)

    summary = generate_company_summary(rankings)

    contributions = (
        generate_dimension_contributions(results)
    )

    methodology = generate_methodology()

    validation = validate_results(
        results,
        impact,
        rankings,
        contributions,
        summary,
    )

    severe = rankings[
        rankings["scenario_id"].eq("ST015")
    ].copy()

    reports = {
        "stress_financial_resilience_scores.csv":
            results,

        "stress_resilience_impact.csv":
            impact,

        "stress_resilience_peer_rankings.csv":
            rankings,

        "stress_company_resilience_summary.csv":
            summary,

        "stress_resilience_dimension_contributions.csv":
            contributions,

        "stress_severe_resilience_comparison.csv":
            severe,

        "stress_resilience_methodology.csv":
            methodology,

        "stress_resilience_internal_validation.csv":
            validation,
    }

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("\nGENERATED RESILIENCE REPORTS")

    print("-" * 70)

    for filename, report in reports.items():

        report.to_csv(
            OUTPUT_DIR / filename,
            index=False,
        )

        print(
            f"{filename:<53}"
            f"{len(report):>6} records"
        )

    print("\nRESILIENCE CALCULATION SUMMARY")

    print("-" * 70)

    print(
        f"Company-scenario simulations: {len(results)}"
    )

    print(
        f"Resilience dimensions: "
        f"{len(RESILIENCE_WEIGHTS)}"
    )

    print(
        f"Dimension score positions: "
        f"{len(contributions)}"
    )

    print(
        "Complete resilience scores: "
        f"{results['resilience_score_status'].eq('Complete').sum()}"
    )

    print(
        "Unavailable resilience scores: "
        f"{results['financial_resilience_score'].isna().sum()}"
    )

    print(
        f"Internal validation checks: {len(validation)}"
    )

    print(
        "Internal validation failures: "
        f"{validation['status'].eq('FAIL').sum()}"
    )

    print("\nRESILIENCE IMPACT CLASSIFICATION")

    print("-" * 70)

    print(
        impact["resilience_impact_status"]
        .value_counts()
        .to_string()
    )

    print("\nBASELINE RESILIENCE RANKINGS")

    print("-" * 70)

    display_columns = [
        "ticker",
        "financial_resilience_score",
        "resilience_classification",
        "resilience_peer_rank",
    ]

    baseline = rankings[
        rankings["scenario_id"].eq("ST000")
    ]

    print(
        baseline[display_columns]
        .round(2)
        .to_string(index=False)
    )

    print("\nSEVERE COMBINED STRESS RESILIENCE RANKINGS")

    print("-" * 70)

    print(
        severe[display_columns + [
            "resilience_score_change_points",
            "peer_rank_change",
        ]].round(2).to_string(index=False)
    )

    print("\nSEVERE STRESS DIMENSION SCORES")

    print("-" * 70)

    print(
        severe[[
            "ticker",
            *RESILIENCE_WEIGHTS.keys(),
        ]].round(2).to_string(index=False)
    )

    print("\nCOMPANY RESILIENCE SUMMARY")

    print("-" * 70)

    print(
        summary[[
            "ticker",
            "minimum_resilience_score",
            "average_resilience_score",
            "worst_scenario_id",
            "first_rank_scenarios",
        ]].round(2).to_string(index=False)
    )

    print("\nInternal resilience validation: PASSED")

    print(
        "Financial resilience analysis: SUCCESSFUL"
    )

    print(
        "Note: Resilience weights and thresholds "
        "are illustrative."
    )

    print(
        "Scenario averages are equally weighted, "
        "not probability-weighted forecasts."
    )

    print(
        "Peer rankings are relative to the "
        "three selected companies."
    )

    print(
        "Existing source data warnings remain visible."
    )

    print("=" * 70)


if __name__ == "__main__":
    main()
