
"""
Financial Risk Severity Classification.

Consolidates individual financial warning evaluations
into company-level and category-level risk profiles.
"""

from pathlib import Path

import pandas as pd

from warning_config import (
    COMPANIES,
    START_YEAR,
    END_YEAR,
    MODEL_VERSION,
    WARNING_RULES,
    RISK_CATEGORIES,
    SEVERITY_LEVELS,
    NOT_EVALUATED,
    validate_warning_configuration,
)


# ==================================================
# 1. FILE CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR
    / "data/warnings/financial_warning_evaluations.csv"
)

OUTPUT_DIR = BASE_DIR / "data/warnings"

INSUFFICIENT_DATA = "Insufficient Data"

SEVERITY_ORDER = (
    "Critical",
    "High",
    "Medium",
    "Low",
)


# ==================================================
# 2. INPUT VALIDATION
# ==================================================

def load_warning_evaluations():

    data = pd.read_csv(INPUT_FILE)

    required_columns = {
        "ticker",
        "company_name",
        "fiscal_year",
        "fiscal_year_end",
        "rule_id",
        "risk_category",
        "evaluation_status",
        "risk_severity",
        "severity_score",
        "financial_data_status",
        "debt_data_quality_status",
        "source_warning_count",
        "warning_model_version",
    }

    missing = required_columns - set(data.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    keys = [
        "ticker",
        "fiscal_year",
        "rule_id",
    ]

    if data.duplicated(keys).any():
        raise ValueError(
            "Duplicate warning evaluations."
        )

    expected_keys = {
        (ticker, year, rule_id)
        for ticker in COMPANIES
        for year in range(START_YEAR, END_YEAR + 1)
        for rule_id in WARNING_RULES
    }

    actual_keys = set(
        data[keys].itertuples(
            index=False,
            name=None,
        )
    )

    if actual_keys != expected_keys:
        raise ValueError(
            "Unexpected warning evaluation coverage."
        )

    valid_statuses = {
        "Triggered",
        "Normal",
        NOT_EVALUATED,
    }

    if not data["evaluation_status"].isin(
        valid_statuses
    ).all():
        raise ValueError(
            "Invalid evaluation status."
        )

    if not data["warning_model_version"].eq(
        MODEL_VERSION
    ).all():
        raise ValueError(
            "Warning model version mismatch."
        )

    for row in data.itertuples(index=False):

        rule = WARNING_RULES[row.rule_id]

        if row.risk_category != rule["category"]:
            raise ValueError(
                f"Category mismatch: {row.rule_id}"
            )

        if row.evaluation_status == "Triggered":

            expected_severity = rule["severity"]

            if row.risk_severity != expected_severity:
                raise ValueError(
                    f"Severity mismatch: {row.rule_id}"
                )

            if (
                row.severity_score
                != SEVERITY_LEVELS[expected_severity]
            ):
                raise ValueError(
                    f"Severity score mismatch: {row.rule_id}"
                )

        elif row.evaluation_status == "Normal":

            if (
                row.risk_severity != "Normal"
                or row.severity_score != 0
            ):
                raise ValueError(
                    "Invalid normal evaluation."
                )

        else:

            if (
                row.risk_severity != NOT_EVALUATED
                or pd.notna(row.severity_score)
            ):
                raise ValueError(
                    "Invalid unavailable evaluation."
                )

    return data.sort_values(
        ["ticker", "fiscal_year", "rule_id"]
    ).reset_index(drop=True)


# ==================================================
# 3. RISK CLASSIFICATION FUNCTION
# ==================================================

def classify_risk(group):

    if group.empty:
        raise ValueError(
            "Cannot classify an empty evaluation group."
        )

    total_rules = len(group)

    triggered = group[
        group["evaluation_status"] == "Triggered"
    ]

    normal_count = int(
        group["evaluation_status"].eq("Normal").sum()
    )

    unavailable_count = int(
        group["evaluation_status"].eq(
            NOT_EVALUATED
        ).sum()
    )

    triggered_count = len(triggered)

    evaluated_count = (
        triggered_count + normal_count
    )

    if (
        evaluated_count + unavailable_count
        != total_rules
    ):
        raise ValueError(
            "Inconsistent evaluation counts."
        )

    severity_counts = {
        severity: int(
            triggered["risk_severity"]
            .eq(severity)
            .sum()
        )
        for severity in SEVERITY_ORDER
    }

    if sum(severity_counts.values()) != triggered_count:
        raise ValueError(
            "Invalid triggered severity distribution."
        )

    coverage_pct = (
        evaluated_count / total_rules
    ) * 100

    trigger_rate_pct = (
        triggered_count / evaluated_count * 100
        if evaluated_count > 0
        else None
    )

    risk_level = None
    risk_score = None

    for severity in SEVERITY_ORDER:

        if severity_counts[severity] > 0:

            risk_level = severity

            risk_score = SEVERITY_LEVELS[
                severity
            ]

            break

    if risk_level is None:

        if unavailable_count > 0:

            risk_level = INSUFFICIENT_DATA

        else:

            risk_level = "Normal"
            risk_score = 0

    if evaluated_count == 0:

        coverage_status = "Unavailable"

    elif unavailable_count > 0:

        coverage_status = "Partial"

    else:

        coverage_status = "Complete"

    if triggered_count > 0:

        highest_priority = triggered[
            triggered["risk_severity"] == risk_level
        ]

        highest_priority_rules = " | ".join(
            sorted(highest_priority["rule_id"])
        )

    else:

        highest_priority_rules = ""

    return {
        "total_rules": total_rules,
        "evaluated_rules": evaluated_count,
        "triggered_warnings": triggered_count,
        "normal_evaluations": normal_count,
        "unavailable_evaluations": unavailable_count,
        "critical_warnings": severity_counts["Critical"],
        "high_warnings": severity_counts["High"],
        "medium_warnings": severity_counts["Medium"],
        "low_warnings": severity_counts["Low"],
        "evaluation_coverage_pct": coverage_pct,
        "warning_trigger_rate_pct": trigger_rate_pct,
        "risk_level": risk_level,
        "risk_severity_score": risk_score,
        "coverage_status": coverage_status,
        "highest_priority_rules": highest_priority_rules,
    }


# ==================================================
# 4. METADATA VALIDATION
# ==================================================

def get_group_metadata(group):

    columns = [
        "ticker",
        "company_name",
        "fiscal_year",
        "fiscal_year_end",
        "financial_data_status",
        "debt_data_quality_status",
        "source_warning_count",
        "warning_model_version",
    ]

    metadata = {}

    for column in columns:

        if group[column].isna().any():
            raise ValueError(
                f"Missing metadata: {column}"
            )

        if group[column].nunique() != 1:
            raise ValueError(
                f"Inconsistent metadata: {column}"
            )

        metadata[column] = group[column].iloc[0]

    return metadata


# ==================================================
# 5. COMPANY-LEVEL RISK PROFILES
# ==================================================

def generate_company_risk_profiles(data):

    profiles = []

    for _, group in data.groupby(
        ["ticker", "fiscal_year"],
        sort=True,
    ):

        metadata = get_group_metadata(group)

        classification = classify_risk(group)

        profiles.append({
            **metadata,
            **classification,
        })

    return pd.DataFrame(profiles)


# ==================================================
# 6. CATEGORY-LEVEL RISK PROFILES
# ==================================================

def generate_category_risk_profiles(data):

    profiles = []

    for _, group in data.groupby(
        ["ticker", "fiscal_year", "risk_category"],
        sort=True,
    ):

        metadata = get_group_metadata(group)

        classification = classify_risk(group)

        profiles.append({
            **metadata,
            "risk_category": (
                group["risk_category"].iloc[0]
            ),
            **classification,
        })

    return pd.DataFrame(profiles)


# ==================================================
# 7. ANNUAL RISK SUMMARY
# ==================================================

def generate_annual_risk_summary(company_profiles):

    records = []

    for year, group in company_profiles.groupby(
        "fiscal_year",
        sort=True,
    ):

        total_rules = int(
            group["total_rules"].sum()
        )

        evaluated = int(
            group["evaluated_rules"].sum()
        )

        triggered = int(
            group["triggered_warnings"].sum()
        )

        record = {
            "fiscal_year": year,
            "companies": len(group),
            "total_rules": total_rules,
            "evaluated_rules": evaluated,
            "triggered_warnings": triggered,
            "normal_evaluations": int(
                group["normal_evaluations"].sum()
            ),
            "unavailable_evaluations": int(
                group["unavailable_evaluations"].sum()
            ),
            "evaluation_coverage_pct": (
                evaluated / total_rules * 100
            ),
            "warning_trigger_rate_pct": (
                triggered / evaluated * 100
                if evaluated > 0
                else None
            ),
        }

        for severity in SEVERITY_ORDER:

            record[
                f"{severity.lower()}_warnings"
            ] = int(
                group[
                    f"{severity.lower()}_warnings"
                ].sum()
            )

        for level in (
            "Critical",
            "High",
            "Medium",
            "Low",
            "Normal",
            INSUFFICIENT_DATA,
        ):

            column = (
                level.lower().replace(" ", "_")
                + "_companies"
            )

            record[column] = int(
                group["risk_level"].eq(level).sum()
            )

        record["warning_model_version"] = MODEL_VERSION

        records.append(record)

    return pd.DataFrame(records)


# ==================================================
# 8. OUTPUT VALIDATION
# ==================================================

def validate_risk_profiles(
    evaluations,
    company_profiles,
    category_profiles,
    annual_summary,
):

    expected_company_years = (
        len(COMPANIES)
        * (END_YEAR - START_YEAR + 1)
    )

    if len(company_profiles) != expected_company_years:
        raise ValueError(
            "Unexpected company profile count."
        )

    if len(category_profiles) != (
        expected_company_years * len(RISK_CATEGORIES)
    ):
        raise ValueError(
            "Unexpected category profile count."
        )

    if len(annual_summary) != (
        END_YEAR - START_YEAR + 1
    ):
        raise ValueError(
            "Unexpected annual summary count."
        )

    expected_triggered = int(
        evaluations["evaluation_status"]
        .eq("Triggered")
        .sum()
    )

    expected_normal = int(
        evaluations["evaluation_status"]
        .eq("Normal")
        .sum()
    )

    expected_unavailable = int(
        evaluations["evaluation_status"]
        .eq(NOT_EVALUATED)
        .sum()
    )

    for name, report in (
        ("Company profiles", company_profiles),
        ("Category profiles", category_profiles),
        ("Annual summary", annual_summary),
    ):

        expected_totals = {
            "total_rules": len(evaluations),
            "triggered_warnings": expected_triggered,
            "normal_evaluations": expected_normal,
            "unavailable_evaluations": expected_unavailable,
            "evaluated_rules": (
                expected_triggered + expected_normal
            ),
        }

        for column, expected in expected_totals.items():

            actual = report[column].sum()

            if actual != expected:
                raise ValueError(
                    f"{name}: Invalid total for {column}."
                )

        if not report[
            "evaluation_coverage_pct"
        ].between(0, 100).all():

            raise ValueError(
                f"{name}: Invalid coverage percentage."
            )

    for report in (
        company_profiles,
        category_profiles,
    ):

        normal = report[
            report["risk_level"] == "Normal"
        ]

        if not normal[
            "unavailable_evaluations"
        ].eq(0).all():

            raise ValueError(
                "Incomplete evaluation classified as Normal."
            )

        insufficient = report[
            report["risk_level"] == INSUFFICIENT_DATA
        ]

        if insufficient[
            "risk_severity_score"
        ].notna().any():

            raise ValueError(
                "Insufficient data has a numeric risk score."
            )

    print("Risk profile validation: PASSED")


# ==================================================
# 9. EXPORT REPORTS
# ==================================================

def export_reports(
    company_profiles,
    category_profiles,
    annual_summary,
):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    latest = company_profiles[
        company_profiles["fiscal_year"] == END_YEAR
    ].copy()

    latest = latest.sort_values(
        [
            "risk_severity_score",
            "triggered_warnings",
            "ticker",
        ],
        ascending=[False, False, True],
        na_position="last",
    )

    reports = {
        "company_risk_profiles.csv": company_profiles,
        "category_risk_profiles.csv": category_profiles,
        "annual_risk_summary.csv": annual_summary,
        "latest_company_risk_comparison.csv": latest,
    }

    print("\nGENERATED RISK REPORTS")
    print("-" * 65)

    for filename, report in reports.items():

        report.to_csv(
            OUTPUT_DIR / filename,
            index=False,
        )

        print(
            f"{filename}: {len(report)} records"
        )

    return latest


# ==================================================
# 10. EXECUTION SUMMARY
# ==================================================

def print_summary(
    company_profiles,
    category_profiles,
    annual_summary,
    latest,
):

    print("\nCOMPANY RISK CLASSIFICATION")
    print("-" * 65)

    for level in (
        "Critical",
        "High",
        "Medium",
        "Low",
        "Normal",
        INSUFFICIENT_DATA,
    ):

        count = int(
            company_profiles["risk_level"]
            .eq(level)
            .sum()
        )

        print(f"{level:<25} {count}")

    print("\nANNUAL WARNING SUMMARY")
    print("-" * 65)

    print(
        annual_summary[
            [
                "fiscal_year",
                "triggered_warnings",
                "unavailable_evaluations",
                "evaluation_coverage_pct",
            ]
        ].round(2).to_string(index=False)
    )

    print("\nLATEST COMPANY RISK COMPARISON")
    print("-" * 65)

    print(
        latest[
            [
                "ticker",
                "risk_level",
                "triggered_warnings",
                "high_warnings",
                "evaluation_coverage_pct",
                "coverage_status",
            ]
        ].round(2).to_string(index=False)
    )

    print("\nLATEST CATEGORY RISK PROFILES")
    print("-" * 65)

    latest_categories = category_profiles[
        category_profiles["fiscal_year"] == END_YEAR
    ]

    comparison = latest_categories.pivot(
        index="risk_category",
        columns="ticker",
        values="risk_level",
    ).reindex(RISK_CATEGORIES)

    print(comparison.to_string())

    print("\nRisk classification: SUCCESSFUL")

    print(
        "Note: Risk severity represents the highest "
        "triggered warning, not a probability of distress."
    )

    print(
        "Source data warnings remain separate "
        "from financial risk classifications."
    )

    print("=" * 65)


# ==================================================
# 11. MAIN EXECUTION
# ==================================================

def main():

    print("=" * 65)
    print("FINANCIAL RISK SEVERITY CLASSIFICATION")
    print("=" * 65)

    validate_warning_configuration()

    evaluations = load_warning_evaluations()

    print(
        f"Loaded warning evaluations: {len(evaluations)}"
    )

    company_profiles = (
        generate_company_risk_profiles(evaluations)
    )

    category_profiles = (
        generate_category_risk_profiles(evaluations)
    )

    annual_summary = generate_annual_risk_summary(
        company_profiles
    )

    validate_risk_profiles(
        evaluations,
        company_profiles,
        category_profiles,
        annual_summary,
    )

    latest = export_reports(
        company_profiles,
        category_profiles,
        annual_summary,
    )

    print_summary(
        company_profiles,
        category_profiles,
        annual_summary,
        latest,
    )


if __name__ == "__main__":
    main()
