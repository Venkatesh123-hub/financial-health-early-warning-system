
"""
Automated tests for the Financial Early Warning System.

Tests configuration, calculations, threshold boundaries,
missing data, risk classification, persistence,
management priorities and dataset regression results.
"""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(BASE_DIR / "src"),
)

from warning_config import (
    WARNING_RULES,
    RISK_CATEGORIES,
    SEVERITY_LEVELS,
    DATA_QUALITY_RULES,
    DEBT_SENSITIVE_KPIS,
    validate_warning_configuration,
)

from detect_financial_warnings import (
    get_numeric_value,
    calculate_comparison_value,
    evaluate_warning_rule,
)

from classify_financial_risks import (
    classify_risk,
)

from analyze_persistent_risks import (
    analyze_rule_history,
    generate_company_risk_trends,
)

from generate_risk_recommendations import (
    assign_priority,
)

from validate_warning_system import (
    independent_rule_result,
)

WARNING_DIR = BASE_DIR / "data/warnings"


# ==================================================
# 2. TEST DATA HELPERS
# ==================================================

def make_record(
    metric,
    value,
    year=2025,
    ticker="MSFT",
    score_status="Complete",
    model_version="1.0.0",
):

    return {
        "ticker": ticker,
        "fiscal_year": year,
        metric: value,
        "score_status": score_status,
        "scoring_model_version": model_version,
    }


def make_risk_group(statuses):

    records = []

    for index, status in enumerate(statuses):

        if status == "Not Evaluated":

            evaluation_status = "Not Evaluated"
            severity_score = None

        elif status == "Normal":

            evaluation_status = "Normal"
            severity_score = 0

        else:

            evaluation_status = "Triggered"

            severity_score = SEVERITY_LEVELS[
                status
            ]

        records.append({
            "rule_id": f"TEST{index:03d}",
            "evaluation_status": evaluation_status,
            "risk_severity": status,
            "severity_score": severity_score,
        })

    return pd.DataFrame(records)


def make_history_group(statuses):

    records = []

    for index, status in enumerate(statuses):

        year = 2021 + index

        if status == "Triggered":

            severity = "High"
            score = 3

        elif status == "Normal":

            severity = "Normal"
            score = 0

        else:

            severity = "Not Evaluated"
            score = None

        records.append({
            "ticker": "MSFT",
            "company_name": "Microsoft",
            "fiscal_year": year,
            "fiscal_year_end": f"{year}-06-30",
            "rule_id": "EW006",
            "rule_name": "Liquidity Pressure",
            "risk_category": "Liquidity",
            "evaluation_status": status,
            "risk_severity": severity,
            "severity_score": score,
            "current_value": 0.8,
            "evaluated_value": 0.8,
            "threshold": 1.0,
            "operator": "lt",
            "unit": "Ratio",
            "evidence": "Synthetic test evidence",
            "recommendation": "Review liquidity",
            "financial_data_status": "Conditional Pass",
            "debt_data_quality_status": (
                "Debt Definition Review Required"
            ),
            "source_warning_count": 1,
        })

    return pd.DataFrame(records)


# ==================================================
# 3. CONFIGURATION TESTS
# ==================================================

def test_configuration_validation():

    categories, severities = (
        validate_warning_configuration()
    )

    assert sum(categories.values()) == 17

    assert sum(severities.values()) == 17


def test_rule_count():

    assert len(WARNING_RULES) == 17


def test_category_count():

    assert len(RISK_CATEGORIES) == 7


def test_data_quality_policy_count():

    assert len(DATA_QUALITY_RULES) == 12


def test_severity_distribution():

    _, counts = (
        validate_warning_configuration()
    )

    assert counts["Critical"] == 1
    assert counts["High"] == 9
    assert counts["Medium"] == 7
    assert counts["Low"] == 0


@pytest.mark.parametrize(
    "rule_id",
    list(WARNING_RULES),
)
def test_rule_has_recommendation(rule_id):

    rule = WARNING_RULES[rule_id]

    assert rule["recommendation"].strip()


@pytest.mark.parametrize(
    "rule_id",
    list(WARNING_RULES),
)
def test_rule_excludes_debt_sensitive_metrics(
    rule_id,
):

    assert (
        WARNING_RULES[rule_id]["metric"]
        not in DEBT_SENSITIVE_KPIS
    )


# ==================================================
# 4. NUMERIC OPERATION TESTS
# ==================================================

@pytest.mark.parametrize(
    "value,expected",
    [
        (0, 0.0),
        (10, 10.0),
        (-10, -10.0),
        (1.25, 1.25),
        ("2.5", 2.5),
        (None, None),
        (np.nan, None),
    ],
)
def test_numeric_conversion(value, expected):

    assert get_numeric_value(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        float("inf"),
        float("-inf"),
        "invalid",
    ],
)
def test_invalid_numeric_values(value):

    with pytest.raises(ValueError):

        get_numeric_value(value)


@pytest.mark.parametrize(
    "current,previous,comparison,expected",
    [
        (10, None, "current", 10),
        (0, None, "current", 0),
        (-5, None, "current", -5),
        (10, 8, "absolute_change", 2),
        (8, 10, "absolute_change", -2),
        (10, 10, "absolute_change", 0),
        (110, 100, "relative_change_pct", 10),
        (90, 100, "relative_change_pct", -10),
        (100, 100, "relative_change_pct", 0),
        (0, 100, "relative_change_pct", -100),
        (None, 100, "current", None),
        (10, None, "absolute_change", None),
        (10, 0, "relative_change_pct", None),
        (10, -5, "relative_change_pct", None),
        (10, None, "relative_change_pct", None),
    ],
)
def test_comparison_calculations(
    current,
    previous,
    comparison,
    expected,
):

    result, _ = calculate_comparison_value(
        current,
        previous,
        comparison,
    )

    if expected is None:

        assert result is None

    else:

        assert result == pytest.approx(expected)


def test_invalid_comparison_type():

    with pytest.raises(ValueError):

        calculate_comparison_value(
            10,
            5,
            "invalid",
        )


# ==================================================
# 5. WARNING THRESHOLD BOUNDARY TESTS
# ==================================================

BOUNDARY_CASES = []

for rule_id, rule in WARNING_RULES.items():

    threshold = rule["threshold"]

    for offset in (-0.01, 0.0, 0.01):

        value = threshold + offset

        BOUNDARY_CASES.append(
            (rule_id, value, offset)
        )


@pytest.mark.parametrize(
    "rule_id,value,offset",
    BOUNDARY_CASES,
)
def test_warning_threshold_boundaries(
    rule_id,
    value,
    offset,
):

    rule = WARNING_RULES[rule_id]

    metric = rule["metric"]

    comparison = rule["comparison"]

    previous = None

    if comparison == "current":

        current = make_record(
            metric,
            value,
        )

    elif comparison == "absolute_change":

        previous = make_record(
            metric,
            0.0,
            year=2024,
        )

        current = make_record(
            metric,
            value,
        )

    else:

        previous = make_record(
            metric,
            100.0,
            year=2024,
        )

        current = make_record(
            metric,
            100.0 + value,
        )

    result = evaluate_warning_rule(
        rule_id,
        rule,
        current,
        previous,
    )

    expected = {
        "lt": offset < 0,
        "le": offset <= 0,
        "gt": offset > 0,
        "ge": offset >= 0,
    }[rule["operator"]]

    assert result["triggered"] == expected

    assert result["evaluation_status"] == (
        "Triggered" if expected else "Normal"
    )

    assert result["risk_severity"] == (
        rule["severity"] if expected else "Normal"
    )


# ==================================================
# 6. MISSING DATA TESTS
# ==================================================

@pytest.mark.parametrize(
    "rule_id",
    list(WARNING_RULES),
)
def test_missing_current_metric(rule_id):

    rule = WARNING_RULES[rule_id]

    current = make_record(
        rule["metric"],
        None,
    )

    previous = make_record(
        rule["metric"],
        10,
        year=2024,
    )

    result = evaluate_warning_rule(
        rule_id,
        rule,
        current,
        previous,
    )

    assert (
        result["evaluation_status"]
        == "Not Evaluated"
    )

    assert result["triggered"] is None

    assert result["severity_score"] is None


@pytest.mark.parametrize(
    "rule_id",
    [
        key
        for key, rule in WARNING_RULES.items()
        if rule["requires_previous_year"]
    ],
)
def test_missing_previous_period(rule_id):

    rule = WARNING_RULES[rule_id]

    current = make_record(
        rule["metric"],
        10,
    )

    result = evaluate_warning_rule(
        rule_id,
        rule,
        current,
    )

    assert (
        result["evaluation_status"]
        == "Not Evaluated"
    )


@pytest.mark.parametrize(
    "status",
    [
        "Partial",
        "Insufficient Data",
    ],
)
def test_incomplete_health_score(status):

    current = make_record(
        "financial_health_score",
        50,
        score_status=status,
    )

    result = evaluate_warning_rule(
        "EW016",
        WARNING_RULES["EW016"],
        current,
    )

    assert (
        result["evaluation_status"]
        == "Not Evaluated"
    )


def test_health_score_version_mismatch():

    current = make_record(
        "financial_health_score",
        60,
        model_version="2.0.0",
    )

    previous = make_record(
        "financial_health_score",
        80,
        year=2024,
        model_version="1.0.0",
    )

    result = evaluate_warning_rule(
        "EW017",
        WARNING_RULES["EW017"],
        current,
        previous,
    )

    assert (
        result["evaluation_status"]
        == "Not Evaluated"
    )


@pytest.mark.parametrize(
    "ticker,year",
    [
        ("AAPL", 2024),
        ("MSFT", 2023),
        ("MSFT", 2025),
    ],
)
def test_invalid_previous_record(
    ticker,
    year,
):

    current = make_record(
        "revenue_growth_yoy",
        5,
    )

    previous = make_record(
        "revenue_growth_yoy",
        15,
        year=year,
        ticker=ticker,
    )

    with pytest.raises(ValueError):

        evaluate_warning_rule(
            "EW002",
            WARNING_RULES["EW002"],
            current,
            previous,
        )


# ==================================================
# 7. RISK CLASSIFICATION TESTS
# ==================================================

@pytest.mark.parametrize(
    "statuses,expected_level,expected_score",
    [
        (["Critical"], "Critical", 4),
        (["High"], "High", 3),
        (["Medium"], "Medium", 2),
        (["Low"], "Low", 1),
        (["Normal"], "Normal", 0),
        (
            ["Not Evaluated"],
            "Insufficient Data",
            None,
        ),
        (
            ["Normal", "Not Evaluated"],
            "Insufficient Data",
            None,
        ),
        (
            ["High", "Medium", "Normal"],
            "High",
            3,
        ),
        (
            ["Critical", "High", "Medium"],
            "Critical",
            4,
        ),
        (
            ["High", "Not Evaluated"],
            "High",
            3,
        ),
        (
            ["Normal", "Normal"],
            "Normal",
            0,
        ),
    ],
)
def test_risk_classification(
    statuses,
    expected_level,
    expected_score,
):

    result = classify_risk(
        make_risk_group(statuses)
    )

    assert result["risk_level"] == expected_level

    assert (
        result["risk_severity_score"]
        == expected_score
    )


@pytest.mark.parametrize(
    "statuses,coverage,coverage_status",
    [
        (
            ["Normal", "High"],
            100,
            "Complete",
        ),
        (
            ["High", "Not Evaluated"],
            50,
            "Partial",
        ),
        (
            ["Not Evaluated", "Not Evaluated"],
            0,
            "Unavailable",
        ),
        (
            [
                "Normal",
                "High",
                "Not Evaluated",
                "Not Evaluated",
            ],
            50,
            "Partial",
        ),
    ],
)
def test_evaluation_coverage(
    statuses,
    coverage,
    coverage_status,
):

    result = classify_risk(
        make_risk_group(statuses)
    )

    assert (
        result["evaluation_coverage_pct"]
        == pytest.approx(coverage)
    )

    assert (
        result["coverage_status"]
        == coverage_status
    )


def test_empty_risk_group():

    with pytest.raises(ValueError):

        classify_risk(pd.DataFrame())


# ==================================================
# 8. HISTORICAL PERSISTENCE TESTS
# ==================================================

@pytest.mark.parametrize(
    "statuses,expected_lifecycle",
    [
        (
            ["Triggered"],
            ["New"],
        ),
        (
            ["Normal", "Triggered"],
            ["Normal", "New"],
        ),
        (
            ["Triggered", "Triggered"],
            ["New", "Persistent"],
        ),
        (
            [
                "Triggered",
                "Triggered",
                "Triggered",
            ],
            [
                "New",
                "Persistent",
                "Persistent",
            ],
        ),
        (
            ["Triggered", "Normal"],
            ["New", "Resolved"],
        ),
        (
            ["Triggered", "Normal", "Triggered"],
            ["New", "Resolved", "Recurring"],
        ),
        (
            ["Not Evaluated", "Triggered"],
            ["Not Evaluated", "Continuity Unknown"],
        ),
        (
            [
                "Triggered",
                "Not Evaluated",
                "Triggered",
            ],
            [
                "New",
                "Not Evaluated",
                "Continuity Unknown",
            ],
        ),
        (
            ["Normal", "Normal"],
            ["Normal", "Normal"],
        ),
    ],
)
def test_warning_lifecycle(
    statuses,
    expected_lifecycle,
):

    result = analyze_rule_history(
        make_history_group(statuses)
    )

    actual = [
        row["risk_lifecycle"]
        for row in result
    ]

    assert actual == expected_lifecycle


def test_four_year_persistence():

    result = analyze_rule_history(
        make_history_group(
            ["Triggered"] * 4
        )
    )

    assert (
        result[-1]["consecutive_trigger_years"]
        == 4
    )

    assert result[-1]["persistent_risk"] is True

    assert (
        result[-1]["longest_observed_streak"]
        == 4
    )


def test_missing_data_interrupts_persistence():

    result = analyze_rule_history(
        make_history_group([
            "Triggered",
            "Triggered",
            "Not Evaluated",
            "Triggered",
        ])
    )

    assert (
        result[2]["consecutive_trigger_years"]
        is None
    )

    assert (
        result[3]["consecutive_trigger_years"]
        == 1
    )

    assert result[3]["persistent_risk"] is False


def test_nonconsecutive_history_rejected():

    group = make_history_group([
        "Triggered",
        "Triggered",
    ])

    group.loc[1, "fiscal_year"] = 2024

    with pytest.raises(ValueError):

        analyze_rule_history(group)


# ==================================================
# 9. COMPANY RISK TREND TESTS
# ==================================================

@pytest.mark.parametrize(
    "previous,current,old_count,new_count,expected",
    [
        (3, 2, 2, 2, "Improving"),
        (2, 3, 2, 2, "Deteriorating"),
        (3, 3, 4, 3, "Improving"),
        (3, 3, 2, 3, "Deteriorating"),
        (0, 0, 0, 0, "Stable"),
        (3, 3, 3, 3, "Stable"),
        (3, 2, 1, 4, "Improving"),
        (2, 3, 4, 1, "Deteriorating"),
    ],
)
def test_company_risk_trends(
    previous,
    current,
    old_count,
    new_count,
    expected,
):

    levels = {
        0: "Normal",
        1: "Low",
        2: "Medium",
        3: "High",
        4: "Critical",
    }

    records = []

    for year, score, count in (
        (2024, previous, old_count),
        (2025, current, new_count),
    ):

        records.append({
            "ticker": "MSFT",
            "company_name": "Microsoft",
            "fiscal_year": year,
            "risk_level": levels[score],
            "risk_severity_score": score,
            "triggered_warnings": count,
            "evaluation_coverage_pct": 100,
            "coverage_status": "Complete",
            "financial_data_status": (
                "Conditional Pass"
            ),
            "debt_data_quality_status": (
                "Debt Definition Review Required"
            ),
            "source_warning_count": 1,
        })

    result = generate_company_risk_trends(
        pd.DataFrame(records)
    )

    assert (
        result.iloc[-1]["risk_trend"]
        == expected
    )


# ==================================================
# 10. MANAGEMENT PRIORITY TESTS
# ==================================================

@pytest.mark.parametrize(
    "severity,persistent,expected",
    [
        ("Critical", False, 1),
        ("Critical", True, 1),
        ("High", False, 2),
        ("High", True, 1),
        ("Medium", False, 3),
        ("Medium", True, 2),
        ("Low", False, 4),
        ("Low", True, 4),
    ],
)
def test_management_priority(
    severity,
    persistent,
    expected,
):

    assert assign_priority(
        severity,
        persistent,
    ) == expected


@pytest.mark.parametrize(
    "severity",
    [
        "Normal",
        "Not Evaluated",
        "Unknown",
    ],
)
def test_invalid_management_priority(severity):

    with pytest.raises(ValueError):

        assign_priority(
            severity,
            False,
        )


# ==================================================
# 11. INDEPENDENT CALCULATION TESTS
# ==================================================

@pytest.mark.parametrize(
    "rule_id",
    list(WARNING_RULES),
)
def test_independent_calculation_agreement(
    rule_id,
):

    rule = WARNING_RULES[rule_id]

    metric = rule["metric"]

    current = make_record(
        metric,
        0.5,
    )

    previous = make_record(
        metric,
        10,
        year=2024,
    )

    production = evaluate_warning_rule(
        rule_id,
        rule,
        current,
        previous,
    )

    independent = independent_rule_result(
        rule,
        current,
        previous,
    )

    for column in (
        "evaluation_status",
        "risk_severity",
        "severity_score",
        "triggered",
    ):

        assert (
            production[column]
            == independent[column]
        )


# ==================================================
# 12. DATASET REGRESSION TESTS
# ==================================================

EXPECTED_REPORT_COUNTS = {
    "financial_warning_evaluations.csv": 255,
    "triggered_financial_warnings.csv": 27,
    "unavailable_warning_evaluations.csv": 39,
    "company_risk_profiles.csv": 15,
    "category_risk_profiles.csv": 105,
    "annual_risk_summary.csv": 5,
    "latest_company_risk_comparison.csv": 3,
    "warning_lifecycle_history.csv": 255,
    "persistent_financial_risks.csv": 11,
    "latest_persistent_risks.csv": 3,
    "resolved_financial_warnings.csv": 13,
    "company_risk_trends.csv": 15,
    "warning_lifecycle_summary.csv": 15,
    "risk_management_recommendations.csv": 27,
    "consolidated_management_actions.csv": 23,
    "latest_management_action_plan.csv": 2,
    "company_management_review_summary.csv": 15,
    "warning_system_validation_report.csv": 10278,
}


@pytest.mark.parametrize(
    "filename,expected_count",
    list(EXPECTED_REPORT_COUNTS.items()),
)
def test_report_row_counts(
    filename,
    expected_count,
):

    data = pd.read_csv(
        WARNING_DIR / filename
    )

    assert len(data) == expected_count


def test_actual_warning_distribution():

    data = pd.read_csv(
        WARNING_DIR
        / "financial_warning_evaluations.csv"
    )

    counts = data[
        "evaluation_status"
    ].value_counts()

    assert counts["Triggered"] == 27
    assert counts["Normal"] == 189
    assert counts["Not Evaluated"] == 39


def test_actual_severity_distribution():

    data = pd.read_csv(
        WARNING_DIR
        / "triggered_financial_warnings.csv"
    )

    counts = data[
        "risk_severity"
    ].value_counts()

    assert counts["High"] == 20
    assert counts["Medium"] == 7
    assert counts.get("Critical", 0) == 0


@pytest.mark.parametrize(
    "year,expected",
    [
        (2021, 2),
        (2022, 7),
        (2023, 10),
        (2024, 5),
        (2025, 3),
    ],
)
def test_annual_warning_counts(
    year,
    expected,
):

    data = pd.read_csv(
        WARNING_DIR / "annual_risk_summary.csv"
    )

    actual = data.loc[
        data["fiscal_year"].eq(year),
        "triggered_warnings",
    ].iloc[0]

    assert actual == expected


@pytest.mark.parametrize(
    "ticker,expected",
    [
        ("AAPL", "High"),
        ("GOOGL", "Normal"),
        ("MSFT", "Normal"),
    ],
)
def test_latest_company_risk(
    ticker,
    expected,
):

    data = pd.read_csv(
        WARNING_DIR
        / "latest_company_risk_comparison.csv"
    )

    actual = data.loc[
        data["ticker"].eq(ticker),
        "risk_level",
    ].iloc[0]

    assert actual == expected


@pytest.mark.parametrize(
    "rule_id,expected",
    [
        ("EW006", 4),
        ("EW008", 4),
        ("EW009", 5),
    ],
)
def test_latest_apple_persistence(
    rule_id,
    expected,
):

    data = pd.read_csv(
        WARNING_DIR
        / "latest_persistent_risks.csv"
    )

    actual = data.loc[
        data["ticker"].eq("AAPL")
        & data["rule_id"].eq(rule_id),
        "consecutive_trigger_years",
    ].iloc[0]

    assert actual == expected


@pytest.mark.parametrize(
    "priority,expected",
    [
        (1, 7),
        (2, 10),
        (3, 6),
        (4, 0),
    ],
)
def test_actual_management_priorities(
    priority,
    expected,
):

    data = pd.read_csv(
        WARNING_DIR
        / "consolidated_management_actions.csv"
    )

    assert (
        data["priority_score"]
        .eq(priority)
        .sum()
        == expected
    )


def test_latest_management_actions():

    data = pd.read_csv(
        WARNING_DIR
        / "latest_management_action_plan.csv"
    )

    assert len(data) == 2

    assert data["ticker"].eq("AAPL").all()

    assert data["priority_score"].eq(1).all()

    assert (
        data["related_warning_count"].sum()
        == 3
    )


def test_independent_validation_results():

    data = pd.read_csv(
        WARNING_DIR
        / "warning_system_validation_report.csv"
    )

    counts = data["status"].value_counts()

    assert len(data) == 10278

    assert counts["PASS"] == 10273

    assert counts.get("FAIL", 0) == 0

    assert counts["WARNING"] == 5

# ==================================================
# 13. WARNING-FREE DATASET TESTS
# ==================================================

from generate_risk_recommendations import (
    generate_recommendations,
    consolidate_management_actions,
    generate_management_summary,
    validate_recommendations,
)

from classify_financial_risks import (
    load_warning_evaluations,
    generate_company_risk_profiles,
)

from analyze_persistent_risks import (
    generate_warning_history,
)


@pytest.fixture
def warning_free_dataset():

    evaluations = load_warning_evaluations().copy()

    evaluations["evaluation_status"] = "Normal"
    evaluations["risk_severity"] = "Normal"
    evaluations["severity_score"] = 0
    evaluations["triggered"] = False
    evaluations["recommendation"] = ""

    history = generate_warning_history(evaluations)

    profiles = generate_company_risk_profiles(
        evaluations
    )

    return history, profiles


def test_warning_free_recommendations(
    warning_free_dataset,
):

    history, _ = warning_free_dataset

    recommendations = generate_recommendations(
        history
    )

    assert recommendations.empty

    assert len(recommendations.columns) == 31

    assert "recommendation_id" in recommendations

    assert "priority_score" in recommendations


def test_warning_free_consolidation(
    warning_free_dataset,
):

    history, _ = warning_free_dataset

    recommendations = generate_recommendations(
        history
    )

    actions = consolidate_management_actions(
        recommendations
    )

    assert actions.empty

    assert len(actions.columns) == 23

    assert "action_id" in actions

    assert "related_warning_count" in actions


def test_warning_free_management_summary(
    warning_free_dataset,
):

    history, profiles = warning_free_dataset

    recommendations = generate_recommendations(
        history
    )

    actions = consolidate_management_actions(
        recommendations
    )

    summary = generate_management_summary(
        profiles,
        actions,
    )

    assert len(summary) == 15

    assert summary["management_actions"].eq(0).all()

    assert summary["triggered_warnings"].eq(0).all()

    assert summary["management_review_status"].eq(
        "Routine Monitoring"
    ).all()

    assert summary["highest_action_priority"].isna().all()


def test_warning_free_validation(
    warning_free_dataset,
):

    history, profiles = warning_free_dataset

    recommendations = generate_recommendations(
        history
    )

    actions = consolidate_management_actions(
        recommendations
    )

    summary = generate_management_summary(
        profiles,
        actions,
    )

    validate_recommendations(
        history,
        recommendations,
        actions,
        summary,
    )


def test_incomplete_coverage_requires_data_review():

    evaluations = load_warning_evaluations().copy()

    active = evaluations["evaluation_status"].eq(
        "Triggered"
    )

    evaluations.loc[
        active, "evaluation_status"
    ] = "Normal"

    evaluations.loc[
        active, "risk_severity"
    ] = "Normal"

    evaluations.loc[
        active, "severity_score"
    ] = 0

    evaluations.loc[
        active, "triggered"
    ] = False

    evaluations.loc[
        active, "recommendation"
    ] = ""

    history = generate_warning_history(evaluations)

    profiles = generate_company_risk_profiles(
        evaluations
    )

    recommendations = generate_recommendations(
        history
    )

    actions = consolidate_management_actions(
        recommendations
    )

    summary = generate_management_summary(
        profiles,
        actions,
    )

    incomplete = summary[
        summary["coverage_status"] != "Complete"
    ]

    complete = summary[
        summary["coverage_status"] == "Complete"
    ]

    assert len(incomplete) == 6

    assert len(complete) == 9

    assert incomplete[
        "management_review_status"
    ].eq("Data Review Required").all()

    assert complete[
        "management_review_status"
    ].eq("Routine Monitoring").all()
