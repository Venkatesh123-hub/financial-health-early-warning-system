
"""
Financial Early Warning System Excel Reporting.

Creates a professionally formatted Excel workbook
with executive summaries, financial risk heatmaps,
historical trends and management recommendations.
"""

from pathlib import Path
from collections import Counter
import os

import pandas as pd

from openpyxl import Workbook, load_workbook
from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment,
    Border,
    Side,
)
from openpyxl.chart import (
    BarChart,
    LineChart,
    Reference,
)
from openpyxl.utils import get_column_letter

from warning_config import (
    WARNING_RULES,
    RISK_CATEGORIES,
    MODEL_VERSION,
    START_YEAR,
    END_YEAR,
    PERSISTENCE_MINIMUM_YEARS,
)


# ==================================================
# 1. FILE CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

WARNING_DIR = BASE_DIR / "data/warnings"

EXCEL_DIR = BASE_DIR / "excel"

OUTPUT_FILE = (
    EXCEL_DIR / "financial_early_warning_report.xlsx"
)

TEMP_FILE = (
    EXCEL_DIR / "financial_early_warning_report.tmp.xlsx"
)

NAVY = "17365D"
BLUE = "4472C4"
LIGHT_BLUE = "EAF1F8"
WHITE = "FFFFFF"
DARK = "243447"
GREEN = "C6EFCE"
GREEN_TEXT = "006100"
RED = "FFC7CE"
RED_TEXT = "9C0006"
ORANGE = "FCE4D6"
AMBER = "FFEB9C"
AMBER_TEXT = "9C6500"
GRAY = "E7E6E6"

RISK_COLORS = {
    "Critical": (RED, RED_TEXT),
    "High": (ORANGE, RED_TEXT),
    "Medium": (AMBER, AMBER_TEXT),
    "Low": (LIGHT_BLUE, NAVY),
    "Normal": (GREEN, GREEN_TEXT),
    "Insufficient Data": (GRAY, DARK),
    "Not Evaluated": (GRAY, DARK),
    "PASS": (GREEN, GREEN_TEXT),
    "FAIL": (RED, RED_TEXT),
    "WARNING": (AMBER, AMBER_TEXT),
    "Triggered": (ORANGE, RED_TEXT),
    "Persistent": (ORANGE, RED_TEXT),
    "Resolved": (GREEN, GREEN_TEXT),
    "Improving": (GREEN, GREEN_TEXT),
    "Deteriorating": (RED, RED_TEXT),
    "Conditional Pass": (AMBER, AMBER_TEXT),
    "Not Comparable": (GRAY, DARK),
    "Continuity Unknown": (GRAY, DARK),
    "P1 - Immediate Review": (RED, RED_TEXT),
    "P2 - Priority Review": (ORANGE, RED_TEXT),
    "P3 - Monitor": (AMBER, AMBER_TEXT),
    "P4 - Routine Review": (LIGHT_BLUE, NAVY),
    "Routine Monitoring": (GREEN, GREEN_TEXT),
    "Data Review Required": (AMBER, AMBER_TEXT),
}

REPORT_SHEETS = {
    "Company Risk Profiles":
        "company_risk_profiles.csv",

    "Annual Risk Trends":
        "annual_risk_summary.csv",

    "Warning Evaluations":
        "financial_warning_evaluations.csv",

    "Triggered Warnings":
        "triggered_financial_warnings.csv",

    "Unavailable Evaluations":
        "unavailable_warning_evaluations.csv",

    "Lifecycle History":
        "warning_lifecycle_history.csv",

    "Persistent Risks":
        "persistent_financial_risks.csv",

    "Resolved Warnings":
        "resolved_financial_warnings.csv",

    "Company Risk Trends":
        "company_risk_trends.csv",

    "Lifecycle Summary":
        "warning_lifecycle_summary.csv",

    "Recommendations":
        "risk_management_recommendations.csv",

    "Consolidated Actions":
        "consolidated_management_actions.csv",

    "Latest Action Plan":
        "latest_management_action_plan.csv",

    "Management Review":
        "company_management_review_summary.csv",

    "Validation Report":
        "warning_system_validation_report.csv",
}


# ==================================================
# 2. LOAD INPUT REPORTS
# ==================================================

def load_reports():

    reports = {}

    filenames = set(REPORT_SHEETS.values())

    filenames.update([
        "category_risk_profiles.csv",
        "latest_company_risk_comparison.csv",
        "latest_persistent_risks.csv",
    ])

    for filename in sorted(filenames):

        path = WARNING_DIR / filename

        if not path.exists():
            raise FileNotFoundError(filename)

        reports[filename] = pd.read_csv(path)

    validation = reports[
        "warning_system_validation_report.csv"
    ]

    if validation.empty:
        raise ValueError(
            "Validation report is empty."
        )

    if not validation["status"].isin(
        ["PASS", "WARNING", "FAIL"]
    ).all():
        raise ValueError(
            "Invalid validation status."
        )

    if validation["status"].eq("FAIL").any():
        raise ValueError(
            "Excel export blocked by failed validation."
        )

    return reports


# ==================================================
# 3. EXCEL FORMATTING UTILITIES
# ==================================================

def excel_value(value):

    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        return value.item()

    return value


def apply_status_style(cell):

    if isinstance(cell.value, str):

        colors = RISK_COLORS.get(cell.value)

        if colors:

            background, foreground = colors

            cell.fill = PatternFill(
                "solid",
                fgColor=background,
            )

            cell.font = Font(
                name="Calibri",
                size=11,
                bold=True,
                color=foreground,
            )


def style_header(cell):

    cell.fill = PatternFill(
        "solid",
        fgColor=NAVY,
    )

    cell.font = Font(
        name="Calibri",
        size=11,
        bold=True,
        color=WHITE,
    )

    cell.alignment = Alignment(
        horizontal="center",
        vertical="center",
        wrap_text=True,
    )


def format_data_sheet(ws):

    ws.sheet_view.showGridLines = False

    ws.freeze_panes = "A2"

    ws.sheet_view.zoomScale = 90

    ws.sheet_properties.tabColor = BLUE

    ws.row_dimensions[1].height = 32

    for cell in ws[1]:
        style_header(cell)

    headers = {
        cell.column: str(cell.value)
        for cell in ws[1]
    }

    for row in ws.iter_rows(min_row=2):

        row_number = row[0].row

        for cell in row:

            cell.font = Font(
                name="Calibri",
                size=11,
                color=DARK,
            )

            cell.alignment = Alignment(
                vertical="center",
                wrap_text=True,
            )

            if row_number % 2 == 0:

                cell.fill = PatternFill(
                    "solid",
                    fgColor=LIGHT_BLUE,
                )

            if isinstance(cell.value, float):

                cell.number_format = (
                    "#,##0.00;[Red](#,##0.00);0.00"
                )

            elif (
                isinstance(cell.value, int)
                and not isinstance(cell.value, bool)
            ):

                if headers[cell.column] in (
                    "fiscal_year",
                    "first_observed_trigger_year",
                    "last_observed_trigger_year",
                ):

                    cell.number_format = "0"

                else:

                    cell.number_format = "#,##0"

            apply_status_style(cell)

    for column in ws.iter_cols():

        header = str(column[0].value)

        sample = column[:201]

        max_length = max(
            len(str(cell.value))
            if cell.value is not None
            else 0
            for cell in sample
        )

        if header in (
            "details",
            "evidence",
            "description",
            "supporting_evidence",
            "management_recommendation",
            "recommendation",
            "review_objective",
            "follow_up_metrics",
        ):

            width = 60

        else:

            width = min(
                max(max_length + 3, 14),
                38,
            )

        ws.column_dimensions[
            get_column_letter(column[0].column)
        ].width = width

    ws.auto_filter.ref = ws.dimensions


def write_dataframe(wb, title, data):

    ws = wb.create_sheet(title)

    ws.append(list(data.columns))

    for row in data.itertuples(
        index=False,
        name=None,
    ):

        ws.append([
            excel_value(value)
            for value in row
        ])

    format_data_sheet(ws)

    return ws


# ==================================================
# 4. EXECUTIVE SUMMARY
# ==================================================

def create_executive_summary(wb, reports):

    ws = wb.active

    ws.title = "Executive Summary"

    ws.sheet_view.showGridLines = False

    ws.sheet_view.zoomScale = 85

    ws.sheet_properties.tabColor = NAVY

    ws.merge_cells("A1:H2")

    ws["A1"] = "FINANCIAL EARLY WARNING SYSTEM"

    ws["A1"].font = Font(
        name="Calibri",
        size=23,
        bold=True,
        color=WHITE,
    )

    ws["A1"].fill = PatternFill(
        "solid",
        fgColor=NAVY,
    )

    ws["A1"].alignment = Alignment(
        vertical="center",
        horizontal="center",
    )

    ws.row_dimensions[1].height = 30
    ws.row_dimensions[2].height = 20

    ws.merge_cells("A3:H3")

    ws["A3"] = (
        f"FY{START_YEAR}–FY{END_YEAR} | "
        f"Financial Risk Analytics | Model {MODEL_VERSION}"
    )

    ws["A3"].font = Font(
        italic=True,
        color=DARK,
        size=11,
    )

    evaluations = reports[
        "financial_warning_evaluations.csv"
    ]

    warnings = reports[
        "triggered_financial_warnings.csv"
    ]

    persistent = reports[
        "persistent_financial_risks.csv"
    ]

    actions = reports[
        "consolidated_management_actions.csv"
    ]

    validation = reports[
        "warning_system_validation_report.csv"
    ]

    validation_counts = Counter(
        validation["status"]
    )

    metrics = [
        ("Companies analyzed",
         evaluations["ticker"].nunique()),

        ("Financial risk rules",
         len(WARNING_RULES)),

        ("Rule evaluations",
         len(evaluations)),

        ("Triggered warnings",
         len(warnings)),

        ("Persistent observations",
         len(persistent)),

        ("Management actions",
         len(actions)),

        ("Independent validation checks",
         len(validation)),

        ("Failed validation checks",
         validation_counts["FAIL"]),

        ("Existing source warnings",
         validation_counts["WARNING"]),
    ]

    ws["A5"] = "KEY PERFORMANCE INDICATORS"
    style_header(ws["A5"])

    ws["B5"] = "VALUE"
    style_header(ws["B5"])

    for index, (label, value) in enumerate(
        metrics,
        start=6,
    ):

        ws.cell(index, 1, label)
        ws.cell(index, 2, int(value))

        ws.cell(index, 1).font = Font(
            bold=True,
            color=DARK,
        )

        ws.cell(index, 2).font = Font(
            size=14,
            bold=True,
            color=NAVY,
        )

        ws.cell(index, 2).number_format = "#,##0"

        for cell in ws[index][:2]:

            cell.fill = PatternFill(
                "solid",
                fgColor=LIGHT_BLUE,
            )

    ws.merge_cells("A16:H16")

    ws["A16"] = (
        f"FY{END_YEAR} COMPANY RISK COMPARISON"
    )

    style_header(ws["A16"])

    latest = reports[
        "latest_company_risk_comparison.csv"
    ]

    columns = [
        "ticker",
        "company_name",
        "risk_level",
        "triggered_warnings",
        "evaluation_coverage_pct",
    ]

    display_headers = [
        "Ticker",
        "Company",
        "Risk Level",
        "Warnings",
        "Coverage (%)",
    ]

    for column, header in enumerate(
        display_headers,
        start=1,
    ):

        style_header(
            ws.cell(17, column, header)
        )

    for index, row in enumerate(
        latest[columns].itertuples(
            index=False,
            name=None,
        ),
        start=18,
    ):

        for column, value in enumerate(
            row,
            start=1,
        ):

            cell = ws.cell(
                index,
                column,
                excel_value(value),
            )

            cell.alignment = Alignment(
                vertical="center",
                wrap_text=True,
            )

            apply_status_style(cell)

    ws.merge_cells("A23:H23")

    ws["A23"] = "EXECUTIVE MANAGEMENT OBSERVATIONS"

    style_header(ws["A23"])

    latest_actions = reports[
        "latest_management_action_plan.csv"
    ]

    current_row = 24

    for row in latest_actions.to_dict("records"):

        ws.merge_cells(
            start_row=current_row,
            start_column=1,
            end_row=current_row,
            end_column=8,
        )

        cell = ws.cell(
            current_row,
            1,
            (
                f"{row['ticker']} | "
                f"{row['action_group']} | "
                f"{row['action_priority']}"
            ),
        )

        cell.fill = PatternFill(
            "solid",
            fgColor=ORANGE,
        )

        cell.font = Font(
            bold=True,
            color=RED_TEXT,
        )

        current_row += 1

        ws.merge_cells(
            start_row=current_row,
            start_column=1,
            end_row=current_row,
            end_column=8,
        )

        ws.cell(
            current_row,
            1,
            row["management_recommendation"],
        ).alignment = Alignment(
            wrap_text=True,
            vertical="center",
        )

        ws.row_dimensions[
            current_row
        ].height = 55

        current_row += 2

    notes = [
        "Normal means no configured warning triggered; "
        "it does not mean risk-free.",

        "Risk severity is not a probability of distress.",

        "Recommendations are illustrative analytical "
        "proposals, not actual management decisions.",

        "Existing financial source warnings require "
        "further verification.",
    ]

    current_row += 1

    for note in notes:

        ws.merge_cells(
            start_row=current_row,
            start_column=1,
            end_row=current_row,
            end_column=8,
        )

        cell = ws.cell(
            current_row,
            1,
            note,
        )

        cell.font = Font(
            italic=True,
            color=DARK,
        )

        cell.alignment = Alignment(
            wrap_text=True,
            vertical="center",
        )

        ws.row_dimensions[
            current_row
        ].height = 28

        current_row += 1

    widths = {
        "A": 37,
        "B": 21,
        "C": 22,
        "D": 17,
        "E": 19,
        "F": 16,
        "G": 16,
        "H": 16,
    }

    for column, width in widths.items():

        ws.column_dimensions[
            column
        ].width = width

    ws.freeze_panes = "A5"

    return ws


# ==================================================
# 5. FINANCIAL RISK HEATMAP
# ==================================================

def create_risk_heatmap(wb, reports):

    data = reports[
        "category_risk_profiles.csv"
    ]

    latest = data[
        data["fiscal_year"].eq(END_YEAR)
    ]

    heatmap = latest.pivot(
        index="risk_category",
        columns="ticker",
        values="risk_level",
    ).reindex(
        RISK_CATEGORIES
    ).reset_index()

    ws = write_dataframe(
        wb,
        "Risk Heatmap",
        heatmap,
    )

    for row in ws.iter_rows(min_row=2):

        ws.row_dimensions[
            row[0].row
        ].height = 34

        for cell in row:

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
                wrap_text=True,
            )

    ws.column_dimensions["A"].width = 25

    for column in range(
        2,
        ws.max_column + 1,
    ):

        ws.column_dimensions[
            get_column_letter(column)
        ].width = 23

    note_row = ws.max_row + 3

    ws.cell(
        note_row,
        1,
        f"Risk category comparison for FY{END_YEAR}",
    )

    ws.cell(
        note_row + 1,
        1,
        "Severity reflects the highest triggered rule.",
    )

    ws.cell(
        note_row + 2,
        1,
        "Normal is not a guarantee of financial safety.",
    )

    ws.sheet_properties.tabColor = "ED7D31"

    return ws


# ==================================================
# 6. WARNING RULE DICTIONARY
# ==================================================

def create_warning_rules(wb):

    records = []

    for rule_id, rule in WARNING_RULES.items():

        records.append({
            "rule_id": rule_id,
            "rule_name": rule["name"],
            "risk_category": rule["category"],
            "metric": rule["metric"],
            "comparison": rule["comparison"],
            "operator": rule["operator"],
            "threshold": rule["threshold"],
            "severity": rule["severity"],
            "unit": rule["unit"],
            "requires_previous_year": (
                rule["requires_previous_year"]
            ),
            "description": rule["description"],
            "recommendation": rule["recommendation"],
        })

    return write_dataframe(
        wb,
        "Warning Rules",
        pd.DataFrame(records),
    )


# ==================================================
# 7. DATA QUALITY NOTES
# ==================================================

def create_data_quality_notes(wb, reports):

    validation = reports[
        "warning_system_validation_report.csv"
    ]

    warnings = validation[
        validation["status"].eq("WARNING")
    ].copy()

    return write_dataframe(
        wb,
        "Data Quality Notes",
        warnings,
    )


# ==================================================
# 8. MODEL METHODOLOGY
# ==================================================

def create_methodology(wb):

    records = [
        (
            "Model",
            "Financial Early Warning System",
        ),
        (
            "Version",
            MODEL_VERSION,
        ),
        (
            "Analysis period",
            f"FY{START_YEAR}–FY{END_YEAR}",
        ),
        (
            "Source",
            "SEC EDGAR public financial statements",
        ),
        (
            "Financial risk rules",
            str(len(WARNING_RULES)),
        ),
        (
            "Risk categories",
            " | ".join(RISK_CATEGORIES),
        ),
        (
            "Risk classification",
            "Highest severity among triggered warnings.",
        ),
        (
            "Persistence",
            f"At least {PERSISTENCE_MINIMUM_YEARS} "
            "consecutive observed triggered fiscal years.",
        ),
        (
            "Missing data",
            "Missing observations are not treated as zero.",
        ),
        (
            "Incomplete coverage",
            "No triggered warnings with unavailable "
            "evaluations results in Insufficient Data.",
        ),
        (
            "Risk trends",
            "Compare consecutive years only when both "
            "have complete rule evaluation coverage.",
        ),
        (
            "Priority P1",
            "Critical warning or persistent High warning.",
        ),
        (
            "Priority P2",
            "Nonpersistent High or persistent Medium warning.",
        ),
        (
            "Priority P3",
            "Nonpersistent Medium warning.",
        ),
        (
            "Priority P4",
            "Low warning.",
        ),
        (
            "Consolidation",
            "Related financial warnings are grouped "
            "into management actions.",
        ),
        (
            "Debt data",
            "Debt-sensitive KPIs with unresolved source "
            "concerns are excluded from warning rules.",
        ),
        (
            "Financial source quality",
            "Existing source warnings remain visible "
            "and require further verification.",
        ),
        (
            "Validation",
            "Independent calculations and automated "
            "unit and regression testing.",
        ),
        (
            "Threshold limitations",
            "Illustrative thresholds are not "
            "statistically calibrated.",
        ),
        (
            "Historical limitation",
            "Annual observations do not establish "
            "continuous intra-year risk conditions.",
        ),
        (
            "Predictive limitation",
            "This is a rule-based historical screening "
            "system, not a bankruptcy prediction model.",
        ),
        (
            "Disclaimer",
            "Independent educational portfolio project. "
            "Not investment advice or a credit rating.",
        ),
    ]

    ws = write_dataframe(
        wb,
        "Model Methodology",
        pd.DataFrame(
            records,
            columns=[
                "methodology_component",
                "description",
            ],
        ),
    )

    ws.column_dimensions["A"].width = 34

    ws.column_dimensions["B"].width = 95

    for row in range(
        2,
        ws.max_row + 1,
    ):

        ws.row_dimensions[row].height = 35

    return ws


# ==================================================
# 9. EXCEL CHARTS
# ==================================================

def find_column(ws, name):

    for cell in ws[1]:

        if cell.value == name:
            return cell.column

    raise ValueError(
        f"Missing chart column: {name}"
    )


def create_annual_charts(wb):

    ws = wb["Annual Risk Trends"]

    last_row = ws.max_row

    year_column = find_column(
        ws, "fiscal_year"
    )

    categories = Reference(
        ws,
        min_col=year_column,
        min_row=2,
        max_row=last_row,
    )

    chart_configs = [
        {
            "column": "triggered_warnings",
            "title": "Annual Triggered Financial Warnings",
            "y_title": "Warning Count",
            "color": "4472C4",
            "maximum": None,
            "major_unit": 2,
            "number_format": "0",
            "anchor": "A10",
        },
        {
            "column": "evaluation_coverage_pct",
            "title": "Annual Rule Evaluation Coverage",
            "y_title": "Coverage (%)",
            "color": "21966C",
            "maximum": 100,
            "major_unit": 20,
            "number_format": '0"%"',
            "anchor": "A32",
        },
    ]

    for config in chart_configs:

        chart = LineChart()

        chart.title = config["title"]

        chart.style = 13

        chart.height = 10
        chart.width = 23

        chart.x_axis.title = "Fiscal Year"
        chart.y_axis.title = config["y_title"]

        chart.x_axis.delete = False
        chart.y_axis.delete = False

        chart.x_axis.tickLblPos = "low"
        chart.y_axis.tickLblPos = "low"

        chart.x_axis.tickMarkSkip = 1
        chart.x_axis.tickLblSkip = 1

        chart.y_axis.scaling.min = 0

        chart.y_axis.majorUnit = (
            config["major_unit"]
        )

        chart.y_axis.numFmt = (
            config["number_format"]
        )

        if config["maximum"] is not None:

            chart.y_axis.scaling.max = (
                config["maximum"]
            )

        value_column = find_column(
            ws, config["column"]
        )

        chart.add_data(
            Reference(
                ws,
                min_col=value_column,
                min_row=1,
                max_row=last_row,
            ),
            titles_from_data=True,
        )

        chart.set_categories(categories)

        chart.legend = None
        chart.varyColors = False
        chart.smooth = False

        series = chart.series[0]

        series.smooth = False

        series.graphicalProperties.line.solidFill = (
            config["color"]
        )

        series.graphicalProperties.line.width = 28000

        series.marker.symbol = "circle"
        series.marker.size = 7

        series.marker.graphicalProperties.solidFill = (
            config["color"]
        )

        series.marker.graphicalProperties.line.solidFill = (
            config["color"]
        )

        ws.add_chart(
            chart,
            config["anchor"],
        )

def create_executive_charts(wb, reports):

    ws = wb["Executive Summary"]

    # Chart data is placed below the executive notes.

    start_row = 42

    ws.cell(start_row, 1, "Priority")

    ws.cell(start_row, 2, "Action Count")

    actions = reports[
        "consolidated_management_actions.csv"
    ]

    for index in range(1, 5):

        ws.cell(
            start_row + index,
            1,
            f"P{index}",
        )

        ws.cell(
            start_row + index,
            2,
            int(
                actions["priority_score"]
                .eq(index).sum()
            ),
        )

    chart = BarChart()

    chart.title = "Management Action Priorities"

    chart.y_axis.title = "Actions"

    chart.x_axis.title = "Priority"

    chart.height = 9

    chart.width = 19

    chart.add_data(
        Reference(
            ws,
            min_col=2,
            min_row=start_row,
            max_row=start_row + 4,
        ),
        titles_from_data=True,
    )

    chart.set_categories(
        Reference(
            ws,
            min_col=1,
            min_row=start_row + 1,
            max_row=start_row + 4,
        )
    )

    chart.legend = None

    chart.y_axis.scaling.min = 0

    ws.add_chart(chart, "D40")

    start_row = 65

    ws.cell(start_row, 1, "Lifecycle")

    ws.cell(start_row, 2, "Observations")

    history = reports[
        "warning_lifecycle_history.csv"
    ]

    counts = history[
        "risk_lifecycle"
    ].value_counts()

    statuses = [
        "New",
        "Persistent",
        "Recurring",
        "Resolved",
        "Normal",
        "Not Evaluated",
        "Continuity Unknown",
    ]

    for index, status in enumerate(
        statuses,
        start=1,
    ):

        ws.cell(
            start_row + index,
            1,
            status,
        )

        ws.cell(
            start_row + index,
            2,
            int(counts.get(status, 0)),
        )

    lifecycle_chart = BarChart()

    lifecycle_chart.type = "bar"

    lifecycle_chart.title = (
        "Warning Lifecycle Distribution"
    )

    lifecycle_chart.height = 10

    lifecycle_chart.width = 19

    lifecycle_chart.add_data(
        Reference(
            ws,
            min_col=2,
            min_row=start_row,
            max_row=start_row + len(statuses),
        ),
        titles_from_data=True,
    )

    lifecycle_chart.set_categories(
        Reference(
            ws,
            min_col=1,
            min_row=start_row + 1,
            max_row=start_row + len(statuses),
        )
    )

    lifecycle_chart.legend = None

    ws.add_chart(
        lifecycle_chart,
        "D63",
    )


# ==================================================
# 10. WORKBOOK VALIDATION
# ==================================================

def validate_workbook(path, reports):

    wb = load_workbook(path)

    try:

        if len(wb.sheetnames) != 20:
            raise ValueError(
                "Expected exactly 20 worksheets."
            )

        for sheet_name, filename in (
            REPORT_SHEETS.items()
        ):

            expected = len(reports[filename])

            actual = (
                wb[sheet_name].max_row - 1
            )

            if actual != expected:

                raise ValueError(
                    f"{sheet_name}: expected "
                    f"{expected}, found {actual}"
                )

        chart_count = sum(
            len(ws._charts)
            for ws in wb.worksheets
        )

        if chart_count != 4:
            raise ValueError(
                "Expected exactly four charts."
            )

        if wb.active.title != "Executive Summary":

            raise ValueError(
                "Executive Summary must be active."
            )

        print("Workbook validation: PASSED")

        return chart_count

    finally:

        wb.close()


# ==================================================
# 11. MAIN EXECUTION
# ==================================================

def main():

    print("=" * 65)

    print(
        "FINANCIAL EARLY WARNING EXCEL REPORT"
    )

    print("=" * 65)

    EXCEL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    reports = load_reports()

    print(
        f"Loaded source reports: {len(reports)}"
    )

    wb = Workbook()

    create_executive_summary(
        wb,
        reports,
    )

    write_dataframe(
        wb,
        "Company Risk Profiles",
        reports["company_risk_profiles.csv"],
    )

    create_risk_heatmap(
        wb,
        reports,
    )

    for sheet_name, filename in (
        REPORT_SHEETS.items()
    ):

        if sheet_name == "Company Risk Profiles":
            continue

        write_dataframe(
            wb,
            sheet_name,
            reports[filename],
        )

        if sheet_name == "Unavailable Evaluations":

            create_warning_rules(wb)

    create_data_quality_notes(
        wb,
        reports,
    )

    create_methodology(wb)

    create_annual_charts(wb)

    create_executive_charts(
        wb,
        reports,
    )

    wb.active = 0

    print("\nGENERATED WORKSHEETS")
    print("-" * 65)

    for index, ws in enumerate(
        wb.worksheets,
        start=1,
    ):

        print(
            f"{index:02d}. "
            f"{ws.title:<28} "
            f"Rows: {ws.max_row}"
        )

    try:

        wb.save(TEMP_FILE)

        wb.close()

        chart_count = validate_workbook(
            TEMP_FILE,
            reports,
        )

        os.replace(
            TEMP_FILE,
            OUTPUT_FILE,
        )

    finally:

        if TEMP_FILE.exists():
            TEMP_FILE.unlink()

    print("\nEXCEL REPORT SUMMARY")
    print("-" * 65)

    print("Total worksheets: 20")

    print(
        f"Total charts: {chart_count}"
    )

    print(
        f"Workbook size: "
        f"{OUTPUT_FILE.stat().st_size / 1024:.2f} KB"
    )

    print(
        f"Output file: "
        f"{OUTPUT_FILE.relative_to(BASE_DIR).as_posix()}"
    )

    print(
        "\nExcel report generation: SUCCESSFUL"
    )

    print("=" * 65)


if __name__ == "__main__":
    main()
