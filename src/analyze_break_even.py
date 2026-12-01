
"""
Financial Break-even Analysis Engine.

Calculates operating break-even revenue, margin
of safety and operating leverage for historical
and hypothetical financial stress scenarios.

Cost behavior assumptions are illustrative.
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
    validate_stress_configuration,
)


# ==================================================
# 1. CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_DIR = BASE_DIR / "data" / "stress_testing"

INPUT_FILE = (
    OUTPUT_DIR / "stressed_financial_statements.csv"
)

VALIDATION_FILES = {
    "stress_baseline_kpi_reconciliation.csv": 90,
    "stress_baseline_score_reconciliation.csv": 72,
    "stress_baseline_warning_reconciliation.csv": 357,
    "stress_baseline_risk_reconciliation.csv": 42,
}

BREAK_EVEN_MODEL_VERSION = "1.0.0"

VARIABLE_COST_OF_REVENUE_SHARE = 1.0

VARIABLE_OPERATING_EXPENSE_SHARE = 0.0

TOLERANCE = 1e-4


# ==================================================
# 2. NUMERIC UTILITIES
# ==================================================

def numeric_or_none(value):

    if value is None or pd.isna(value):
        return None

    value = float(value)

    if not isfinite(value):
        raise ValueError(
            "Nonfinite financial value."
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


def safe_divide(numerator, denominator):

    if (
        numerator is None
        or denominator is None
        or denominator <= 0
    ):
        return None

    return numerator / denominator


# ==================================================
# 3. INPUT VALIDATION
# ==================================================

def validate_configuration():

    for share in (
        VARIABLE_COST_OF_REVENUE_SHARE,
        VARIABLE_OPERATING_EXPENSE_SHARE,
    ):

        if not isfinite(share) or not 0 <= share <= 1:

            raise ValueError(
                "Variable cost shares must be between 0 and 1."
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
                f"{filename}: reconciliation failed."
            )


def load_simulations():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(INPUT_FILE.name)

    data = pd.read_csv(INPUT_FILE)

    required_columns = {
        "ticker",
        "company_name",
        "fiscal_year",
        "fiscal_year_end",
        "currency",
        "scenario_id",
        "scenario_name",
        "scenario_group",
        "stress_severity",
        "scenario_type",
        "revenue",
        "cost_of_revenue",
        "operating_expenses",
        "operating_income",
        "financial_data_status",
        "debt_data_quality_status",
        "source_warning_count",
        "stress_model_version",
    }

    missing = required_columns.difference(
        data.columns
    )

    if missing:

        raise ValueError(
            f"Missing input columns: {sorted(missing)}"
        )

    if len(data) != EXPECTED_SIMULATION_COUNT:

        raise ValueError(
            "Unexpected simulation count."
        )

    if data.duplicated(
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
            "Unexpected fiscal year."
        )

    if not data["currency"].eq("USD").all():

        raise ValueError(
            "Unexpected currency."
        )

    if not data["stress_model_version"].eq(
        MODEL_VERSION
    ).all():

        raise ValueError(
            "Stress model version mismatch."
        )

    return data


# ==================================================
# 4. BREAK-EVEN CALCULATION
# ==================================================

def calculate_break_even(
    revenue,
    cost_of_revenue,
    operating_expenses,
    operating_income,
    variable_cor_share=VARIABLE_COST_OF_REVENUE_SHARE,
    variable_opex_share=VARIABLE_OPERATING_EXPENSE_SHARE,
):

    revenue = numeric_or_none(revenue)

    cost_of_revenue = numeric_or_none(
        cost_of_revenue
    )

    operating_expenses = numeric_or_none(
        operating_expenses
    )

    operating_income = numeric_or_none(
        operating_income
    )

    for share in (
        variable_cor_share,
        variable_opex_share,
    ):

        if not isfinite(share) or not 0 <= share <= 1:

            raise ValueError(
                "Invalid variable cost share."
            )

    if any(
        value is None
        for value in (
            revenue,
            cost_of_revenue,
            operating_expenses,
            operating_income,
        )
    ):

        raise ValueError(
            "Required break-even inputs are missing."
        )

    if (
        revenue <= 0
        or cost_of_revenue < 0
        or operating_expenses < 0
    ):

        raise ValueError(
            "Unsupported revenue or cost values."
        )

    variable_costs = (
        cost_of_revenue * variable_cor_share
        + operating_expenses * variable_opex_share
    )

    fixed_costs = (
        cost_of_revenue * (1 - variable_cor_share)
        + operating_expenses * (1 - variable_opex_share)
    )

    contribution_margin = (
        revenue - variable_costs
    )

    contribution_margin_ratio = (
        contribution_margin / revenue
    )

    modeled_operating_income = (
        contribution_margin - fixed_costs
    )

    if not values_match(
        modeled_operating_income,
        operating_income,
    ):

        raise ValueError(
            "Operating income reconciliation failed."
        )

    variable_cost_ratio = (
        variable_costs / revenue
    )

    break_even_revenue = None

    margin_of_safety = None

    margin_of_safety_pct = None

    maximum_additional_revenue_decline_pct = None

    required_revenue_increase_pct = None

    break_even_operating_income = None

    operating_leverage = safe_divide(
        contribution_margin,
        operating_income,
    )

    if contribution_margin_ratio > 0:

        break_even_revenue = (
            fixed_costs
            / contribution_margin_ratio
        )

        margin_of_safety = (
            revenue - break_even_revenue
        )

        margin_of_safety_pct = (
            margin_of_safety / revenue * 100
        )

        maximum_additional_revenue_decline_pct = max(
            0.0,
            margin_of_safety_pct,
        )

        required_revenue_increase_pct = max(
            0.0,
            -margin_of_safety_pct,
        )

        break_even_operating_income = (
            break_even_revenue
            * contribution_margin_ratio
            - fixed_costs
        )

        if not values_match(
            break_even_operating_income,
            0,
        ):

            raise ValueError(
                "Break-even formula reconciliation failed."
            )

        if values_match(operating_income, 0):

            operating_status = "At Break-even"

        elif operating_income > 0:

            operating_status = "Above Break-even"

        else:

            operating_status = "Below Break-even"

        calculation_status = "Complete"

    else:

        operating_status = (
            "Nonpositive Contribution Margin"
        )

        calculation_status = (
            "No Unique Positive Break-even Revenue"
        )

    return {
        "revenue": revenue,
        "cost_of_revenue": cost_of_revenue,
        "operating_expenses": operating_expenses,
        "operating_income": operating_income,
        "estimated_variable_costs": variable_costs,
        "estimated_fixed_costs": fixed_costs,
        "variable_cost_ratio_pct": (
            variable_cost_ratio * 100
        ),
        "contribution_margin": contribution_margin,
        "contribution_margin_ratio_pct": (
            contribution_margin_ratio * 100
        ),
        "modeled_operating_income": (
            modeled_operating_income
        ),
        "break_even_revenue": break_even_revenue,
        "margin_of_safety": margin_of_safety,
        "margin_of_safety_pct": margin_of_safety_pct,
        "maximum_additional_revenue_decline_pct": (
            maximum_additional_revenue_decline_pct
        ),
        "required_revenue_increase_pct": (
            required_revenue_increase_pct
        ),
        "degree_of_operating_leverage": (
            operating_leverage
        ),
        "break_even_operating_income": (
            break_even_operating_income
        ),
        "operating_status": operating_status,
        "calculation_status": calculation_status,
    }


# ==================================================
# 5. SCENARIO METADATA
# ==================================================

def scenario_metadata(row):

    return {
        "ticker": row["ticker"],
        "company_name": row["company_name"],
        "fiscal_year": int(row["fiscal_year"]),
        "fiscal_year_end": row["fiscal_year_end"],
        "currency": row["currency"],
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
        "break_even_model_version": (
            BREAK_EVEN_MODEL_VERSION
        ),
    }


# ==================================================
# 6. GENERATE BREAK-EVEN RESULTS
# ==================================================

def generate_break_even_results(simulations):

    records = []

    for row in simulations.to_dict("records"):

        result = calculate_break_even(
            row["revenue"],
            row["cost_of_revenue"],
            row["operating_expenses"],
            row["operating_income"],
        )

        records.append({
            **scenario_metadata(row),
            **result,
            "variable_cost_of_revenue_share_pct": (
                VARIABLE_COST_OF_REVENUE_SHARE * 100
            ),
            "variable_operating_expense_share_pct": (
                VARIABLE_OPERATING_EXPENSE_SHARE * 100
            ),
            "cost_behavior_assumption": (
                "Illustrative fixed-variable cost allocation"
            ),
        })

    return pd.DataFrame(records).sort_values(
        ["ticker", "scenario_id"]
    ).reset_index(drop=True)


# ==================================================
# 7. BASELINE IMPACT COMPARISON
# ==================================================

def generate_break_even_impact(results):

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

        baseline_safety = numeric_or_none(
            baseline["margin_of_safety_pct"]
        )

        stressed_safety = numeric_or_none(
            row["margin_of_safety_pct"]
        )

        baseline_break_even = numeric_or_none(
            baseline["break_even_revenue"]
        )

        stressed_break_even = numeric_or_none(
            row["break_even_revenue"]
        )

        comparable = (
            baseline["calculation_status"] == "Complete"
            and row["calculation_status"] == "Complete"
        )

        if comparable:

            safety_change = (
                stressed_safety - baseline_safety
            )

            break_even_change = (
                stressed_break_even
                - baseline_break_even
            )

            if values_match(safety_change, 0):

                impact = "Stable"

            elif safety_change < 0:

                impact = "Reduced Margin of Safety"

            else:

                impact = "Increased Margin of Safety"

        else:

            safety_change = None

            break_even_change = None

            impact = "Not Comparable"

        records.append({
            **row,
            "baseline_break_even_revenue": (
                baseline_break_even
            ),
            "break_even_revenue_change": (
                break_even_change
            ),
            "baseline_margin_of_safety_pct": (
                baseline_safety
            ),
            "margin_of_safety_change_points": (
                safety_change
            ),
            "baseline_operating_income": (
                baseline["operating_income"]
            ),
            "operating_income_change": (
                row["operating_income"]
                - baseline["operating_income"]
            ),
            "break_even_impact_status": impact,
            "comparison_status": (
                "Comparable"
                if comparable
                else "Not Comparable"
            ),
        })

    return pd.DataFrame(records)


# ==================================================
# 8. COST STRUCTURE SENSITIVITY
# ==================================================

def generate_cost_structure_sensitivity(
    simulations,
):

    assumptions = (
        (
            "CS001",
            "Base Cost Allocation",
            1.00,
            0.00,
        ),
        (
            "CS002",
            "Partially Variable Operating Expenses",
            1.00,
            0.25,
        ),
        (
            "CS003",
            "Mixed Cost Structure",
            0.80,
            0.20,
        ),
    )

    records = []

    for row in simulations.to_dict("records"):

        for (
            assumption_id,
            assumption_name,
            cor_share,
            opex_share,
        ) in assumptions:

            result = calculate_break_even(
                row["revenue"],
                row["cost_of_revenue"],
                row["operating_expenses"],
                row["operating_income"],
                variable_cor_share=cor_share,
                variable_opex_share=opex_share,
            )

            records.append({
                **scenario_metadata(row),
                "cost_assumption_id": assumption_id,
                "cost_assumption_name": assumption_name,
                "variable_cor_share_pct": (
                    cor_share * 100
                ),
                "variable_opex_share_pct": (
                    opex_share * 100
                ),
                **result,
            })

    return pd.DataFrame(records)


# ==================================================
# 9. COMPANY BREAK-EVEN SUMMARY
# ==================================================

def generate_company_summary(impact):

    records = []

    for ticker, group in impact.groupby("ticker"):

        baseline = group[
            group["scenario_id"].eq("ST000")
        ].iloc[0]

        stress = group[
            group["scenario_id"].ne("ST000")
        ]

        comparable = stress[
            stress["comparison_status"].eq(
                "Comparable"
            )
        ]

        if comparable.empty:

            minimum_safety = None

            maximum_break_even = None

            worst_scenario = None

        else:

            worst = comparable.sort_values(
                ["margin_of_safety_pct", "scenario_id"]
            ).iloc[0]

            minimum_safety = worst[
                "margin_of_safety_pct"
            ]

            worst_scenario = worst["scenario_id"]

            maximum_break_even = comparable[
                "break_even_revenue"
            ].max()

        records.append({
            "ticker": ticker,
            "company_name": baseline["company_name"],
            "fiscal_year": BASELINE_YEAR,
            "baseline_revenue": baseline["revenue"],
            "baseline_break_even_revenue": (
                baseline["break_even_revenue"]
            ),
            "baseline_margin_of_safety_pct": (
                baseline["margin_of_safety_pct"]
            ),
            "stress_scenarios": len(stress),
            "comparable_scenarios": len(comparable),
            "minimum_margin_of_safety_pct": (
                minimum_safety
            ),
            "maximum_break_even_revenue": (
                maximum_break_even
            ),
            "worst_scenario_id": worst_scenario,
            "above_break_even_scenarios": int(
                stress["operating_status"]
                .eq("Above Break-even").sum()
            ),
            "at_break_even_scenarios": int(
                stress["operating_status"]
                .eq("At Break-even").sum()
            ),
            "below_break_even_scenarios": int(
                stress["operating_status"]
                .eq("Below Break-even").sum()
            ),
            "unavailable_break_even_scenarios": int(
                stress["calculation_status"]
                .ne("Complete").sum()
            ),
            "reduced_safety_scenarios": int(
                stress["break_even_impact_status"]
                .eq("Reduced Margin of Safety").sum()
            ),
            "financial_data_status": (
                baseline["financial_data_status"]
            ),
            "source_warning_count": (
                baseline["source_warning_count"]
            ),
            "stress_model_version": MODEL_VERSION,
            "break_even_model_version": (
                BREAK_EVEN_MODEL_VERSION
            ),
        })

    return pd.DataFrame(records)


# ==================================================
# 10. MODEL ASSUMPTIONS
# ==================================================

def generate_assumptions():

    assumptions = [
        (
            "BE001",
            "Variable cost of revenue",
            "100% under the base cost allocation.",
        ),
        (
            "BE002",
            "Fixed operating expenses",
            "100% under the base cost allocation.",
        ),
        (
            "BE003",
            "Cost behavior",
            "Variable cost ratios remain constant "
            "within each modeled revenue range.",
        ),
        (
            "BE004",
            "Break-even definition",
            "Revenue at which modeled operating "
            "income equals zero.",
        ),
        (
            "BE005",
            "Revenue tolerance",
            "Additional decline measured from each "
            "scenario's own revenue level.",
        ),
        (
            "BE006",
            "Operating leverage",
            "Reported only when operating income "
            "is positive.",
        ),
        (
            "BE007",
            "Missing values",
            "Unavailable break-even metrics are "
            "not replaced with zero.",
        ),
        (
            "BE008",
            "Nonpositive contribution margin",
            "No unique positive operating "
            "break-even revenue is reported.",
        ),
        (
            "BE009",
            "Cost structure sensitivity",
            "Three illustrative fixed-variable "
            "cost allocations are compared.",
        ),
        (
            "BE010",
            "Source limitation",
            "Public financial statements do not "
            "establish actual fixed-variable "
            "cost behavior.",
        ),
        (
            "BE011",
            "Cash flow limitation",
            "Operating break-even is not cash flow "
            "or net income break-even.",
        ),
        (
            "BE012",
            "Interpretation",
            "Results are hypothetical financial "
            "sensitivities, not forecasts.",
        ),
    ]

    return pd.DataFrame([
        {
            "assumption_id": assumption_id,
            "assumption_name": name,
            "description": description,
            "break_even_model_version": (
                BREAK_EVEN_MODEL_VERSION
            ),
        }
        for assumption_id, name, description
        in assumptions
    ])


# ==================================================
# 11. INTERNAL VALIDATION
# ==================================================

def validate_results(
    simulations,
    results,
    impact,
    sensitivity,
    summary,
):

    if (
        len(results) != EXPECTED_SIMULATION_COUNT
        or len(impact) != EXPECTED_SIMULATION_COUNT
        or len(sensitivity) != (
            EXPECTED_SIMULATION_COUNT * 3
        )
        or len(summary) != len(COMPANIES)
    ):

        raise ValueError(
            "Unexpected break-even report counts."
        )

    if results.duplicated(
        ["ticker", "scenario_id"]
    ).any():

        raise ValueError(
            "Duplicate break-even results."
        )

    if sensitivity.duplicated(
        [
            "ticker",
            "scenario_id",
            "cost_assumption_id",
        ]
    ).any():

        raise ValueError(
            "Duplicate sensitivity results."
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
            "break_even_model_version": (
                BREAK_EVEN_MODEL_VERSION
            ),
        })

    for row in results.to_dict("records"):

        ticker = row["ticker"]

        scenario_id = row["scenario_id"]

        add_check(
            ticker,
            scenario_id,
            "Operating income reconciliation",
            values_match(
                row["modeled_operating_income"],
                row["operating_income"],
            ),
        )

        add_check(
            ticker,
            scenario_id,
            "Cost allocation reconciliation",
            values_match(
                row["estimated_variable_costs"]
                + row["estimated_fixed_costs"],
                row["cost_of_revenue"]
                + row["operating_expenses"],
            ),
        )

        if row["calculation_status"] == "Complete":

            add_check(
                ticker,
                scenario_id,
                "Break-even operating income",
                values_match(
                    row["break_even_operating_income"],
                    0,
                ),
            )

            add_check(
                ticker,
                scenario_id,
                "Margin of safety reconciliation",
                values_match(
                    row["margin_of_safety"],
                    row["revenue"]
                    - row["break_even_revenue"],
                ),
            )

            add_check(
                ticker,
                scenario_id,
                "Margin of safety percentage",
                values_match(
                    row["margin_of_safety_pct"],
                    row["margin_of_safety"]
                    / row["revenue"] * 100,
                ),
            )

            add_check(
                ticker,
                scenario_id,
                "Operating income sign consistency",
                (
                    values_match(
                        row["operating_income"], 0
                    )
                    and values_match(
                        row["margin_of_safety"], 0
                    )
                )
                or (
                    row["operating_income"] > 0
                    and row["margin_of_safety"] > 0
                )
                or (
                    row["operating_income"] < 0
                    and row["margin_of_safety"] < 0
                ),
            )

    base_sensitivity = sensitivity[
        sensitivity["cost_assumption_id"].eq(
            "CS001"
        )
    ]

    lookup = {
        (row["ticker"], row["scenario_id"]): row
        for row in results.to_dict("records")
    }

    for row in base_sensitivity.to_dict("records"):

        original = lookup[
            (row["ticker"], row["scenario_id"])
        ]

        add_check(
            row["ticker"],
            row["scenario_id"],
            "Base sensitivity reconciliation",
            values_match(
                row["break_even_revenue"],
                original["break_even_revenue"],
            ),
        )

    report = pd.DataFrame(records)

    if report["status"].eq("FAIL").any():

        print(
            report[
                report["status"].eq("FAIL")
            ].to_string(index=False)
        )

        raise ValueError(
            "Break-even internal validation failed."
        )

    return report


# ==================================================
# 12. MAIN EXECUTION
# ==================================================

def main():

    print("=" * 70)

    print("FINANCIAL BREAK-EVEN ANALYSIS ENGINE")

    print("=" * 70)

    validate_stress_configuration()

    validate_configuration()

    validate_upstream_reports()

    simulations = load_simulations()

    results = generate_break_even_results(
        simulations
    )

    impact = generate_break_even_impact(
        results
    )

    sensitivity = (
        generate_cost_structure_sensitivity(
            simulations
        )
    )

    summary = generate_company_summary(
        impact
    )

    assumptions = generate_assumptions()

    validation = validate_results(
        simulations,
        results,
        impact,
        sensitivity,
        summary,
    )

    severe = impact[
        impact["scenario_id"].eq("ST015")
    ].copy()

    reports = {
        "stress_break_even_results.csv":
            results,

        "stress_break_even_impact.csv":
            impact,

        "stress_cost_structure_sensitivity.csv":
            sensitivity,

        "stress_company_break_even_summary.csv":
            summary,

        "stress_severe_break_even_comparison.csv":
            severe,

        "stress_break_even_assumptions.csv":
            assumptions,

        "stress_break_even_internal_validation.csv":
            validation,
    }

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("\nGENERATED BREAK-EVEN REPORTS")

    print("-" * 70)

    for filename, report in reports.items():

        report.to_csv(
            OUTPUT_DIR / filename,
            index=False,
        )

        print(
            f"{filename:<49}"
            f"{len(report):>6} records"
        )

    print("\nBREAK-EVEN ANALYSIS SUMMARY")

    print("-" * 70)

    print(
        f"Company-scenario simulations: {len(results)}"
    )

    print(
        f"Cost structure sensitivity simulations: "
        f"{len(sensitivity)}"
    )

    print(
        "Complete break-even calculations: "
        f"{results['calculation_status'].eq('Complete').sum()}"
    )

    print(
        "Unavailable break-even calculations: "
        f"{results['calculation_status'].ne('Complete').sum()}"
    )

    print(
        f"Internal validation checks: {len(validation)}"
    )

    print(
        "Internal validation failures: "
        f"{validation['status'].eq('FAIL').sum()}"
    )

    print("\nOPERATING BREAK-EVEN STATUS")

    print("-" * 70)

    print(
        results["operating_status"]
        .value_counts()
        .to_string()
    )

    print("\nMARGIN OF SAFETY IMPACT")

    print("-" * 70)

    print(
        impact["break_even_impact_status"]
        .value_counts()
        .to_string()
    )

    print("\nBASELINE BREAK-EVEN RESULTS")

    print("-" * 70)

    display_columns = [
        "ticker",
        "revenue",
        "break_even_revenue",
        "margin_of_safety_pct",
        "degree_of_operating_leverage",
    ]

    baseline_display = results[
        results["scenario_id"].eq("ST000")
    ][display_columns].copy()

    severe_display = severe[
        display_columns
    ].copy()

    for display in (
        baseline_display,
        severe_display,
    ):

        display["revenue"] /= 1e9

        display["break_even_revenue"] /= 1e9

        display.columns = [
            "Ticker",
            "Revenue ($B)",
            "Break-even ($B)",
            "Safety Margin %",
            "Operating Leverage",
        ]

    print(
        baseline_display.round(2).to_string(
            index=False
        )
    )

    print("\nSEVERE COMBINED STRESS BREAK-EVEN RESULTS")

    print("-" * 70)

    print(
        severe_display.round(2).to_string(
            index=False
        )
    )

    print("\nCOMPANY BREAK-EVEN SUMMARY")

    print("-" * 70)

    print(
        summary[[
            "ticker",
            "baseline_margin_of_safety_pct",
            "minimum_margin_of_safety_pct",
            "worst_scenario_id",
            "above_break_even_scenarios",
        ]].round(2).to_string(index=False)
    )

    print("\nInternal break-even validation: PASSED")

    print(
        "Financial break-even analysis: SUCCESSFUL"
    )

    print(
        "Note: Fixed-variable cost allocations "
        "are illustrative assumptions."
    )

    print(
        "Revenue tolerance is conditional on "
        "each scenario's cost structure."
    )

    print(
        "Operating break-even does not establish "
        "cash flow or net income break-even."
    )

    print(
        "Existing source data warnings remain visible."
    )

    print("=" * 70)


if __name__ == "__main__":
    main()
