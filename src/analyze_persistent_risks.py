
"""
Historical and Persistent Financial Risk Analysis.

Tracks financial warning lifecycles, consecutive
warning periods and historical company risk trends.
"""

from pathlib import Path

import pandas as pd

from warning_config import (
    COMPANIES,
    START_YEAR,
    END_YEAR,
    MODEL_VERSION,
    WARNING_RULES,
    NOT_EVALUATED,
    PERSISTENCE_MINIMUM_YEARS,
    validate_warning_configuration,
)

from classify_financial_risks import (
    load_warning_evaluations,
    generate_company_risk_profiles,
)


# ==================================================
# 1. FILE CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_DIR = BASE_DIR / "data/warnings"

LIFECYCLE_STATUSES = (
    "New",
    "Persistent",
    "Recurring",
    "Resolved",
    "Normal",
    "Not Evaluated",
    "Continuity Unknown",
)


# ==================================================
# 2. INDIVIDUAL WARNING HISTORY
# ==================================================

def analyze_rule_history(group):

    group = group.sort_values("fiscal_year")

    records = []

    previous_status = None
    previous_year = None

    consecutive_years = 0
    lifetime_triggers = 0
    longest_streak = 0

    first_trigger_year = None
    last_trigger_year = None

    for row in group.to_dict("records"):

        year = int(row["fiscal_year"])

        status = row["evaluation_status"]

        if (
            previous_year is not None
            and year != previous_year + 1
        ):
            raise ValueError(
                "Nonconsecutive fiscal year history."
            )

        lifecycle = None

        if status == "Triggered":

            if previous_status == "Triggered":

                consecutive_years += 1

                lifecycle = "Persistent"

            else:

                consecutive_years = 1

                if previous_status == NOT_EVALUATED:

                    lifecycle = "Continuity Unknown"

                elif lifetime_triggers > 0:

                    lifecycle = "Recurring"

                else:

                    lifecycle = "New"

            lifetime_triggers += 1

            if first_trigger_year is None:

                first_trigger_year = year

            last_trigger_year = year

            longest_streak = max(
                longest_streak,
                consecutive_years,
            )

        elif status == "Normal":

            if previous_status == "Triggered":

                lifecycle = "Resolved"

            else:

                lifecycle = "Normal"

            consecutive_years = 0

        elif status == NOT_EVALUATED:

            lifecycle = "Not Evaluated"

            consecutive_years = 0

        else:

            raise ValueError(
                f"Unknown evaluation status: {status}"
            )

        persistent = (
            status == "Triggered"
            and consecutive_years
            >= PERSISTENCE_MINIMUM_YEARS
        )

        records.append({
            "ticker": row["ticker"],
            "company_name": row["company_name"],
            "fiscal_year": year,
            "fiscal_year_end": row["fiscal_year_end"],
            "rule_id": row["rule_id"],
            "rule_name": row["rule_name"],
            "risk_category": row["risk_category"],
            "evaluation_status": status,
            "previous_evaluation_status": previous_status,
            "risk_severity": row["risk_severity"],
            "severity_score": row["severity_score"],
            "risk_lifecycle": lifecycle,
            "consecutive_trigger_years": (
                consecutive_years
                if status != NOT_EVALUATED
                else None
            ),
            "cumulative_trigger_count": lifetime_triggers,
            "longest_observed_streak": longest_streak,
            "first_observed_trigger_year": first_trigger_year,
            "last_observed_trigger_year": last_trigger_year,
            "persistent_risk": (
                persistent
                if status != NOT_EVALUATED
                else None
            ),
            "current_value": row["current_value"],
            "evaluated_value": row["evaluated_value"],
            "threshold": row["threshold"],
            "operator": row["operator"],
            "unit": row["unit"],
            "evidence": row["evidence"],
            "recommendation": row["recommendation"],
            "financial_data_status": (
                row["financial_data_status"]
            ),
            "debt_data_quality_status": (
                row["debt_data_quality_status"]
            ),
            "source_warning_count": (
                row["source_warning_count"]
            ),
            "warning_model_version": MODEL_VERSION,
        })

        previous_status = status
        previous_year = year

    return records


# ==================================================
# 3. GENERATE COMPLETE WARNING HISTORY
# ==================================================

def generate_warning_history(evaluations):

    records = []

    for _, group in evaluations.groupby(
        ["ticker", "rule_id"],
        sort=True,
    ):

        records.extend(
            analyze_rule_history(group)
        )

    return pd.DataFrame(records).sort_values(
        ["ticker", "fiscal_year", "rule_id"]
    ).reset_index(drop=True)


# ==================================================
# 4. COMPANY RISK TRENDS
# ==================================================

def generate_company_risk_trends(company_profiles):

    records = []

    for ticker, group in company_profiles.groupby(
        "ticker",
        sort=True,
    ):

        previous = None

        for row in group.sort_values(
            "fiscal_year"
        ).to_dict("records"):

            current_score = row["risk_severity_score"]

            previous_score = None
            previous_level = None
            previous_warnings = None

            severity_change = None
            warning_count_change = None

            trend = "Not Comparable"

            if previous is not None:

                previous_score = previous[
                    "risk_severity_score"
                ]

                previous_level = previous["risk_level"]

                previous_warnings = previous[
                    "triggered_warnings"
                ]

                comparable = (
                    row["fiscal_year"]
                    == previous["fiscal_year"] + 1
                    and row["coverage_status"] == "Complete"
                    and previous["coverage_status"]
                    == "Complete"
                    and pd.notna(current_score)
                    and pd.notna(previous_score)
                )

                if comparable:

                    severity_change = (
                        current_score - previous_score
                    )

                    warning_count_change = (
                        row["triggered_warnings"]
                        - previous_warnings
                    )

                    if severity_change > 0:

                        trend = "Deteriorating"

                    elif severity_change < 0:

                        trend = "Improving"

                    elif warning_count_change > 0:

                        trend = "Deteriorating"

                    elif warning_count_change < 0:

                        trend = "Improving"

                    else:

                        trend = "Stable"

            records.append({
                "ticker": ticker,
                "company_name": row["company_name"],
                "fiscal_year": row["fiscal_year"],
                "risk_level": row["risk_level"],
                "previous_risk_level": previous_level,
                "risk_severity_score": current_score,
                "previous_risk_severity_score": (
                    previous_score
                ),
                "severity_change": severity_change,
                "triggered_warnings": (
                    row["triggered_warnings"]
                ),
                "previous_triggered_warnings": (
                    previous_warnings
                ),
                "warning_count_change": (
                    warning_count_change
                ),
                "evaluation_coverage_pct": (
                    row["evaluation_coverage_pct"]
                ),
                "coverage_status": row["coverage_status"],
                "risk_trend": trend,
                "financial_data_status": (
                    row["financial_data_status"]
                ),
                "debt_data_quality_status": (
                    row["debt_data_quality_status"]
                ),
                "source_warning_count": (
                    row["source_warning_count"]
                ),
                "warning_model_version": MODEL_VERSION,
            })

            previous = row

    return pd.DataFrame(records)


# ==================================================
# 5. COMPANY LIFECYCLE SUMMARY
# ==================================================

def generate_lifecycle_summary(history):

    records = []

    for (ticker, year), group in history.groupby(
        ["ticker", "fiscal_year"],
        sort=True,
    ):

        counts = group[
            "risk_lifecycle"
        ].value_counts()

        record = {
            "ticker": ticker,
            "company_name": group[
                "company_name"
            ].iloc[0],
            "fiscal_year": year,
            "total_rules": len(group),
        }

        for status in LIFECYCLE_STATUSES:

            column = (
                status.lower().replace(" ", "_")
                + "_count"
            )

            record[column] = int(
                counts.get(status, 0)
            )

        record["active_warnings"] = int(
            group["evaluation_status"]
            .eq("Triggered")
            .sum()
        )

        record["persistent_warnings"] = int(
            group["persistent_risk"]
            .eq(True)
            .sum()
        )

        record["financial_data_status"] = group[
            "financial_data_status"
        ].iloc[0]

        record["debt_data_quality_status"] = group[
            "debt_data_quality_status"
        ].iloc[0]

        record["source_warning_count"] = group[
            "source_warning_count"
        ].iloc[0]

        record["warning_model_version"] = MODEL_VERSION

        records.append(record)

    return pd.DataFrame(records)


# ==================================================
# 6. OUTPUT VALIDATION
# ==================================================

def validate_history(
    evaluations,
    history,
    trends,
    lifecycle_summary,
):

    expected_company_years = (
        len(COMPANIES)
        * (END_YEAR - START_YEAR + 1)
    )

    expected_positions = (
        expected_company_years
        * len(WARNING_RULES)
    )

    if len(history) != expected_positions:
        raise ValueError(
            "Unexpected warning history count."
        )

    if len(trends) != expected_company_years:
        raise ValueError(
            "Unexpected company trend count."
        )

    if len(lifecycle_summary) != expected_company_years:
        raise ValueError(
            "Unexpected lifecycle summary count."
        )

    keys = [
        "ticker",
        "fiscal_year",
        "rule_id",
    ]

    if history.duplicated(keys).any():
        raise ValueError(
            "Duplicate warning history records."
        )

    if not history["risk_lifecycle"].isin(
        LIFECYCLE_STATUSES
    ).all():
        raise ValueError(
            "Invalid risk lifecycle status."
        )

    source_status = evaluations.set_index(
        keys
    )["evaluation_status"].sort_index()

    history_status = history.set_index(
        keys
    )["evaluation_status"].sort_index()

    if not source_status.equals(history_status):
        raise ValueError(
            "Historical evaluation status mismatch."
        )

    active_lifecycles = {
        "New",
        "Persistent",
        "Recurring",
        "Continuity Unknown",
    }

    active = history[
        history["evaluation_status"] == "Triggered"
    ]

    if not active["risk_lifecycle"].isin(
        active_lifecycles
    ).all():
        raise ValueError(
            "Invalid active warning lifecycle."
        )

    persistent = history[
        history["persistent_risk"].eq(True)
    ]

    if not persistent[
        "consecutive_trigger_years"
    ].ge(PERSISTENCE_MINIMUM_YEARS).all():
        raise ValueError(
            "Invalid persistent risk duration."
        )

    if not persistent[
        "evaluation_status"
    ].eq("Triggered").all():
        raise ValueError(
            "Inactive warning marked persistent."
        )

    resolved = history[
        history["risk_lifecycle"] == "Resolved"
    ]

    if not resolved[
        "previous_evaluation_status"
    ].eq("Triggered").all():
        raise ValueError(
            "Resolved warning lacks prior trigger."
        )

    if not resolved[
        "evaluation_status"
    ].eq("Normal").all():
        raise ValueError(
            "Invalid resolved warning status."
        )

    unavailable = history[
        history["evaluation_status"] == NOT_EVALUATED
    ]

    if unavailable[
        "consecutive_trigger_years"
    ].notna().any():
        raise ValueError(
            "Unavailable evaluation has a known streak."
        )

    if unavailable[
        "persistent_risk"
    ].notna().any():
        raise ValueError(
            "Unavailable evaluation has persistence flag."
        )

    lifecycle_columns = [
        status.lower().replace(" ", "_") + "_count"
        for status in LIFECYCLE_STATUSES
    ]

    if not lifecycle_summary[
        lifecycle_columns
    ].sum(axis=1).eq(
        lifecycle_summary["total_rules"]
    ).all():
        raise ValueError(
            "Lifecycle summary count mismatch."
        )

    if lifecycle_summary[
        "active_warnings"
    ].sum() != len(active):
        raise ValueError(
            "Active warning total mismatch."
        )

    if lifecycle_summary[
        "persistent_warnings"
    ].sum() != len(persistent):
        raise ValueError(
            "Persistent warning total mismatch."
        )

    print("Historical risk validation: PASSED")


# ==================================================
# 7. EXPORT REPORTS
# ==================================================

def export_reports(
    history,
    trends,
    lifecycle_summary,
):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    persistent = history[
        history["persistent_risk"].eq(True)
    ].copy()

    latest_persistent = persistent[
        persistent["fiscal_year"] == END_YEAR
    ].copy()

    resolved = history[
        history["risk_lifecycle"] == "Resolved"
    ].copy()

    reports = {
        "warning_lifecycle_history.csv": history,
        "persistent_financial_risks.csv": persistent,
        "latest_persistent_risks.csv": latest_persistent,
        "resolved_financial_warnings.csv": resolved,
        "company_risk_trends.csv": trends,
        "warning_lifecycle_summary.csv": lifecycle_summary,
    }

    print("\nGENERATED HISTORICAL RISK REPORTS")
    print("-" * 65)

    for filename, report in reports.items():

        report.to_csv(
            OUTPUT_DIR / filename,
            index=False,
        )

        print(
            f"{filename}: {len(report)} records"
        )

    return persistent, latest_persistent, resolved


# ==================================================
# 8. EXECUTION SUMMARY
# ==================================================

def print_summary(
    history,
    trends,
    persistent,
    latest_persistent,
    resolved,
):

    print("\nWARNING LIFECYCLE DISTRIBUTION")
    print("-" * 65)

    for status in LIFECYCLE_STATUSES:

        count = history[
            "risk_lifecycle"
        ].eq(status).sum()

        print(f"{status:<25} {count}")

    print("\nPERSISTENT RISK SUMMARY")
    print("-" * 65)

    print(
        f"Historical persistent warnings: "
        f"{len(persistent)}"
    )

    print(
        f"Latest persistent warnings: "
        f"{len(latest_persistent)}"
    )

    print(
        f"Resolved warning observations: "
        f"{len(resolved)}"
    )

    print("\nLATEST PERSISTENT FINANCIAL RISKS")
    print("-" * 65)

    if latest_persistent.empty:

        print("No persistent warnings detected.")

    else:

        print(
            latest_persistent[
                [
                    "ticker",
                    "rule_id",
                    "rule_name",
                    "risk_severity",
                    "consecutive_trigger_years",
                ]
            ].to_string(index=False)
        )

    print("\nCOMPANY RISK TREND DISTRIBUTION")
    print("-" * 65)

    print(
        trends["risk_trend"]
        .value_counts()
        .to_string()
    )

    print("\nLATEST COMPANY RISK TRENDS")
    print("-" * 65)

    latest = trends[
        trends["fiscal_year"] == END_YEAR
    ]

    print(
        latest[
            [
                "ticker",
                "previous_risk_level",
                "risk_level",
                "warning_count_change",
                "risk_trend",
            ]
        ].to_string(index=False)
    )

    print("\nHistorical risk analysis: SUCCESSFUL")

    print(
        "Note: Persistence refers to observed "
        "consecutive fiscal years only."
    )

    print(
        "Unavailable observations interrupt "
        "confirmed warning continuity."
    )

    print(
        "Risk resolution means a rule no longer "
        "triggers, not that the underlying issue "
        "has been independently resolved."
    )

    print("=" * 65)


# ==================================================
# 9. MAIN EXECUTION
# ==================================================

def main():

    print("=" * 65)
    print("HISTORICAL AND PERSISTENT RISK ANALYSIS")
    print("=" * 65)

    validate_warning_configuration()

    evaluations = load_warning_evaluations()

    print(
        f"Loaded warning evaluations: {len(evaluations)}"
    )

    company_profiles = (
        generate_company_risk_profiles(evaluations)
    )

    history = generate_warning_history(
        evaluations
    )

    trends = generate_company_risk_trends(
        company_profiles
    )

    lifecycle_summary = (
        generate_lifecycle_summary(history)
    )

    validate_history(
        evaluations,
        history,
        trends,
        lifecycle_summary,
    )

    persistent, latest_persistent, resolved = (
        export_reports(
            history,
            trends,
            lifecycle_summary,
        )
    )

    print_summary(
        history,
        trends,
        persistent,
        latest_persistent,
        resolved,
    )


if __name__ == "__main__":
    main()
