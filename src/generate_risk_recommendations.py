
"""
Financial Risk Management Recommendation Engine.

Converts detected financial warnings into prioritized
management review recommendations.

Recommendations are rule-based analytical suggestions,
not investment advice or verified management decisions.
"""

from pathlib import Path

import pandas as pd

from warning_config import (
    COMPANIES,
    START_YEAR,
    END_YEAR,
    MODEL_VERSION,
    WARNING_RULES,
    PERSISTENCE_MINIMUM_YEARS,
    validate_warning_configuration,
)

from classify_financial_risks import (
    load_warning_evaluations,
    generate_company_risk_profiles,
)

from analyze_persistent_risks import (
    generate_warning_history,
)


# ==================================================
# 1. FILE CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_DIR = BASE_DIR / "data/warnings"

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


# ==================================================
# 2. MANAGEMENT ACTION CONFIGURATION
# ==================================================

CATEGORY_ACTIONS = {

    "Growth": {
        "suggested_owner": (
            "FP&A and Commercial Finance"
        ),
        "review_objective": (
            "Identify revenue and operating income drivers."
        ),
        "follow_up_metrics": (
            "Revenue growth | Operating income growth"
        ),
    },

    "Profitability": {
        "suggested_owner": (
            "FP&A and Business Finance"
        ),
        "review_objective": (
            "Assess margin sustainability and cost drivers."
        ),
        "follow_up_metrics": (
            "Operating margin | Net profit margin"
        ),
    },

    "Liquidity": {
        "suggested_owner": (
            "Treasury and Working Capital Management"
        ),
        "review_objective": (
            "Assess short-term funding capacity and "
            "working capital requirements."
        ),
        "follow_up_metrics": (
            "Current ratio | Cash ratio | "
            "Working capital | Operating cash flow"
        ),
    },

    "Solvency": {
        "suggested_owner": (
            "Treasury and Corporate Finance"
        ),
        "review_objective": (
            "Evaluate capital structure and "
            "long-term financial obligations."
        ),
        "follow_up_metrics": (
            "Liabilities to assets | Equity to assets | "
            "Operating cash flow"
        ),
    },

    "Efficiency": {
        "suggested_owner": (
            "Operations Finance and FP&A"
        ),
        "review_objective": (
            "Assess asset utilization and operating costs."
        ),
        "follow_up_metrics": (
            "Asset turnover | Operating expense ratio"
        ),
    },

    "Cash Flow": {
        "suggested_owner": (
            "Treasury and FP&A"
        ),
        "review_objective": (
            "Evaluate cash generation and "
            "capital expenditure requirements."
        ),
        "follow_up_metrics": (
            "Free cash flow | Operating cash flow | "
            "Capital expenditure | Cash conversion"
        ),
    },

    "Financial Health": {
        "suggested_owner": (
            "Corporate Finance and FP&A"
        ),
        "review_objective": (
            "Review underlying financial health "
            "score components."
        ),
        "follow_up_metrics": (
            "Financial health score | Category scores"
        ),
    },
}


# ==================================================
# 3. RELATED WARNING GROUPS
# ==================================================

# Related indicators are consolidated into one
# management action where appropriate.

RELATED_ACTION_GROUPS = {
    "EW006": "Liquidity and Working Capital",
    "EW008": "Liquidity and Working Capital",
    "EW007": "Cash Reserve Management",
    "EW009": "Capital Structure Review",
    "EW010": "Capital Structure Review",
}


# ==================================================
# 4. PRIORITY ASSIGNMENT
# ==================================================

def assign_priority(severity, persistent):

    if severity == "Critical":
        return 1

    if severity == "High":
        return 1 if persistent else 2

    if severity == "Medium":
        return 2 if persistent else 3

    if severity == "Low":
        return 4

    raise ValueError(
        f"Invalid triggered severity: {severity}"
    )


# ==================================================
# 5. GENERATE INDIVIDUAL RECOMMENDATIONS
# ==================================================

def generate_recommendations(history):

    active = history[
        history["evaluation_status"] == "Triggered"
    ].copy()

    records = []

    for row in active.to_dict("records"):

        rule_id = row["rule_id"]

        rule = WARNING_RULES[rule_id]

        category = row["risk_category"]

        action = CATEGORY_ACTIONS[category]

        streak = int(
            row["consecutive_trigger_years"]
        )

        persistent = (
            streak >= PERSISTENCE_MINIMUM_YEARS
        )

        priority = assign_priority(
            row["risk_severity"],
            persistent,
        )

        action_group = RELATED_ACTION_GROUPS.get(
            rule_id,
            rule["name"],
        )

        recommendation_id = (
            f"REC-{row['ticker']}-"
            f"{row['fiscal_year']}-{rule_id}"
        )

        records.append({
            "recommendation_id": recommendation_id,
            "ticker": row["ticker"],
            "company_name": row["company_name"],
            "fiscal_year": row["fiscal_year"],
            "fiscal_year_end": row["fiscal_year_end"],
            "rule_id": rule_id,
            "rule_name": row["rule_name"],
            "risk_category": category,
            "risk_severity": row["risk_severity"],
            "risk_lifecycle": row["risk_lifecycle"],
            "consecutive_trigger_years": streak,
            "persistent_risk": persistent,
            "priority_score": priority,
            "action_priority": PRIORITY_LEVELS[priority],
            "suggested_review_window": (
                REVIEW_WINDOWS[priority]
            ),
            "action_group": action_group,
            "suggested_owner": action["suggested_owner"],
            "review_objective": action["review_objective"],
            "management_recommendation": (
                rule["recommendation"]
            ),
            "follow_up_metrics": (
                action["follow_up_metrics"]
            ),
            "current_value": row["current_value"],
            "evaluated_value": row["evaluated_value"],
            "threshold": row["threshold"],
            "operator": row["operator"],
            "unit": row["unit"],
            "supporting_evidence": row["evidence"],
            "financial_data_status": (
                row["financial_data_status"]
            ),
            "debt_data_quality_status": (
                row["debt_data_quality_status"]
            ),
            "source_warning_count": (
                row["source_warning_count"]
            ),
            "action_status": "Proposed",
            "warning_model_version": MODEL_VERSION,
        })

    if not records:
        return pd.DataFrame(columns=[
            "recommendation_id",
            "ticker",
            "company_name",
            "fiscal_year",
            "fiscal_year_end",
            "rule_id",
            "rule_name",
            "risk_category",
            "risk_severity",
            "risk_lifecycle",
            "consecutive_trigger_years",
            "persistent_risk",
            "priority_score",
            "action_priority",
            "suggested_review_window",
            "action_group",
            "suggested_owner",
            "review_objective",
            "management_recommendation",
            "follow_up_metrics",
            "current_value",
            "evaluated_value",
            "threshold",
            "operator",
            "unit",
            "supporting_evidence",
            "financial_data_status",
            "debt_data_quality_status",
            "source_warning_count",
            "action_status",
            "warning_model_version",
        ])

    return pd.DataFrame(records).sort_values(
        [
            "fiscal_year",
            "priority_score",
            "ticker",
            "rule_id",
        ],
        ascending=[False, True, True, True],
    ).reset_index(drop=True)


# ==================================================
# 6. CONSOLIDATE RELATED MANAGEMENT ACTIONS
# ==================================================

def consolidate_management_actions(recommendations):

    if recommendations.empty:
        return pd.DataFrame(columns=[
            "action_id",
            "ticker",
            "company_name",
            "fiscal_year",
            "risk_category",
            "action_group",
            "related_rule_ids",
            "related_warning_count",
            "persistent_warning_count",
            "maximum_consecutive_years",
            "priority_score",
            "action_priority",
            "suggested_review_window",
            "suggested_owner",
            "review_objective",
            "management_recommendation",
            "follow_up_metrics",
            "supporting_evidence",
            "financial_data_status",
            "debt_data_quality_status",
            "source_warning_count",
            "action_status",
            "warning_model_version",
        ])

    records = []

    group_columns = [
        "ticker",
        "fiscal_year",
        "risk_category",
        "action_group",
    ]

    for keys, group in recommendations.groupby(
        group_columns,
        sort=True,
    ):

        ticker, year, category, action_group = keys

        group = group.sort_values(
            ["priority_score", "rule_id"]
        )

        first = group.iloc[0]

        priority = int(
            group["priority_score"].min()
        )

        rule_ids = sorted(
            group["rule_id"].unique()
        )

        recommendation_text = " | ".join(
            dict.fromkeys(
                group["management_recommendation"]
            )
        )

        supporting_evidence = " | ".join(
            f"{row.rule_id}: {row.supporting_evidence}"
            for row in group.itertuples(index=False)
        )

        records.append({
            "action_id": (
                f"ACT-{ticker}-{year}-{rule_ids[0]}"
            ),
            "ticker": ticker,
            "company_name": first["company_name"],
            "fiscal_year": year,
            "risk_category": category,
            "action_group": action_group,
            "related_rule_ids": " | ".join(rule_ids),
            "related_warning_count": len(group),
            "persistent_warning_count": int(
                group["persistent_risk"].sum()
            ),
            "maximum_consecutive_years": int(
                group["consecutive_trigger_years"].max()
            ),
            "priority_score": priority,
            "action_priority": PRIORITY_LEVELS[priority],
            "suggested_review_window": (
                REVIEW_WINDOWS[priority]
            ),
            "suggested_owner": first["suggested_owner"],
            "review_objective": first["review_objective"],
            "management_recommendation": (
                recommendation_text
            ),
            "follow_up_metrics": (
                first["follow_up_metrics"]
            ),
            "supporting_evidence": supporting_evidence,
            "financial_data_status": (
                first["financial_data_status"]
            ),
            "debt_data_quality_status": (
                first["debt_data_quality_status"]
            ),
            "source_warning_count": (
                first["source_warning_count"]
            ),
            "action_status": "Proposed",
            "warning_model_version": MODEL_VERSION,
        })

    return pd.DataFrame(records).sort_values(
        [
            "fiscal_year",
            "priority_score",
            "ticker",
            "action_group",
        ],
        ascending=[False, True, True, True],
    ).reset_index(drop=True)


# ==================================================
# 7. COMPANY MANAGEMENT REVIEW SUMMARY
# ==================================================

def generate_management_summary(
    company_profiles,
    actions,
):

    records = []

    for row in company_profiles.to_dict("records"):

        company_actions = actions[
            (actions["ticker"] == row["ticker"])
            & (
                actions["fiscal_year"]
                == row["fiscal_year"]
            )
        ]

        action_count = len(company_actions)

        if action_count > 0:

            priority = int(
                company_actions["priority_score"].min()
            )

            review_status = PRIORITY_LEVELS[priority]

            review_window = REVIEW_WINDOWS[priority]

        elif row["coverage_status"] != "Complete":

            priority = None

            review_status = "Data Review Required"

            review_window = (
                "Before financial risk conclusions"
            )

        else:

            priority = None

            review_status = "Routine Monitoring"

            review_window = "Next scheduled review"

        records.append({
            "ticker": row["ticker"],
            "company_name": row["company_name"],
            "fiscal_year": row["fiscal_year"],
            "risk_level": row["risk_level"],
            "triggered_warnings": (
                row["triggered_warnings"]
            ),
            "management_actions": action_count,
            "p1_actions": int(
                company_actions["priority_score"]
                .eq(1).sum()
            ),
            "p2_actions": int(
                company_actions["priority_score"]
                .eq(2).sum()
            ),
            "p3_actions": int(
                company_actions["priority_score"]
                .eq(3).sum()
            ),
            "p4_actions": int(
                company_actions["priority_score"]
                .eq(4).sum()
            ),
            "highest_action_priority": priority,
            "management_review_status": review_status,
            "suggested_review_window": review_window,
            "evaluation_coverage_pct": (
                row["evaluation_coverage_pct"]
            ),
            "coverage_status": row["coverage_status"],
            "financial_data_status": (
                row["financial_data_status"]
            ),
            "debt_data_quality_status": (
                row["debt_data_quality_status"]
            ),
            "source_warning_count": (
                row["source_warning_count"]
            ),
            "warning_model_version": MODEL_VERSION,
        })

    return pd.DataFrame(records)


# ==================================================
# 8. OUTPUT VALIDATION
# ==================================================

def validate_recommendations(
    history,
    recommendations,
    actions,
    summary,
):

    active = history[
        history["evaluation_status"] == "Triggered"
    ]

    if len(recommendations) != len(active):
        raise ValueError(
            "Recommendation count mismatch."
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

    keys = [
        "ticker",
        "fiscal_year",
        "rule_id",
    ]

    source_keys = set(
        active[keys].itertuples(
            index=False,
            name=None,
        )
    )

    recommendation_keys = set(
        recommendations[keys].itertuples(
            index=False,
            name=None,
        )
    )

    if source_keys != recommendation_keys:
        raise ValueError(
            "Recommendation source mismatch."
        )

    if actions[
        "related_warning_count"
    ].sum() != len(recommendations):
        raise ValueError(
            "Consolidated warning count mismatch."
        )

    if actions[
        "persistent_warning_count"
    ].sum() != recommendations[
        "persistent_risk"
    ].sum():
        raise ValueError(
            "Persistent warning count mismatch."
        )

    if not recommendations[
        "priority_score"
    ].isin([1, 2, 3, 4]).all():
        raise ValueError(
            "Invalid recommendation priority."
        )

    for row in recommendations.itertuples(
        index=False
    ):

        expected = assign_priority(
            row.risk_severity,
            row.persistent_risk,
        )

        if row.priority_score != expected:
            raise ValueError(
                "Incorrect recommendation priority."
            )

    for row in actions.itertuples(index=False):

        group = recommendations[
            (recommendations["ticker"] == row.ticker)
            & (
                recommendations["fiscal_year"]
                == row.fiscal_year
            )
            & (
                recommendations["risk_category"]
                == row.risk_category
            )
            & (
                recommendations["action_group"]
                == row.action_group
            )
        ]

        if len(group) != row.related_warning_count:
            raise ValueError(
                "Incorrect action group count."
            )

        if (
            group["priority_score"].min()
            != row.priority_score
        ):
            raise ValueError(
                "Incorrect consolidated priority."
            )

    expected_company_years = (
        len(COMPANIES)
        * (END_YEAR - START_YEAR + 1)
    )

    if len(summary) != expected_company_years:
        raise ValueError(
            "Incorrect management summary count."
        )

    if summary[
        "management_actions"
    ].sum() != len(actions):
        raise ValueError(
            "Management action summary mismatch."
        )

    if summary[
        "triggered_warnings"
    ].sum() != len(recommendations):
        raise ValueError(
            "Management warning summary mismatch."
        )

    priority_columns = [
        "p1_actions",
        "p2_actions",
        "p3_actions",
        "p4_actions",
    ]

    if not summary[
        priority_columns
    ].sum(axis=1).eq(
        summary["management_actions"]
    ).all():
        raise ValueError(
            "Priority summary mismatch."
        )

    for report in (recommendations, actions):

        for column in (
            "management_recommendation",
            "supporting_evidence",
            "suggested_owner",
            "follow_up_metrics",
        ):

            if report[column].fillna(
                ""
            ).str.strip().eq("").any():

                raise ValueError(
                    f"Missing action information: {column}"
                )

    print("Recommendation validation: PASSED")


# ==================================================
# 9. EXPORT REPORTS
# ==================================================

def export_reports(
    recommendations,
    actions,
    summary,
):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    latest_actions = actions[
        actions["fiscal_year"] == END_YEAR
    ].copy()

    reports = {
        "risk_management_recommendations.csv": (
            recommendations
        ),
        "consolidated_management_actions.csv": actions,
        "latest_management_action_plan.csv": latest_actions,
        "company_management_review_summary.csv": summary,
    }

    print("\nGENERATED MANAGEMENT REPORTS")
    print("-" * 65)

    for filename, report in reports.items():

        report.to_csv(
            OUTPUT_DIR / filename,
            index=False,
        )

        print(
            f"{filename}: {len(report)} records"
        )

    return latest_actions


# ==================================================
# 10. EXECUTION SUMMARY
# ==================================================

def print_summary(
    recommendations,
    actions,
    summary,
    latest_actions,
):

    print("\nMANAGEMENT RECOMMENDATION SUMMARY")
    print("-" * 65)

    print(
        f"Individual recommendations: "
        f"{len(recommendations)}"
    )

    print(
        f"Consolidated management actions: "
        f"{len(actions)}"
    )

    print(
        f"Related recommendations consolidated: "
        f"{len(recommendations) - len(actions)}"
    )

    print(
        f"Latest management actions: "
        f"{len(latest_actions)}"
    )

    print("\nMANAGEMENT ACTION PRIORITIES")
    print("-" * 65)

    for priority, label in PRIORITY_LEVELS.items():

        count = actions[
            "priority_score"
        ].eq(priority).sum()

        print(f"{label:<30} {count}")

    print("\nLATEST MANAGEMENT ACTION PLAN")
    print("-" * 65)

    if latest_actions.empty:

        print("No active management actions.")

    else:

        print(
            latest_actions[
                [
                    "ticker",
                    "action_group",
                    "related_warning_count",
                    "action_priority",
                ]
            ].to_string(index=False)
        )

    print("\nLATEST COMPANY MANAGEMENT REVIEW")
    print("-" * 65)

    latest = summary[
        summary["fiscal_year"] == END_YEAR
    ]

    print(
        latest[
            [
                "ticker",
                "risk_level",
                "management_actions",
                "management_review_status",
            ]
        ].to_string(index=False)
    )

    print(
        "\nManagement recommendation generation: "
        "SUCCESSFUL"
    )

    print(
        "Note: Recommendations, owners and review "
        "windows are illustrative proposals."
    )

    print(
        "Related warnings are consolidated to "
        "reduce duplicate management actions."
    )

    print(
        "Source data warnings remain visible."
    )

    print("=" * 65)


# ==================================================
# 11. MAIN EXECUTION
# ==================================================

def main():

    print("=" * 65)
    print("FINANCIAL RISK MANAGEMENT RECOMMENDATION ENGINE")
    print("=" * 65)

    validate_warning_configuration()

    evaluations = load_warning_evaluations()

    company_profiles = (
        generate_company_risk_profiles(evaluations)
    )

    history = generate_warning_history(
        evaluations
    )

    recommendations = generate_recommendations(
        history
    )

    actions = consolidate_management_actions(
        recommendations
    )

    summary = generate_management_summary(
        company_profiles,
        actions,
    )

    validate_recommendations(
        history,
        recommendations,
        actions,
        summary,
    )

    latest_actions = export_reports(
        recommendations,
        actions,
        summary,
    )

    print_summary(
        recommendations,
        actions,
        summary,
        latest_actions,
    )


if __name__ == "__main__":
    main()
