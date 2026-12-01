
"""
Stressed Financial KPI Calculation Engine.

Reuses the existing financial KPI calculation engine
to evaluate historical baseline and hypothetical
financial stress scenarios.
"""

from pathlib import Path
from math import isclose, isfinite

import pandas as pd

from stress_config import (
    MODEL_VERSION,
    BASELINE_YEAR,
    COMPARISON_YEAR,
    COMPANIES,
    STRESS_SCENARIOS,
    EXPECTED_SIMULATION_COUNT,
    IMPACT_KPIS,
    EXCLUDED_DEBT_KPIS,
    validate_stress_configuration,
)

from kpi_config import (
    START_YEAR,
    KPI_COLUMNS,
    KPI_DEFINITIONS,
)

from calculate_financial_kpis import (
    calculate_company_year_kpis,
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

SIMULATION_FILE = (
    OUTPUT_DIR / "stressed_financial_statements.csv"
)

VALIDATION_FILE = (
    DATA_DIR / "kpi/kpi_validation_report.csv"
)

ABSOLUTE_TOLERANCE = 1e-7

RELATIVE_TOLERANCE = 1e-12


# ==================================================
# 2. NUMERIC UTILITIES
# ==================================================

def numeric_or_none(value):

    if value is None or pd.isna(value):
        return None

    value = float(value)

    if not isfinite(value):
        raise ValueError(
            "Nonfinite KPI value."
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
        rel_tol=RELATIVE_TOLERANCE,
        abs_tol=ABSOLUTE_TOLERANCE,
    )


def percentage_change(baseline, stressed):

    baseline = numeric_or_none(baseline)
    stressed = numeric_or_none(stressed)

    if (
        baseline is None
        or stressed is None
        or baseline <= 0
    ):
        return None

    return (
        (stressed - baseline)
        / baseline
        * 100
    )


# ==================================================
# 3. LOAD INPUT DATA
# ==================================================

def load_inputs():

    for path in (
        FINANCIAL_FILE,
        KPI_FILE,
        SIMULATION_FILE,
        VALIDATION_FILE,
    ):

        if not path.exists():
            raise FileNotFoundError(path.name)

    validation = pd.read_csv(
        VALIDATION_FILE
    )

    if validation.empty:
        raise ValueError(
            "KPI validation report is empty."
        )

    if not validation["status"].isin(
        ["PASS", "WARNING", "FAIL"]
    ).all():

        raise ValueError(
            "Invalid upstream validation status."
        )

    if validation["status"].eq("FAIL").any():

        raise ValueError(
            "Upstream KPI validation failed."
        )

    financial = pd.read_csv(
        FINANCIAL_FILE
    )

    historical_kpis = pd.read_csv(
        KPI_FILE
    )

    simulations = pd.read_csv(
        SIMULATION_FILE
    )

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

    if financial.duplicated(
        ["ticker", "fiscal_year"]
    ).any():

        raise ValueError(
            "Duplicate historical financial records."
        )

    if historical_kpis.duplicated(
        ["ticker", "fiscal_year"]
    ).any():

        raise ValueError(
            "Duplicate historical KPI records."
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
            "Incomplete simulation coverage."
        )

    if not simulations["fiscal_year"].eq(
        BASELINE_YEAR
    ).all():

        raise ValueError(
            "Unexpected simulation fiscal year."
        )

    if not simulations["stress_model_version"].eq(
        MODEL_VERSION
    ).all():

        raise ValueError(
            "Stress model version mismatch."
        )

    historical_lookup = {

        (
            record["ticker"],
            int(record["fiscal_year"]),
        ): record

        for record in financial.to_dict("records")
    }

    baseline_kpis = historical_kpis[
        historical_kpis["fiscal_year"].eq(
            BASELINE_YEAR
        )
    ]

    if (
        len(baseline_kpis) != len(COMPANIES)
        or set(baseline_kpis["ticker"]) != set(COMPANIES)
    ):

        raise ValueError(
            "Incomplete baseline KPI coverage."
        )

    baseline_lookup = {

        record["ticker"]: record

        for record in baseline_kpis.to_dict("records")
    }

    for ticker in COMPANIES:

        for year in (
            START_YEAR,
            COMPARISON_YEAR,
            BASELINE_YEAR,
        ):

            if (ticker, year) not in historical_lookup:

                raise ValueError(
                    f"Missing historical data: "
                    f"{ticker}, FY{year}"
                )

    return (
        simulations,
        historical_lookup,
        baseline_lookup,
    )


# ==================================================
# 4. CALCULATE SCENARIO KPIS
# ==================================================

def calculate_scenario_kpis(
    scenario,
    previous,
    beginning,
):

    current = scenario.copy()

    # Support the historical source naming convention.
    current["company"] = current["company_name"]

    calculated = calculate_company_year_kpis(
        current,
        previous,
        beginning,
    )

    missing_keys = set(KPI_COLUMNS).difference(
        calculated
    )

    if missing_keys:

        raise ValueError(
            f"Missing calculated KPIs: "
            f"{sorted(missing_keys)}"
        )

    record = {

        "ticker": scenario["ticker"],

        "company_name": scenario["company_name"],

        "fiscal_year": int(
            scenario["fiscal_year"]
        ),

        "fiscal_year_end": scenario["fiscal_year_end"],

        "currency": scenario["currency"],

        "scenario_id": scenario["scenario_id"],

        "scenario_name": scenario["scenario_name"],

        "scenario_group": scenario["scenario_group"],

        "stress_severity": scenario["stress_severity"],

        "scenario_type": scenario["scenario_type"],
    }

    for kpi in KPI_COLUMNS:

        record[kpi] = numeric_or_none(
            calculated[kpi]
        )

    record.update({

        "financial_data_status": (
            scenario["financial_data_status"]
        ),

        "debt_data_quality_status": (
            scenario["debt_data_quality_status"]
        ),

        "source_warning_count": int(
            scenario["source_warning_count"]
        ),

        "balance_sheet_assumption": (
            "Historical balances held constant"
        ),

        "historical_comparison_year": (
            COMPARISON_YEAR
        ),

        "stress_model_version": MODEL_VERSION,
    })

    return record


def generate_stressed_kpis(
    simulations,
    historical_lookup,
):

    records = []

    for scenario in simulations.to_dict("records"):

        ticker = scenario["ticker"]

        previous = historical_lookup[
            (ticker, COMPARISON_YEAR)
        ]

        beginning = historical_lookup[
            (ticker, START_YEAR)
        ]

        records.append(
            calculate_scenario_kpis(
                scenario,
                previous,
                beginning,
            )
        )

    result = pd.DataFrame(records)

    if len(result) != EXPECTED_SIMULATION_COUNT:

        raise ValueError(
            "Unexpected stressed KPI record count."
        )

    if result.duplicated(
        ["ticker", "scenario_id"]
    ).any():

        raise ValueError(
            "Duplicate stressed KPI records."
        )

    return result.sort_values(
        ["ticker", "scenario_id"]
    ).reset_index(drop=True)


# ==================================================
# 5. BASELINE KPI RECONCILIATION
# ==================================================

def reconcile_baseline_kpis(
    stressed_kpis,
    historical_baseline,
):

    records = []

    baseline = stressed_kpis[
        stressed_kpis["scenario_id"].eq("ST000")
    ]

    for row in baseline.to_dict("records"):

        ticker = row["ticker"]

        historical = historical_baseline[ticker]

        for kpi in KPI_COLUMNS:

            expected = numeric_or_none(
                historical[kpi]
            )

            actual = numeric_or_none(
                row[kpi]
            )

            passed = values_match(
                expected,
                actual,
            )

            difference = (
                actual - expected
                if actual is not None
                and expected is not None
                else None
            )

            records.append({

                "ticker": ticker,

                "fiscal_year": BASELINE_YEAR,

                "kpi_key": kpi,

                "historical_value": expected,

                "recalculated_value": actual,

                "difference": difference,

                "status": (
                    "PASS" if passed else "FAIL"
                ),

                "stress_model_version": MODEL_VERSION,
            })

    report = pd.DataFrame(records)

    if report["status"].eq("FAIL").any():

        failures = report[
            report["status"].eq("FAIL")
        ]

        print(
            failures.to_string(index=False)
        )

        raise ValueError(
            "Baseline KPI reconciliation failed."
        )

    return report


# ==================================================
# 6. KPI IMPACT ANALYSIS
# ==================================================

def generate_kpi_impact(stressed_kpis):

    baseline_lookup = {

        record["ticker"]: record

        for record in stressed_kpis[
            stressed_kpis["scenario_id"].eq("ST000")
        ].to_dict("records")
    }

    records = []

    for scenario in stressed_kpis.to_dict("records"):

        baseline = baseline_lookup[
            scenario["ticker"]
        ]

        for kpi in IMPACT_KPIS:

            definition = KPI_DEFINITIONS[kpi]

            baseline_value = numeric_or_none(
                baseline[kpi]
            )

            stressed_value = numeric_or_none(
                scenario[kpi]
            )

            if (
                baseline_value is None
                or stressed_value is None
            ):

                change = None

                direction = "Not Available"

                impact_status = "Insufficient Data"

            else:

                change = (
                    stressed_value - baseline_value
                )

                if values_match(
                    baseline_value,
                    stressed_value,
                ):

                    direction = "Unchanged"

                elif change > 0:

                    direction = "Increase"

                else:

                    direction = "Decrease"

                preference = definition["direction"]

                if direction == "Unchanged":

                    impact_status = "Unchanged"

                elif preference == "higher_preferred":

                    impact_status = (
                        "Favorable"
                        if change > 0
                        else "Adverse"
                    )

                elif preference == "lower_preferred":

                    impact_status = (
                        "Favorable"
                        if change < 0
                        else "Adverse"
                    )

                else:

                    impact_status = "Context Dependent"

            unit = definition["unit"]

            change_unit = (
                "Percentage Points"
                if unit == "Percentage"
                else unit
            )

            records.append({

                "ticker": scenario["ticker"],

                "company_name": scenario["company_name"],

                "fiscal_year": BASELINE_YEAR,

                "scenario_id": scenario["scenario_id"],

                "scenario_name": scenario["scenario_name"],

                "scenario_group": scenario["scenario_group"],

                "stress_severity": scenario["stress_severity"],

                "kpi_key": kpi,

                "kpi_name": definition["name"],

                "category": definition["category"],

                "unit": unit,

                "baseline_value": baseline_value,

                "stressed_value": stressed_value,

                "absolute_change": change,

                "change_unit": change_unit,

                "relative_change_pct": percentage_change(
                    baseline_value,
                    stressed_value,
                ),

                "change_direction": direction,

                "preferred_direction": definition["direction"],

                "impact_status": impact_status,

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
        * len(IMPACT_KPIS)
    )

    if len(impact) != expected_count:

        raise ValueError(
            "Unexpected KPI impact record count."
        )

    return impact


# ==================================================
# 7. KPI CALCULATION SUMMARY
# ==================================================

def generate_calculation_summary(stressed_kpis):

    records = []

    for kpi in KPI_COLUMNS:

        definition = KPI_DEFINITIONS[kpi]

        total = len(stressed_kpis)

        populated = int(
            stressed_kpis[kpi].notna().sum()
        )

        missing = total - populated

        records.append({

            "kpi_key": kpi,

            "kpi_name": definition["name"],

            "category": definition["category"],

            "unit": definition["unit"],

            "total_positions": total,

            "calculated_values": populated,

            "missing_values": missing,

            "availability_pct": (
                populated / total * 100
            ),

            "selected_for_impact_analysis": (
                kpi in IMPACT_KPIS
            ),

            "debt_sensitive": (
                kpi in EXCLUDED_DEBT_KPIS
            ),

            "calculation_status": (
                "Complete"
                if missing == 0
                else "Review Required"
            ),

            "stress_model_version": MODEL_VERSION,
        })

    return pd.DataFrame(records)


# ==================================================
# 8. KPI DATA QUALITY REPORT
# ==================================================

def generate_data_quality(stressed_kpis):

    records = []

    for scenario in stressed_kpis.to_dict("records"):

        for kpi in KPI_COLUMNS:

            value = numeric_or_none(
                scenario[kpi]
            )

            if value is None:

                records.append({

                    "ticker": scenario["ticker"],

                    "fiscal_year": BASELINE_YEAR,

                    "scenario_id": scenario["scenario_id"],

                    "kpi_key": kpi,

                    "issue_type": "MISSING_KPI",

                    "status": "WARNING",

                    "details": (
                        "KPI unavailable under the existing "
                        "calculation rules. Missing values "
                        "are not replaced with zero."
                    ),

                    "stress_model_version": MODEL_VERSION,
                })

            if kpi in EXCLUDED_DEBT_KPIS:

                records.append({

                    "ticker": scenario["ticker"],

                    "fiscal_year": BASELINE_YEAR,

                    "scenario_id": scenario["scenario_id"],

                    "kpi_key": kpi,

                    "issue_type": "DEBT_SOURCE_QUALITY",

                    "status": "WARNING",

                    "details": (
                        scenario["debt_data_quality_status"]
                        + ". Excluded from selected "
                        "stress impact KPIs."
                    ),

                    "stress_model_version": MODEL_VERSION,
                })

        records.append({

            "ticker": scenario["ticker"],

            "fiscal_year": BASELINE_YEAR,

            "scenario_id": scenario["scenario_id"],

            "kpi_key": "MODEL_ASSUMPTION",

            "issue_type": "STATIC_BALANCE_SHEET",

            "status": "INFORMATION",

            "details": (
                "Balance sheet metrics are held constant. "
                "Ratios using assets, liabilities or equity "
                "are conditional on historical balances."
            ),

            "stress_model_version": MODEL_VERSION,
        })

    return pd.DataFrame(records)


# ==================================================
# 9. SCENARIO KPI IMPACT SUMMARY
# ==================================================

def generate_impact_summary(impact):

    records = []

    for (ticker, scenario_id), group in impact.groupby(
        ["ticker", "scenario_id"],
        sort=True,
    ):

        counts = group["impact_status"].value_counts()

        first = group.iloc[0]

        records.append({

            "ticker": ticker,

            "company_name": first["company_name"],

            "fiscal_year": BASELINE_YEAR,

            "scenario_id": scenario_id,

            "scenario_name": first["scenario_name"],

            "scenario_group": first["scenario_group"],

            "stress_severity": first["stress_severity"],

            "total_impact_kpis": len(group),

            "favorable_kpis": int(
                counts.get("Favorable", 0)
            ),

            "adverse_kpis": int(
                counts.get("Adverse", 0)
            ),

            "unchanged_kpis": int(
                counts.get("Unchanged", 0)
            ),

            "context_dependent_kpis": int(
                counts.get("Context Dependent", 0)
            ),

            "unavailable_kpis": int(
                counts.get("Insufficient Data", 0)
            ),

            "financial_data_status": (
                first["financial_data_status"]
            ),

            "source_warning_count": int(
                first["source_warning_count"]
            ),

            "stress_model_version": MODEL_VERSION,
        })

    return pd.DataFrame(records)


# ==================================================
# 10. MAIN EXECUTION
# ==================================================

def main():

    print("=" * 65)

    print("STRESSED FINANCIAL KPI CALCULATION ENGINE")

    print("=" * 65)

    validate_stress_configuration()

    (
        simulations,
        historical_lookup,
        historical_baseline,
    ) = load_inputs()

    stressed_kpis = generate_stressed_kpis(
        simulations,
        historical_lookup,
    )

    reconciliation = reconcile_baseline_kpis(
        stressed_kpis,
        historical_baseline,
    )

    impact = generate_kpi_impact(
        stressed_kpis
    )

    summary = generate_calculation_summary(
        stressed_kpis
    )

    quality = generate_data_quality(
        stressed_kpis
    )

    impact_summary = generate_impact_summary(
        impact
    )

    reports = {

        "stressed_financial_kpis.csv":
            stressed_kpis,

        "stress_baseline_kpi_reconciliation.csv":
            reconciliation,

        "stress_kpi_impact.csv":
            impact,

        "stress_kpi_calculation_summary.csv":
            summary,

        "stress_kpi_data_quality.csv":
            quality,

        "stress_kpi_impact_summary.csv":
            impact_summary,
    }

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("\nGENERATED KPI REPORTS")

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

    total_positions = (
        len(stressed_kpis)
        * len(KPI_COLUMNS)
    )

    missing_positions = int(
        stressed_kpis[list(KPI_COLUMNS)]
        .isna().sum().sum()
    )

    print("\nKPI CALCULATION SUMMARY")

    print("-" * 65)

    print(
        f"Company-scenario simulations: "
        f"{len(stressed_kpis)}"
    )

    print(
        f"KPIs per simulation: {len(KPI_COLUMNS)}"
    )

    print(
        f"Total KPI positions: {total_positions}"
    )

    print(
        f"Calculated KPI values: "
        f"{total_positions - missing_positions}"
    )

    print(
        f"Missing KPI values: {missing_positions}"
    )

    print(
        f"Baseline reconciliation checks: "
        f"{len(reconciliation)}"
    )

    print(
        f"Baseline reconciliation failures: "
        f"{reconciliation['status'].eq('FAIL').sum()}"
    )

    print(
        f"KPI impact records: {len(impact)}"
    )

    print("\nKPI IMPACT CLASSIFICATION")

    print("-" * 65)

    print(
        impact["impact_status"]
        .value_counts()
        .to_string()
    )

    print("\nSEVERE COMBINED STRESS KPIS")

    print("-" * 65)

    severe = stressed_kpis[
        stressed_kpis["scenario_id"].eq("ST015")
    ]

    display = severe[[
        "ticker",
        "revenue_growth_yoy",
        "operating_profit_margin",
        "net_profit_margin",
        "current_ratio",
        "free_cash_flow_margin",
        "cash_conversion_ratio",
    ]].copy()

    display.columns = [
        "Ticker",
        "Revenue Growth %",
        "Operating Margin %",
        "Net Margin %",
        "Current Ratio",
        "FCF Margin %",
        "Cash Conversion",
    ]

    print(
        display.round(2).to_string(index=False)
    )

    print("\nBaseline KPI reconciliation: PASSED")

    print(
        "Stressed financial KPI calculation: SUCCESSFUL"
    )

    print(
        "Note: Historical balance sheet values "
        "remain fixed."
    )

    print(
        "KPI direction labels are descriptive, "
        "not independent risk assessments."
    )

    print(
        "Existing source data warnings remain visible."
    )

    print("=" * 65)


if __name__ == "__main__":
    main()
