
"""
Financial Stress Simulation Engine.

Generates hypothetical financial stress simulations
using actual FY2025 financial statements.

Historical source data is never modified.
"""

from pathlib import Path
from collections import Counter
from math import isfinite, isclose

import pandas as pd

from stress_config import (
    MODEL_VERSION,
    BASELINE_YEAR,
    COMPARISON_YEAR,
    CURRENCY,
    COMPANIES,
    STRESS_SCENARIOS,
    SHOCK_FIELDS,
    SIMULATION_POLICIES,
    STRESSED_FINANCIAL_METRICS,
    FIXED_BALANCE_SHEET_METRICS,
    FIXED_CASH_FLOW_METRICS,
    EXPECTED_SIMULATION_COUNT,
    validate_stress_configuration,
)


# ==================================================
# 1. FILE CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"

OUTPUT_DIR = DATA_DIR / "stress_testing"

FINANCIAL_FILE = (
    DATA_DIR / "processed/annual_financial_data.csv"
)

KPI_FILE = (
    DATA_DIR / "kpi/financial_kpis.csv"
)

VALIDATION_FILES = (
    DATA_DIR / "processed/financial_validation_report.csv",
    DATA_DIR / "kpi/kpi_validation_report.csv",
    DATA_DIR / "scoring/health_score_validation_report.csv",
    DATA_DIR / "warnings/warning_system_validation_report.csv",
)

FINANCIAL_METRICS = (
    STRESSED_FINANCIAL_METRICS
    + FIXED_BALANCE_SHEET_METRICS
    + FIXED_CASH_FLOW_METRICS
)

ABSOLUTE_TOLERANCE = 0.01

RELATIVE_TOLERANCE = 1e-12


# ==================================================
# 2. NUMERIC VALIDATION
# ==================================================

def numeric_value(value):

    if pd.isna(value):
        raise ValueError(
            "Missing financial value."
        )

    value = float(value)

    if not isfinite(value):
        raise ValueError(
            "Nonfinite financial value."
        )

    return value


def approximately_equal(first, second):

    return isclose(
        float(first),
        float(second),
        rel_tol=RELATIVE_TOLERANCE,
        abs_tol=ABSOLUTE_TOLERANCE,
    )


def calculate_percentage_change(
    baseline,
    stressed,
):

    baseline = numeric_value(baseline)
    stressed = numeric_value(stressed)

    if baseline <= 0:
        return None

    return (
        (stressed - baseline)
        / baseline
        * 100
    )


# ==================================================
# 3. UPSTREAM VALIDATION
# ==================================================

def validate_upstream_reports():

    records = []

    for path in VALIDATION_FILES:

        if not path.exists():
            raise FileNotFoundError(path.name)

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

        counts = Counter(
            report["status"]
        )

        if counts["FAIL"] > 0:

            raise ValueError(
                f"{path.name}: upstream validation failed."
            )

        records.append({
            "source_report": (
                path.relative_to(BASE_DIR).as_posix()
            ),
            "total_checks": len(report),
            "passed_checks": counts["PASS"],
            "warning_checks": counts["WARNING"],
            "failed_checks": counts["FAIL"],
            "validation_status": (
                "Conditional Pass"
                if counts["WARNING"] > 0
                else "Passed"
            ),
        })

    return pd.DataFrame(records)


# ==================================================
# 4. LOAD HISTORICAL FINANCIAL DATA
# ==================================================

def load_financial_data():

    financial = pd.read_csv(FINANCIAL_FILE)

    kpis = pd.read_csv(KPI_FILE)

    required_columns = {
        "ticker",
        "company",
        "fiscal_year",
        "fiscal_year_end",
        "currency",
        *FINANCIAL_METRICS,
    }

    missing = required_columns.difference(
        financial.columns
    )

    if missing:
        raise ValueError(
            f"Missing financial columns: {sorted(missing)}"
        )

    if financial.duplicated(
        ["ticker", "fiscal_year"]
    ).any():

        raise ValueError(
            "Duplicate historical financial records."
        )

    if kpis.duplicated(
        ["ticker", "fiscal_year"]
    ).any():

        raise ValueError(
            "Duplicate historical KPI records."
        )

    if set(financial["ticker"]) != set(COMPANIES):

        raise ValueError(
            "Unexpected company coverage."
        )

    if not financial["currency"].eq(
        CURRENCY
    ).all():

        raise ValueError(
            "Unexpected financial currency."
        )

    for metric in FINANCIAL_METRICS:

        financial[metric] = financial[
            metric
        ].map(numeric_value)

    baseline = financial[
        financial["fiscal_year"].eq(
            BASELINE_YEAR
        )
    ].copy()

    previous = financial[
        financial["fiscal_year"].eq(
            COMPARISON_YEAR
        )
    ].copy()

    for dataset in (baseline, previous):

        if (
            len(dataset) != len(COMPANIES)
            or set(dataset["ticker"]) != set(COMPANIES)
        ):

            raise ValueError(
                "Incomplete historical company coverage."
            )

    quality_columns = [
        "ticker",
        "fiscal_year",
        "financial_data_status",
        "debt_data_quality_status",
        "source_warning_count",
    ]

    baseline = baseline.merge(
        kpis[quality_columns],
        on=["ticker", "fiscal_year"],
        how="left",
        validate="one_to_one",
    )

    if baseline[quality_columns].isna().any().any():

        raise ValueError(
            "Missing source quality metadata."
        )

    return baseline.sort_values(
        "ticker"
    ).reset_index(drop=True)


# ==================================================
# 5. VALIDATE FINANCIAL IDENTITIES
# ==================================================

def validate_financial_identities(record):

    identities = {

        "gross_profit_identity": (
            record["gross_profit"],
            record["revenue"]
            - record["cost_of_revenue"],
        ),

        "operating_income_identity": (
            record["operating_income"],
            record["gross_profit"]
            - record["operating_expenses"],
        ),

        "free_cash_flow_identity": (
            record["free_cash_flow"],
            record["operating_cash_flow"]
            - record["capital_expenditure"],
        ),

        "balance_sheet_identity": (
            record["total_assets"],
            record["total_liabilities"]
            + record["shareholders_equity"],
        ),
    }

    for name, values in identities.items():

        if not approximately_equal(*values):

            raise ValueError(
                f"Financial identity failed: {name}"
            )

    if record["revenue"] <= 0:

        raise ValueError(
            "Revenue must be positive."
        )

    for metric in (
        "cost_of_revenue",
        "operating_expenses",
        "capital_expenditure",
    ):

        if record[metric] < 0:

            raise ValueError(
                f"{metric} cannot be negative."
            )


# ==================================================
# 6. FINANCIAL SIMULATION ENGINE
# ==================================================

def simulate_financial_scenario(
    baseline,
    scenario_id,
    scenario,
):

    original = {
        metric: numeric_value(baseline[metric])
        for metric in FINANCIAL_METRICS
    }

    validate_financial_identities(original)

    if original["operating_cash_flow"] < 0:

        raise ValueError(
            "Current cash flow shock methodology "
            "requires nonnegative baseline operating "
            "cash flow."
        )

    revenue_shock = (
        scenario["revenue_decline_pct"] / 100
    )

    expense_shock = (
        scenario["operating_expense_increase_pct"]
        / 100
    )

    margin_shock = (
        scenario["gross_margin_compression_pp"]
        / 100
    )

    cash_flow_shock = (
        scenario["operating_cash_flow_reduction_pct"]
        / 100
    )

    baseline_margin = (
        original["gross_profit"]
        / original["revenue"]
    )

    stressed_margin = (
        baseline_margin - margin_shock
    )

    # Preserve the historical non-operating
    # and tax residual.

    net_income_residual = (
        original["net_income"]
        - original["operating_income"]
    )

    stressed = original.copy()

    if scenario_id != "ST000":

        stressed["revenue"] = (
            original["revenue"]
            * (1 - revenue_shock)
        )

        stressed["gross_profit"] = (
            stressed["revenue"]
            * stressed_margin
        )

        stressed["cost_of_revenue"] = (
            stressed["revenue"]
            - stressed["gross_profit"]
        )

        stressed["operating_expenses"] = (
            original["operating_expenses"]
            * (1 + expense_shock)
        )

        stressed["operating_income"] = (
            stressed["gross_profit"]
            - stressed["operating_expenses"]
        )

        stressed["net_income"] = (
            stressed["operating_income"]
            + net_income_residual
        )

        stressed["operating_cash_flow"] = (
            original["operating_cash_flow"]
            * (1 - cash_flow_shock)
        )

        stressed["free_cash_flow"] = (
            stressed["operating_cash_flow"]
            - stressed["capital_expenditure"]
        )

    validate_financial_identities(stressed)

    for metric in (
        FIXED_BALANCE_SHEET_METRICS
        + FIXED_CASH_FLOW_METRICS
    ):

        if stressed[metric] != original[metric]:

            raise ValueError(
                f"Fixed metric changed: {metric}"
            )

    if scenario_id == "ST000":

        if stressed != original:

            raise ValueError(
                "Baseline scenario changed source data."
            )

    record = {
        "ticker": baseline["ticker"],
        "company_name": baseline["company"],
        "fiscal_year": int(baseline["fiscal_year"]),
        "fiscal_year_end": baseline["fiscal_year_end"],
        "currency": baseline["currency"],
        "scenario_id": scenario_id,
        "scenario_name": scenario["name"],
        "scenario_group": scenario["group"],
        "stress_severity": scenario["severity"],
        "scenario_type": (
            "Historical Baseline"
            if scenario_id == "ST000"
            else "Hypothetical Stress"
        ),
    }

    for field in SHOCK_FIELDS:

        record[field] = scenario[field]

    record.update(stressed)

    record.update({

        "gross_margin_pct": (
            stressed["gross_profit"]
            / stressed["revenue"]
            * 100
        ),

        "operating_margin_pct": (
            stressed["operating_income"]
            / stressed["revenue"]
            * 100
        ),

        "net_margin_pct": (
            stressed["net_income"]
            / stressed["revenue"]
            * 100
        ),

        "free_cash_flow_margin_pct": (
            stressed["free_cash_flow"]
            / stressed["revenue"]
            * 100
        ),

        "financial_data_status": (
            baseline["financial_data_status"]
        ),

        "debt_data_quality_status": (
            baseline["debt_data_quality_status"]
        ),

        "source_warning_count": int(
            baseline["source_warning_count"]
        ),

        "balance_sheet_assumption": (
            "Historical balances held constant"
        ),

        "cash_flow_assumption": (
            "Independent operating cash flow shock"
        ),

        "stress_model_version": MODEL_VERSION,
    })

    return record


# ==================================================
# 7. GENERATE ALL SIMULATIONS
# ==================================================

def generate_simulations(baseline):

    records = []

    for company in baseline.to_dict("records"):

        for scenario_id, scenario in (
            STRESS_SCENARIOS.items()
        ):

            records.append(
                simulate_financial_scenario(
                    company,
                    scenario_id,
                    scenario,
                )
            )

    simulations = pd.DataFrame(records)

    if len(simulations) != EXPECTED_SIMULATION_COUNT:

        raise ValueError(
            "Unexpected simulation count."
        )

    if simulations.duplicated(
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
        simulations[
            ["ticker", "scenario_id"]
        ].itertuples(index=False, name=None)
    )

    if actual_keys != expected_keys:

        raise ValueError(
            "Incomplete company-scenario coverage."
        )

    return simulations.sort_values(
        ["ticker", "scenario_id"]
    ).reset_index(drop=True)


# ==================================================
# 8. FINANCIAL METRIC IMPACT REPORT
# ==================================================

def generate_financial_impact(simulations):

    baseline_lookup = {

        record["ticker"]: record

        for record in simulations[
            simulations["scenario_id"].eq("ST000")
        ].to_dict("records")
    }

    records = []

    for scenario in simulations.to_dict("records"):

        baseline = baseline_lookup[
            scenario["ticker"]
        ]

        for metric in FINANCIAL_METRICS:

            baseline_value = baseline[metric]

            stressed_value = scenario[metric]

            change = (
                stressed_value - baseline_value
            )

            if approximately_equal(
                baseline_value,
                stressed_value,
            ):

                direction = "Unchanged"

            elif change > 0:

                direction = "Increase"

            else:

                direction = "Decrease"

            records.append({

                "ticker": scenario["ticker"],

                "company_name": (
                    scenario["company_name"]
                ),

                "fiscal_year": (
                    scenario["fiscal_year"]
                ),

                "scenario_id": (
                    scenario["scenario_id"]
                ),

                "scenario_name": (
                    scenario["scenario_name"]
                ),

                "scenario_group": (
                    scenario["scenario_group"]
                ),

                "stress_severity": (
                    scenario["stress_severity"]
                ),

                "metric": metric,

                "metric_type": (
                    "Stress-sensitive"
                    if metric in STRESSED_FINANCIAL_METRICS
                    else "Fixed"
                ),

                "baseline_value": baseline_value,

                "stressed_value": stressed_value,

                "absolute_change": change,

                "percentage_change": (
                    calculate_percentage_change(
                        baseline_value,
                        stressed_value,
                    )
                ),

                "change_direction": direction,

                "unit": CURRENCY,

                "financial_data_status": (
                    scenario["financial_data_status"]
                ),

                "debt_data_quality_status": (
                    scenario["debt_data_quality_status"]
                ),

                "source_warning_count": (
                    scenario["source_warning_count"]
                ),

                "stress_model_version": MODEL_VERSION,
            })

    impact = pd.DataFrame(records)

    expected_count = (
        EXPECTED_SIMULATION_COUNT
        * len(FINANCIAL_METRICS)
    )

    if len(impact) != expected_count:

        raise ValueError(
            "Unexpected financial impact record count."
        )

    return impact


# ==================================================
# 9. SCENARIO PERFORMANCE SUMMARY
# ==================================================

def generate_scenario_summary(simulations):

    baseline_lookup = {

        record["ticker"]: record

        for record in simulations[
            simulations["scenario_id"].eq("ST000")
        ].to_dict("records")
    }

    records = []

    for scenario in simulations.to_dict("records"):

        baseline = baseline_lookup[
            scenario["ticker"]
        ]

        record = {

            "ticker": scenario["ticker"],

            "company_name": scenario["company_name"],

            "fiscal_year": scenario["fiscal_year"],

            "scenario_id": scenario["scenario_id"],

            "scenario_name": scenario["scenario_name"],

            "scenario_group": scenario["scenario_group"],

            "stress_severity": scenario["stress_severity"],
        }

        for metric in (
            "revenue",
            "gross_profit",
            "operating_income",
            "net_income",
            "operating_cash_flow",
            "free_cash_flow",
        ):

            record[f"baseline_{metric}"] = (
                baseline[metric]
            )

            record[f"stressed_{metric}"] = (
                scenario[metric]
            )

            record[f"{metric}_change"] = (
                scenario[metric]
                - baseline[metric]
            )

            record[f"{metric}_change_pct"] = (
                calculate_percentage_change(
                    baseline[metric],
                    scenario[metric],
                )
            )

        for margin in (
            "gross_margin_pct",
            "operating_margin_pct",
            "net_margin_pct",
            "free_cash_flow_margin_pct",
        ):

            record[f"baseline_{margin}"] = (
                baseline[margin]
            )

            record[f"stressed_{margin}"] = (
                scenario[margin]
            )

            record[f"{margin}_change_pp"] = (
                scenario[margin]
                - baseline[margin]
            )

        record.update({

            "operating_loss": (
                scenario["operating_income"] < 0
            ),

            "net_loss": (
                scenario["net_income"] < 0
            ),

            "negative_free_cash_flow": (
                scenario["free_cash_flow"] < 0
            ),

            "financial_data_status": (
                scenario["financial_data_status"]
            ),

            "debt_data_quality_status": (
                scenario["debt_data_quality_status"]
            ),

            "source_warning_count": (
                scenario["source_warning_count"]
            ),

            "stress_model_version": MODEL_VERSION,
        })

        records.append(record)

    return pd.DataFrame(records)


# ==================================================
# 10. SCENARIO DICTIONARY
# ==================================================

def generate_scenario_dictionary():

    records = []

    for scenario_id, scenario in (
        STRESS_SCENARIOS.items()
    ):

        records.append({

            "scenario_id": scenario_id,

            "scenario_name": scenario["name"],

            "scenario_group": scenario["group"],

            "stress_severity": scenario["severity"],

            **{
                field: scenario[field]
                for field in SHOCK_FIELDS
            },

            "description": scenario["description"],

            "stress_model_version": MODEL_VERSION,
        })

    return pd.DataFrame(records)


# ==================================================
# 11. SIMULATION POLICY REPORT
# ==================================================

def generate_policy_report():

    return pd.DataFrame([

        {
            "policy": policy,
            "description": description,
            "stress_model_version": MODEL_VERSION,
        }

        for policy, description in (
            SIMULATION_POLICIES.items()
        )

    ])


# ==================================================
# 12. MAIN EXECUTION
# ==================================================

def main():

    print("=" * 65)

    print("FINANCIAL STRESS SIMULATION ENGINE")

    print("=" * 65)

    validate_stress_configuration()

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    upstream = validate_upstream_reports()

    baseline = load_financial_data()

    simulations = generate_simulations(
        baseline
    )

    impact = generate_financial_impact(
        simulations
    )

    summary = generate_scenario_summary(
        simulations
    )

    dictionary = generate_scenario_dictionary()

    policies = generate_policy_report()

    reports = {

        "stress_scenario_dictionary.csv":
            dictionary,

        "stress_simulation_policies.csv":
            policies,

        "stress_source_validation.csv":
            upstream,

        "stress_baseline_financial_data.csv":
            baseline,

        "stressed_financial_statements.csv":
            simulations,

        "financial_stress_impact.csv":
            impact,

        "stress_scenario_summary.csv":
            summary,
    }

    print("\nGENERATED STRESS TESTING REPORTS")

    print("-" * 65)

    for filename, report in reports.items():

        report.to_csv(
            OUTPUT_DIR / filename,
            index=False,
        )

        print(
            f"{filename:<43}"
            f"{len(report):>6} records"
        )

    print("\nSIMULATION SUMMARY")

    print("-" * 65)

    print(
        f"Baseline fiscal year: {BASELINE_YEAR}"
    )

    print(
        f"Companies: {len(baseline)}"
    )

    print(
        f"Scenarios: {len(dictionary)}"
    )

    print(
        f"Total simulations: {len(simulations)}"
    )

    print(
        "Historical baseline simulations: "
        f"{simulations['scenario_id'].eq('ST000').sum()}"
    )

    print(
        "Hypothetical stress simulations: "
        f"{simulations['scenario_id'].ne('ST000').sum()}"
    )

    print(
        f"Financial metric positions: {len(impact)}"
    )

    print(
        "Missing simulated financial values: "
        f"{simulations[list(FINANCIAL_METRICS)].isna().sum().sum()}"
    )

    print(
        "Operating loss scenarios: "
        f"{summary['operating_loss'].sum()}"
    )

    print(
        "Net loss scenarios: "
        f"{summary['net_loss'].sum()}"
    )

    print(
        "Negative free cash flow scenarios: "
        f"{summary['negative_free_cash_flow'].sum()}"
    )

    print("\nSEVERE COMBINED STRESS RESULTS")

    print("-" * 65)

    severe = summary[
        summary["scenario_id"].eq("ST015")
    ].copy()

    display = pd.DataFrame({

        "Ticker": severe["ticker"],

        "Revenue ($B)": (
            severe["stressed_revenue"] / 1e9
        ),

        "Operating Income ($B)": (
            severe["stressed_operating_income"] / 1e9
        ),

        "Net Income ($B)": (
            severe["stressed_net_income"] / 1e9
        ),

        "Free Cash Flow ($B)": (
            severe["stressed_free_cash_flow"] / 1e9
        ),
    })

    print(
        display.round(2).to_string(index=False)
    )

    print("\nInternal simulation checks: PASSED")

    print(
        "Financial stress simulation: SUCCESSFUL"
    )

    print(
        "Note: Results are hypothetical sensitivities, "
        "not forecasts."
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
