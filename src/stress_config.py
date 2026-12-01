
"""
Financial Stress Testing and Scenario Configuration.

Defines hypothetical financial stress assumptions,
simulation policies, severity levels and validation
requirements for the Financial Health Early Warning
System.
"""

from collections import Counter
from math import isfinite

from kpi_config import (
    COMPANIES,
    START_YEAR,
    END_YEAR,
    KPI_DEFINITIONS,
    DEBT_SENSITIVE_KPIS,
)


# ==================================================
# 1. MODEL CONFIGURATION
# ==================================================

MODEL_NAME = "Financial Stress Testing Model"

MODEL_VERSION = "1.0.0"

BASELINE_YEAR = END_YEAR

COMPARISON_YEAR = BASELINE_YEAR - 1

CURRENCY = "USD"

DISPLAY_DECIMALS = 2

EXPECTED_SCENARIO_COUNT = 16

EXPECTED_COMPANY_COUNT = len(COMPANIES)

EXPECTED_SIMULATION_COUNT = (
    EXPECTED_SCENARIO_COUNT
    * EXPECTED_COMPANY_COUNT
)

NUMERIC_TOLERANCE = 1e-9


# ==================================================
# 2. SCENARIO CLASSIFICATION
# ==================================================

SCENARIO_GROUPS = (
    "Baseline",
    "Revenue Stress",
    "Operating Expense Stress",
    "Gross Margin Stress",
    "Cash Flow Stress",
    "Combined Stress",
)

STRESS_SEVERITIES = {
    "Baseline": 0,
    "Mild": 1,
    "Moderate": 2,
    "Severe": 3,
}

SHOCK_FIELDS = (
    "revenue_decline_pct",
    "operating_expense_increase_pct",
    "gross_margin_compression_pp",
    "operating_cash_flow_reduction_pct",
)


# ==================================================
# 3. SCENARIO DEFINITION FUNCTION
# ==================================================

def define_scenario(
    name,
    group,
    severity,
    revenue_decline_pct=0.0,
    operating_expense_increase_pct=0.0,
    gross_margin_compression_pp=0.0,
    operating_cash_flow_reduction_pct=0.0,
    description="",
):

    return {
        "name": name,
        "group": group,
        "severity": severity,
        "revenue_decline_pct": (
            revenue_decline_pct
        ),
        "operating_expense_increase_pct": (
            operating_expense_increase_pct
        ),
        "gross_margin_compression_pp": (
            gross_margin_compression_pp
        ),
        "operating_cash_flow_reduction_pct": (
            operating_cash_flow_reduction_pct
        ),
        "description": description,
    }


# ==================================================
# 4. BASELINE SCENARIO
# ==================================================

STRESS_SCENARIOS = {

    "ST000": define_scenario(
        name="Historical Baseline",
        group="Baseline",
        severity="Baseline",
        description=(
            "Unchanged historical financial results "
            "used as the comparison reference."
        ),
    ),


    # ==============================================
    # 5. REVENUE STRESS SCENARIOS
    # ==============================================

    "ST001": define_scenario(
        name="Mild Revenue Decline",
        group="Revenue Stress",
        severity="Mild",
        revenue_decline_pct=5.0,
        description=(
            "Simulates a five percent revenue decline."
        ),
    ),

    "ST002": define_scenario(
        name="Moderate Revenue Decline",
        group="Revenue Stress",
        severity="Moderate",
        revenue_decline_pct=10.0,
        description=(
            "Simulates a ten percent revenue decline."
        ),
    ),

    "ST003": define_scenario(
        name="Severe Revenue Decline",
        group="Revenue Stress",
        severity="Severe",
        revenue_decline_pct=20.0,
        description=(
            "Simulates a twenty percent revenue decline."
        ),
    ),


    # ==============================================
    # 6. OPERATING EXPENSE STRESS
    # ==============================================

    "ST004": define_scenario(
        name="Mild Operating Expense Increase",
        group="Operating Expense Stress",
        severity="Mild",
        operating_expense_increase_pct=5.0,
        description=(
            "Simulates a five percent increase "
            "in operating expenses."
        ),
    ),

    "ST005": define_scenario(
        name="Moderate Operating Expense Increase",
        group="Operating Expense Stress",
        severity="Moderate",
        operating_expense_increase_pct=10.0,
        description=(
            "Simulates a ten percent increase "
            "in operating expenses."
        ),
    ),

    "ST006": define_scenario(
        name="Severe Operating Expense Increase",
        group="Operating Expense Stress",
        severity="Severe",
        operating_expense_increase_pct=15.0,
        description=(
            "Simulates a fifteen percent increase "
            "in operating expenses."
        ),
    ),


    # ==============================================
    # 7. GROSS MARGIN STRESS
    # ==============================================

    "ST007": define_scenario(
        name="Mild Gross Margin Compression",
        group="Gross Margin Stress",
        severity="Mild",
        gross_margin_compression_pp=2.0,
        description=(
            "Reduces gross profit margin by "
            "two percentage points."
        ),
    ),

    "ST008": define_scenario(
        name="Moderate Gross Margin Compression",
        group="Gross Margin Stress",
        severity="Moderate",
        gross_margin_compression_pp=5.0,
        description=(
            "Reduces gross profit margin by "
            "five percentage points."
        ),
    ),

    "ST009": define_scenario(
        name="Severe Gross Margin Compression",
        group="Gross Margin Stress",
        severity="Severe",
        gross_margin_compression_pp=10.0,
        description=(
            "Reduces gross profit margin by "
            "ten percentage points."
        ),
    ),


    # ==============================================
    # 8. CASH FLOW STRESS
    # ==============================================

    "ST010": define_scenario(
        name="Mild Cash Flow Reduction",
        group="Cash Flow Stress",
        severity="Mild",
        operating_cash_flow_reduction_pct=10.0,
        description=(
            "Reduces operating cash flow by "
            "ten percent."
        ),
    ),

    "ST011": define_scenario(
        name="Moderate Cash Flow Reduction",
        group="Cash Flow Stress",
        severity="Moderate",
        operating_cash_flow_reduction_pct=20.0,
        description=(
            "Reduces operating cash flow by "
            "twenty percent."
        ),
    ),

    "ST012": define_scenario(
        name="Severe Cash Flow Reduction",
        group="Cash Flow Stress",
        severity="Severe",
        operating_cash_flow_reduction_pct=30.0,
        description=(
            "Reduces operating cash flow by "
            "thirty percent."
        ),
    ),


    # ==============================================
    # 9. COMBINED STRESS SCENARIOS
    # ==============================================

    "ST013": define_scenario(
        name="Mild Combined Stress",
        group="Combined Stress",
        severity="Mild",
        revenue_decline_pct=5.0,
        operating_expense_increase_pct=5.0,
        gross_margin_compression_pp=2.0,
        operating_cash_flow_reduction_pct=10.0,
        description=(
            "Combines mild revenue, expense, margin "
            "and cash flow shocks."
        ),
    ),

    "ST014": define_scenario(
        name="Moderate Combined Stress",
        group="Combined Stress",
        severity="Moderate",
        revenue_decline_pct=10.0,
        operating_expense_increase_pct=10.0,
        gross_margin_compression_pp=5.0,
        operating_cash_flow_reduction_pct=20.0,
        description=(
            "Combines moderate revenue, expense, "
            "margin and cash flow shocks."
        ),
    ),

    "ST015": define_scenario(
        name="Severe Combined Stress",
        group="Combined Stress",
        severity="Severe",
        revenue_decline_pct=20.0,
        operating_expense_increase_pct=15.0,
        gross_margin_compression_pp=10.0,
        operating_cash_flow_reduction_pct=30.0,
        description=(
            "Combines severe revenue, expense, "
            "margin and cash flow shocks."
        ),
    ),
}


# ==================================================
# 10. FINANCIAL SIMULATION POLICIES
# ==================================================

SIMULATION_POLICIES = {

    "baseline": (
        "Use actual FY2025 financial results "
        "as the historical baseline."
    ),

    "historical_comparison": (
        "Use actual FY2024 financial results "
        "for historical growth calculations."
    ),

    "scenario_independence": (
        "Each scenario starts from the original "
        "historical baseline. Scenarios are not cumulative."
    ),

    "revenue": (
        "Stressed revenue equals baseline revenue "
        "multiplied by one minus the revenue decline rate."
    ),

    "gross_margin": (
        "Stressed gross margin equals baseline gross "
        "margin minus the configured percentage-point shock."
    ),

    "gross_profit": (
        "Stressed gross profit equals stressed revenue "
        "multiplied by stressed gross margin."
    ),

    "cost_of_revenue": (
        "Stressed cost of revenue equals stressed "
        "revenue minus stressed gross profit."
    ),

    "operating_expenses": (
        "Stressed operating expenses equal baseline "
        "operating expenses multiplied by one plus "
        "the configured expense increase rate."
    ),

    "operating_income": (
        "Stressed operating income equals stressed "
        "gross profit minus stressed operating expenses."
    ),

    "net_income": (
        "Hold the historical difference between net "
        "income and operating income constant. "
        "This is a simplified assumption that does "
        "not separately model taxes or financing costs."
    ),

    "operating_cash_flow": (
        "Apply the explicit cash flow reduction "
        "to baseline operating cash flow. "
        "Cash flow is modeled independently from "
        "profitability to avoid unsupported assumptions."
    ),

    "capital_expenditure": (
        "Hold historical capital expenditure constant."
    ),

    "free_cash_flow": (
        "Calculate stressed free cash flow as stressed "
        "operating cash flow minus capital expenditure."
    ),

    "balance_sheet": (
        "Hold historical balance sheet values constant. "
        "This is a static balance sheet sensitivity model, "
        "not an integrated financial statement forecast."
    ),

    "cash_flow_scope": (
        "Do not infer changes in ending cash balances "
        "from stressed operating cash flow without "
        "a complete cash flow reconciliation."
    ),

    "negative_profit": (
        "Allow negative gross profit, operating income, "
        "net income and free cash flow when supported "
        "by scenario calculations."
    ),

    "missing_data": (
        "Do not replace missing financial values with zero."
    ),

    "precision": (
        "Retain full calculation precision and round "
        "only for presentation."
    ),

    "health_scoring": (
        "Reuse the existing financial health scoring "
        "methodology and coverage requirements."
    ),

    "warning_detection": (
        "Reuse existing warning thresholds and "
        "severity classification rules."
    ),

    "debt_quality": (
        "Preserve source data warnings and exclude "
        "unverified debt-sensitive metrics from "
        "resilience scoring."
    ),

    "break_even": (
        "Calculate operating break-even revenue using "
        "stressed operating expenses divided by "
        "stressed gross margin expressed as a decimal. "
        "A nonpositive gross margin makes this "
        "break-even calculation unavailable."
    ),

    "source_validation": (
        "Block scenario generation when upstream "
        "validation contains failed checks."
    ),

    "scenario_interpretation": (
        "Scenario results are hypothetical sensitivities, "
        "not forecasts, probabilities or credit ratings."
    ),
}


# ==================================================
# 11. FINANCIAL METRIC CONFIGURATION
# ==================================================

STRESSED_FINANCIAL_METRICS = (
    "revenue",
    "cost_of_revenue",
    "gross_profit",
    "operating_expenses",
    "operating_income",
    "net_income",
    "operating_cash_flow",
    "free_cash_flow",
)

FIXED_BALANCE_SHEET_METRICS = (
    "total_assets",
    "total_liabilities",
    "shareholders_equity",
    "current_assets",
    "current_liabilities",
    "cash_and_equivalents",
    "short_term_debt",
    "long_term_debt",
    "retained_earnings",
)

FIXED_CASH_FLOW_METRICS = (
    "investing_cash_flow",
    "financing_cash_flow",
    "capital_expenditure",
)

IMPACT_KPIS = (
    "revenue_growth_yoy",
    "operating_income_growth_yoy",
    "net_income_growth_yoy",
    "gross_profit_margin",
    "operating_profit_margin",
    "net_profit_margin",
    "return_on_assets",
    "return_on_equity",
    "current_ratio",
    "cash_ratio",
    "working_capital",
    "liabilities_to_assets_ratio",
    "asset_turnover_ratio",
    "operating_expense_ratio",
    "free_cash_flow",
    "free_cash_flow_margin",
    "operating_cash_flow_margin",
    "free_cash_flow_growth",
    "cash_conversion_ratio",
    "operating_cash_flow_ratio",
)

EXCLUDED_DEBT_KPIS = tuple(
    DEBT_SENSITIVE_KPIS
)


# ==================================================
# 12. HEALTH SCORE IMPACT CLASSIFICATION
# ==================================================

HEALTH_SCORE_IMPACT_THRESHOLDS = (
    (20.0, "Severe Deterioration"),
    (10.0, "High Deterioration"),
    (5.0, "Moderate Deterioration"),
    (0.0, "Mild Deterioration"),
)

IMPACT_UNAVAILABLE = "Insufficient Data"


def classify_health_score_impact(
    baseline_score,
    stressed_score,
):

    if (
        baseline_score is None
        or stressed_score is None
    ):
        return IMPACT_UNAVAILABLE

    baseline_score = float(baseline_score)
    stressed_score = float(stressed_score)

    if not (
        isfinite(baseline_score)
        and isfinite(stressed_score)
    ):
        return IMPACT_UNAVAILABLE

    if not (
        0 <= baseline_score <= 100
        and 0 <= stressed_score <= 100
    ):
        raise ValueError(
            "Health scores must be between 0 and 100."
        )

    deterioration = (
        baseline_score - stressed_score
    )

    if abs(deterioration) <= NUMERIC_TOLERANCE:
        return "Stable"

    if deterioration < 0:
        return "Improvement"

    for threshold, classification in (
        HEALTH_SCORE_IMPACT_THRESHOLDS
    ):

        if deterioration >= threshold:
            return classification

    raise RuntimeError(
        "Unable to classify health score impact."
    )


# ==================================================
# 13. CONFIGURATION VALIDATION
# ==================================================

def validate_stress_configuration():

    if BASELINE_YEAR <= START_YEAR:
        raise ValueError(
            "Baseline year requires historical data."
        )

    if COMPARISON_YEAR < START_YEAR:
        raise ValueError(
            "Comparison year is outside project scope."
        )

    if len(STRESS_SCENARIOS) != (
        EXPECTED_SCENARIO_COUNT
    ):
        raise ValueError(
            "Unexpected scenario count."
        )

    expected_ids = {
        f"ST{index:03d}"
        for index in range(
            EXPECTED_SCENARIO_COUNT
        )
    }

    if set(STRESS_SCENARIOS) != expected_ids:
        raise ValueError(
            "Invalid scenario identifiers."
        )

    names = [
        scenario["name"]
        for scenario in STRESS_SCENARIOS.values()
    ]

    if len(names) != len(set(names)):
        raise ValueError(
            "Duplicate scenario names."
        )

    group_counts = Counter()

    severity_counts = Counter()

    group_severity_counts = Counter()

    group_shocks = {
        "Revenue Stress":
            "revenue_decline_pct",

        "Operating Expense Stress":
            "operating_expense_increase_pct",

        "Gross Margin Stress":
            "gross_margin_compression_pp",

        "Cash Flow Stress":
            "operating_cash_flow_reduction_pct",
    }

    for scenario_id, scenario in (
        STRESS_SCENARIOS.items()
    ):

        group = scenario["group"]

        severity = scenario["severity"]

        if group not in SCENARIO_GROUPS:
            raise ValueError(
                f"{scenario_id}: invalid group."
            )

        if severity not in STRESS_SEVERITIES:
            raise ValueError(
                f"{scenario_id}: invalid severity."
            )

        group_counts[group] += 1

        severity_counts[severity] += 1

        group_severity_counts[
            (group, severity)
        ] += 1

        for field in SHOCK_FIELDS:

            value = scenario[field]

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not isfinite(value)
                or value < 0
            ):
                raise ValueError(
                    f"{scenario_id}: invalid {field}."
                )

        if scenario["revenue_decline_pct"] >= 100:
            raise ValueError(
                "Revenue decline must be below 100%."
            )

        if (
            scenario[
                "operating_cash_flow_reduction_pct"
            ] > 100
        ):
            raise ValueError(
                "Cash flow reduction exceeds 100%."
            )

        if (
            scenario["gross_margin_compression_pp"]
            > 100
        ):
            raise ValueError(
                "Gross margin compression exceeds "
                "100 percentage points."
            )

        active_shocks = {
            field
            for field in SHOCK_FIELDS
            if scenario[field] > 0
        }

        if scenario_id == "ST000":

            if (
                group != "Baseline"
                or severity != "Baseline"
                or active_shocks
            ):
                raise ValueError(
                    "Baseline must contain zero shocks."
                )

        else:

            if (
                group == "Baseline"
                or severity == "Baseline"
            ):
                raise ValueError(
                    "Invalid stress scenario classification."
                )

            if group == "Combined Stress":

                if active_shocks != set(SHOCK_FIELDS):
                    raise ValueError(
                        "Combined scenario requires "
                        "all four shocks."
                    )

            elif active_shocks != {
                group_shocks[group]
            }:

                raise ValueError(
                    f"{scenario_id}: invalid shock combination."
                )

    if group_counts["Baseline"] != 1:
        raise ValueError(
            "Exactly one baseline is required."
        )

    for group in SCENARIO_GROUPS[1:]:

        if group_counts[group] != 3:
            raise ValueError(
                f"{group}: expected three scenarios."
            )

        for severity in (
            "Mild",
            "Moderate",
            "Severe",
        ):

            if group_severity_counts[
                (group, severity)
            ] != 1:

                raise ValueError(
                    f"{group}: invalid severity distribution."
                )

    for group in SCENARIO_GROUPS[1:]:

        scenarios = sorted(
            [
                scenario
                for scenario in STRESS_SCENARIOS.values()
                if scenario["group"] == group
            ],
            key=lambda scenario: STRESS_SEVERITIES[
                scenario["severity"]
            ],
        )

        active_fields = (
            SHOCK_FIELDS
            if group == "Combined Stress"
            else (group_shocks[group],)
        )

        for field in active_fields:

            values = [
                scenario[field]
                for scenario in scenarios
            ]

            if not values[0] < values[1] < values[2]:
                raise ValueError(
                    f"{group}: shocks must increase "
                    "with severity."
                )

    for scenario in STRESS_SCENARIOS.values():

        if scenario["group"] != "Combined Stress":
            continue

        for group, field in group_shocks.items():

            matching = [
                item
                for item in STRESS_SCENARIOS.values()
                if (
                    item["group"] == group
                    and item["severity"]
                    == scenario["severity"]
                )
            ]

            if scenario[field] != matching[0][field]:
                raise ValueError(
                    "Combined shock must match "
                    "the corresponding standalone shock."
                )

    if len(IMPACT_KPIS) != len(set(IMPACT_KPIS)):
        raise ValueError(
            "Duplicate impact KPIs."
        )

    for kpi in IMPACT_KPIS:

        if kpi not in KPI_DEFINITIONS:
            raise ValueError(
                f"Unknown impact KPI: {kpi}"
            )

        if kpi in EXCLUDED_DEBT_KPIS:
            raise ValueError(
                f"Debt-sensitive impact KPI: {kpi}"
            )

    metric_groups = (
        STRESSED_FINANCIAL_METRICS,
        FIXED_BALANCE_SHEET_METRICS,
        FIXED_CASH_FLOW_METRICS,
    )

    all_metrics = [
        metric
        for group in metric_groups
        for metric in group
    ]

    if (
        len(all_metrics) != 20
        or len(set(all_metrics)) != 20
    ):
        raise ValueError(
            "Expected 20 distinct financial metrics."
        )

    return group_counts, severity_counts


# ==================================================
# 14. CONFIGURATION SUMMARY
# ==================================================

def main():

    group_counts, severity_counts = (
        validate_stress_configuration()
    )

    print("=" * 65)

    print("FINANCIAL STRESS TESTING CONFIGURATION")

    print("=" * 65)

    print(f"Model: {MODEL_NAME}")
    print(f"Version: {MODEL_VERSION}")
    print(f"Baseline fiscal year: {BASELINE_YEAR}")
    print(f"Comparison fiscal year: {COMPARISON_YEAR}")
    print(f"Currency: {CURRENCY}")

    print("\nCONFIGURATION VALIDATION")
    print("-" * 65)

    print("Configuration validation: PASSED")

    print(
        f"Companies: {EXPECTED_COMPANY_COUNT}"
    )

    print(
        f"Scenario groups: {len(SCENARIO_GROUPS)}"
    )

    print(
        f"Total scenarios: {len(STRESS_SCENARIOS)}"
    )

    print(
        f"Stress scenarios: {len(STRESS_SCENARIOS) - 1}"
    )

    print(
        f"Expected simulations: "
        f"{EXPECTED_SIMULATION_COUNT}"
    )

    print(
        f"Stressed financial metrics: "
        f"{len(STRESSED_FINANCIAL_METRICS)}"
    )

    print(
        f"Fixed financial metrics: "
        f"{len(FIXED_BALANCE_SHEET_METRICS) + len(FIXED_CASH_FLOW_METRICS)}"
    )

    print(
        f"Impact KPIs: {len(IMPACT_KPIS)}"
    )

    print(
        f"Simulation policies: "
        f"{len(SIMULATION_POLICIES)}"
    )

    print(
        f"Excluded debt-sensitive KPIs: "
        f"{len(EXCLUDED_DEBT_KPIS)}"
    )

    print("\nSCENARIO GROUP DISTRIBUTION")
    print("-" * 65)

    for group in SCENARIO_GROUPS:

        print(
            f"{group:<35}"
            f"{group_counts[group]:>5}"
        )

    print("\nSEVERITY DISTRIBUTION")
    print("-" * 65)

    for severity in STRESS_SEVERITIES:

        print(
            f"{severity:<35}"
            f"{severity_counts[severity]:>5}"
        )

    print("\nCONFIGURED STRESS SCENARIOS")
    print("-" * 65)

    for scenario_id, scenario in (
        STRESS_SCENARIOS.items()
    ):

        print(
            f"{scenario_id} | "
            f"{scenario['name']}"
        )

    print("\nConfiguration status: SUCCESSFUL")

    print(
        "Note: Stress scenarios are hypothetical "
        "financial sensitivities, not forecasts."
    )

    print("=" * 65)


if __name__ == "__main__":
    main()
