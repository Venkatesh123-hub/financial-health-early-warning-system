
"""
Automated Financial Stress Testing.

Tests scenario configuration, financial simulation,
numerical boundaries, generated reports and
independent validation results.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR / "src"))

from stress_config import (
    MODEL_VERSION,
    BASELINE_YEAR,
    COMPANIES,
    STRESS_SCENARIOS,
    EXPECTED_SIMULATION_COUNT,
    FIXED_BALANCE_SHEET_METRICS,
    FIXED_CASH_FLOW_METRICS,
    classify_health_score_impact,
    validate_stress_configuration,
)

from simulate_financial_stress import (
    simulate_financial_scenario,
    calculate_percentage_change,
)

from generate_stress_recommendations import (
    RECOMMENDATION_RULES,
    evaluate_recommendation_rule,
    compare_value,
)

from validate_stress_testing import (
    independent_normalization,
    independent_financial_values,
)

from scoring_config import SCORING_KPIS


OUTPUT_DIR = (
    BASE_DIR / "data" / "stress_testing"
)

FINANCIAL_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "annual_financial_data.csv"
)

SCENARIO_KEYS = [
    (ticker, scenario_id)
    for ticker in COMPANIES
    for scenario_id in STRESS_SCENARIOS
]


# ==================================================
# 2. TEST FIXTURES
# ==================================================

@pytest.fixture(scope="module")
def historical_data():

    data = pd.read_csv(FINANCIAL_FILE)

    return data[
        data["fiscal_year"].eq(BASELINE_YEAR)
    ].set_index("ticker", drop=False)


@pytest.fixture(scope="module")
def financial_data():

    return pd.read_csv(
        OUTPUT_DIR
        / "stressed_financial_statements.csv"
    ).set_index(["ticker", "scenario_id"])


@pytest.fixture(scope="module")
def health_data():

    return pd.read_csv(
        OUTPUT_DIR
        / "stressed_financial_health_scores.csv"
    ).set_index(["ticker", "scenario_id"])


@pytest.fixture(scope="module")
def resilience_data():

    return pd.read_csv(
        OUTPUT_DIR
        / "stress_resilience_peer_rankings.csv"
    ).set_index(["ticker", "scenario_id"])


@pytest.fixture(scope="module")
def warning_data():

    return pd.read_csv(
        OUTPUT_DIR
        / "stress_warning_evaluations.csv"
    )


@pytest.fixture(scope="module")
def break_even_data():

    return pd.read_csv(
        OUTPUT_DIR
        / "stress_break_even_impact.csv"
    ).set_index(["ticker", "scenario_id"])


@pytest.fixture(scope="module")
def management_data():

    return pd.read_csv(
        OUTPUT_DIR
        / "stress_scenario_management_summary.csv"
    ).set_index(["ticker", "scenario_id"])


# ==================================================
# 3. CONFIGURATION TESTS
# ==================================================

def test_stress_configuration():

    validate_stress_configuration()


def test_company_count():

    assert len(COMPANIES) == 3


def test_scenario_count():

    assert len(STRESS_SCENARIOS) == 16


def test_simulation_count():

    assert EXPECTED_SIMULATION_COUNT == 48

    assert len(SCENARIO_KEYS) == 48


@pytest.mark.parametrize(
    "field",
    [
        "revenue_decline_pct",
        "operating_expense_increase_pct",
        "gross_margin_compression_pp",
        "operating_cash_flow_reduction_pct",
    ],
)
def test_baseline_has_no_shocks(field):

    assert STRESS_SCENARIOS["ST000"][field] == 0


@pytest.mark.parametrize(
    "scenario_id",
    list(STRESS_SCENARIOS),
)
def test_scenario_shocks_are_nonnegative(
    scenario_id,
):

    scenario = STRESS_SCENARIOS[scenario_id]

    fields = [
        "revenue_decline_pct",
        "operating_expense_increase_pct",
        "gross_margin_compression_pp",
        "operating_cash_flow_reduction_pct",
    ]

    for field in fields:

        assert scenario[field] >= 0


# ==================================================
# 4. PERCENTAGE CHANGE TESTS
# ==================================================

@pytest.mark.parametrize(
    "baseline,stressed,expected",
    [
        (100, 80, -20),
        (100, 120, 20),
        (100, 100, 0),
        (100, 0, -100),
        (200, 100, -50),
        (100, -20, -120),
        (0, 100, None),
        (-100, -50, None),
    ],
)
def test_percentage_change(
    baseline,
    stressed,
    expected,
):

    actual = calculate_percentage_change(
        baseline,
        stressed,
    )

    if expected is None:

        assert actual is None

    else:

        assert actual == pytest.approx(expected)


# ==================================================
# 5. FINANCIAL SIMULATION TESTS
# ==================================================

@pytest.mark.parametrize(
    "ticker,scenario_id",
    SCENARIO_KEYS,
)
def test_financial_simulation(
    ticker,
    scenario_id,
    historical_data,
    financial_data,
):

    baseline = historical_data.loc[
        ticker
    ].to_dict()

    expected = independent_financial_values(
        baseline,
        scenario_id,
    )

    actual = financial_data.loc[
        (ticker, scenario_id)
    ]

    for metric, value in expected.items():

        assert float(actual[metric]) == (
            pytest.approx(
                float(value),
                abs=0.01,
                rel=0,
            )
        )


@pytest.mark.parametrize(
    "ticker,scenario_id",
    SCENARIO_KEYS,
)
def test_production_simulation(
    ticker,
    scenario_id,
    historical_data,
):

    baseline = historical_data.loc[
        ticker
    ].to_dict()

    baseline.update({
        "financial_data_status": "Test",
        "debt_data_quality_status": "Test",
        "source_warning_count": 0,
    })

    actual = simulate_financial_scenario(
        baseline,
        scenario_id,
        STRESS_SCENARIOS[scenario_id],
    )

    expected = independent_financial_values(
        baseline,
        scenario_id,
    )

    for metric, value in expected.items():

        assert float(actual[metric]) == (
            pytest.approx(
                float(value),
                abs=0.01,
                rel=0,
            )
        )


# ==================================================
# 6. FINANCIAL IDENTITY TESTS
# ==================================================

@pytest.mark.parametrize(
    "ticker,scenario_id",
    SCENARIO_KEYS,
)
def test_financial_identities(
    ticker,
    scenario_id,
    financial_data,
):

    row = financial_data.loc[
        (ticker, scenario_id)
    ]

    assert row["gross_profit"] == pytest.approx(
        row["revenue"] - row["cost_of_revenue"],
        abs=0.01,
        rel=0,
    )

    assert row["operating_income"] == pytest.approx(
        row["gross_profit"] - row["operating_expenses"],
        abs=0.01,
        rel=0,
    )

    assert row["free_cash_flow"] == pytest.approx(
        row["operating_cash_flow"]
        - row["capital_expenditure"],
        abs=0.01,
        rel=0,
    )

    assert row["total_assets"] == pytest.approx(
        row["total_liabilities"]
        + row["shareholders_equity"],
        abs=0.01,
        rel=0,
    )


@pytest.mark.parametrize(
    "ticker,scenario_id",
    SCENARIO_KEYS,
)
def test_fixed_financial_metrics(
    ticker,
    scenario_id,
    financial_data,
):

    baseline = financial_data.loc[
        (ticker, "ST000")
    ]

    stressed = financial_data.loc[
        (ticker, scenario_id)
    ]

    for metric in (
        FIXED_BALANCE_SHEET_METRICS
        + FIXED_CASH_FLOW_METRICS
    ):

        assert stressed[metric] == baseline[metric]


# ==================================================
# 7. SHOCK DIRECTION TESTS
# ==================================================

@pytest.mark.parametrize(
    "ticker",
    list(COMPANIES),
)
@pytest.mark.parametrize(
    "scenario_ids,metric,direction",
    [
        (
            ["ST000", "ST001", "ST002", "ST003"],
            "revenue",
            "decreasing",
        ),
        (
            ["ST000", "ST004", "ST005", "ST006"],
            "operating_expenses",
            "increasing",
        ),
        (
            ["ST000", "ST007", "ST008", "ST009"],
            "gross_profit",
            "decreasing",
        ),
        (
            ["ST000", "ST010", "ST011", "ST012"],
            "operating_cash_flow",
            "decreasing",
        ),
        (
            ["ST000", "ST013", "ST014", "ST015"],
            "operating_income",
            "decreasing",
        ),
    ],
)
def test_shock_severity_direction(
    ticker,
    scenario_ids,
    metric,
    direction,
    financial_data,
):

    values = [
        financial_data.loc[
            (ticker, scenario_id),
            metric,
        ]
        for scenario_id in scenario_ids
    ]

    if direction == "decreasing":

        assert all(
            a > b
            for a, b in zip(values, values[1:])
        )

    else:

        assert all(
            a < b
            for a, b in zip(values, values[1:])
        )


# ==================================================
# 8. HEALTH SCORE IMPACT TESTS
# ==================================================

@pytest.mark.parametrize(
    "baseline,stressed,expected",
    [
        (80, 80, "Stable"),
        (80, 79, "Mild Deterioration"),
        (80, 75, "Moderate Deterioration"),
        (80, 70, "High Deterioration"),
        (80, 60, "Severe Deterioration"),
        (80, 40, "Severe Deterioration"),
        (80, 85, "Improvement"),
        (None, 80, "Insufficient Data"),
        (80, None, "Insufficient Data"),
    ],
)
def test_health_score_impact(
    baseline,
    stressed,
    expected,
):

    assert classify_health_score_impact(
        baseline,
        stressed,
    ) == expected


@pytest.mark.parametrize(
    "baseline,stressed",
    [
        (-1, 50),
        (101, 50),
        (50, -1),
        (50, 101),
    ],
)
def test_invalid_health_scores(
    baseline,
    stressed,
):

    with pytest.raises(ValueError):

        classify_health_score_impact(
            baseline,
            stressed,
        )


@pytest.mark.parametrize(
    "metric",
    list(SCORING_KPIS),
)
@pytest.mark.parametrize(
    "anchor,expected",
    [
        ("score_zero", 0),
        ("score_fifty", 50),
        ("score_hundred", 100),
    ],
)
def test_normalization_anchors(
    metric,
    anchor,
    expected,
):

    config = SCORING_KPIS[metric]

    actual = independent_normalization(
        config[anchor],
        config,
    )

    assert float(actual) == pytest.approx(expected)


@pytest.mark.parametrize(
    "ticker,scenario_id",
    SCENARIO_KEYS,
)
def test_health_score_bounds(
    ticker,
    scenario_id,
    health_data,
):

    row = health_data.loc[
        (ticker, scenario_id)
    ]

    assert 0 <= row["financial_health_score"] <= 100

    assert row["score_status"] == "Complete"

    assert row["available_kpis"] == 12

    assert row["coverage_pct"] == pytest.approx(100)


@pytest.mark.parametrize(
    "ticker",
    list(COMPANIES),
)
def test_severe_health_deterioration(
    ticker,
    health_data,
):

    baseline = health_data.loc[
        (ticker, "ST000"),
        "financial_health_score",
    ]

    severe = health_data.loc[
        (ticker, "ST015"),
        "financial_health_score",
    ]

    assert baseline - severe >= 20


# ==================================================
# 9. EARLY WARNING TESTS
# ==================================================

@pytest.mark.parametrize(
    "ticker,scenario_id",
    SCENARIO_KEYS,
)
def test_warning_coverage(
    ticker,
    scenario_id,
    warning_data,
):

    group = warning_data[
        warning_data["ticker"].eq(ticker)
        & warning_data["scenario_id"].eq(scenario_id)
    ]

    assert len(group) == 17

    assert group["rule_id"].nunique() == 17

    assert not group["risk_severity"].eq(
        "Not Evaluated"
    ).any()


@pytest.mark.parametrize(
    "ticker,expected_count",
    [
        ("AAPL", 13),
        ("GOOGL", 9),
        ("MSFT", 9),
    ],
)
def test_severe_warning_counts(
    ticker,
    expected_count,
    warning_data,
):

    group = warning_data[
        warning_data["ticker"].eq(ticker)
        & warning_data["scenario_id"].eq("ST015")
    ]

    active = group[
        group["risk_severity"].isin([
            "Low",
            "Medium",
            "High",
            "Critical",
        ])
    ]

    assert len(active) == expected_count


# ==================================================
# 10. BREAK-EVEN TESTS
# ==================================================

@pytest.mark.parametrize(
    "ticker,scenario_id",
    SCENARIO_KEYS,
)
def test_break_even_reconciliation(
    ticker,
    scenario_id,
    financial_data,
    break_even_data,
):

    financial = financial_data.loc[
        (ticker, scenario_id)
    ]

    result = break_even_data.loc[
        (ticker, scenario_id)
    ]

    revenue = financial["revenue"]

    break_even = result["break_even_revenue"]

    expected_safety = (
        (revenue - break_even)
        / revenue
        * 100
    )

    assert result["margin_of_safety_pct"] == (
        pytest.approx(
            expected_safety,
            abs=0.0000001,
        )
    )

    assert result["operating_status"] == (
        "Above Break-even"
    )

    assert revenue > break_even


@pytest.mark.parametrize(
    "ticker",
    list(COMPANIES),
)
def test_severe_margin_of_safety_decline(
    ticker,
    break_even_data,
):

    baseline = break_even_data.loc[
        (ticker, "ST000"),
        "margin_of_safety_pct",
    ]

    severe = break_even_data.loc[
        (ticker, "ST015"),
        "margin_of_safety_pct",
    ]

    assert severe < baseline


# ==================================================
# 11. RESILIENCE TESTS
# ==================================================

@pytest.mark.parametrize(
    "ticker,scenario_id",
    SCENARIO_KEYS,
)
def test_resilience_score_bounds(
    ticker,
    scenario_id,
    resilience_data,
):

    row = resilience_data.loc[
        (ticker, scenario_id)
    ]

    dimensions = [
        "financial_strength_score",
        "health_retention_score",
        "risk_resistance_score",
        "operating_resilience_score",
        "cash_flow_resilience_score",
        "financial_resilience_score",
    ]

    for dimension in dimensions:

        assert 0 <= row[dimension] <= 100

    assert row["resilience_score_status"] == (
        "Complete"
    )


@pytest.mark.parametrize(
    "scenario_id",
    list(STRESS_SCENARIOS),
)
def test_resilience_peer_ranking(
    scenario_id,
    resilience_data,
):

    group = resilience_data.xs(
        scenario_id,
        level="scenario_id",
    )

    expected = group[
        "financial_resilience_score"
    ].round(8).rank(
        ascending=False,
        method="min",
    )

    assert (
        group["resilience_peer_rank"]
        == expected
    ).all()


@pytest.mark.parametrize(
    "ticker",
    list(COMPANIES),
)
def test_severe_resilience_decline(
    ticker,
    resilience_data,
):

    baseline = resilience_data.loc[
        (ticker, "ST000"),
        "financial_resilience_score",
    ]

    severe = resilience_data.loc[
        (ticker, "ST015"),
        "financial_resilience_score",
    ]

    assert severe < baseline


# ==================================================
# 12. RECOMMENDATION RULE TESTS
# ==================================================

@pytest.mark.parametrize(
    "value,operator,threshold,expected",
    [
        (10, "lt", 20, True),
        (20, "lt", 20, False),
        (20, "le", 20, True),
        (21, "le", 20, False),
        (20, "ge", 20, True),
        (19, "ge", 20, False),
    ],
)
def test_recommendation_operators(
    value,
    operator,
    threshold,
    expected,
):

    assert compare_value(
        value,
        operator,
        threshold,
    ) == expected


@pytest.mark.parametrize(
    "rule_id",
    list(RECOMMENDATION_RULES),
)
def test_missing_recommendation_metric(
    rule_id,
):

    rule = RECOMMENDATION_RULES[rule_id]

    result = evaluate_recommendation_rule(
        rule_id,
        rule,
        {rule["metric"]: None},
    )

    assert result["evaluation_status"] == (
        "Not Evaluated"
    )

    assert result["priority_score"] is None


@pytest.mark.parametrize(
    "rule_id",
    list(RECOMMENDATION_RULES),
)
@pytest.mark.parametrize(
    "priority_index",
    [0, 1, 2],
)
def test_recommendation_priority(
    rule_id,
    priority_index,
):

    rule = RECOMMENDATION_RULES[rule_id]

    priority, threshold = rule[
        "thresholds"
    ][priority_index]

    value = (
        threshold - 0.000001
        if rule["operator"] == "lt"
        else threshold
    )

    result = evaluate_recommendation_rule(
        rule_id,
        rule,
        {rule["metric"]: value},
    )

    assert result["evaluation_status"] == (
        "Triggered"
    )

    assert result["priority_score"] == priority


@pytest.mark.parametrize(
    "ticker,scenario_id",
    SCENARIO_KEYS,
)
def test_management_action_counts(
    ticker,
    scenario_id,
    management_data,
):

    row = management_data.loc[
        (ticker, scenario_id)
    ]

    total = (
        row["immediate_review_actions"]
        + row["priority_review_actions"]
        + row["monitoring_actions"]
    )

    assert row["management_action_count"] == total

    assert row["unavailable_rule_evaluations"] == 0


@pytest.mark.parametrize(
    "ticker,actions,immediate",
    [
        ("AAPL", 7, 3),
        ("GOOGL", 5, 5),
        ("MSFT", 5, 3),
    ],
)
def test_severe_management_actions(
    ticker,
    actions,
    immediate,
    management_data,
):

    row = management_data.loc[
        (ticker, "ST015")
    ]

    assert row["management_action_count"] == actions

    assert row["immediate_review_actions"] == immediate

    assert row["management_review_status"] == (
        "P1 - Immediate Review"
    )


# ==================================================
# 13. GENERATED REPORT TESTS
# ==================================================

EXPECTED_REPORTS = {
    "stressed_financial_statements.csv": 48,
    "financial_stress_impact.csv": 960,
    "stressed_financial_kpis.csv": 48,
    "stress_kpi_impact.csv": 960,
    "stress_normalized_kpi_scores.csv": 576,
    "stress_category_health_scores.csv": 288,
    "stressed_financial_health_scores.csv": 48,
    "stress_warning_evaluations.csv": 816,
    "stress_triggered_warnings.csv": 195,
    "stress_newly_triggered_warnings.csv": 147,
    "stress_break_even_results.csv": 48,
    "stress_cost_structure_sensitivity.csv": 144,
    "stress_financial_resilience_scores.csv": 48,
    "stress_resilience_peer_rankings.csv": 48,
    "stress_resilience_dimension_contributions.csv": 240,
    "stress_recommendation_rule_evaluations.csv": 384,
    "stress_management_recommendations.csv": 165,
    "stress_consolidated_management_actions.csv": 146,
    "stress_severe_management_action_plan.csv": 17,
    "stress_scenario_management_summary.csv": 48,
}


@pytest.mark.parametrize(
    "filename,expected_count",
    list(EXPECTED_REPORTS.items()),
)
def test_generated_report_counts(
    filename,
    expected_count,
):

    path = OUTPUT_DIR / filename

    assert path.exists()

    data = pd.read_csv(path)

    assert len(data) == expected_count


@pytest.mark.parametrize(
    "filename",
    [
        "stressed_financial_statements.csv",
        "stressed_financial_kpis.csv",
        "stressed_financial_health_scores.csv",
        "stress_break_even_results.csv",
        "stress_resilience_peer_rankings.csv",
        "stress_scenario_management_summary.csv",
    ],
)
def test_unique_scenario_keys(filename):

    data = pd.read_csv(
        OUTPUT_DIR / filename
    )

    assert not data.duplicated([
        "ticker",
        "scenario_id",
    ]).any()

    actual = set(
        data[
            ["ticker", "scenario_id"]
        ].itertuples(index=False, name=None)
    )

    assert actual == set(SCENARIO_KEYS)


# ==================================================
# 14. DATA QUALITY AND VALIDATION TESTS
# ==================================================

def test_independent_validation_report():

    report = pd.read_csv(
        OUTPUT_DIR
        / "stress_testing_validation_report.csv"
    )

    assert len(report) == 8619

    assert report["status"].eq("PASS").sum() == 8614

    assert report["status"].eq("FAIL").sum() == 0

    assert report["status"].eq("WARNING").sum() == 5


def test_validation_failures_report():

    report = pd.read_csv(
        OUTPUT_DIR
        / "stress_testing_validation_failures.csv"
    )

    assert report.empty


def test_source_warnings_preserved():

    report = pd.read_csv(
        OUTPUT_DIR
        / "stress_testing_validation_report.csv"
    )

    warnings = report[
        report["status"].eq("WARNING")
    ]

    assert len(warnings) == 5

    assert warnings[
        "validation_category"
    ].eq("Source Data Quality").all()


@pytest.mark.parametrize(
    "filename",
    [
        "stress_baseline_kpi_reconciliation.csv",
        "stress_baseline_score_reconciliation.csv",
        "stress_baseline_warning_reconciliation.csv",
        "stress_baseline_risk_reconciliation.csv",
        "stress_break_even_internal_validation.csv",
        "stress_resilience_internal_validation.csv",
        "stress_recommendation_internal_validation.csv",
    ],
)
def test_upstream_validation_reports(filename):

    report = pd.read_csv(
        OUTPUT_DIR / filename
    )

    assert not report.empty

    assert report["status"].eq("PASS").all()
