
"""
Financial Stress Early Warning Impact Engine.

Reuses the historical financial warning engine
to evaluate hypothetical financial stress scenarios.

Compares each scenario against the historical
FY2025 baseline using actual FY2024 comparison data.
"""

from pathlib import Path
from math import isclose

import pandas as pd

from stress_config import (
    MODEL_VERSION,
    BASELINE_YEAR,
    COMPARISON_YEAR,
    COMPANIES,
    STRESS_SCENARIOS,
    EXPECTED_SIMULATION_COUNT,
    validate_stress_configuration,
)

from warning_config import (
    MODEL_VERSION as WARNING_MODEL_VERSION,
    WARNING_RULES,
    SEVERITY_LEVELS,
    validate_warning_configuration,
)

from scoring_config import (
    MODEL_VERSION as SCORING_MODEL_VERSION,
)

from detect_financial_warnings import (
    evaluate_warning_rule,
)

from classify_financial_risks import (
    classify_risk,
)


# ==================================================
# 1. FILE CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"

OUTPUT_DIR = DATA_DIR / "stress_testing"

STRESSED_KPI_FILE = (
    OUTPUT_DIR / "stressed_financial_kpis.csv"
)

STRESSED_SCORE_FILE = (
    OUTPUT_DIR / "stressed_financial_health_scores.csv"
)

HISTORICAL_KPI_FILE = (
    DATA_DIR / "kpi/financial_kpis.csv"
)

HISTORICAL_SCORE_FILE = (
    DATA_DIR / "scoring/financial_health_scores.csv"
)

HISTORICAL_WARNING_FILE = (
    DATA_DIR / "warnings/financial_warning_evaluations.csv"
)

HISTORICAL_RISK_FILE = (
    DATA_DIR / "warnings/company_risk_profiles.csv"
)

VALIDATION_FILES = (
    DATA_DIR / "warnings/warning_system_validation_report.csv",
    OUTPUT_DIR / "stress_baseline_kpi_reconciliation.csv",
    OUTPUT_DIR / "stress_baseline_score_reconciliation.csv",
)

EXPECTED_EVALUATION_COUNT = (
    EXPECTED_SIMULATION_COUNT * len(WARNING_RULES)
)

TOLERANCE = 1e-7


# ==================================================
# 2. GENERAL VALIDATION UTILITIES
# ==================================================

def values_match(first, second):

    if pd.isna(first) or pd.isna(second):
        return bool(
            pd.isna(first) and pd.isna(second)
        )

    if isinstance(first, str) or isinstance(second, str):
        return first == second

    return isclose(
        float(first),
        float(second),
        rel_tol=1e-12,
        abs_tol=TOLERANCE,
    )


def validate_unique_keys(data, keys, name):

    if data.duplicated(keys).any():

        raise ValueError(
            f"{name}: duplicate records."
        )


def validate_upstream_reports():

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

        if report["status"].eq("FAIL").any():

            raise ValueError(
                f"{path.name}: upstream validation failed."
            )

        if path.parent == OUTPUT_DIR:

            expected_count = (
                90
                if "kpi_reconciliation" in path.name
                else 72
            )

            if (
                len(report) != expected_count
                or not report["status"].eq("PASS").all()
            ):

                raise ValueError(
                    f"{path.name}: incomplete reconciliation."
                )


# ==================================================
# 3. LOAD HISTORICAL COMPARISON DATA
# ==================================================

def load_historical_comparison():

    kpis = pd.read_csv(
        HISTORICAL_KPI_FILE
    )

    scores = pd.read_csv(
        HISTORICAL_SCORE_FILE
    )

    keys = ["ticker", "fiscal_year"]

    validate_unique_keys(
        kpis, keys, "Historical KPIs"
    )

    validate_unique_keys(
        scores, keys, "Historical scores"
    )

    kpis = kpis[
        kpis["fiscal_year"].eq(COMPARISON_YEAR)
    ].copy()

    scores = scores[
        scores["fiscal_year"].eq(COMPARISON_YEAR)
    ].copy()

    if not scores["model_version"].eq(
        SCORING_MODEL_VERSION
    ).all():

        raise ValueError(
            "Historical scoring version mismatch."
        )

    columns = keys + [
        "financial_health_score",
        "health_classification",
        "score_status",
        "model_version",
    ]

    previous = kpis.merge(
        scores[columns],
        on=keys,
        how="left",
        validate="one_to_one",
    )

    if (
        len(previous) != len(COMPANIES)
        or set(previous["ticker"]) != set(COMPANIES)
    ):

        raise ValueError(
            "Incomplete historical comparison coverage."
        )

    if not previous["score_status"].eq(
        "Complete"
    ).all():

        raise ValueError(
            "Historical comparison scores must be complete."
        )

    previous["scoring_model_version"] = (
        previous["model_version"]
    )

    return {
        row["ticker"]: row
        for row in previous.to_dict("records")
    }


# ==================================================
# 4. LOAD STRESSED KPI AND SCORE DATA
# ==================================================

def load_stressed_inputs():

    kpis = pd.read_csv(
        STRESSED_KPI_FILE
    )

    scores = pd.read_csv(
        STRESSED_SCORE_FILE
    )

    keys = ["ticker", "scenario_id"]

    expected_keys = {
        (ticker, scenario_id)
        for ticker in COMPANIES
        for scenario_id in STRESS_SCENARIOS
    }

    for name, data in (
        ("Stressed KPIs", kpis),
        ("Stressed scores", scores),
    ):

        validate_unique_keys(data, keys, name)

        actual_keys = set(
            data[keys].itertuples(
                index=False, name=None
            )
        )

        if actual_keys != expected_keys:

            raise ValueError(
                f"{name}: incomplete scenario coverage."
            )

        if not data["fiscal_year"].eq(
            BASELINE_YEAR
        ).all():

            raise ValueError(
                f"{name}: invalid fiscal year."
            )

        if not data["stress_model_version"].eq(
            MODEL_VERSION
        ).all():

            raise ValueError(
                f"{name}: stress model version mismatch."
            )

    if not scores["scoring_model_version"].eq(
        SCORING_MODEL_VERSION
    ).all():

        raise ValueError(
            "Stressed scoring version mismatch."
        )

    columns = keys + [
        "financial_health_score",
        "health_classification",
        "score_status",
        "scoring_model_version",
    ]

    current = kpis.merge(
        scores[columns],
        on=keys,
        how="left",
        validate="one_to_one",
    )

    current["model_version"] = (
        current["scoring_model_version"]
    )

    if len(current) != EXPECTED_SIMULATION_COUNT:

        raise ValueError(
            "Unexpected merged scenario count."
        )

    return current


# ==================================================
# 5. SCENARIO METADATA
# ==================================================

def scenario_metadata(row):

    return {
        "ticker": row["ticker"],
        "company_name": row["company_name"],
        "fiscal_year": int(row["fiscal_year"]),
        "fiscal_year_end": row["fiscal_year_end"],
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
        "warning_model_version": WARNING_MODEL_VERSION,
        "scoring_model_version": SCORING_MODEL_VERSION,
    }


# ==================================================
# 6. GENERATE WARNING EVALUATIONS
# ==================================================

def generate_warning_evaluations(
    current,
    historical_lookup,
):

    records = []

    for row in current.to_dict("records"):

        previous = historical_lookup[
            row["ticker"]
        ]

        for rule_id, rule in WARNING_RULES.items():

            result = evaluate_warning_rule(
                rule_id,
                rule,
                row,
                previous,
            )

            records.append({
                **scenario_metadata(row),
                **result,
            })

    evaluations = pd.DataFrame(records)

    if len(evaluations) != EXPECTED_EVALUATION_COUNT:

        raise ValueError(
            "Unexpected warning evaluation count."
        )

    validate_unique_keys(
        evaluations,
        ["ticker", "scenario_id", "rule_id"],
        "Stress warning evaluations",
    )

    return evaluations.sort_values(
        ["ticker", "scenario_id", "rule_id"]
    ).reset_index(drop=True)


# ==================================================
# 7. BASELINE WARNING RECONCILIATION
# ==================================================

def reconcile_baseline_warnings(evaluations):

    historical = pd.read_csv(
        HISTORICAL_WARNING_FILE
    )

    historical = historical[
        historical["fiscal_year"].eq(BASELINE_YEAR)
    ].copy()

    baseline = evaluations[
        evaluations["scenario_id"].eq("ST000")
    ].copy()

    keys = ["ticker", "rule_id"]

    validate_unique_keys(
        historical, keys, "Historical warnings"
    )

    validate_unique_keys(
        baseline, keys, "Baseline warnings"
    )

    expected_keys = {
        (ticker, rule_id)
        for ticker in COMPANIES
        for rule_id in WARNING_RULES
    }

    for data in (historical, baseline):

        actual_keys = set(
            data[keys].itertuples(
                index=False, name=None
            )
        )

        if actual_keys != expected_keys:

            raise ValueError(
                "Incomplete baseline warning coverage."
            )

    if not historical["warning_model_version"].eq(
        WARNING_MODEL_VERSION
    ).all():

        raise ValueError(
            "Historical warning version mismatch."
        )

    historical_lookup = {
        (row["ticker"], row["rule_id"]): row
        for row in historical.to_dict("records")
    }

    fields = (
        "current_value",
        "previous_value",
        "evaluated_value",
        "evaluation_status",
        "risk_severity",
        "severity_score",
        "triggered",
    )

    records = []

    for row in baseline.to_dict("records"):

        original = historical_lookup[
            (row["ticker"], row["rule_id"])
        ]

        for field in fields:

            passed = values_match(
                original[field],
                row[field],
            )

            records.append({
                "ticker": row["ticker"],
                "fiscal_year": BASELINE_YEAR,
                "rule_id": row["rule_id"],
                "check_name": field,
                "historical_value": original[field],
                "recalculated_value": row[field],
                "status": "PASS" if passed else "FAIL",
                "stress_model_version": MODEL_VERSION,
                "warning_model_version": WARNING_MODEL_VERSION,
            })

    report = pd.DataFrame(records)

    if report["status"].eq("FAIL").any():

        print(
            report[
                report["status"].eq("FAIL")
            ].to_string(index=False)
        )

        raise ValueError(
            "Baseline warning reconciliation failed."
        )

    return report


# ==================================================
# 8. CLASSIFY WARNING IMPACT
# ==================================================

def classify_warning_impact(
    baseline_triggered,
    stressed_triggered,
):

    if (
        pd.isna(baseline_triggered)
        or pd.isna(stressed_triggered)
    ):

        return "Not Comparable"

    baseline_triggered = bool(
        baseline_triggered
    )

    stressed_triggered = bool(
        stressed_triggered
    )

    if baseline_triggered and stressed_triggered:
        return "Existing Warning Retained"

    if not baseline_triggered and stressed_triggered:
        return "Newly Triggered Warning"

    if baseline_triggered and not stressed_triggered:
        return "Warning No Longer Triggered"

    return "Remains Normal"


def generate_warning_impact(evaluations):

    baseline_lookup = {
        (row["ticker"], row["rule_id"]): row
        for row in evaluations[
            evaluations["scenario_id"].eq("ST000")
        ].to_dict("records")
    }

    records = []

    for row in evaluations.to_dict("records"):

        baseline = baseline_lookup[
            (row["ticker"], row["rule_id"])
        ]

        impact = classify_warning_impact(
            baseline["triggered"],
            row["triggered"],
        )

        first = baseline["evaluated_value"]

        second = row["evaluated_value"]

        change = (
            second - first
            if pd.notna(first) and pd.notna(second)
            else None
        )

        records.append({
            **row,
            "baseline_triggered": baseline["triggered"],
            "baseline_risk_severity": (
                baseline["risk_severity"]
            ),
            "baseline_evaluated_value": first,
            "stressed_evaluated_value": second,
            "evaluated_value_change": change,
            "warning_impact_status": impact,
        })

    return pd.DataFrame(records)


# ==================================================
# 9. SCENARIO RISK PROFILES
# ==================================================

def generate_scenario_risk_profiles(evaluations):

    records = []

    for (ticker, scenario_id), group in (
        evaluations.groupby(
            ["ticker", "scenario_id"],
            sort=True,
        )
    ):

        first = group.iloc[0].to_dict()

        profile = classify_risk(group)

        records.append({
            **scenario_metadata(first),
            **profile,
        })

    profiles = pd.DataFrame(records)

    if len(profiles) != EXPECTED_SIMULATION_COUNT:

        raise ValueError(
            "Unexpected scenario risk profile count."
        )

    return profiles


# ==================================================
# 10. BASELINE RISK RECONCILIATION
# ==================================================

def reconcile_baseline_risk_profiles(profiles):

    historical = pd.read_csv(
        HISTORICAL_RISK_FILE
    )

    historical = historical[
        historical["fiscal_year"].eq(BASELINE_YEAR)
    ]

    baseline = profiles[
        profiles["scenario_id"].eq("ST000")
    ]

    validate_unique_keys(
        historical,
        ["ticker"],
        "Historical risk profiles",
    )

    if set(historical["ticker"]) != set(COMPANIES):

        raise ValueError(
            "Incomplete historical risk profiles."
        )

    historical_lookup = {
        row["ticker"]: row
        for row in historical.to_dict("records")
    }

    fields = (
        "total_rules",
        "evaluated_rules",
        "triggered_warnings",
        "normal_evaluations",
        "unavailable_evaluations",
        "critical_warnings",
        "high_warnings",
        "medium_warnings",
        "low_warnings",
        "evaluation_coverage_pct",
        "warning_trigger_rate_pct",
        "risk_level",
        "risk_severity_score",
        "coverage_status",
    )

    records = []

    for row in baseline.to_dict("records"):

        original = historical_lookup[
            row["ticker"]
        ]

        for field in fields:

            passed = values_match(
                original[field],
                row[field],
            )

            records.append({
                "ticker": row["ticker"],
                "fiscal_year": BASELINE_YEAR,
                "check_name": field,
                "historical_value": original[field],
                "recalculated_value": row[field],
                "status": "PASS" if passed else "FAIL",
                "stress_model_version": MODEL_VERSION,
            })

    report = pd.DataFrame(records)

    if report["status"].eq("FAIL").any():

        print(
            report[
                report["status"].eq("FAIL")
            ].to_string(index=False)
        )

        raise ValueError(
            "Baseline risk reconciliation failed."
        )

    return report


# ==================================================
# 11. OVERALL RISK IMPACT
# ==================================================

def classify_risk_impact(baseline, stressed):

    if (
        baseline["coverage_status"] != "Complete"
        or stressed["coverage_status"] != "Complete"
    ):

        return "Not Comparable"

    first = SEVERITY_LEVELS.get(
        baseline["risk_level"]
    )

    second = SEVERITY_LEVELS.get(
        stressed["risk_level"]
    )

    if first is None or second is None:
        return "Not Comparable"

    if second > first:
        return "Deteriorated"

    if second < first:
        return "Improved"

    baseline_count = baseline[
        "triggered_warnings"
    ]

    stressed_count = stressed[
        "triggered_warnings"
    ]

    if stressed_count > baseline_count:
        return "Deteriorated"

    if stressed_count < baseline_count:
        return "Improved"

    return "Stable"


def generate_risk_impact(profiles, warning_impact):

    baseline_lookup = {
        row["ticker"]: row
        for row in profiles[
            profiles["scenario_id"].eq("ST000")
        ].to_dict("records")
    }

    impact_lookup = {
        key: group
        for key, group in warning_impact.groupby(
            ["ticker", "scenario_id"]
        )
    }

    records = []

    for row in profiles.to_dict("records"):

        baseline = baseline_lookup[
            row["ticker"]
        ]

        group = impact_lookup[
            (row["ticker"], row["scenario_id"])
        ]

        counts = group[
            "warning_impact_status"
        ].value_counts()

        new_warnings = int(
            counts.get("Newly Triggered Warning", 0)
        )

        retained = int(
            counts.get("Existing Warning Retained", 0)
        )

        no_longer_triggered = int(
            counts.get("Warning No Longer Triggered", 0)
        )

        remains_normal = int(
            counts.get("Remains Normal", 0)
        )

        not_comparable = int(
            counts.get("Not Comparable", 0)
        )

        comparable = (
            baseline["coverage_status"] == "Complete"
            and row["coverage_status"] == "Complete"
        )

        if comparable:

            expected = (
                baseline["triggered_warnings"]
                + new_warnings
                - no_longer_triggered
            )

            if expected != row["triggered_warnings"]:

                raise ValueError(
                    "Warning count reconciliation failed."
                )

            if (
                retained + new_warnings
                != row["triggered_warnings"]
            ):

                raise ValueError(
                    "Triggered warning count mismatch."
                )

        records.append({
            **row,
            "baseline_risk_level": baseline["risk_level"],
            "stressed_risk_level": row["risk_level"],
            "baseline_warning_count": (
                baseline["triggered_warnings"]
            ),
            "stressed_warning_count": (
                row["triggered_warnings"]
            ),
            "warning_count_change": (
                row["triggered_warnings"]
                - baseline["triggered_warnings"]
                if comparable else None
            ),
            "newly_triggered_warnings": new_warnings,
            "retained_warnings": retained,
            "warnings_no_longer_triggered": (
                no_longer_triggered
            ),
            "remaining_normal_rules": remains_normal,
            "not_comparable_rules": not_comparable,
            "risk_impact_status": classify_risk_impact(
                baseline, row
            ),
        })

    return pd.DataFrame(records)


# ==================================================
# 12. COMPANY WARNING IMPACT SUMMARY
# ==================================================

def generate_company_summary(risk_impact):

    records = []

    for ticker, group in risk_impact.groupby("ticker"):

        baseline = group[
            group["scenario_id"].eq("ST000")
        ].iloc[0]

        stress = group[
            group["scenario_id"].ne("ST000")
        ].copy()

        comparable = stress[
            stress["risk_impact_status"].ne(
                "Not Comparable"
            )
        ].copy()

        if comparable.empty:

            worst_scenario = None
            maximum_warnings = None
            maximum_new_warnings = None
            worst_risk_level = None

        else:

            comparable["severity_rank"] = (
                comparable["stressed_risk_level"]
                .map(SEVERITY_LEVELS)
            )

            worst = comparable.sort_values(
                [
                    "severity_rank",
                    "stressed_warning_count",
                    "scenario_id",
                ],
                ascending=[False, False, True],
            ).iloc[0]

            worst_scenario = worst["scenario_id"]

            worst_risk_level = worst[
                "stressed_risk_level"
            ]

            maximum_warnings = int(
                comparable["stressed_warning_count"].max()
            )

            maximum_new_warnings = int(
                comparable["newly_triggered_warnings"].max()
            )

        records.append({
            "ticker": ticker,
            "company_name": baseline["company_name"],
            "fiscal_year": BASELINE_YEAR,
            "baseline_risk_level": (
                baseline["baseline_risk_level"]
            ),
            "baseline_warning_count": (
                baseline["baseline_warning_count"]
            ),
            "stress_scenarios": len(stress),
            "comparable_scenarios": len(comparable),
            "maximum_warning_count": maximum_warnings,
            "maximum_new_warnings": maximum_new_warnings,
            "worst_risk_level": worst_risk_level,
            "worst_scenario_id": worst_scenario,
            "deteriorating_scenarios": int(
                stress["risk_impact_status"]
                .eq("Deteriorated").sum()
            ),
            "stable_scenarios": int(
                stress["risk_impact_status"]
                .eq("Stable").sum()
            ),
            "improving_scenarios": int(
                stress["risk_impact_status"]
                .eq("Improved").sum()
            ),
            "not_comparable_scenarios": int(
                stress["risk_impact_status"]
                .eq("Not Comparable").sum()
            ),
            "financial_data_status": (
                baseline["financial_data_status"]
            ),
            "source_warning_count": (
                baseline["source_warning_count"]
            ),
            "stress_model_version": MODEL_VERSION,
            "warning_model_version": WARNING_MODEL_VERSION,
        })

    return pd.DataFrame(records)


# ==================================================
# 13. MAIN EXECUTION
# ==================================================

def main():

    print("=" * 70)

    print("FINANCIAL STRESS EARLY WARNING IMPACT ENGINE")

    print("=" * 70)

    validate_stress_configuration()

    validate_warning_configuration()

    validate_upstream_reports()

    previous = load_historical_comparison()

    current = load_stressed_inputs()

    evaluations = generate_warning_evaluations(
        current,
        previous,
    )

    warning_reconciliation = (
        reconcile_baseline_warnings(evaluations)
    )

    warning_impact = generate_warning_impact(
        evaluations
    )

    profiles = generate_scenario_risk_profiles(
        evaluations
    )

    risk_reconciliation = (
        reconcile_baseline_risk_profiles(profiles)
    )

    risk_impact = generate_risk_impact(
        profiles,
        warning_impact,
    )

    company_summary = generate_company_summary(
        risk_impact
    )

    triggered = evaluations[
        evaluations["triggered"].eq(True)
    ].copy()

    newly_triggered = warning_impact[
        warning_impact["warning_impact_status"].eq(
            "Newly Triggered Warning"
        )
    ].copy()

    no_longer_triggered = warning_impact[
        warning_impact["warning_impact_status"].eq(
            "Warning No Longer Triggered"
        )
    ].copy()

    severe = risk_impact[
        risk_impact["scenario_id"].eq("ST015")
    ].copy()

    if (
        len(warning_impact) != EXPECTED_EVALUATION_COUNT
        or len(risk_impact) != EXPECTED_SIMULATION_COUNT
        or len(company_summary) != len(COMPANIES)
        or len(warning_reconciliation) != 357
        or len(risk_reconciliation) != 42
        or len(severe) != len(COMPANIES)
    ):

        raise ValueError(
            "Unexpected warning report record counts."
        )

    reports = {
        "stress_warning_evaluations.csv":
            evaluations,

        "stress_triggered_warnings.csv":
            triggered,

        "stress_warning_impact.csv":
            warning_impact,

        "stress_newly_triggered_warnings.csv":
            newly_triggered,

        "stress_warnings_no_longer_triggered.csv":
            no_longer_triggered,

        "stress_scenario_risk_profiles.csv":
            profiles,

        "stress_risk_impact.csv":
            risk_impact,

        "stress_baseline_warning_reconciliation.csv":
            warning_reconciliation,

        "stress_baseline_risk_reconciliation.csv":
            risk_reconciliation,

        "stress_company_warning_summary.csv":
            company_summary,

        "stress_severe_risk_comparison.csv":
            severe,
    }

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("\nGENERATED EARLY WARNING REPORTS")

    print("-" * 70)

    for filename, report in reports.items():

        report.to_csv(
            OUTPUT_DIR / filename,
            index=False,
        )

        print(
            f"{filename:<48}"
            f"{len(report):>6} records"
        )

    print("\nWARNING EVALUATION SUMMARY")

    print("-" * 70)

    print(
        f"Company-scenario simulations: {len(profiles)}"
    )

    print(
        f"Warning rules per simulation: {len(WARNING_RULES)}"
    )

    print(
        f"Total warning evaluations: {len(evaluations)}"
    )

    print(
        "Evaluated rules: "
        f"{evaluations['triggered'].notna().sum()}"
    )

    print(
        "Unavailable evaluations: "
        f"{evaluations['triggered'].isna().sum()}"
    )

    print(
        f"Triggered warning observations: {len(triggered)}"
    )

    print(
        f"Newly triggered warning observations: "
        f"{len(newly_triggered)}"
    )

    print(
        f"Warnings no longer triggered: "
        f"{len(no_longer_triggered)}"
    )

    print(
        "Baseline reconciliation checks: "
        f"{len(warning_reconciliation) + len(risk_reconciliation)}"
    )

    print("Baseline reconciliation failures: 0")

    print("\nWARNING IMPACT CLASSIFICATION")

    print("-" * 70)

    print(
        warning_impact["warning_impact_status"]
        .value_counts()
        .to_string()
    )

    print("\nSCENARIO RISK IMPACT CLASSIFICATION")

    print("-" * 70)

    print(
        risk_impact["risk_impact_status"]
        .value_counts()
        .to_string()
    )

    print("\nSEVERE COMBINED STRESS RISK COMPARISON")

    print("-" * 70)

    columns = [
        "ticker",
        "baseline_risk_level",
        "stressed_risk_level",
        "baseline_warning_count",
        "stressed_warning_count",
        "newly_triggered_warnings",
        "risk_impact_status",
    ]

    print(
        severe[columns].to_string(index=False)
    )

    print("\nSEVERE COMBINED STRESS ACTIVE WARNINGS")

    print("-" * 70)

    severe_warnings = warning_impact[
        warning_impact["scenario_id"].eq("ST015")
        & warning_impact["triggered"].eq(True)
    ]

    print(
        severe_warnings[[
            "ticker",
            "rule_id",
            "rule_name",
            "risk_severity",
            "warning_impact_status",
        ]].to_string(index=False)
    )

    print("\nBaseline warning reconciliation: PASSED")

    print("Baseline risk reconciliation: PASSED")

    print(
        "Financial stress warning analysis: SUCCESSFUL"
    )

    print(
        "Note: Warning observations are hypothetical "
        "scenario results, not future predictions."
    )

    print(
        "Historical balance sheet values remain fixed."
    )

    print(
        "A warning no longer triggering does not "
        "establish that the underlying risk is resolved."
    )

    print(
        "Existing source data warnings remain visible."
    )

    print("=" * 70)


if __name__ == "__main__":
    main()
