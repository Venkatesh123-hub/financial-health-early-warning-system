
"""
Independent Financial Stress Testing Validation.

Recalculates financial formulas using Decimal
without calling the production calculation engines.

Configuration assumptions are shared intentionally.
This validates implementation consistency, not
predictive accuracy or external source accuracy.
"""

from pathlib import Path
from decimal import Decimal
from collections import Counter

import pandas as pd

from stress_config import (
    MODEL_VERSION,
    BASELINE_YEAR,
    COMPANIES,
    STRESS_SCENARIOS,
    STRESSED_FINANCIAL_METRICS,
    FIXED_BALANCE_SHEET_METRICS,
    FIXED_CASH_FLOW_METRICS,
)

from scoring_config import (
    SCORING_KPIS,
    CATEGORY_WEIGHTS,
    HEALTH_CLASSIFICATIONS,
)

from warning_config import WARNING_RULES

from analyze_financial_resilience import (
    RESILIENCE_WEIGHTS,
    SEVERITY_WEIGHTS,
)

from generate_stress_recommendations import (
    RECOMMENDATION_RULES,
)


# ==================================================
# 1. CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_DIR = BASE_DIR / "data" / "stress_testing"

FINANCIAL_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "annual_financial_data.csv"
)

HISTORICAL_KPI_FILE = (
    BASE_DIR
    / "data"
    / "kpi"
    / "financial_kpis.csv"
)

HISTORICAL_SCORE_FILE = (
    BASE_DIR
    / "data"
    / "scoring"
    / "financial_health_scores.csv"
)

DOLLAR_TOLERANCE = Decimal("0.01")

RATIO_TOLERANCE = Decimal("0.0000001")

HUNDRED = Decimal("100")

ZERO = Decimal("0")

KEYS = ["ticker", "scenario_id"]

CHECKS = []

EXPECTED_KEYS = {
    (ticker, scenario_id)
    for ticker in COMPANIES
    for scenario_id in STRESS_SCENARIOS
}

REPORT_COUNTS = {
    "stress_scenario_dictionary.csv": 16,
    "stress_simulation_policies.csv": 24,
    "stress_baseline_financial_data.csv": 3,
    "stressed_financial_statements.csv": 48,
    "financial_stress_impact.csv": 960,
    "stress_scenario_summary.csv": 48,
    "stressed_financial_kpis.csv": 48,
    "stress_kpi_impact.csv": 960,
    "stress_normalized_kpi_scores.csv": 576,
    "stress_category_health_scores.csv": 288,
    "stressed_financial_health_scores.csv": 48,
    "stress_kpi_score_contributions.csv": 576,
    "stress_health_score_impact.csv": 48,
    "stress_warning_evaluations.csv": 816,
    "stress_triggered_warnings.csv": 195,
    "stress_newly_triggered_warnings.csv": 147,
    "stress_scenario_risk_profiles.csv": 48,
    "stress_risk_impact.csv": 48,
    "stress_break_even_results.csv": 48,
    "stress_cost_structure_sensitivity.csv": 144,
    "stress_financial_resilience_scores.csv": 48,
    "stress_resilience_peer_rankings.csv": 48,
    "stress_resilience_dimension_contributions.csv": 240,
    "stress_recommendation_rule_evaluations.csv": 384,
    "stress_management_recommendations.csv": 165,
    "stress_consolidated_management_actions.csv": 146,
    "stress_scenario_management_summary.csv": 48,
    "stress_severe_management_action_plan.csv": 17,
}

UPSTREAM_VALIDATION_REPORTS = {
    "stress_baseline_kpi_reconciliation.csv": 90,
    "stress_baseline_score_reconciliation.csv": 72,
    "stress_baseline_warning_reconciliation.csv": 357,
    "stress_baseline_risk_reconciliation.csv": 42,
    "stress_break_even_internal_validation.csv": 336,
    "stress_resilience_internal_validation.csv": 441,
    "stress_recommendation_internal_validation.csv": 628,
}


# ==================================================
# 2. VALIDATION UTILITIES
# ==================================================

def dec(value):

    if value is None or pd.isna(value):
        return None

    result = Decimal(str(value))

    if not result.is_finite():
        raise ValueError("Nonfinite numeric value.")

    return result


def add_check(
    category,
    ticker,
    scenario_id,
    check_name,
    passed,
    details="",
):

    CHECKS.append({
        "validation_category": category,
        "ticker": ticker,
        "scenario_id": scenario_id,
        "check_name": check_name,
        "status": "PASS" if passed else "FAIL",
        "details": str(details),
        "stress_model_version": MODEL_VERSION,
    })


def check_number(
    category,
    ticker,
    scenario_id,
    name,
    actual,
    expected,
    tolerance=RATIO_TOLERANCE,
):

    actual = dec(actual)

    expected = dec(expected)

    if actual is None or expected is None:

        passed = (
            actual is None and expected is None
        )

    else:

        passed = (
            abs(actual - expected) <= tolerance
        )

    add_check(
        category,
        ticker,
        scenario_id,
        name,
        passed,
        f"Actual={actual}; Expected={expected}",
    )


def ratio(numerator, denominator):

    numerator = dec(numerator)

    denominator = dec(denominator)

    if (
        numerator is None
        or denominator is None
        or denominator <= ZERO
    ):
        return None

    return numerator / denominator


def percent(numerator, denominator):

    value = ratio(numerator, denominator)

    return (
        value * HUNDRED
        if value is not None
        else None
    )


def growth(current, previous):

    current = dec(current)

    previous = dec(previous)

    if (
        current is None
        or previous is None
        or previous <= ZERO
    ):
        return None

    return (
        (current - previous)
        / previous
        * HUNDRED
    )


def clip(value):

    return min(HUNDRED, max(ZERO, value))


def read_report(filename):

    path = OUTPUT_DIR / filename

    if not path.exists():
        raise FileNotFoundError(filename)

    return pd.read_csv(path)


def scenario_lookup(filename):

    data = read_report(filename)

    actual_keys = set(
        data[KEYS].itertuples(
            index=False,
            name=None,
        )
    )

    if (
        data.duplicated(KEYS).any()
        or actual_keys != EXPECTED_KEYS
    ):
        raise ValueError(
            f"{filename}: invalid scenario coverage."
        )

    return {
        (row["ticker"], row["scenario_id"]): row
        for row in data.to_dict("records")
    }


def compare(value, operator, threshold):

    if operator == "lt":
        return value < threshold

    if operator == "le":
        return value <= threshold

    if operator == "gt":
        return value > threshold

    if operator == "ge":
        return value >= threshold

    raise ValueError(
        f"Unsupported operator: {operator}"
    )


# ==================================================
# 3. REPORT STRUCTURE VALIDATION
# ==================================================

def validate_report_structure():

    for filename, expected_count in (
        REPORT_COUNTS.items()
    ):

        report = read_report(filename)

        add_check(
            "Report Structure",
            "ALL",
            "ALL",
            filename + ": record count",
            len(report) == expected_count,
            f"Actual={len(report)}; "
            f"Expected={expected_count}",
        )

        if "stress_model_version" in report:

            add_check(
                "Report Structure",
                "ALL",
                "ALL",
                filename + ": model version",
                report["stress_model_version"]
                .eq(MODEL_VERSION).all(),
            )

    for filename, expected_count in (
        UPSTREAM_VALIDATION_REPORTS.items()
    ):

        report = read_report(filename)

        add_check(
            "Upstream Validation",
            "ALL",
            "ALL",
            filename + ": record count",
            len(report) == expected_count,
        )

        add_check(
            "Upstream Validation",
            "ALL",
            "ALL",
            filename + ": all checks passed",
            report["status"].eq("PASS").all(),
        )


# ==================================================
# 4. HISTORICAL DATA
# ==================================================

def load_historical_data():

    data = pd.read_csv(FINANCIAL_FILE)

    if data.duplicated([
        "ticker", "fiscal_year"
    ]).any():

        raise ValueError(
            "Duplicate historical financial records."
        )

    return {
        (row["ticker"], int(row["fiscal_year"])): row
        for row in data.to_dict("records")
    }


# ==================================================
# 5. INDEPENDENT FINANCIAL SIMULATION
# ==================================================

def independent_financial_values(
    baseline,
    scenario_id,
):

    scenario = STRESS_SCENARIOS[scenario_id]

    original = {
        metric: dec(baseline[metric])
        for metric in (
            STRESSED_FINANCIAL_METRICS
            + FIXED_BALANCE_SHEET_METRICS
            + FIXED_CASH_FLOW_METRICS
        )
    }

    if scenario_id == "ST000":
        return original

    revenue_shock = (
        dec(scenario["revenue_decline_pct"])
        / HUNDRED
    )

    expense_shock = (
        dec(scenario["operating_expense_increase_pct"])
        / HUNDRED
    )

    margin_shock = (
        dec(scenario["gross_margin_compression_pp"])
        / HUNDRED
    )

    cash_shock = (
        dec(scenario["operating_cash_flow_reduction_pct"])
        / HUNDRED
    )

    revenue = (
        original["revenue"]
        * (Decimal("1") - revenue_shock)
    )

    margin = (
        original["gross_profit"]
        / original["revenue"]
        - margin_shock
    )

    gross_profit = revenue * margin

    expenses = (
        original["operating_expenses"]
        * (Decimal("1") + expense_shock)
    )

    operating_income = gross_profit - expenses

    residual = (
        original["net_income"]
        - original["operating_income"]
    )

    operating_cash_flow = (
        original["operating_cash_flow"]
        * (Decimal("1") - cash_shock)
    )

    return {
        **original,
        "revenue": revenue,
        "gross_profit": gross_profit,
        "cost_of_revenue": revenue - gross_profit,
        "operating_expenses": expenses,
        "operating_income": operating_income,
        "net_income": operating_income + residual,
        "operating_cash_flow": operating_cash_flow,
        "free_cash_flow": (
            operating_cash_flow
            - original["capital_expenditure"]
        ),
    }


def validate_financial_statements(
    financial,
    historical,
):

    expected_values = {}

    for (ticker, scenario_id), row in financial.items():

        baseline = historical[
            (ticker, BASELINE_YEAR)
        ]

        expected = independent_financial_values(
            baseline,
            scenario_id,
        )

        expected_values[
            (ticker, scenario_id)
        ] = expected

        for metric, value in expected.items():

            check_number(
                "Financial Simulation",
                ticker,
                scenario_id,
                metric,
                row[metric],
                value,
                DOLLAR_TOLERANCE,
            )

        identities = {
            "Gross profit identity": (
                dec(row["gross_profit"]),
                dec(row["revenue"])
                - dec(row["cost_of_revenue"]),
            ),
            "Operating income identity": (
                dec(row["operating_income"]),
                dec(row["gross_profit"])
                - dec(row["operating_expenses"]),
            ),
            "Free cash flow identity": (
                dec(row["free_cash_flow"]),
                dec(row["operating_cash_flow"])
                - dec(row["capital_expenditure"]),
            ),
            "Balance sheet identity": (
                dec(row["total_assets"]),
                dec(row["total_liabilities"])
                + dec(row["shareholders_equity"]),
            ),
        }

        for name, (actual, value) in identities.items():

            check_number(
                "Financial Identities",
                ticker,
                scenario_id,
                name,
                actual,
                value,
                DOLLAR_TOLERANCE,
            )

        for metric in (
            FIXED_BALANCE_SHEET_METRICS
            + FIXED_CASH_FLOW_METRICS
        ):

            check_number(
                "Fixed Financial Metrics",
                ticker,
                scenario_id,
                metric,
                row[metric],
                baseline[metric],
                ZERO,
            )

    return expected_values


# ==================================================
# 6. INDEPENDENT KPI CALCULATIONS
# ==================================================

def independent_kpis(current, previous, beginning):

    c = current

    p = {
        key: dec(value)
        for key, value in previous.items()
        if key in current
    }

    average_assets = (
        c["total_assets"] + p["total_assets"]
    ) / Decimal("2")

    average_equity = (
        c["shareholders_equity"]
        + p["shareholders_equity"]
    ) / Decimal("2")

    working_capital = (
        c["current_assets"]
        - c["current_liabilities"]
    )

    total_debt = (
        c["short_term_debt"]
        + c["long_term_debt"]
    )

    beginning_revenue = dec(
        beginning["revenue"]
    )

    revenue_cagr = (
        (
            c["revenue"]
            / beginning_revenue
        ) ** Decimal("0.25")
        - Decimal("1")
    ) * HUNDRED

    return {
        "revenue_growth_yoy":
            growth(c["revenue"], p["revenue"]),

        "net_income_growth_yoy":
            growth(c["net_income"], p["net_income"]),

        "operating_income_growth_yoy":
            growth(
                c["operating_income"],
                p["operating_income"],
            ),

        "revenue_cagr": revenue_cagr,

        "total_assets_growth_yoy":
            growth(
                c["total_assets"],
                p["total_assets"],
            ),

        "gross_profit_margin":
            percent(c["gross_profit"], c["revenue"]),

        "operating_profit_margin":
            percent(
                c["operating_income"],
                c["revenue"],
            ),

        "net_profit_margin":
            percent(c["net_income"], c["revenue"]),

        "return_on_assets":
            percent(c["net_income"], average_assets),

        "return_on_equity":
            percent(c["net_income"], average_equity),

        "current_ratio":
            ratio(
                c["current_assets"],
                c["current_liabilities"],
            ),

        "cash_ratio":
            ratio(
                c["cash_and_equivalents"],
                c["current_liabilities"],
            ),

        "working_capital": working_capital,

        "working_capital_to_revenue":
            percent(working_capital, c["revenue"]),

        "operating_cash_flow_ratio":
            ratio(
                c["operating_cash_flow"],
                c["current_liabilities"],
            ),

        "total_debt": total_debt,

        "debt_to_equity_ratio":
            ratio(total_debt, c["shareholders_equity"]),

        "debt_to_assets_ratio":
            percent(total_debt, c["total_assets"]),

        "liabilities_to_assets_ratio":
            percent(
                c["total_liabilities"],
                c["total_assets"],
            ),

        "equity_to_assets_ratio":
            percent(
                c["shareholders_equity"],
                c["total_assets"],
            ),

        "asset_turnover_ratio":
            ratio(c["revenue"], average_assets),

        "equity_multiplier":
            ratio(average_assets, average_equity),

        "operating_expense_ratio":
            percent(
                c["operating_expenses"],
                c["revenue"],
            ),

        "cost_of_revenue_ratio":
            percent(
                c["cost_of_revenue"],
                c["revenue"],
            ),

        "free_cash_flow": c["free_cash_flow"],

        "free_cash_flow_margin":
            percent(c["free_cash_flow"], c["revenue"]),

        "operating_cash_flow_margin":
            percent(
                c["operating_cash_flow"],
                c["revenue"],
            ),

        "free_cash_flow_growth":
            growth(
                c["free_cash_flow"],
                p["free_cash_flow"],
            ),

        "capital_expenditure_to_revenue":
            percent(
                c["capital_expenditure"],
                c["revenue"],
            ),

        "cash_conversion_ratio":
            ratio(
                c["operating_cash_flow"],
                c["net_income"],
            ),
    }


def validate_kpis(
    kpis,
    expected_financial,
    historical,
):

    expected_kpis = {}

    for (ticker, scenario_id), row in kpis.items():

        expected = independent_kpis(
            expected_financial[(ticker, scenario_id)],
            historical[(ticker, BASELINE_YEAR - 1)],
            historical[(ticker, 2021)],
        )

        expected_kpis[
            (ticker, scenario_id)
        ] = expected

        for metric, value in expected.items():

            tolerance = (
                DOLLAR_TOLERANCE
                if metric in (
                    "working_capital",
                    "total_debt",
                    "free_cash_flow",
                )
                else RATIO_TOLERANCE
            )

            check_number(
                "Financial KPIs",
                ticker,
                scenario_id,
                metric,
                row[metric],
                value,
                tolerance,
            )

    return expected_kpis


# ==================================================
# 7. INDEPENDENT HEALTH SCORING
# ==================================================

def independent_normalization(value, config):

    value = dec(value)

    if value is None:
        return None

    low = dec(config["score_zero"])

    middle = dec(config["score_fifty"])

    high = dec(config["score_hundred"])

    if config["direction"] == "lower":

        value = -value
        low = -low
        middle = -middle
        high = -high

    if value <= low:
        return ZERO

    if value >= high:
        return HUNDRED

    if value <= middle:

        return (
            Decimal("50")
            * (value - low)
            / (middle - low)
        )

    return (
        Decimal("50")
        + Decimal("50")
        * (value - middle)
        / (high - middle)
    )


def health_classification(score):

    for threshold, label in HEALTH_CLASSIFICATIONS:

        if score >= dec(threshold):
            return label

    raise ValueError("Invalid health score.")


def validate_health_scores(
    health,
    expected_kpis,
):

    normalized = read_report(
        "stress_normalized_kpi_scores.csv"
    )

    categories = read_report(
        "stress_category_health_scores.csv"
    )

    if normalized.duplicated(
        KEYS + ["kpi_key"]
    ).any():

        raise ValueError(
            "Duplicate normalized KPI records."
        )

    if categories.duplicated(
        KEYS + ["category"]
    ).any():

        raise ValueError(
            "Duplicate category score records."
        )

    normalized_lookup = {
        (
            row["ticker"],
            row["scenario_id"],
            row["kpi_key"],
        ): row
        for row in normalized.to_dict("records")
    }

    category_lookup = {
        (
            row["ticker"],
            row["scenario_id"],
            row["category"],
        ): row
        for row in categories.to_dict("records")
    }

    expected_scores = {}

    for (ticker, scenario_id), row in health.items():

        weighted_total = ZERO

        category_points = {
            category: ZERO
            for category in CATEGORY_WEIGHTS
        }

        for metric, config in SCORING_KPIS.items():

            value = expected_kpis[
                (ticker, scenario_id)
            ][metric]

            score = independent_normalization(
                value,
                config,
            )

            if score is None:

                raise ValueError(
                    "Unexpected unavailable scoring KPI."
                )

            weight = dec(config["weight"])

            points = score * weight / HUNDRED

            weighted_total += points

            category_points[
                config["category"]
            ] += points

            actual = normalized_lookup[
                (ticker, scenario_id, metric)
            ]

            check_number(
                "Health Normalization",
                ticker,
                scenario_id,
                metric,
                actual["normalized_score"],
                score,
            )

        for category, points in (
            category_points.items()
        ):

            expected = (
                points
                / dec(CATEGORY_WEIGHTS[category])
                * HUNDRED
            )

            actual = category_lookup[
                (ticker, scenario_id, category)
            ]

            check_number(
                "Health Category Scores",
                ticker,
                scenario_id,
                category,
                actual["category_score"],
                expected,
            )

        check_number(
            "Financial Health Scores",
            ticker,
            scenario_id,
            "Overall health score",
            row["financial_health_score"],
            weighted_total,
        )

        add_check(
            "Financial Health Scores",
            ticker,
            scenario_id,
            "Health classification",
            row["health_classification"]
            == health_classification(weighted_total),
        )

        expected_scores[
            (ticker, scenario_id)
        ] = weighted_total

    return expected_scores


# ==================================================
# 8. INDEPENDENT WARNING VALIDATION
# ==================================================

def validate_warning_rules(
    expected_kpis,
    expected_scores,
):

    evaluations = read_report(
        "stress_warning_evaluations.csv"
    )

    historical_kpis = pd.read_csv(
        HISTORICAL_KPI_FILE
    )

    historical_scores = pd.read_csv(
        HISTORICAL_SCORE_FILE
    )

    prior_kpis = {
        row["ticker"]: row
        for row in historical_kpis[
            historical_kpis["fiscal_year"]
            .eq(BASELINE_YEAR - 1)
        ].to_dict("records")
    }

    prior_scores = {
        row["ticker"]: row["financial_health_score"]
        for row in historical_scores[
            historical_scores["fiscal_year"]
            .eq(BASELINE_YEAR - 1)
        ].to_dict("records")
    }

    if evaluations.duplicated(
        KEYS + ["rule_id"]
    ).any():

        raise ValueError(
            "Duplicate warning evaluations."
        )

    severity_counts = {
        key: Counter()
        for key in EXPECTED_KEYS
    }

    for row in evaluations.to_dict("records"):

        ticker = row["ticker"]

        scenario_id = row["scenario_id"]

        rule = WARNING_RULES[row["rule_id"]]

        metric = rule["metric"]

        key = (ticker, scenario_id)

        if metric == "financial_health_score":

            current = expected_scores[key]

            previous = dec(prior_scores[ticker])

        else:

            current = expected_kpis[key][metric]

            previous = dec(
                prior_kpis[ticker][metric]
            )

        comparison = rule["comparison"]

        if comparison == "current":

            evaluated = current

        elif comparison == "absolute_change":

            evaluated = current - previous

        elif comparison == "relative_change_pct":

            evaluated = growth(current, previous)

        else:

            raise ValueError(
                "Unknown warning comparison."
            )

        if evaluated is None:

            expected_severity = "Not Evaluated"

        else:

            triggered = compare(
                evaluated,
                rule["operator"],
                dec(rule["threshold"]),
            )

            expected_severity = (
                rule["severity"]
                if triggered
                else "Normal"
            )

            if triggered:

                severity_counts[key][
                    expected_severity
                ] += 1

        check_number(
            "Early Warning Rules",
            ticker,
            scenario_id,
            row["rule_id"] + ": evaluated value",
            row["evaluated_value"],
            evaluated,
            (
                DOLLAR_TOLERANCE
                if rule["unit"] == "USD"
                else RATIO_TOLERANCE
            ),
        )

        add_check(
            "Early Warning Rules",
            ticker,
            scenario_id,
            row["rule_id"] + ": severity",
            row["risk_severity"] == expected_severity,
            f"Expected={expected_severity}",
        )

    return severity_counts


# ==================================================
# 9. RISK PROFILE VALIDATION
# ==================================================

def validate_risk_profiles(
    risk,
    severity_counts,
):

    for (ticker, scenario_id), row in risk.items():

        counts = severity_counts[
            (ticker, scenario_id)
        ]

        expected_level = "Normal"

        for severity in (
            "Critical", "High", "Medium", "Low"
        ):

            if counts[severity] > 0:

                expected_level = severity
                break

        for severity in (
            "Critical", "High", "Medium", "Low"
        ):

            check_number(
                "Risk Profiles",
                ticker,
                scenario_id,
                severity + " warning count",
                row[f"{severity.lower()}_warnings"],
                counts[severity],
                ZERO,
            )

        check_number(
            "Risk Profiles",
            ticker,
            scenario_id,
            "Total warning count",
            row["stressed_warning_count"],
            sum(counts.values()),
            ZERO,
        )

        add_check(
            "Risk Profiles",
            ticker,
            scenario_id,
            "Risk level",
            row["stressed_risk_level"]
            == expected_level,
        )


# ==================================================
# 10. BREAK-EVEN VALIDATION
# ==================================================

def validate_break_even(
    break_even,
    expected_financial,
):

    for (ticker, scenario_id), row in break_even.items():

        financial = expected_financial[
            (ticker, scenario_id)
        ]

        revenue = financial["revenue"]

        operating_income = financial[
            "operating_income"
        ]

        break_even_revenue = dec(
            row["break_even_revenue"]
        )

        expected_safety = (
            revenue - break_even_revenue
        )

        expected_safety_pct = (
            expected_safety / revenue * HUNDRED
        )

        check_number(
            "Break-even Analysis",
            ticker,
            scenario_id,
            "Margin of safety amount",
            row["margin_of_safety"],
            expected_safety,
            DOLLAR_TOLERANCE,
        )

        check_number(
            "Break-even Analysis",
            ticker,
            scenario_id,
            "Margin of safety percentage",
            row["margin_of_safety_pct"],
            expected_safety_pct,
        )

        expected_leverage = (
            revenue / expected_safety
            if expected_safety > ZERO
            and operating_income > ZERO
            else None
        )

        check_number(
            "Break-even Analysis",
            ticker,
            scenario_id,
            "Operating leverage reconciliation",
            row["degree_of_operating_leverage"],
            expected_leverage,
        )

        add_check(
            "Break-even Analysis",
            ticker,
            scenario_id,
            "Operating break-even status",
            (
                row["operating_status"]
                == "Above Break-even"
            ) == (operating_income > ZERO),
        )

        # Validate the fixed-cost formula when the
        # required source columns are available.

        if (
            "fixed_costs" in row
            and "contribution_margin_ratio" in row
        ):

            contribution_ratio = dec(
                row["contribution_margin_ratio"]
            )

            fixed_costs = dec(row["fixed_costs"])

            if contribution_ratio > ZERO:

                check_number(
                    "Break-even Analysis",
                    ticker,
                    scenario_id,
                    "Fixed cost break-even formula",
                    break_even_revenue,
                    fixed_costs / contribution_ratio,
                    DOLLAR_TOLERANCE,
                )


# ==================================================
# 11. INDEPENDENT RESILIENCE VALIDATION
# ==================================================

def validate_resilience(
    resilience,
    expected_scores,
    expected_financial,
    severity_counts,
    break_even,
):

    maximum_burden = sum(
        SEVERITY_WEIGHTS[rule["severity"]]
        for rule in WARNING_RULES.values()
    )

    expected_composites = {}

    for (ticker, scenario_id), row in resilience.items():

        key = (ticker, scenario_id)

        baseline_key = (ticker, "ST000")

        score = expected_scores[key]

        baseline_score = expected_scores[
            baseline_key
        ]

        counts = severity_counts[key]

        burden = sum(
            counts[severity] * weight
            for severity, weight
            in SEVERITY_WEIGHTS.items()
        )

        dimensions = {
            "financial_strength_score": score,

            "health_retention_score": clip(
                score / baseline_score * HUNDRED
            ),

            "risk_resistance_score": clip(
                HUNDRED * (
                    Decimal("1")
                    - dec(burden)
                    / dec(maximum_burden)
                )
            ),

            "operating_resilience_score": clip(
                dec(
                    break_even[key][
                        "margin_of_safety_pct"
                    ]
                )
            ),

            "cash_flow_resilience_score": clip(
                expected_financial[key][
                    "free_cash_flow"
                ]
                / expected_financial[baseline_key][
                    "free_cash_flow"
                ]
                * HUNDRED
            ),
        }

        composite = ZERO

        for dimension, expected in dimensions.items():

            check_number(
                "Resilience Dimensions",
                ticker,
                scenario_id,
                dimension,
                row[dimension],
                expected,
            )

            composite += (
                expected
                * dec(RESILIENCE_WEIGHTS[dimension])
                / HUNDRED
            )

        check_number(
            "Financial Resilience",
            ticker,
            scenario_id,
            "Composite resilience score",
            row["financial_resilience_score"],
            composite,
        )

        expected_composites[key] = composite

        if composite >= Decimal("85"):
            classification = "Very High"

        elif composite >= Decimal("70"):
            classification = "High"

        elif composite >= Decimal("55"):
            classification = "Moderate"

        elif composite >= Decimal("40"):
            classification = "Low"

        else:
            classification = "Very Low"

        add_check(
            "Financial Resilience",
            ticker,
            scenario_id,
            "Resilience classification",
            row["resilience_classification"]
            == classification,
        )

    for (ticker, scenario_id), row in resilience.items():

        score = round(
            expected_composites[(ticker, scenario_id)],
            8,
        )

        expected_rank = 1 + sum(
            round(
                expected_composites[
                    (peer, scenario_id)
                ],
                8,
            ) > score
            for peer in COMPANIES
        )

        check_number(
            "Peer Rankings",
            ticker,
            scenario_id,
            "Resilience peer rank",
            row["resilience_peer_rank"],
            expected_rank,
            ZERO,
        )

    return expected_composites


# ==================================================
# 12. RECOMMENDATION VALIDATION
# ==================================================

def validate_recommendations(
    expected_financial,
    expected_scores,
    expected_composites,
    break_even,
):

    evaluations = read_report(
        "stress_recommendation_rule_evaluations.csv"
    )

    recommendations = read_report(
        "stress_management_recommendations.csv"
    )

    actions = read_report(
        "stress_consolidated_management_actions.csv"
    )

    summary = scenario_lookup(
        "stress_scenario_management_summary.csv"
    )

    expected_actions = {}

    expected_recommendations = set()

    for row in evaluations.to_dict("records"):

        ticker = row["ticker"]

        scenario_id = row["scenario_id"]

        key = (ticker, scenario_id)

        baseline_key = (ticker, "ST000")

        current = expected_financial[key]

        baseline = expected_financial[baseline_key]

        metrics = {
            "revenue_change_pct":
                growth(
                    current["revenue"],
                    baseline["revenue"],
                ),

            "operating_margin_decline_pp": (
                percent(
                    baseline["operating_income"],
                    baseline["revenue"],
                )
                - percent(
                    current["operating_income"],
                    current["revenue"],
                )
            ),

            "current_ratio":
                ratio(
                    current["current_assets"],
                    current["current_liabilities"],
                ),

            "liabilities_to_assets_pct":
                percent(
                    current["total_liabilities"],
                    current["total_assets"],
                ),

            "free_cash_flow_retention_pct":
                percent(
                    current["free_cash_flow"],
                    baseline["free_cash_flow"],
                ),

            "margin_of_safety_pct":
                dec(
                    break_even[key][
                        "margin_of_safety_pct"
                    ]
                ),

            "financial_resilience_score":
                expected_composites[key],

            "score_deterioration_points": (
                expected_scores[baseline_key]
                - expected_scores[key]
            ),
        }

        rule_id = row["recommendation_rule_id"]

        rule = RECOMMENDATION_RULES[rule_id]

        value = metrics[rule["metric"]]

        check_number(
            "Management Recommendations",
            ticker,
            scenario_id,
            rule_id + ": metric value",
            row["metric_value"],
            value,
        )

        matched = [
            priority
            for priority, threshold
            in rule["thresholds"]
            if compare(
                value,
                rule["operator"],
                dec(threshold),
            )
        ]

        expected_priority = (
            min(matched) if matched else None
        )

        check_number(
            "Management Recommendations",
            ticker,
            scenario_id,
            rule_id + ": action priority",
            row["priority_score"],
            expected_priority,
            ZERO,
        )

        expected_status = (
            "Triggered"
            if matched
            else "Not Triggered"
        )

        add_check(
            "Management Recommendations",
            ticker,
            scenario_id,
            rule_id + ": evaluation status",
            row["evaluation_status"]
            == expected_status,
        )

        if matched:

            expected_recommendations.add(
                (ticker, scenario_id, rule_id)
            )

            action_key = (
                ticker,
                scenario_id,
                rule["management_area"],
            )

            expected_actions[action_key] = min(
                expected_actions.get(action_key, 4),
                expected_priority,
            )

    actual_recommendations = set(
        recommendations[[
            "ticker",
            "scenario_id",
            "recommendation_rule_id",
        ]].itertuples(index=False, name=None)
    )

    add_check(
        "Management Recommendations",
        "ALL",
        "ALL",
        "Active recommendation coverage",
        actual_recommendations
        == expected_recommendations
        and len(recommendations)
        == len(expected_recommendations),
    )

    actual_actions = {
        (
            row["ticker"],
            row["scenario_id"],
            row["management_area"],
        ): int(row["priority_score"])
        for row in actions.to_dict("records")
    }

    add_check(
        "Management Recommendations",
        "ALL",
        "ALL",
        "Consolidated action reconciliation",
        actual_actions == expected_actions
        and len(actions) == len(expected_actions),
    )

    for (ticker, scenario_id), row in summary.items():

        expected_count = sum(
            key[0] == ticker
            and key[1] == scenario_id
            for key in expected_actions
        )

        check_number(
            "Management Summary",
            ticker,
            scenario_id,
            "Consolidated management action count",
            row["management_action_count"],
            expected_count,
            ZERO,
        )


# ==================================================
# 13. DATA QUALITY PROPAGATION
# ==================================================

def validate_data_quality(financial):

    fields = [
        "financial_data_status",
        "debt_data_quality_status",
        "source_warning_count",
    ]

    filenames = [
        "stressed_financial_kpis.csv",
        "stressed_financial_health_scores.csv",
        "stress_risk_impact.csv",
        "stress_financial_resilience_scores.csv",
        "stress_scenario_management_summary.csv",
    ]

    for filename in filenames:

        report = scenario_lookup(filename)

        for key, row in report.items():

            ticker, scenario_id = key

            for field in fields:

                add_check(
                    "Data Quality Propagation",
                    ticker,
                    scenario_id,
                    filename + ": " + field,
                    row[field] == financial[key][field],
                )

    # Preserve the original unresolved source warnings.

    source_validation = pd.read_csv(
        BASE_DIR
        / "data"
        / "processed"
        / "financial_validation_report.csv"
    )

    warnings = source_validation[
        source_validation["status"].eq("WARNING")
    ]

    for row in warnings.to_dict("records"):

        CHECKS.append({
            "validation_category": "Source Data Quality",
            "ticker": row.get("ticker", "ALL"),
            "scenario_id": "ALL",
            "check_name": row.get(
                "validation_check",
                "Existing source warning",
            ),
            "status": "WARNING",
            "details": row.get("details", ""),
            "stress_model_version": MODEL_VERSION,
        })


# ==================================================
# 14. EXPORT VALIDATION REPORTS
# ==================================================

def export_validation_reports():

    report = pd.DataFrame(CHECKS)

    summary = (
        report.groupby([
            "validation_category",
            "status",
        ])
        .size()
        .unstack(fill_value=0)
        .reindex(
            columns=["PASS", "FAIL", "WARNING"],
            fill_value=0,
        )
        .reset_index()
    )

    summary["total_checks"] = (
        summary["PASS"]
        + summary["FAIL"]
        + summary["WARNING"]
    )

    report.to_csv(
        OUTPUT_DIR / "stress_testing_validation_report.csv",
        index=False,
    )

    summary.to_csv(
        OUTPUT_DIR / "stress_testing_validation_summary.csv",
        index=False,
    )

    failed = report[
        report["status"].eq("FAIL")
    ]

    failed.to_csv(
        OUTPUT_DIR / "stress_testing_validation_failures.csv",
        index=False,
    )

    print("\nVALIDATION CATEGORY SUMMARY")

    print("-" * 75)

    print(summary.to_string(index=False))

    print("\nOVERALL VALIDATION RESULTS")

    print("-" * 75)

    print(f"Total checks: {len(report)}")

    print(
        "Passed checks: "
        f"{report['status'].eq('PASS').sum()}"
    )

    print(
        "Failed checks: "
        f"{report['status'].eq('FAIL').sum()}"
    )

    print(
        "Warning checks: "
        f"{report['status'].eq('WARNING').sum()}"
    )

    if not failed.empty:

        print("\nFAILED VALIDATION CHECKS")

        print(
            failed.head(30).to_string(index=False)
        )

        raise ValueError(
            "Independent stress testing validation failed."
        )

    print("\nIndependent stress testing validation: PASSED")

    print(
        "Existing source data warnings remain unresolved."
    )

    print(
        "Validation confirms implementation consistency, "
        "not real-world predictive accuracy."
    )


# ==================================================
# 15. MAIN EXECUTION
# ==================================================

def main():

    CHECKS.clear()

    print("=" * 75)

    print(
        "INDEPENDENT FINANCIAL STRESS TESTING VALIDATION"
    )

    print("=" * 75)

    print("\n[1/11] Validating report structure...")

    validate_report_structure()

    historical = load_historical_data()

    financial = scenario_lookup(
        "stressed_financial_statements.csv"
    )

    kpis = scenario_lookup(
        "stressed_financial_kpis.csv"
    )

    health = scenario_lookup(
        "stressed_financial_health_scores.csv"
    )

    risk = scenario_lookup(
        "stress_risk_impact.csv"
    )

    break_even = scenario_lookup(
        "stress_break_even_impact.csv"
    )

    resilience = scenario_lookup(
        "stress_resilience_peer_rankings.csv"
    )

    print("[2/11] Validating financial simulations...")

    expected_financial = validate_financial_statements(
        financial,
        historical,
    )

    print("[3/11] Validating financial KPIs...")

    expected_kpis = validate_kpis(
        kpis,
        expected_financial,
        historical,
    )

    print("[4/11] Validating health scores...")

    expected_scores = validate_health_scores(
        health,
        expected_kpis,
    )

    print("[5/11] Validating early warning rules...")

    severity_counts = validate_warning_rules(
        expected_kpis,
        expected_scores,
    )

    print("[6/11] Validating risk profiles...")

    validate_risk_profiles(
        risk,
        severity_counts,
    )

    print("[7/11] Validating break-even calculations...")

    validate_break_even(
        break_even,
        expected_financial,
    )

    print("[8/11] Validating financial resilience...")

    expected_composites = validate_resilience(
        resilience,
        expected_scores,
        expected_financial,
        severity_counts,
        break_even,
    )

    print("[9/11] Validating management recommendations...")

    validate_recommendations(
        expected_financial,
        expected_scores,
        expected_composites,
        break_even,
    )

    print("[10/11] Validating data quality propagation...")

    validate_data_quality(financial)

    print("[11/11] Exporting validation reports...")

    export_validation_reports()

    print("=" * 75)


if __name__ == "__main__":
    main()
