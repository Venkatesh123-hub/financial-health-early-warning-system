
"""
Financial Stress Management Recommendation Engine.

Converts hypothetical financial stress results
into prioritized management review recommendations.

Recommendations are illustrative, not actual
company management decisions.
"""

from pathlib import Path
from math import isfinite

import pandas as pd

from stress_config import (
    MODEL_VERSION,
    BASELINE_YEAR,
    COMPANIES,
    STRESS_SCENARIOS,
    EXPECTED_SIMULATION_COUNT,
    validate_stress_configuration,
)


# ==================================================
# 1. CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_DIR = BASE_DIR / "data" / "stress_testing"

INPUT_FILE = (
    OUTPUT_DIR / "stress_resilience_peer_rankings.csv"
)

RECOMMENDATION_MODEL_VERSION = "1.0.0"

PRIORITY_LEVELS = {
    1: "P1 - Immediate Review",
    2: "P2 - Priority Review",
    3: "P3 - Monitor",
    4: "P4 - Routine Review",
}

REVIEW_WINDOWS = {
    1: "Within 7 days",
    2: "Within 30 days",
    3: "Within 90 days",
    4: "Next scheduled review",
}

VALIDATION_FILES = {
    "stress_baseline_kpi_reconciliation.csv": 90,
    "stress_baseline_score_reconciliation.csv": 72,
    "stress_baseline_warning_reconciliation.csv": 357,
    "stress_baseline_risk_reconciliation.csv": 42,
    "stress_break_even_internal_validation.csv": 336,
    "stress_resilience_internal_validation.csv": 441,
}


# ==================================================
# 2. RECOMMENDATION RULE CONFIGURATION
# ==================================================

def define_rule(
    area,
    metric,
    operator,
    thresholds,
    unit,
    owner,
    recommendation,
    follow_up,
):

    return {
        "management_area": area,
        "metric": metric,
        "operator": operator,
        "thresholds": thresholds,
        "unit": unit,
        "suggested_owner": owner,
        "recommendation": recommendation,
        "follow_up_metrics": follow_up,
    }


RECOMMENDATION_RULES = {

    "SR001": define_rule(
        "Revenue",
        "revenue_change_pct",
        "le",
        [(1, -20), (2, -10), (3, -5)],
        "Percentage",
        "FP&A and Commercial Leadership",
        "Review revenue concentration, customer "
        "retention, pricing strategy and demand "
        "assumptions. Prepare downside revenue plans.",
        "Revenue growth, customer retention, "
        "sales pipeline and forecast variance",
    ),

    "SR002": define_rule(
        "Profitability",
        "operating_margin_decline_pp",
        "ge",
        [(1, 15), (2, 8), (3, 3)],
        "Percentage Points",
        "CFO and FP&A",
        "Review cost drivers, operating expenses "
        "and product profitability. Evaluate targeted "
        "cost controls without compromising "
        "critical business capabilities.",
        "Operating margin, gross margin, "
        "expense ratio and operating income",
    ),

    "SR003": define_rule(
        "Liquidity",
        "current_ratio",
        "lt",
        [(1, 0.75), (2, 1.0), (3, 1.2)],
        "Ratio",
        "Treasury and Working Capital Management",
        "Review short-term obligations, cash "
        "availability and working capital requirements. "
        "Prepare a rolling liquidity forecast.",
        "Current ratio, cash ratio, working "
        "capital and short-term cash forecast",
    ),

    "SR004": define_rule(
        "Solvency",
        "liabilities_to_assets_pct",
        "ge",
        [(1, 85), (2, 75), (3, 65)],
        "Percentage",
        "Treasury and CFO",
        "Review liability composition, maturity "
        "schedules and capital structure. Assess "
        "refinancing exposure using verified "
        "debt information.",
        "Liabilities-to-assets ratio, debt "
        "maturities and interest obligations",
    ),

    "SR005": define_rule(
        "Cash Flow",
        "free_cash_flow_retention_pct",
        "lt",
        [(1, 40), (2, 65), (3, 85)],
        "Percentage",
        "Treasury and Capital Planning",
        "Prepare cash flow contingency plans. "
        "Review discretionary capital expenditure, "
        "cash generation and funding requirements.",
        "Free cash flow, operating cash flow, "
        "capital expenditure and cash reserves",
    ),

    "SR006": define_rule(
        "Operating Resilience",
        "margin_of_safety_pct",
        "lt",
        [(1, 25), (2, 40), (3, 55)],
        "Percentage",
        "FP&A and Operations Leadership",
        "Review the estimated break-even revenue "
        "and operating leverage. Evaluate flexible "
        "cost arrangements and revenue protection.",
        "Margin of safety, contribution margin "
        "and degree of operating leverage",
    ),

    "SR007": define_rule(
        "Financial Resilience",
        "financial_resilience_score",
        "lt",
        [(1, 55), (2, 70), (3, 85)],
        "Score",
        "CFO and Enterprise Risk Management",
        "Conduct an integrated financial risk "
        "review. Coordinate revenue, expense, "
        "liquidity and cash flow contingency plans.",
        "Financial resilience score, health "
        "score and active warning exposure",
    ),

    "SR008": define_rule(
        "Financial Resilience",
        "score_deterioration_points",
        "ge",
        [(1, 20), (2, 10), (3, 5)],
        "Score Points",
        "FP&A and Enterprise Risk Management",
        "Investigate the main contributors to "
        "financial health deterioration. Establish "
        "scenario-specific monitoring indicators.",
        "Health score, category scores "
        "and KPI contribution changes",
    ),
}


# ==================================================
# 3. NUMERIC UTILITIES
# ==================================================

def numeric_or_none(value):

    if value is None or pd.isna(value):
        return None

    value = float(value)

    if not isfinite(value):
        raise ValueError(
            "Nonfinite recommendation input."
        )

    return value


def percentage_change(current, baseline):

    current = numeric_or_none(current)

    baseline = numeric_or_none(baseline)

    if (
        current is None
        or baseline is None
        or baseline <= 0
    ):
        return None

    return (
        (current - baseline)
        / baseline
        * 100
    )


def safe_ratio(numerator, denominator):

    numerator = numeric_or_none(numerator)

    denominator = numeric_or_none(denominator)

    if (
        numerator is None
        or denominator is None
        or denominator <= 0
    ):
        return None

    return numerator / denominator


# ==================================================
# 4. VALIDATE CONFIGURATION
# ==================================================

def validate_configuration():

    if len(RECOMMENDATION_RULES) != 8:

        raise ValueError(
            "Unexpected recommendation rule count."
        )

    for rule_id, rule in (
        RECOMMENDATION_RULES.items()
    ):

        if rule["operator"] not in (
            "lt", "le", "ge"
        ):

            raise ValueError(
                f"{rule_id}: invalid operator."
            )

        priorities = [
            priority
            for priority, threshold
            in rule["thresholds"]
        ]

        if priorities != [1, 2, 3]:

            raise ValueError(
                f"{rule_id}: invalid priority order."
            )

        thresholds = [
            threshold
            for priority, threshold
            in rule["thresholds"]
        ]

        if not all(
            isfinite(value)
            for value in thresholds
        ):

            raise ValueError(
                f"{rule_id}: invalid threshold."
            )

        expected = sorted(
            thresholds,
            reverse=rule["operator"] == "ge",
        )

        if thresholds != expected:

            raise ValueError(
                f"{rule_id}: invalid threshold order."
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
# 5. LOAD SCENARIO DATA
# ==================================================

def load_inputs():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(INPUT_FILE.name)

    data = pd.read_csv(INPUT_FILE)

    if len(data) != EXPECTED_SIMULATION_COUNT:

        raise ValueError(
            "Unexpected scenario record count."
        )

    if data.duplicated(
        ["ticker", "scenario_id"]
    ).any():

        raise ValueError(
            "Duplicate scenario records."
        )

    expected_keys = {
        (ticker, scenario_id)
        for ticker in COMPANIES
        for scenario_id in STRESS_SCENARIOS
    }

    actual_keys = set(
        data[
            ["ticker", "scenario_id"]
        ].itertuples(index=False, name=None)
    )

    if actual_keys != expected_keys:

        raise ValueError(
            "Incomplete scenario coverage."
        )

    if not data["fiscal_year"].eq(
        BASELINE_YEAR
    ).all():

        raise ValueError(
            "Invalid fiscal year."
        )

    if not data["stress_model_version"].eq(
        MODEL_VERSION
    ).all():

        raise ValueError(
            "Stress model version mismatch."
        )

    if not data["resilience_score_status"].eq(
        "Complete"
    ).all():

        raise ValueError(
            "Incomplete resilience scores."
        )

    return data


# ==================================================
# 6. PREPARE MANAGEMENT METRICS
# ==================================================

def prepare_management_metrics(data):

    records = []

    baseline_lookup = {
        row["ticker"]: row
        for row in data[
            data["scenario_id"].eq("ST000")
        ].to_dict("records")
    }

    for row in data.to_dict("records"):

        baseline = baseline_lookup[
            row["ticker"]
        ]

        current_ratio = safe_ratio(
            row["current_assets"],
            row["current_liabilities"],
        )

        liabilities_ratio = safe_ratio(
            row["total_liabilities"],
            row["total_assets"],
        )

        current_margin = safe_ratio(
            row["operating_income"],
            row["revenue"],
        )

        baseline_margin = safe_ratio(
            baseline["operating_income"],
            baseline["revenue"],
        )

        margin_decline = (
            (baseline_margin - current_margin) * 100
            if current_margin is not None
            and baseline_margin is not None
            else None
        )

        records.append({
            **row,

            "revenue_change_pct": percentage_change(
                row["revenue"],
                baseline["revenue"],
            ),

            "operating_margin_decline_pp": (
                margin_decline
            ),

            "current_ratio": current_ratio,

            "liabilities_to_assets_pct": (
                liabilities_ratio * 100
                if liabilities_ratio is not None
                else None
            ),
        })

    return pd.DataFrame(records)


# ==================================================
# 7. RULE EVALUATION
# ==================================================

def compare_value(value, operator, threshold):

    if operator == "lt":
        return value < threshold

    if operator == "le":
        return value <= threshold

    if operator == "ge":
        return value >= threshold

    raise ValueError(
        f"Unsupported operator: {operator}"
    )


def evaluate_recommendation_rule(
    rule_id,
    rule,
    row,
):

    value = numeric_or_none(
        row[rule["metric"]]
    )

    priority = None

    matched_threshold = None

    if value is None:

        status = "Not Evaluated"

    else:

        status = "Not Triggered"

        for candidate, threshold in (
            rule["thresholds"]
        ):

            if compare_value(
                value,
                rule["operator"],
                threshold,
            ):

                priority = candidate

                matched_threshold = threshold

                status = "Triggered"

                break

    return {
        "recommendation_rule_id": rule_id,

        "management_area": (
            rule["management_area"]
        ),

        "metric": rule["metric"],

        "metric_value": value,

        "operator": rule["operator"],

        "matched_threshold": matched_threshold,

        "unit": rule["unit"],

        "evaluation_status": status,

        "priority_score": priority,

        "action_priority": (
            PRIORITY_LEVELS[priority]
            if priority is not None
            else None
        ),

        "suggested_review_window": (
            REVIEW_WINDOWS[priority]
            if priority is not None
            else None
        ),

        "suggested_owner": (
            rule["suggested_owner"]
        ),

        "management_recommendation": (
            rule["recommendation"]
        ),

        "follow_up_metrics": (
            rule["follow_up_metrics"]
        ),
    }


# ==================================================
# 8. SCENARIO METADATA
# ==================================================

def scenario_metadata(row):

    return {
        "ticker": row["ticker"],

        "company_name": row["company_name"],

        "fiscal_year": int(row["fiscal_year"]),

        "scenario_id": row["scenario_id"],

        "scenario_name": row["scenario_name"],

        "scenario_group": row["scenario_group"],

        "stress_severity": row["stress_severity"],

        "financial_resilience_score": (
            row["financial_resilience_score"]
        ),

        "stressed_health_score": (
            row["stressed_health_score"]
        ),

        "stressed_risk_level": (
            row["stressed_risk_level"]
        ),

        "stressed_warning_count": (
            row["stressed_warning_count"]
        ),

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

        "recommendation_model_version": (
            RECOMMENDATION_MODEL_VERSION
        ),
    }


# ==================================================
# 9. GENERATE RULE EVALUATIONS
# ==================================================

def generate_rule_evaluations(data):

    records = []

    for row in data.to_dict("records"):

        for rule_id, rule in (
            RECOMMENDATION_RULES.items()
        ):

            result = evaluate_recommendation_rule(
                rule_id,
                rule,
                row,
            )

            records.append({
                **scenario_metadata(row),
                **result,
            })

    return pd.DataFrame(records)


# ==================================================
# 10. GENERATE ACTIVE RECOMMENDATIONS
# ==================================================

def generate_recommendations(evaluations):

    recommendations = evaluations[
        evaluations["evaluation_status"]
        .eq("Triggered")
    ].copy()

    baseline_lookup = {
        (
            row["ticker"],
            row["recommendation_rule_id"],
        ): row
        for row in evaluations[
            evaluations["scenario_id"].eq("ST000")
        ].to_dict("records")
    }

    impact_labels = []

    for row in recommendations.to_dict("records"):

        baseline = baseline_lookup[
            (
                row["ticker"],
                row["recommendation_rule_id"],
            )
        ]

        if row["scenario_id"] == "ST000":

            impact = "Historical Baseline Action"

        elif baseline["evaluation_status"] == (
            "Not Evaluated"
        ):

            impact = "Baseline Not Comparable"

        elif baseline["evaluation_status"] != (
            "Triggered"
        ):

            impact = "New Stress Action"

        elif row["priority_score"] < (
            baseline["priority_score"]
        ):

            impact = "Escalated Baseline Action"

        elif row["priority_score"] > (
            baseline["priority_score"]
        ):

            impact = "Reduced Priority Action"

        else:

            impact = "Existing Action Retained"

        impact_labels.append(impact)

    recommendations["action_impact_status"] = (
        impact_labels
    )

    recommendations["recommendation_id"] = (
        recommendations["ticker"]
        + "-"
        + recommendations["scenario_id"]
        + "-"
        + recommendations["recommendation_rule_id"]
    )

    recommendations["action_status"] = (
        "Proposed - Not Implemented"
    )

    recommendations["recommendation_scope"] = (
        "Illustrative Management Review"
    )

    return recommendations.sort_values([
        "ticker",
        "scenario_id",
        "priority_score",
        "recommendation_rule_id",
    ]).reset_index(drop=True)


# ==================================================
# 11. CONSOLIDATE MANAGEMENT ACTIONS
# ==================================================

def consolidate_actions(recommendations):

    columns = [
        "action_id",
        "ticker",
        "company_name",
        "fiscal_year",
        "scenario_id",
        "scenario_name",
        "management_area",
        "priority_score",
        "action_priority",
        "suggested_review_window",
        "related_rule_ids",
        "related_recommendation_count",
        "suggested_owner",
        "management_recommendation",
        "follow_up_metrics",
        "action_impact_status",
        "financial_data_status",
        "debt_data_quality_status",
        "source_warning_count",
        "action_status",
        "stress_model_version",
        "recommendation_model_version",
    ]

    records = []

    groups = recommendations.groupby([
        "ticker",
        "scenario_id",
        "management_area",
    ])

    for (ticker, scenario_id, area), group in groups:

        group = group.sort_values([
            "priority_score",
            "recommendation_rule_id",
        ])

        first = group.iloc[0]

        priority = int(
            group["priority_score"].min()
        )

        records.append({

            "action_id": (
                f"{ticker}-{scenario_id}-"
                f"{area.replace(' ', '_').upper()}"
            ),

            "ticker": ticker,

            "company_name": first["company_name"],

            "fiscal_year": BASELINE_YEAR,

            "scenario_id": scenario_id,

            "scenario_name": first["scenario_name"],

            "management_area": area,

            "priority_score": priority,

            "action_priority": (
                PRIORITY_LEVELS[priority]
            ),

            "suggested_review_window": (
                REVIEW_WINDOWS[priority]
            ),

            "related_rule_ids": "; ".join(
                sorted(
                    group[
                        "recommendation_rule_id"
                    ].unique()
                )
            ),

            "related_recommendation_count": (
                len(group)
            ),

            "suggested_owner": "; ".join(
                sorted(
                    group["suggested_owner"].unique()
                )
            ),

            "management_recommendation": " ".join(
                group[
                    "management_recommendation"
                ].drop_duplicates()
            ),

            "follow_up_metrics": "; ".join(
                group[
                    "follow_up_metrics"
                ].drop_duplicates()
            ),

            "action_impact_status": "; ".join(
                sorted(
                    group[
                        "action_impact_status"
                    ].unique()
                )
            ),

            "financial_data_status": (
                first["financial_data_status"]
            ),

            "debt_data_quality_status": (
                first["debt_data_quality_status"]
            ),

            "source_warning_count": (
                first["source_warning_count"]
            ),

            "action_status": (
                "Proposed - Not Implemented"
            ),

            "stress_model_version": MODEL_VERSION,

            "recommendation_model_version": (
                RECOMMENDATION_MODEL_VERSION
            ),
        })

    return pd.DataFrame(
        records,
        columns=columns,
    ).sort_values([
        "ticker",
        "scenario_id",
        "priority_score",
        "management_area",
    ]).reset_index(drop=True)


# ==================================================
# 12. SCENARIO MANAGEMENT SUMMARY
# ==================================================

def generate_management_summary(
    data,
    evaluations,
    actions,
):

    records = []

    for row in data.to_dict("records"):

        ticker = row["ticker"]

        scenario_id = row["scenario_id"]

        group = actions[
            actions["ticker"].eq(ticker)
            & actions["scenario_id"].eq(scenario_id)
        ]

        rule_group = evaluations[
            evaluations["ticker"].eq(ticker)
            & evaluations["scenario_id"].eq(
                scenario_id
            )
        ]

        unavailable = int(
            rule_group["evaluation_status"]
            .eq("Not Evaluated").sum()
        )

        counts = group[
            "priority_score"
        ].value_counts()

        if group.empty:

            priority = None if unavailable else 4

            review_status = (
                "Data Review Required"
                if unavailable
                else "Routine Monitoring"
            )

        else:

            priority = int(
                group["priority_score"].min()
            )

            review_status = (
                PRIORITY_LEVELS[priority]
            )

        records.append({
            **scenario_metadata(row),

            "management_action_count": len(group),

            "immediate_review_actions": int(
                counts.get(1, 0)
            ),

            "priority_review_actions": int(
                counts.get(2, 0)
            ),

            "monitoring_actions": int(
                counts.get(3, 0)
            ),

            "highest_priority_score": priority,

            "management_review_status": (
                review_status
            ),

            "unavailable_rule_evaluations": (
                unavailable
            ),

            "additional_data_review_required": (
                unavailable > 0
                or row["source_warning_count"] > 0
            ),

            "management_areas": "; ".join(
                sorted(
                    group["management_area"].unique()
                )
            ),
        })

    return pd.DataFrame(records)


# ==================================================
# 13. COMPANY MANAGEMENT SUMMARY
# ==================================================

def generate_company_summary(summary):

    records = []

    for ticker, group in summary.groupby("ticker"):

        stress = group[
            group["scenario_id"].ne("ST000")
        ]

        severe = group[
            group["scenario_id"].eq("ST015")
        ].iloc[0]

        records.append({

            "ticker": ticker,

            "company_name": severe["company_name"],

            "fiscal_year": BASELINE_YEAR,

            "stress_scenarios": len(stress),

            "scenarios_requiring_immediate_review": int(
                stress["immediate_review_actions"]
                .gt(0).sum()
            ),

            "scenarios_with_priority_actions": int(
                stress["priority_review_actions"]
                .gt(0).sum()
            ),

            "total_stress_action_observations": int(
                stress["management_action_count"]
                .sum()
            ),

            "maximum_actions_in_one_scenario": int(
                stress["management_action_count"]
                .max()
            ),

            "severe_stress_action_count": int(
                severe["management_action_count"]
            ),

            "severe_stress_immediate_actions": int(
                severe["immediate_review_actions"]
            ),

            "severe_stress_review_status": (
                severe["management_review_status"]
            ),

            "financial_data_status": (
                severe["financial_data_status"]
            ),

            "source_warning_count": (
                severe["source_warning_count"]
            ),

            "recommendation_model_version": (
                RECOMMENDATION_MODEL_VERSION
            ),
        })

    return pd.DataFrame(records)


# ==================================================
# 14. RULE DICTIONARY
# ==================================================

def generate_rule_dictionary():

    records = []

    for rule_id, rule in (
        RECOMMENDATION_RULES.items()
    ):

        for priority, threshold in (
            rule["thresholds"]
        ):

            records.append({

                "recommendation_rule_id": rule_id,

                "management_area": (
                    rule["management_area"]
                ),

                "metric": rule["metric"],

                "operator": rule["operator"],

                "threshold": threshold,

                "unit": rule["unit"],

                "priority_score": priority,

                "action_priority": (
                    PRIORITY_LEVELS[priority]
                ),

                "suggested_review_window": (
                    REVIEW_WINDOWS[priority]
                ),

                "suggested_owner": (
                    rule["suggested_owner"]
                ),

                "recommendation_model_version": (
                    RECOMMENDATION_MODEL_VERSION
                ),
            })

    return pd.DataFrame(records)


# ==================================================
# 15. INTERNAL VALIDATION
# ==================================================

def validate_results(
    evaluations,
    recommendations,
    actions,
    summary,
):

    expected = (
        EXPECTED_SIMULATION_COUNT
        * len(RECOMMENDATION_RULES)
    )

    if len(evaluations) != expected:

        raise ValueError(
            "Unexpected rule evaluation count."
        )

    if len(summary) != EXPECTED_SIMULATION_COUNT:

        raise ValueError(
            "Unexpected management summary count."
        )

    if evaluations.duplicated([
        "ticker",
        "scenario_id",
        "recommendation_rule_id",
    ]).any():

        raise ValueError(
            "Duplicate rule evaluations."
        )

    if recommendations[
        "recommendation_id"
    ].duplicated().any():

        raise ValueError(
            "Duplicate recommendation IDs."
        )

    if actions["action_id"].duplicated().any():

        raise ValueError(
            "Duplicate management action IDs."
        )

    records = []

    def add_check(
        ticker,
        scenario_id,
        name,
        passed,
    ):

        records.append({
            "ticker": ticker,
            "scenario_id": scenario_id,
            "check_name": name,
            "status": "PASS" if passed else "FAIL",
            "recommendation_model_version": (
                RECOMMENDATION_MODEL_VERSION
            ),
        })

    add_check(
        "ALL",
        "ALL",
        "Triggered recommendation count",
        len(recommendations) == int(
            evaluations["evaluation_status"]
            .eq("Triggered").sum()
        ),
    )

    add_check(
        "ALL",
        "ALL",
        "Consolidated recommendation coverage",
        int(
            actions[
                "related_recommendation_count"
            ].sum()
        ) == len(recommendations),
    )

    for row in evaluations.to_dict("records"):

        rule = RECOMMENDATION_RULES[
            row["recommendation_rule_id"]
        ]

        value = numeric_or_none(
            row["metric_value"]
        )

        matched = []

        if value is not None:

            for priority, threshold in (
                rule["thresholds"]
            ):

                if compare_value(
                    value,
                    rule["operator"],
                    threshold,
                ):

                    matched.append(priority)

        expected_priority = (
            min(matched) if matched else None
        )

        actual_priority = numeric_or_none(
            row["priority_score"]
        )

        expected_status = (
            "Not Evaluated"
            if value is None
            else (
                "Triggered"
                if matched
                else "Not Triggered"
            )
        )

        add_check(
            row["ticker"],
            row["scenario_id"],
            (
                row["recommendation_rule_id"]
                + ": rule priority reconciliation"
            ),
            actual_priority == expected_priority
            and row["evaluation_status"]
            == expected_status,
        )

    for row in actions.to_dict("records"):

        related = recommendations[
            recommendations["ticker"]
            .eq(row["ticker"])
            & recommendations["scenario_id"]
            .eq(row["scenario_id"])
            & recommendations["management_area"]
            .eq(row["management_area"])
        ]

        add_check(
            row["ticker"],
            row["scenario_id"],
            "Consolidated action priority",
            not related.empty
            and row["priority_score"]
            == related["priority_score"].min()
            and row["related_recommendation_count"]
            == len(related),
        )

    for row in summary.to_dict("records"):

        related = actions[
            actions["ticker"].eq(row["ticker"])
            & actions["scenario_id"].eq(
                row["scenario_id"]
            )
        ]

        add_check(
            row["ticker"],
            row["scenario_id"],
            "Management action count",
            row["management_action_count"]
            == len(related),
        )

        add_check(
            row["ticker"],
            row["scenario_id"],
            "Management priority count",
            (
                row["immediate_review_actions"]
                + row["priority_review_actions"]
                + row["monitoring_actions"]
            ) == len(related),
        )

    report = pd.DataFrame(records)

    if report["status"].eq("FAIL").any():

        print(
            report[
                report["status"].eq("FAIL")
            ].to_string(index=False)
        )

        raise ValueError(
            "Management recommendation validation failed."
        )

    return report


# ==================================================
# 16. MAIN EXECUTION
# ==================================================

def main():

    print("=" * 70)

    print(
        "FINANCIAL STRESS MANAGEMENT RECOMMENDATION ENGINE"
    )

    print("=" * 70)

    validate_stress_configuration()

    validate_configuration()

    validate_upstream_reports()

    data = load_inputs()

    data = prepare_management_metrics(data)

    evaluations = generate_rule_evaluations(data)

    recommendations = generate_recommendations(
        evaluations
    )

    actions = consolidate_actions(
        recommendations
    )

    summary = generate_management_summary(
        data,
        evaluations,
        actions,
    )

    company_summary = generate_company_summary(
        summary
    )

    rule_dictionary = generate_rule_dictionary()

    validation = validate_results(
        evaluations,
        recommendations,
        actions,
        summary,
    )

    severe_actions = actions[
        actions["scenario_id"].eq("ST015")
    ].copy()

    severe_summary = summary[
        summary["scenario_id"].eq("ST015")
    ].copy()

    reports = {

        "stress_recommendation_rule_evaluations.csv":
            evaluations,

        "stress_management_recommendations.csv":
            recommendations,

        "stress_consolidated_management_actions.csv":
            actions,

        "stress_scenario_management_summary.csv":
            summary,

        "stress_company_management_summary.csv":
            company_summary,

        "stress_severe_management_action_plan.csv":
            severe_actions,

        "stress_severe_management_summary.csv":
            severe_summary,

        "stress_recommendation_rule_dictionary.csv":
            rule_dictionary,

        "stress_recommendation_internal_validation.csv":
            validation,
    }

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("\nGENERATED MANAGEMENT REPORTS")

    print("-" * 70)

    for filename, report in reports.items():

        report.to_csv(
            OUTPUT_DIR / filename,
            index=False,
        )

        print(
            f"{filename:<57}"
            f"{len(report):>5} records"
        )

    print("\nMANAGEMENT RECOMMENDATION SUMMARY")

    print("-" * 70)

    print(
        f"Company-scenario simulations: {len(data)}"
    )

    print(
        f"Recommendation rules: "
        f"{len(RECOMMENDATION_RULES)}"
    )

    print(
        f"Total rule evaluations: {len(evaluations)}"
    )

    print(
        "Unavailable evaluations: "
        f"{evaluations['evaluation_status'].eq('Not Evaluated').sum()}"
    )

    print(
        f"Triggered recommendations: "
        f"{len(recommendations)}"
    )

    print(
        f"Consolidated management actions: "
        f"{len(actions)}"
    )

    print(
        f"Severe stress management actions: "
        f"{len(severe_actions)}"
    )

    print(
        f"Internal validation checks: {len(validation)}"
    )

    print(
        "Internal validation failures: "
        f"{validation['status'].eq('FAIL').sum()}"
    )

    print("\nMANAGEMENT ACTION PRIORITIES")

    print("-" * 70)

    print(
        actions["action_priority"]
        .value_counts()
        .to_string()
    )

    print("\nRECOMMENDATION IMPACT CLASSIFICATION")

    print("-" * 70)

    print(
        recommendations["action_impact_status"]
        .value_counts()
        .to_string()
    )

    print("\nSEVERE COMBINED STRESS MANAGEMENT SUMMARY")

    print("-" * 70)

    print(
        severe_summary[[
            "ticker",
            "management_action_count",
            "immediate_review_actions",
            "priority_review_actions",
            "monitoring_actions",
            "management_review_status",
        ]].to_string(index=False)
    )

    print("\nSEVERE COMBINED STRESS ACTION PLAN")

    print("-" * 70)

    print(
        severe_actions[[
            "ticker",
            "management_area",
            "action_priority",
            "suggested_review_window",
        ]].to_string(index=False)
    )

    print("\nCOMPANY MANAGEMENT SUMMARY")

    print("-" * 70)

    print(
        company_summary[[
            "ticker",
            "scenarios_requiring_immediate_review",
            "total_stress_action_observations",
            "severe_stress_action_count",
        ]].to_string(index=False)
    )

    print("\nInternal recommendation validation: PASSED")

    print(
        "Financial stress recommendation analysis: SUCCESSFUL"
    )

    print(
        "Note: Recommendations and review windows "
        "are illustrative management proposals."
    )

    print(
        "Scenario actions are not actual "
        "company obligations or decisions."
    )

    print(
        "Balance sheet values remain fixed "
        "under the stress model."
    )

    print(
        "Existing source data warnings remain visible."
    )

    print("=" * 70)


if __name__ == "__main__":
    main()
