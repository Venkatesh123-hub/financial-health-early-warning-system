
"""
Independent Financial Early Warning System Validation.

Recalculates warning results using independent logic
and reconciles generated financial risk reports.

Does not call the production detection, classification,
persistence or recommendation functions.
"""

from pathlib import Path
from decimal import Decimal
from collections import Counter
import math

import pandas as pd

from warning_config import (
    COMPANIES,
    START_YEAR,
    END_YEAR,
    MODEL_VERSION,
    WARNING_RULES,
    RISK_CATEGORIES,
    SEVERITY_LEVELS,
    PERSISTENCE_MINIMUM_YEARS,
)


# ==================================================
# 1. FILE CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

WARNING_DIR = BASE_DIR / "data/warnings"

OUTPUT_FILE = (
    WARNING_DIR / "warning_system_validation_report.csv"
)

VALIDATION_RESULTS = []

EXPECTED_REPORTS = {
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
}

RULE_KEYS = [
    "ticker",
    "fiscal_year",
    "rule_id",
]

COMPANY_KEYS = [
    "ticker",
    "fiscal_year",
]

SEVERITIES = (
    "Critical",
    "High",
    "Medium",
    "Low",
)

LIFECYCLES = (
    "New",
    "Persistent",
    "Recurring",
    "Resolved",
    "Normal",
    "Not Evaluated",
    "Continuity Unknown",
)


# ==================================================
# 2. VALIDATION UTILITIES
# ==================================================

def record_check(
    category,
    check_name,
    condition,
    ticker="ALL",
    fiscal_year="ALL",
    details="",
    warning=False,
):

    if warning:
        status = "WARNING"
    else:
        status = "PASS" if bool(condition) else "FAIL"

    VALIDATION_RESULTS.append({
        "category": category,
        "ticker": ticker,
        "fiscal_year": fiscal_year,
        "check_name": check_name,
        "status": status,
        "details": str(details),
    })


def equal_values(actual, expected):

    actual_missing = pd.isna(actual)
    expected_missing = pd.isna(expected)

    if actual_missing or expected_missing:
        return bool(
            actual_missing and expected_missing
        )

    if isinstance(expected, bool):

        return (
            str(actual).strip().lower()
            == str(expected).lower()
        )

    if isinstance(
        expected,
        (int, float, Decimal),
    ):

        try:

            return math.isclose(
                float(actual),
                float(expected),
                rel_tol=1e-10,
                abs_tol=1e-8,
            )

        except (TypeError, ValueError):

            return False

    return str(actual) == str(expected)


def compare(
    category,
    name,
    actual,
    expected,
    ticker="ALL",
    year="ALL",
):

    record_check(
        category,
        name,
        equal_values(actual, expected),
        ticker,
        year,
        f"Actual={actual}; Expected={expected}",
    )


def decimal_value(value):

    if value is None or pd.isna(value):
        return None

    result = Decimal(str(value))

    if not result.is_finite():
        raise ValueError("Non-finite input value.")

    return result


def key_set(data, columns):

    return set(
        data[columns].itertuples(
            index=False,
            name=None,
        )
    )


def compare_keys(
    category,
    name,
    actual,
    expected,
    columns,
):

    record_check(
        category,
        name,
        key_set(actual, columns)
        == key_set(expected, columns)
        and len(actual) == len(expected),
        details=f"Key columns: {columns}",
    )


# ==================================================
# 3. LOAD AND VALIDATE REPORTS
# ==================================================

def load_reports():

    reports = {}

    for filename, expected_rows in (
        EXPECTED_REPORTS.items()
    ):

        path = WARNING_DIR / filename

        record_check(
            "Report Integrity",
            f"{filename}: Exists",
            path.exists(),
        )

        if not path.exists():
            raise FileNotFoundError(path.name)

        data = pd.read_csv(path)

        reports[filename] = data

        compare(
            "Report Integrity",
            f"{filename}: Row count",
            len(data),
            expected_rows,
        )

        record_check(
            "Report Integrity",
            f"{filename}: Duplicate rows",
            not data.duplicated().any(),
        )

        if "warning_model_version" in data:

            record_check(
                "Report Integrity",
                f"{filename}: Model version",
                data["warning_model_version"]
                .eq(MODEL_VERSION).all(),
            )

    return reports


def load_source_data():

    kpis = pd.read_csv(
        BASE_DIR / "data/kpi/financial_kpis.csv"
    )

    scores = pd.read_csv(
        BASE_DIR
        / "data/scoring/financial_health_scores.csv"
    )

    expected_keys = {
        (ticker, year)
        for ticker in COMPANIES
        for year in range(
            START_YEAR,
            END_YEAR + 1,
        )
    }

    for name, data in (
        ("Financial KPIs", kpis),
        ("Health scores", scores),
    ):

        record_check(
            "Source Integrity",
            f"{name}: Company-year coverage",
            key_set(data, COMPANY_KEYS)
            == expected_keys,
        )

        record_check(
            "Source Integrity",
            f"{name}: Unique company-year records",
            not data.duplicated(
                COMPANY_KEYS
            ).any(),
        )

    score_data = scores[
        COMPANY_KEYS + [
            "fiscal_year_end",
            "financial_health_score",
            "score_status",
            "model_version",
        ]
    ].rename(columns={
        "fiscal_year_end": "score_fiscal_year_end",
        "model_version": "scoring_model_version",
    })

    merged = kpis.merge(
        score_data,
        on=COMPANY_KEYS,
        validate="one_to_one",
    )

    record_check(
        "Source Integrity",
        "Matching fiscal year end dates",
        merged["fiscal_year_end"].eq(
            merged["score_fiscal_year_end"]
        ).all(),
    )

    return {
        (row["ticker"], row["fiscal_year"]): row
        for row in merged.to_dict("records")
    }


# ==================================================
# 4. INDEPENDENT RULE CALCULATIONS
# ==================================================

def independent_rule_result(
    rule,
    current,
    previous,
):

    metric = rule["metric"]

    current_value = decimal_value(
        current.get(metric)
    )

    previous_value = (
        decimal_value(previous.get(metric))
        if previous is not None
        else None
    )

    result = {
        "current_value": current_value,
        "previous_value": previous_value,
        "evaluated_value": None,
        "evaluation_status": "Not Evaluated",
        "risk_severity": "Not Evaluated",
        "severity_score": None,
        "triggered": None,
    }

    if current_value is None:
        return result

    if metric == "financial_health_score":

        if current["score_status"] != "Complete":
            return result

        if rule["comparison"] != "current":

            if previous is None:
                return result

            if previous["score_status"] != "Complete":
                return result

            current_version = current[
                "scoring_model_version"
            ]

            previous_version = previous[
                "scoring_model_version"
            ]

            if (
                pd.isna(current_version)
                or pd.isna(previous_version)
                or current_version != previous_version
            ):
                return result

    comparison = rule["comparison"]

    if comparison == "current":

        value = current_value

    elif comparison == "absolute_change":

        if previous_value is None:
            return result

        value = current_value - previous_value

    elif comparison == "relative_change_pct":

        if (
            previous_value is None
            or previous_value <= 0
        ):
            return result

        value = (
            (current_value - previous_value)
            / previous_value
        ) * Decimal("100")

    else:

        raise ValueError(
            f"Unknown comparison: {comparison}"
        )

    threshold = Decimal(
        str(rule["threshold"])
    )

    conditions = {
        "lt": value < threshold,
        "le": value <= threshold,
        "gt": value > threshold,
        "ge": value >= threshold,
    }

    triggered = conditions[rule["operator"]]

    severity = (
        rule["severity"]
        if triggered
        else "Normal"
    )

    result.update({
        "evaluated_value": value,
        "evaluation_status": (
            "Triggered" if triggered else "Normal"
        ),
        "risk_severity": severity,
        "severity_score": SEVERITY_LEVELS[severity],
        "triggered": triggered,
    })

    return result


def validate_rule_evaluations(
    evaluations,
    source_data,
):

    expected_keys = {
        (ticker, year, rule_id)
        for ticker, year in source_data
        for rule_id in WARNING_RULES
    }

    record_check(
        "Rule Evaluation",
        "Complete evaluation key coverage",
        key_set(evaluations, RULE_KEYS)
        == expected_keys
        and len(evaluations) == len(expected_keys),
    )

    for row in evaluations.to_dict("records"):

        ticker = row["ticker"]
        year = row["fiscal_year"]
        rule_id = row["rule_id"]

        rule = WARNING_RULES[rule_id]

        current = source_data[(ticker, year)]

        previous = source_data.get(
            (ticker, year - 1)
        )

        expected = independent_rule_result(
            rule,
            current,
            previous,
        )

        expected.update({
            "rule_name": rule["name"],
            "risk_category": rule["category"],
            "metric": rule["metric"],
            "comparison_type": rule["comparison"],
            "operator": rule["operator"],
            "threshold": rule["threshold"],
            "unit": rule["unit"],
            "configured_severity": rule["severity"],
            "company_name": current["company_name"],
            "fiscal_year_end": current["fiscal_year_end"],
            "financial_data_status": (
                current["financial_data_status"]
            ),
            "debt_data_quality_status": (
                current["debt_data_quality_status"]
            ),
            "source_warning_count": (
                current["source_warning_count"]
            ),
        })

        for column, value in expected.items():

            compare(
                "Rule Evaluation",
                f"{rule_id}: {column}",
                row[column],
                value,
                ticker,
                year,
            )

        expected_recommendation = (
            rule["recommendation"]
            if expected["triggered"] is True
            else ""
        )

        actual_recommendation = (
            ""
            if pd.isna(row["recommendation"])
            else row["recommendation"]
        )

        compare(
            "Rule Evaluation",
            f"{rule_id}: Recommendation",
            actual_recommendation,
            expected_recommendation,
            ticker,
            year,
        )

        record_check(
            "Rule Evaluation",
            f"{rule_id}: Supporting evidence",
            pd.notna(row["evidence"])
            and bool(str(row["evidence"]).strip()),
            ticker,
            year,
        )


# ==================================================
# 5. INDEPENDENT RISK CLASSIFICATION
# ==================================================

def independent_profile(group):

    counts = Counter(
        group["evaluation_status"]
    )

    active = group[
        group["evaluation_status"] == "Triggered"
    ]

    severity_counts = Counter(
        active["risk_severity"]
    )

    triggered = counts["Triggered"]

    normal = counts["Normal"]

    unavailable = counts["Not Evaluated"]

    evaluated = triggered + normal

    if triggered:

        risk_level = max(
            severity_counts,
            key=lambda s: SEVERITY_LEVELS[s],
        )

        score = SEVERITY_LEVELS[risk_level]

    elif unavailable:

        risk_level = "Insufficient Data"
        score = None

    else:

        risk_level = "Normal"
        score = 0

    if evaluated == 0:
        coverage_status = "Unavailable"
    elif unavailable:
        coverage_status = "Partial"
    else:
        coverage_status = "Complete"

    return {
        "total_rules": len(group),
        "evaluated_rules": evaluated,
        "triggered_warnings": triggered,
        "normal_evaluations": normal,
        "unavailable_evaluations": unavailable,
        "critical_warnings": severity_counts["Critical"],
        "high_warnings": severity_counts["High"],
        "medium_warnings": severity_counts["Medium"],
        "low_warnings": severity_counts["Low"],
        "evaluation_coverage_pct": (
            evaluated / len(group) * 100
        ),
        "warning_trigger_rate_pct": (
            triggered / evaluated * 100
            if evaluated
            else None
        ),
        "risk_level": risk_level,
        "risk_severity_score": score,
        "coverage_status": coverage_status,
    }


def validate_profiles(
    evaluations,
    profiles,
    category_level=False,
):

    keys = COMPANY_KEYS.copy()

    if category_level:
        keys.append("risk_category")

    category = (
        "Category Risk"
        if category_level
        else "Company Risk"
    )

    record_check(
        category,
        "Unique profile keys",
        not profiles.duplicated(keys).any(),
    )

    expected_keys = key_set(
        evaluations,
        keys,
    )

    record_check(
        category,
        "Complete profile coverage",
        key_set(profiles, keys)
        == expected_keys,
    )

    for row in profiles.to_dict("records"):

        ticker = row["ticker"]
        year = row["fiscal_year"]

        group = evaluations[
            evaluations["ticker"].eq(ticker)
            & evaluations["fiscal_year"].eq(year)
        ]

        if category_level:

            group = group[
                group["risk_category"].eq(
                    row["risk_category"]
                )
            ]

        expected = independent_profile(group)

        for column, value in expected.items():

            compare(
                category,
                column,
                row[column],
                value,
                ticker,
                year,
            )


# ==================================================
# 6. HISTORICAL PERSISTENCE VALIDATION
# ==================================================

def validate_history(evaluations, history):

    compare_keys(
        "Historical Risk",
        "History matches evaluation keys",
        history,
        evaluations,
        RULE_KEYS,
    )

    lookup = {
        (
            row["ticker"],
            row["fiscal_year"],
            row["rule_id"],
        ): row
        for row in history.to_dict("records")
    }

    for (ticker, rule_id), group in (
        evaluations.groupby(
            ["ticker", "rule_id"]
        )
    ):

        statuses = []
        trigger_years = []
        streak = 0
        longest = 0

        for source in group.sort_values(
            "fiscal_year"
        ).to_dict("records"):

            year = source["fiscal_year"]

            status = source["evaluation_status"]

            previous = (
                statuses[-1]
                if statuses
                else None
            )

            if status == "Triggered":

                streak += 1

                if previous == "Triggered":
                    lifecycle = "Persistent"
                elif previous == "Not Evaluated":
                    lifecycle = "Continuity Unknown"
                elif trigger_years:
                    lifecycle = "Recurring"
                else:
                    lifecycle = "New"

                trigger_years.append(year)

                longest = max(longest, streak)

            elif status == "Normal":

                lifecycle = (
                    "Resolved"
                    if previous == "Triggered"
                    else "Normal"
                )

                streak = 0

            else:

                lifecycle = "Not Evaluated"

                streak = 0

            expected = {
                "evaluation_status": status,
                "previous_evaluation_status": previous,
                "risk_lifecycle": lifecycle,
                "consecutive_trigger_years": (
                    None
                    if status == "Not Evaluated"
                    else streak
                ),
                "cumulative_trigger_count": (
                    len(trigger_years)
                ),
                "longest_observed_streak": longest,
                "first_observed_trigger_year": (
                    trigger_years[0]
                    if trigger_years
                    else None
                ),
                "last_observed_trigger_year": (
                    trigger_years[-1]
                    if trigger_years
                    else None
                ),
                "persistent_risk": (
                    None
                    if status == "Not Evaluated"
                    else (
                        status == "Triggered"
                        and streak
                        >= PERSISTENCE_MINIMUM_YEARS
                    )
                ),
            }

            actual = lookup[
                (ticker, year, rule_id)
            ]

            for column, value in expected.items():

                compare(
                    "Historical Risk",
                    f"{rule_id}: {column}",
                    actual[column],
                    value,
                    ticker,
                    year,
                )

            statuses.append(status)


# ==================================================
# 7. COMPANY RISK TREND VALIDATION
# ==================================================

def validate_company_trends(profiles, trends):

    compare_keys(
        "Risk Trends",
        "Company trend key coverage",
        trends,
        profiles,
        COMPANY_KEYS,
    )

    lookup = {
        (r["ticker"], r["fiscal_year"]): r
        for r in profiles.to_dict("records")
    }

    for row in trends.to_dict("records"):

        ticker = row["ticker"]
        year = row["fiscal_year"]

        current = lookup[(ticker, year)]

        previous = lookup.get(
            (ticker, year - 1)
        )

        severity_change = None
        warning_change = None
        expected_trend = "Not Comparable"

        if (
            previous is not None
            and current["coverage_status"] == "Complete"
            and previous["coverage_status"] == "Complete"
        ):

            severity_change = (
                current["risk_severity_score"]
                - previous["risk_severity_score"]
            )

            warning_change = (
                current["triggered_warnings"]
                - previous["triggered_warnings"]
            )

            movement = (
                severity_change
                if severity_change != 0
                else warning_change
            )

            expected_trend = (
                "Deteriorating"
                if movement > 0
                else "Improving"
                if movement < 0
                else "Stable"
            )

        for column, value in {
            "risk_trend": expected_trend,
            "severity_change": severity_change,
            "warning_count_change": warning_change,
        }.items():

            compare(
                "Risk Trends",
                column,
                row[column],
                value,
                ticker,
                year,
            )


# ==================================================
# 8. MANAGEMENT RECOMMENDATION VALIDATION
# ==================================================

def independent_priority(severity, persistent):

    priorities = {
        ("Critical", False): 1,
        ("Critical", True): 1,
        ("High", False): 2,
        ("High", True): 1,
        ("Medium", False): 3,
        ("Medium", True): 2,
        ("Low", False): 4,
        ("Low", True): 4,
    }

    return priorities[(severity, persistent)]


def validate_management(
    history,
    recommendations,
    actions,
    summary,
    profiles,
):

    active = history[
        history["evaluation_status"] == "Triggered"
    ]

    compare_keys(
        "Management Actions",
        "Recommendation coverage",
        recommendations,
        active,
        RULE_KEYS,
    )

    lookup = {
        (
            r["ticker"],
            r["fiscal_year"],
            r["rule_id"],
        ): r
        for r in active.to_dict("records")
    }

    action_groups = {
        "EW006": "Liquidity and Working Capital",
        "EW008": "Liquidity and Working Capital",
        "EW007": "Cash Reserve Management",
        "EW009": "Capital Structure Review",
        "EW010": "Capital Structure Review",
    }

    for row in recommendations.to_dict("records"):

        ticker = row["ticker"]
        year = row["fiscal_year"]
        rule_id = row["rule_id"]

        source = lookup[
            (ticker, year, rule_id)
        ]

        persistent = (
            source["consecutive_trigger_years"]
            >= PERSISTENCE_MINIMUM_YEARS
        )

        priority = independent_priority(
            source["risk_severity"],
            persistent,
        )

        expected = {
            "priority_score": priority,
            "persistent_risk": persistent,
            "risk_severity": source["risk_severity"],
            "risk_lifecycle": source["risk_lifecycle"],
            "action_group": action_groups.get(
                rule_id,
                WARNING_RULES[rule_id]["name"],
            ),
            "management_recommendation": (
                WARNING_RULES[rule_id]["recommendation"]
            ),
            "action_status": "Proposed",
        }

        for column, value in expected.items():

            compare(
                "Management Actions",
                f"{rule_id}: {column}",
                row[column],
                value,
                ticker,
                year,
            )

    group_keys = [
        "ticker",
        "fiscal_year",
        "risk_category",
        "action_group",
    ]

    record_check(
        "Management Actions",
        "Unique consolidated action groups",
        not actions.duplicated(
            group_keys
        ).any(),
    )

    record_check(
        "Management Actions",
        "Complete action group coverage",
        key_set(actions, group_keys)
        == key_set(recommendations, group_keys),
    )

    for row in actions.to_dict("records"):

        group = recommendations

        for key in group_keys:

            group = group[
                group[key].eq(row[key])
            ]

        expected = {
            "related_warning_count": len(group),
            "persistent_warning_count": int(
                group["persistent_risk"].eq(True).sum()
            ),
            "priority_score": (
                group["priority_score"].min()
            ),
            "maximum_consecutive_years": (
                group["consecutive_trigger_years"].max()
            ),
            "related_rule_ids": " | ".join(
                sorted(group["rule_id"].unique())
            ),
        }

        for column, value in expected.items():

            compare(
                "Management Actions",
                column,
                row[column],
                value,
                row["ticker"],
                row["fiscal_year"],
            )

    compare_keys(
        "Management Actions",
        "Management summary coverage",
        summary,
        profiles,
        COMPANY_KEYS,
    )

    for row in summary.to_dict("records"):

        ticker = row["ticker"]
        year = row["fiscal_year"]

        group = actions[
            actions["ticker"].eq(ticker)
            & actions["fiscal_year"].eq(year)
        ]

        compare(
            "Management Actions",
            "Company action count",
            row["management_actions"],
            len(group),
            ticker,
            year,
        )

        for priority in range(1, 5):

            compare(
                "Management Actions",
                f"P{priority} action count",
                row[f"p{priority}_actions"],
                int(
                    group["priority_score"]
                    .eq(priority).sum()
                ),
                ticker,
                year,
            )


# ==================================================
# 9. REPORT RECONCILIATION
# ==================================================

def validate_report_subsets(reports):

    evaluations = reports[
        "financial_warning_evaluations.csv"
    ]

    history = reports[
        "warning_lifecycle_history.csv"
    ]

    profiles = reports[
        "company_risk_profiles.csv"
    ]

    actions = reports[
        "consolidated_management_actions.csv"
    ]

    subsets = [
        (
            "triggered_financial_warnings.csv",
            evaluations[
                evaluations["evaluation_status"]
                .eq("Triggered")
            ],
            RULE_KEYS,
        ),
        (
            "unavailable_warning_evaluations.csv",
            evaluations[
                evaluations["evaluation_status"]
                .eq("Not Evaluated")
            ],
            RULE_KEYS,
        ),
        (
            "persistent_financial_risks.csv",
            history[
                history["persistent_risk"].eq(True)
            ],
            RULE_KEYS,
        ),
        (
            "latest_persistent_risks.csv",
            history[
                history["persistent_risk"].eq(True)
                & history["fiscal_year"].eq(END_YEAR)
            ],
            RULE_KEYS,
        ),
        (
            "resolved_financial_warnings.csv",
            history[
                history["risk_lifecycle"].eq("Resolved")
            ],
            RULE_KEYS,
        ),
        (
            "latest_company_risk_comparison.csv",
            profiles[
                profiles["fiscal_year"].eq(END_YEAR)
            ],
            COMPANY_KEYS,
        ),
        (
            "latest_management_action_plan.csv",
            actions[
                actions["fiscal_year"].eq(END_YEAR)
            ],
            ["action_id"],
        ),
    ]

    for filename, expected, keys in subsets:

        actual = reports[filename]

        compare_keys(
            "Report Reconciliation",
            filename,
            actual,
            expected,
            keys,
        )

        actual_sorted = actual.sort_values(
            keys
        ).reset_index(drop=True)

        expected_sorted = expected.sort_values(
            keys
        ).reset_index(drop=True)

        try:

            pd.testing.assert_frame_equal(
                actual_sorted,
                expected_sorted,
                check_dtype=False,
                check_exact=False,
                rtol=1e-10,
                atol=1e-8,
            )

            passed = True

        except AssertionError:

            passed = False

        record_check(
            "Report Reconciliation",
            f"{filename}: Full content",
            passed,
        )

    annual = reports["annual_risk_summary.csv"]

    for row in annual.to_dict("records"):

        year = row["fiscal_year"]

        group = evaluations[
            evaluations["fiscal_year"].eq(year)
        ]

        expected = independent_profile(group)

        for column in (
            "total_rules",
            "evaluated_rules",
            "triggered_warnings",
            "normal_evaluations",
            "unavailable_evaluations",
            "evaluation_coverage_pct",
            "warning_trigger_rate_pct",
            "critical_warnings",
            "high_warnings",
            "medium_warnings",
            "low_warnings",
        ):

            compare(
                "Annual Summary",
                column,
                row[column],
                expected[column],
                year=year,
            )

    lifecycle = reports[
        "warning_lifecycle_summary.csv"
    ]

    for row in lifecycle.to_dict("records"):

        ticker = row["ticker"]
        year = row["fiscal_year"]

        group = history[
            history["ticker"].eq(ticker)
            & history["fiscal_year"].eq(year)
        ]

        for status in LIFECYCLES:

            column = (
                status.lower().replace(" ", "_")
                + "_count"
            )

            compare(
                "Lifecycle Summary",
                column,
                row[column],
                int(
                    group["risk_lifecycle"]
                    .eq(status).sum()
                ),
                ticker,
                year,
            )


# ==================================================
# 10. SOURCE DATA QUALITY WARNINGS
# ==================================================

def validate_source_warnings():

    upstream_files = [
        BASE_DIR
        / "data/kpi/kpi_validation_report.csv",

        BASE_DIR
        / "data/scoring/health_score_validation_report.csv",
    ]

    for path in upstream_files:

        data = pd.read_csv(path)

        record_check(
            "Source Quality",
            f"{path.name}: Valid statuses",
            not data.empty
            and data["status"].isin(
                ["PASS", "WARNING", "FAIL"]
            ).all(),
        )

        compare(
            "Source Quality",
            f"{path.name}: Failed checks",
            int(data["status"].eq("FAIL").sum()),
            0,
        )

        compare(
            "Source Quality",
            f"{path.name}: Existing warnings",
            int(data["status"].eq("WARNING").sum()),
            5,
        )

    source = pd.read_csv(upstream_files[0])

    warnings = source[
        source["status"] == "WARNING"
    ]

    for row in warnings.to_dict("records"):

        record_check(
            "Source Quality",
            row.get(
                "check_name",
                "Existing financial source warning",
            ),
            True,
            row.get("ticker", "ALL"),
            row.get("fiscal_year", "ALL"),
            row.get("details", ""),
            warning=True,
        )


# ==================================================
# 11. EXPORT VALIDATION REPORT
# ==================================================

def export_validation_report():

    report = pd.DataFrame(
        VALIDATION_RESULTS
    )

    report.to_csv(
        OUTPUT_FILE,
        index=False,
    )

    counts = report["status"].value_counts()

    passed = int(counts.get("PASS", 0))
    failed = int(counts.get("FAIL", 0))
    warnings = int(counts.get("WARNING", 0))

    print("\nVALIDATION CATEGORY SUMMARY")
    print("-" * 65)

    print(
        pd.crosstab(
            report["category"],
            report["status"],
        ).to_string()
    )

    print("\nFINAL VALIDATION SUMMARY")
    print("-" * 65)

    print(f"Total checks: {len(report)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Warnings: {warnings}")

    print(
        f"Pass rate: "
        f"{passed / len(report) * 100:.2f}%"
    )

    print(
        f"Report saved: "
        f"{OUTPUT_FILE.relative_to(BASE_DIR).as_posix()}"
    )

    if failed:

        print("\nFAILED VALIDATION CHECKS")
        print("-" * 65)

        print(
            report[
                report["status"] == "FAIL"
            ].head(20).to_string(index=False)
        )

        print("\nValidation status: FAILED")

    elif warnings:

        print(
            "\nValidation status: CONDITIONAL PASS"
        )

        print(
            "Existing source data warnings "
            "require further verification."
        )

    else:

        print("\nValidation status: PASSED")

    print("=" * 65)

    return failed


# ==================================================
# 12. MAIN EXECUTION
# ==================================================

def main():

    VALIDATION_RESULTS.clear()

    print("=" * 65)
    print("INDEPENDENT FINANCIAL WARNING SYSTEM VALIDATION")
    print("=" * 65)

    try:

        reports = load_reports()

        print("Report integrity checks completed.")

        source_data = load_source_data()

        evaluations = reports[
            "financial_warning_evaluations.csv"
        ]

        profiles = reports[
            "company_risk_profiles.csv"
        ]

        history = reports[
            "warning_lifecycle_history.csv"
        ]

        validate_rule_evaluations(
            evaluations,
            source_data,
        )

        print("Independent rule calculations completed.")

        validate_profiles(
            evaluations,
            profiles,
        )

        validate_profiles(
            evaluations,
            reports["category_risk_profiles.csv"],
            category_level=True,
        )

        print("Risk classification checks completed.")

        validate_history(
            evaluations,
            history,
        )

        validate_company_trends(
            profiles,
            reports["company_risk_trends.csv"],
        )

        print("Historical risk checks completed.")

        validate_management(
            history,
            reports["risk_management_recommendations.csv"],
            reports["consolidated_management_actions.csv"],
            reports["company_management_review_summary.csv"],
            profiles,
        )

        print("Management action checks completed.")

        validate_report_subsets(reports)

        print("Report reconciliation completed.")

        validate_source_warnings()

        print("Source quality checks completed.")

    except Exception as exc:

        record_check(
            "Execution",
            "Validation execution completed",
            False,
            details=f"{type(exc).__name__}: {exc}",
        )

    failures = export_validation_report()

    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
