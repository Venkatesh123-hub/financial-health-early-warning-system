
"""
Financial Early Warning Detection Engine.

Evaluates configurable financial risk rules using
historical financial KPIs and financial health scores.

This is an analytical screening system, not a
validated bankruptcy prediction model.
"""

from pathlib import Path
import math
import operator

import numpy as np
import pandas as pd

from warning_config import (
    MODEL_VERSION,
    COMPANIES,
    START_YEAR,
    END_YEAR,
    WARNING_RULES,
    SEVERITY_LEVELS,
    NOT_EVALUATED,
    validate_warning_configuration,
)


# ==================================================
# 1. FILE CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

KPI_FILE = (
    BASE_DIR / "data/kpi/financial_kpis.csv"
)

HEALTH_SCORE_FILE = (
    BASE_DIR / "data/scoring/financial_health_scores.csv"
)

KPI_VALIDATION_FILE = (
    BASE_DIR / "data/kpi/kpi_validation_report.csv"
)

HEALTH_VALIDATION_FILE = (
    BASE_DIR / "data/scoring/health_score_validation_report.csv"
)

OUTPUT_DIR = BASE_DIR / "data/warnings"

OPERATORS = {
    "lt": operator.lt,
    "le": operator.le,
    "gt": operator.gt,
    "ge": operator.ge,
}

OPERATOR_LABELS = {
    "lt": "<",
    "le": "<=",
    "gt": ">",
    "ge": ">=",
}


# ==================================================
# 2. INPUT VALIDATION
# ==================================================

def validate_upstream_reports():

    for path in (
        KPI_VALIDATION_FILE,
        HEALTH_VALIDATION_FILE,
    ):

        report = pd.read_csv(path)

        if report.empty:
            raise ValueError(
                f"Empty validation report: {path.name}"
            )

        if "status" not in report.columns:
            raise ValueError(
                f"Missing validation status: {path.name}"
            )

        if not report["status"].isin(
            ["PASS", "WARNING", "FAIL"]
        ).all():
            raise ValueError(
                f"Invalid validation status: {path.name}"
            )

        failures = (
            report["status"] == "FAIL"
        ).sum()

        if failures > 0:
            raise ValueError(
                f"{path.name} contains "
                f"{failures} failed checks."
            )

        print(
            f"Validated upstream report: {path.name}"
        )


def validate_company_years(data, name):

    keys = ["ticker", "fiscal_year"]

    if data.duplicated(keys).any():
        raise ValueError(
            f"Duplicate company-year records in {name}."
        )

    expected = {
        (ticker, year)
        for ticker in COMPANIES
        for year in range(START_YEAR, END_YEAR + 1)
    }

    actual = set(
        zip(data["ticker"], data["fiscal_year"])
    )

    if actual != expected:
        raise ValueError(
            f"Unexpected company-year coverage in {name}."
        )


def load_financial_inputs():

    validate_upstream_reports()

    kpis = pd.read_csv(KPI_FILE)

    scores = pd.read_csv(HEALTH_SCORE_FILE)

    validate_company_years(kpis, "Financial KPIs")

    validate_company_years(scores, "Health Scores")

    required_kpis = {
        rule["metric"]
        for rule in WARNING_RULES.values()
        if rule["metric"] != "financial_health_score"
    }

    required_kpi_columns = required_kpis | {
        "ticker",
        "company_name",
        "fiscal_year",
        "fiscal_year_end",
        "financial_data_status",
        "debt_data_quality_status",
        "source_warning_count",
    }

    missing = required_kpi_columns - set(kpis.columns)

    if missing:
        raise ValueError(
            f"Missing KPI columns: {sorted(missing)}"
        )

    score_columns = [
        "ticker",
        "fiscal_year",
        "fiscal_year_end",
        "financial_health_score",
        "health_classification",
        "score_status",
        "model_version",
    ]

    missing = set(score_columns) - set(scores.columns)

    if missing:
        raise ValueError(
            f"Missing score columns: {sorted(missing)}"
        )

    score_data = scores[score_columns].rename(
        columns={
            "model_version": "scoring_model_version",
            "fiscal_year_end": "score_fiscal_year_end",
        }
    )

    data = kpis.merge(
        score_data,
        on=["ticker", "fiscal_year"],
        how="inner",
        validate="one_to_one",
    )

    if not (
        data["fiscal_year_end"]
        == data["score_fiscal_year_end"]
    ).all():
        raise ValueError(
            "Financial period mismatch between inputs."
        )

    for metric in required_kpis | {
        "financial_health_score"
    }:

        data[metric] = pd.to_numeric(
            data[metric],
            errors="raise",
        )

        available = data[metric].dropna()

        if not np.isfinite(available).all():
            raise ValueError(
                f"Non-finite values in {metric}."
            )

    available_scores = (
        data["financial_health_score"].dropna()
    )

    if not available_scores.between(0, 100).all():
        raise ValueError(
            "Health scores outside the valid range."
        )

    validate_company_years(data, "Merged Inputs")

    return data.sort_values(
        ["ticker", "fiscal_year"]
    ).reset_index(drop=True)


# ==================================================
# 3. SAFE NUMERIC OPERATIONS
# ==================================================

def get_numeric_value(value):

    if value is None or pd.isna(value):
        return None

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(
            "Non-finite financial value."
        )

    return value


def calculate_comparison_value(
    current_value,
    previous_value,
    comparison,
):

    current = get_numeric_value(current_value)

    if current is None:
        return None, "Current metric is unavailable."

    if comparison == "current":
        return current, "Current-period evaluation."

    previous = get_numeric_value(previous_value)

    if previous is None:
        return None, "Previous metric is unavailable."

    if comparison == "absolute_change":

        return (
            current - previous,
            "Absolute change from previous fiscal year.",
        )

    if comparison == "relative_change_pct":

        if previous <= 0:
            return (
                None,
                "Previous value must be positive "
                "for relative change calculations.",
            )

        return (
            ((current - previous) / previous) * 100,
            "Relative change from previous fiscal year.",
        )

    raise ValueError(
        f"Unknown comparison type: {comparison}"
    )


# ==================================================
# 4. INDIVIDUAL RULE EVALUATION
# ==================================================

def evaluate_warning_rule(
    rule_id,
    rule,
    current,
    previous=None,
):

    metric = rule["metric"]

    current_value = get_numeric_value(
        current.get(metric)
    )

    previous_value = None

    if previous is not None:

        if (
            previous["ticker"] != current["ticker"]
            or previous["fiscal_year"]
            != current["fiscal_year"] - 1
        ):
            raise ValueError(
                "Invalid previous-period record."
            )

        previous_value = get_numeric_value(
            previous.get(metric)
        )

    result = {
        "rule_id": rule_id,
        "rule_name": rule["name"],
        "risk_category": rule["category"],
        "metric": metric,
        "comparison_type": rule["comparison"],
        "operator": rule["operator"],
        "threshold": rule["threshold"],
        "unit": rule["unit"],
        "current_value": current_value,
        "previous_value": previous_value,
        "evaluated_value": None,
        "configured_severity": rule["severity"],
        "evaluation_status": NOT_EVALUATED,
        "risk_severity": NOT_EVALUATED,
        "severity_score": None,
        "triggered": None,
        "description": rule["description"],
        "evidence": "",
        "recommendation": "",
    }

    # Financial health rules require complete scores.

    if metric == "financial_health_score":

        if current.get("score_status") != "Complete":

            result["evidence"] = (
                "Current financial health score "
                "is not complete."
            )

            return result

        if rule["requires_previous_year"]:

            if previous is None:

                result["evidence"] = (
                    "Previous fiscal year is unavailable."
                )

                return result

            if previous.get("score_status") != "Complete":

                result["evidence"] = (
                    "Previous financial health score "
                    "is not complete."
                )

                return result

            current_version = current.get(
                "scoring_model_version"
            )

            previous_version = previous.get(
                "scoring_model_version"
            )

            if (
                pd.isna(current_version)
                or pd.isna(previous_version)
                or current_version != previous_version
            ):

                result["evidence"] = (
                    "Scoring model versions are "
                    "missing or different."
                )

                return result

    # Historical rules require the previous fiscal year.

    if (
        rule["requires_previous_year"]
        and previous is None
    ):

        result["evidence"] = (
            "Previous fiscal year is unavailable."
        )

        return result

    evaluated_value, explanation = (
        calculate_comparison_value(
            current_value,
            previous_value,
            rule["comparison"],
        )
    )

    if evaluated_value is None:

        result["evidence"] = explanation

        return result

    if not math.isfinite(evaluated_value):
        raise ValueError(
            f"Invalid evaluated value for {rule_id}."
        )

    comparison_function = OPERATORS[
        rule["operator"]
    ]

    triggered = bool(
        comparison_function(
            evaluated_value,
            rule["threshold"],
        )
    )

    severity = (
        rule["severity"] if triggered else "Normal"
    )

    result.update({
        "evaluated_value": evaluated_value,
        "evaluation_status": (
            "Triggered" if triggered else "Normal"
        ),
        "risk_severity": severity,
        "severity_score": SEVERITY_LEVELS[severity],
        "triggered": triggered,
        "evidence": (
            f"Evaluated value: {evaluated_value:.6g}; "
            f"warning condition: "
            f"{OPERATOR_LABELS[rule['operator']]} "
            f"{rule['threshold']:.6g} "
            f"{rule['unit']}. "
            f"{explanation}"
        ),
        "recommendation": (
            rule["recommendation"]
            if triggered
            else ""
        ),
    })

    return result


# ==================================================
# 5. COMPANY-YEAR WARNING GENERATION
# ==================================================

def generate_warning_evaluations(data):

    records = {
        (row["ticker"], row["fiscal_year"]): row
        for row in data.to_dict("records")
    }

    evaluations = []

    for (ticker, year), current in records.items():

        previous = records.get(
            (ticker, year - 1)
        )

        for rule_id, rule in WARNING_RULES.items():

            evaluation = evaluate_warning_rule(
                rule_id,
                rule,
                current,
                previous,
            )

            evaluations.append({
                "ticker": ticker,
                "company_name": current["company_name"],
                "fiscal_year": year,
                "fiscal_year_end": (
                    current["fiscal_year_end"]
                ),
                **evaluation,
                "financial_data_status": (
                    current["financial_data_status"]
                ),
                "debt_data_quality_status": (
                    current["debt_data_quality_status"]
                ),
                "source_warning_count": (
                    current["source_warning_count"]
                ),
                "warning_model_version": MODEL_VERSION,
                "scoring_model_version": (
                    current["scoring_model_version"]
                ),
            })

    result = pd.DataFrame(evaluations)

    return result.sort_values(
        ["ticker", "fiscal_year", "rule_id"]
    ).reset_index(drop=True)


# ==================================================
# 6. WARNING EVALUATION VALIDATION
# ==================================================

def validate_evaluations(evaluations):

    expected_count = (
        len(COMPANIES)
        * (END_YEAR - START_YEAR + 1)
        * len(WARNING_RULES)
    )

    if len(evaluations) != expected_count:
        raise ValueError(
            "Unexpected rule evaluation count."
        )

    if evaluations.duplicated(
        ["ticker", "fiscal_year", "rule_id"]
    ).any():
        raise ValueError(
            "Duplicate warning evaluations."
        )

    valid_statuses = {
        "Triggered",
        "Normal",
        NOT_EVALUATED,
    }

    if not evaluations["evaluation_status"].isin(
        valid_statuses
    ).all():
        raise ValueError(
            "Invalid warning evaluation status."
        )

    unavailable = evaluations[
        evaluations["evaluation_status"]
        == NOT_EVALUATED
    ]

    if unavailable["severity_score"].notna().any():
        raise ValueError(
            "Unavailable evaluations have severity scores."
        )

    if unavailable["triggered"].notna().any():
        raise ValueError(
            "Unavailable evaluations have trigger results."
        )

    triggered = evaluations[
        evaluations["evaluation_status"]
        == "Triggered"
    ]

    if not triggered["triggered"].eq(True).all():
        raise ValueError(
            "Inconsistent triggered warning status."
        )

    if triggered["recommendation"].str.strip().eq("").any():
        raise ValueError(
            "Triggered warnings lack recommendations."
        )

    normal = evaluations[
        evaluations["evaluation_status"] == "Normal"
    ]

    if not normal["severity_score"].eq(0).all():
        raise ValueError(
            "Normal evaluations have nonzero severity."
        )

    if not normal["triggered"].eq(False).all():
        raise ValueError(
            "Normal evaluations have incorrect trigger flags."
        )


# ==================================================
# 7. EXPORT REPORTS
# ==================================================

def export_warning_reports(evaluations):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    triggered = evaluations[
        evaluations["evaluation_status"]
        == "Triggered"
    ].copy()

    triggered = triggered.sort_values(
        [
            "fiscal_year",
            "severity_score",
            "ticker",
            "rule_id",
        ],
        ascending=[False, False, True, True],
    )

    unavailable = evaluations[
        evaluations["evaluation_status"]
        == NOT_EVALUATED
    ].copy()

    reports = {
        "financial_warning_evaluations.csv": evaluations,
        "triggered_financial_warnings.csv": triggered,
        "unavailable_warning_evaluations.csv": unavailable,
    }

    print("\nGENERATED REPORTS")
    print("-" * 65)

    for filename, report in reports.items():

        path = OUTPUT_DIR / filename

        report.to_csv(path, index=False)

        print(
            f"{filename}: {len(report)} records"
        )

    return triggered, unavailable


# ==================================================
# 8. EXECUTION SUMMARY
# ==================================================

def print_summary(
    evaluations,
    triggered,
    unavailable,
):

    normal_count = (
        evaluations["evaluation_status"]
        == "Normal"
    ).sum()

    evaluated_count = (
        len(evaluations) - len(unavailable)
    )

    coverage = (
        evaluated_count / len(evaluations)
    ) * 100

    print("\nWARNING EVALUATION SUMMARY")
    print("-" * 65)

    print(
        f"Total evaluation positions: "
        f"{len(evaluations)}"
    )

    print(f"Successfully evaluated: {evaluated_count}")

    print(f"Triggered warnings: {len(triggered)}")

    print(f"Normal evaluations: {normal_count}")

    print(f"Not evaluated: {len(unavailable)}")

    print(f"Evaluation coverage: {coverage:.2f}%")

    print("\nTRIGGERED WARNING SEVERITY")
    print("-" * 65)

    for severity in (
        "Critical",
        "High",
        "Medium",
        "Low",
    ):

        count = (
            triggered["risk_severity"] == severity
        ).sum()

        print(f"{severity:<25} {count}")

    print("\nLATEST FISCAL YEAR WARNINGS")
    print("-" * 65)

    latest = triggered[
        triggered["fiscal_year"] == END_YEAR
    ]

    if latest.empty:

        print("No warning rules triggered.")

    else:

        for row in latest.itertuples(index=False):

            print(
                f"{row.ticker:<7} "
                f"{row.rule_id:<7} "
                f"{row.risk_severity:<10} "
                f"{row.rule_name}"
            )

    print("\nWarning generation: SUCCESSFUL")

    print(
        "Note: Source data warnings remain visible."
    )

    print(
        "Financial warnings are analytical "
        "screening signals."
    )

    print("=" * 65)


# ==================================================
# 9. MAIN EXECUTION
# ==================================================

def main():

    print("=" * 65)
    print("FINANCIAL EARLY WARNING DETECTION ENGINE")
    print("=" * 65)

    validate_warning_configuration()

    data = load_financial_inputs()

    print(
        f"\nLoaded company-year records: {len(data)}"
    )

    print(
        f"Configured warning rules: {len(WARNING_RULES)}"
    )

    evaluations = generate_warning_evaluations(data)

    validate_evaluations(evaluations)

    triggered, unavailable = (
        export_warning_reports(evaluations)
    )

    print_summary(
        evaluations,
        triggered,
        unavailable,
    )


if __name__ == "__main__":
    main()
