
"""
Project: Financial Health & Early Warning System
File: export_scoring_excel.py

Purpose:
    Generate a professional Excel financial health
    scoring report from validated project outputs.
"""

from pathlib import Path
import math
import xml.etree.ElementTree as ET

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
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter

from scoring_config import (
    MODEL_NAME,
    MODEL_VERSION,
    SCORING_KPIS,
    CATEGORY_WEIGHTS,
    HEALTH_CLASSIFICATIONS,
)


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

SCORING_DIR = BASE_DIR / "data" / "scoring"

EXCEL_DIR = BASE_DIR / "excel"

OUTPUT_FILE = (
    EXCEL_DIR / "financial_health_scoring_report.xlsx"
)

TEMP_FILE = (
    EXCEL_DIR / "financial_health_scoring_report.tmp.xlsx"
)

REPORT_FILES = {

    "Health Scores":
        "financial_health_scores.csv",

    "Category Scores":
        "category_health_scores.csv",

    "Historical Trends":
        "health_score_trends.csv",

    "Peer Rankings":
        "health_score_peer_rankings.csv",

    "KPI Contributions":
        "kpi_score_contributions.csv",

    "Normalized KPIs":
        "normalized_kpi_scores.csv",

    "Coverage Analysis":
        "scoring_coverage_report.csv",

    "Normalization Summary":
        "normalization_summary.csv",

    "Sensitivity Results":
        "score_sensitivity_results.csv",

    "Sensitivity Summary":
        "score_sensitivity_summary.csv",

    "Scenario Weights":
        "sensitivity_scenario_weights.csv",

    "Scenario Rankings":
        "sensitivity_peer_rankings.csv",

    "Data Quality":
        "scoring_data_quality.csv",

    "Validation Results":
        "health_score_validation_report.csv",
}

EXPECTED_ROWS = {

    "Health Scores": 15,
    "Category Scores": 90,
    "Historical Trends": 15,
    "Peer Rankings": 15,
    "KPI Contributions": 180,
    "Normalized KPIs": 180,
    "Coverage Analysis": 105,
    "Normalization Summary": 12,
    "Sensitivity Results": 75,
    "Sensitivity Summary": 15,
    "Scenario Weights": 30,
    "Scenario Rankings": 75,
    "Data Quality": 29,
    "Validation Results": 5314,
}

SHEET_ORDER = [

    "Executive Summary",
    "Health Scores",
    "Category Scores",
    "Historical Trends",
    "Peer Rankings",
    "KPI Contributions",
    "Normalized KPIs",
    "Model Configuration",
    "Coverage Analysis",
    "Normalization Summary",
    "Sensitivity Results",
    "Sensitivity Summary",
    "Scenario Weights",
    "Scenario Rankings",
    "Data Quality",
    "Validation Results",
    "Unit Test Results",
]

TICKERS = ["AAPL", "GOOGL", "MSFT"]

NAVY = "17365D"
BLUE = "4472C4"
LIGHT_BLUE = "EAF1F8"
WHITE = "FFFFFF"
DARK = "243447"
GREEN = "E2F0D9"
GREEN_TEXT = "375623"
AMBER = "FFF2CC"
AMBER_TEXT = "9C6500"
RED = "FCE4D6"
RED_TEXT = "9C0006"
GRAY = "E7E6E6"
TEAL = "008C95"

COMPANY_COLORS = {

    "AAPL": "D69E36",
    "GOOGL": "4472C4",
    "MSFT": "27966F",
}


# ============================================================
# 2. LOAD AND VALIDATE INPUT REPORTS
# ============================================================

def load_reports():

    reports = {}

    for sheet_name, filename in REPORT_FILES.items():

        path = SCORING_DIR / filename

        if not path.exists():

            raise FileNotFoundError(path)

        data = pd.read_csv(path)

        expected = EXPECTED_ROWS[sheet_name]

        if len(data) != expected:

            raise ValueError(
                f"{filename}: expected {expected} "
                f"rows, found {len(data)}."
            )

        reports[sheet_name] = data

    validation = reports["Validation Results"]

    if validation["status"].eq("FAIL").any():

        raise ValueError(
            "Financial scoring validation contains failures."
        )

    if validation["status"].eq("WARNING").sum() != 5:

        raise ValueError(
            "Unexpected source warning count."
        )

    health = reports["Health Scores"]

    if health.duplicated(
        ["ticker", "fiscal_year"]
    ).any():

        raise ValueError(
            "Duplicate company-year health scores."
        )

    if health["financial_health_score"].notna().sum() != 12:

        raise ValueError(
            "Unexpected calculated health score count."
        )

    valid_scores = health[
        "financial_health_score"
    ].dropna()

    if not valid_scores.between(0, 100).all():

        raise ValueError(
            "Health scores outside valid range."
        )

    if set(health["model_version"]) != {MODEL_VERSION}:

        raise ValueError(
            "Unexpected model version."
        )

    return reports


# ============================================================
# 3. LOAD AUTOMATED TEST RESULTS
# ============================================================

def read_test_results(filename, expected_count):

    path = SCORING_DIR / filename

    if not path.exists():

        raise FileNotFoundError(path)

    root = ET.parse(path).getroot()

    cases = root.findall(".//testcase")

    if len(cases) != expected_count:

        raise ValueError(
            f"{filename}: expected {expected_count} "
            f"tests, found {len(cases)}."
        )

    records = []

    for case in cases:

        if case.find("failure") is not None:

            status = "FAIL"

        elif case.find("error") is not None:

            status = "ERROR"

        elif case.find("skipped") is not None:

            status = "SKIPPED"

        else:

            status = "PASS"

        records.append({

            "test_module":
                case.attrib.get("classname", ""),

            "test_name":
                case.attrib.get("name", ""),

            "duration_seconds":
                float(case.attrib.get("time", 0)),

            "status": status,
        })

    data = pd.DataFrame(records)

    if not data["status"].eq("PASS").all():

        raise ValueError(
            f"Unsuccessful tests found in {filename}."
        )

    return data


# ============================================================
# 4. EXCEL VALUE CONVERSION
# ============================================================

def excel_value(value):

    if pd.isna(value):

        return None

    if hasattr(value, "item"):

        value = value.item()

    if isinstance(value, float):

        if not math.isfinite(value):

            raise ValueError(
                "Non-finite numeric Excel value."
            )

    # Prevent imported text from becoming a formula.
    if isinstance(value, str):

        if value.startswith(("=", "+", "-", "@")):

            return "'" + value

    return value


# ============================================================
# 5. WORKSHEET FORMATTING
# ============================================================

def style_header(ws, row=1):

    for cell in ws[row]:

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

    ws.row_dimensions[row].height = 32


def style_status(cell):

    value = str(cell.value).strip().upper()

    if value in {

        "PASS",
        "PASSED",
        "COMPLETE",
        "ELIGIBLE",
        "STRONG",
        "EXCELLENT",
        "IMPROVING",
        "LOW",
        "INCLUDED",
    }:

        fill, color = GREEN, GREEN_TEXT

    elif value in {

        "WARNING",
        "MODERATE",
        "PARTIAL",
        "CONDITIONAL PASS",
        "HIGH",
    }:

        fill, color = AMBER, AMBER_TEXT

    elif value in {

        "FAIL",
        "ERROR",
        "WEAK",
        "CRITICAL",
        "DETERIORATING",
    }:

        fill, color = RED, RED_TEXT

    elif value in {

        "INSUFFICIENT DATA",
        "EXPECTED_NULL",
        "NOT COMPARABLE",
        "MISSING KPI",
        "OVERALL SCORE UNAVAILABLE",
    }:

        fill, color = GRAY, DARK

    else:

        return

    cell.fill = PatternFill(
        "solid",
        fgColor=fill,
    )

    cell.font = Font(
        name="Calibri",
        size=11,
        bold=True,
        color=color,
    )


def format_data_sheet(ws):

    ws.sheet_view.showGridLines = False

    ws.sheet_view.zoomScale = 90

    ws.freeze_panes = "B2"

    ws.auto_filter.ref = ws.dimensions

    ws.sheet_properties.tabColor = BLUE

    style_header(ws)

    headers = {

        cell.column: str(cell.value)

        for cell in ws[1]
    }

    for row in ws.iter_rows(min_row=2):

        for cell in row:

            header = headers[cell.column].lower()

            cell.font = Font(
                name="Calibri",
                size=11,
                color=DARK,
            )

            cell.fill = PatternFill(
                "solid",
                fgColor=(
                    LIGHT_BLUE
                    if cell.row % 2 == 0
                    else WHITE
                ),
            )

            cell.alignment = Alignment(
                vertical="center",
                horizontal=(
                    "right"
                    if isinstance(cell.value, (int, float))
                    else "left"
                ),
            )

            if isinstance(cell.value, float):

                cell.number_format = (
                    '#,##0.00;[Red](#,##0.00);0.00'
                )

            if header.endswith("_pct"):

                # Source values already use 0–100 scale.
                cell.number_format = '0.00"%"'

            if any(
                key in header
                for key in [
                    "details",
                    "rationale",
                    "description",
                    "test_name",
                ]
            ):

                cell.alignment = Alignment(
                    vertical="top",
                    wrap_text=True,
                )

                ws.row_dimensions[cell.row].height = 45

            if cell.value is None:

                cell.fill = PatternFill(
                    "solid",
                    fgColor=GRAY,
                )

            style_status(cell)

    for col in ws.columns:

        letter = col[0].column_letter

        header = str(col[0].value)

        longest = max(

            len(str(cell.value))
            if cell.value is not None
            else 0

            for cell in col
        )

        width = min(
            max(longest + 3, 15),
            55,
        )

        if header in {
            "details",
            "rationale",
            "description",
            "test_name",
        }:

            width = 65

        ws.column_dimensions[letter].width = width

    score_columns = {

        "financial_health_score",
        "category_score",
        "normalized_score",
        "scenario_score",
        "baseline_score",
    }

    for column, header in headers.items():

        if header in score_columns:

            letter = get_column_letter(column)

            ws.conditional_formatting.add(

                f"{letter}2:{letter}{ws.max_row}",

                ColorScaleRule(
                    start_type="num",
                    start_value=0,
                    start_color="F8696B",

                    mid_type="num",
                    mid_value=60,
                    mid_color="FFEB84",

                    end_type="num",
                    end_value=100,
                    end_color="63BE7B",
                ),
            )


def write_dataframe(ws, data):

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


# ============================================================
# 6. MODEL CONFIGURATION WORKSHEET
# ============================================================

def create_model_configuration(ws):

    records = []

    for kpi, config in SCORING_KPIS.items():

        records.append({

            "kpi_key": kpi,

            "category": config["category"],

            "kpi_weight": config["weight"],

            "category_weight":
                CATEGORY_WEIGHTS[config["category"]],

            "direction": config["direction"],

            "score_zero": config["score_zero"],

            "score_fifty": config["score_fifty"],

            "score_hundred": config["score_hundred"],

            "rationale": config["rationale"],

            "model_version": MODEL_VERSION,
        })

    write_dataframe(
        ws,
        pd.DataFrame(records),
    )

    start = ws.max_row + 3

    ws.cell(start, 1, "Health Classification")

    ws.cell(start, 2, "Minimum Score")

    for index, (threshold, label) in enumerate(
        HEALTH_CLASSIFICATIONS,
        start=start + 1,
    ):

        ws.cell(index, 1, label)

        ws.cell(index, 2, threshold)

        style_status(ws.cell(index, 1))

    style_header(ws, start)

    ws.sheet_properties.tabColor = TEAL


# ============================================================
# 7. EXECUTIVE SUMMARY HELPERS
# ============================================================

def section_title(ws, row, title, end_col=12):

    ws.merge_cells(
        start_row=row,
        start_column=1,
        end_row=row,
        end_column=end_col,
    )

    cell = ws.cell(row, 1, title)

    cell.font = Font(
        name="Calibri",
        size=13,
        bold=True,
        color=WHITE,
    )

    cell.fill = PatternFill(
        "solid",
        fgColor=NAVY,
    )

    cell.alignment = Alignment(
        vertical="center",
    )

    ws.row_dimensions[row].height = 26


def write_summary_table(ws, start_row, headers, rows):

    for col, header in enumerate(headers, 1):

        cell = ws.cell(
            start_row,
            col,
            header,
        )

        cell.fill = PatternFill(
            "solid",
            fgColor=NAVY,
        )

        cell.font = Font(
            bold=True,
            color=WHITE,
            size=11,
        )

        cell.alignment = Alignment(
            wrap_text=True,
            horizontal="center",
        )

    ws.row_dimensions[start_row].height = 32

    for row_index, values in enumerate(
        rows,
        start=start_row + 1,
    ):

        for col_index, value in enumerate(
            values,
            start=1,
        ):

            cell = ws.cell(
                row_index,
                col_index,
                excel_value(value),
            )

            cell.fill = PatternFill(
                "solid",
                fgColor=(
                    LIGHT_BLUE
                    if row_index % 2 == 0
                    else WHITE
                ),
            )

            cell.font = Font(
                name="Calibri",
                color=DARK,
                size=11,
            )

            if isinstance(cell.value, float):

                cell.number_format = "0.00"

            style_status(cell)


def configure_chart(chart, title, y_title):

    chart.title = title

    chart.y_axis.title = y_title

    chart.y_axis.scaling.min = 0

    chart.y_axis.scaling.max = 100

    chart.width = 25

    chart.height = 11

    chart.style = 10

    chart.legend.position = "b"


def add_company_colors(chart, tickers, line=False):

    for series, ticker in zip(
        chart.series,
        tickers,
    ):

        color = COMPANY_COLORS[ticker]

        if line:

            series.graphicalProperties.line.solidFill = color

            series.graphicalProperties.line.width = 28000

            series.marker.symbol = "circle"

            series.marker.size = 6

        else:

            series.graphicalProperties.solidFill = color


# ============================================================
# 8. EXECUTIVE SUMMARY AND CHARTS
# ============================================================

def create_executive_summary(ws, reports, tests):

    ws.sheet_view.showGridLines = False

    ws.sheet_view.zoomScale = 80

    ws.sheet_properties.tabColor = NAVY

    for col in range(1, 13):

        ws.column_dimensions[
            get_column_letter(col)
        ].width = 17

    ws.column_dimensions["A"].width = 26

    ws.column_dimensions["B"].width = 20

    ws.column_dimensions["C"].width = 23

    ws.column_dimensions["D"].width = 20

    ws.column_dimensions["E"].width = 20

    ws.column_dimensions["F"].width = 20

    health = reports["Health Scores"]

    latest_year = int(
        health["fiscal_year"].max()
    )

    latest = health[
        health["fiscal_year"].eq(latest_year)
    ].sort_values(
        "financial_health_score",
        ascending=False,
    )

    validation = reports["Validation Results"]

    sensitivity = reports["Sensitivity Summary"]

    sensitivity = sensitivity[
        sensitivity["fiscal_year"].eq(latest_year)
    ]

    section_title(
        ws,
        1,
        "FINANCIAL HEALTH & EARLY WARNING SYSTEM",
    )

    ws.merge_cells("A2:L2")

    ws["A2"] = (
        f"Executive Scoring Report | FY{latest_year} "
        f"| Model v{MODEL_VERSION}"
    )

    ws["A2"].font = Font(
        size=14,
        bold=True,
        color=NAVY,
    )

    section_title(
        ws,
        4,
        "01 | Latest Financial Health Assessment",
    )

    rows = []

    for rank, (_, record) in enumerate(
        latest.iterrows(),
        start=1,
    ):

        rows.append([

            record["company_name"],

            record["ticker"],

            record["financial_health_score"],

            record["health_classification"],

            record["coverage_pct"],

            rank,
        ])

    write_summary_table(

        ws,
        5,

        [
            "Company",
            "Ticker",
            "Health Score",
            "Classification",
            "Coverage (%)",
            "Peer Rank",
        ],

        rows,
    )

    section_title(
        ws,
        11,
        "02 | Validation and Testing Summary",
    )

    quality_rows = [

        ["Validation checks", len(validation)],

        [
            "Passed checks",
            int(validation["status"].eq("PASS").sum()),
        ],

        [
            "Failed checks",
            int(validation["status"].eq("FAIL").sum()),
        ],

        [
            "Source warnings",
            int(validation["status"].eq("WARNING").sum()),
        ],

        ["Automated tests passed", len(tests)],

        ["Financial source status", "Conditional Pass"],
    ]

    write_summary_table(
        ws,
        12,
        ["Quality Metric", "Result"],
        quality_rows,
    )

    section_title(
        ws,
        21,
        "03 | Historical Financial Health Scores",
    )

    historical = health.pivot(

        index="fiscal_year",

        columns="ticker",

        values="financial_health_score",

    ).reindex(columns=TICKERS)

    historical_rows = [

        [int(year)] + list(values)

        for year, values in historical.iterrows()
    ]

    write_summary_table(
        ws,
        22,
        ["Fiscal Year"] + TICKERS,
        historical_rows,
    )

    chart = LineChart()

    chart.add_data(

        Reference(
            ws,
            min_col=2,
            max_col=4,
            min_row=22,
            max_row=27,
        ),

        titles_from_data=True,
    )

    chart.set_categories(

        Reference(
            ws,
            min_col=1,
            min_row=23,
            max_row=27,
        )
    )

    chart.display_blanks = "gap"

    configure_chart(
        chart,
        "Historical Financial Health Scores",
        "Score (0-100)",
    )

    add_company_colors(
        chart,
        TICKERS,
        line=True,
    )

    ws.add_chart(chart, "A30")

    section_title(
        ws,
        55,
        "04 | Financial Category Performance",
    )

    categories = reports["Category Scores"]

    category_latest = categories[
        categories["fiscal_year"].eq(latest_year)
    ]

    category_pivot = category_latest.pivot(

        index="category",

        columns="ticker",

        values="category_score",

    ).reindex(

        index=list(CATEGORY_WEIGHTS),

        columns=TICKERS,
    )

    category_rows = [

        [category] + list(values)

        for category, values in category_pivot.iterrows()
    ]

    write_summary_table(
        ws,
        56,
        ["Category"] + TICKERS,
        category_rows,
    )

    chart = BarChart()

    chart.type = "col"

    chart.grouping = "clustered"

    chart.overlap = 0

    chart.add_data(

        Reference(
            ws,
            min_col=2,
            max_col=4,
            min_row=56,
            max_row=62,
        ),

        titles_from_data=True,
    )

    chart.set_categories(

        Reference(
            ws,
            min_col=1,
            min_row=57,
            max_row=62,
        )
    )

    configure_chart(
        chart,
        "Financial Category Comparison",
        "Score (0-100)",
    )

    add_company_colors(chart, TICKERS)

    ws.add_chart(chart, "A65")

    section_title(
        ws,
        90,
        "05 | Model Sensitivity Analysis",
    )

    scenarios = reports["Sensitivity Results"]

    scenarios = scenarios[
        scenarios["fiscal_year"].eq(latest_year)
    ]

    scenario_pivot = scenarios.pivot(

        index="scenario",

        columns="ticker",

        values="scenario_score",

    ).reindex(

        index=[
            "Baseline",
            "Growth Focused",
            "Profitability Focused",
            "Risk Focused",
            "Cash Flow Focused",
        ],

        columns=TICKERS,
    )

    scenario_rows = [

        [scenario] + list(values)

        for scenario, values in scenario_pivot.iterrows()
    ]

    write_summary_table(
        ws,
        91,
        ["Scenario"] + TICKERS,
        scenario_rows,
    )

    chart = BarChart()

    chart.type = "col"

    chart.grouping = "clustered"

    chart.overlap = 0

    chart.add_data(

        Reference(
            ws,
            min_col=2,
            max_col=4,
            min_row=91,
            max_row=96,
        ),

        titles_from_data=True,
    )

    chart.set_categories(

        Reference(
            ws,
            min_col=1,
            min_row=92,
            max_row=96,
        )
    )

    configure_chart(
        chart,
        "Alternative Scoring Scenarios",
        "Score (0-100)",
    )

    add_company_colors(chart, TICKERS)

    ws.add_chart(chart, "A99")

    section_title(
        ws,
        124,
        "06 | Sensitivity and Score Stability",
    )

    stability_rows = []

    for _, record in sensitivity.iterrows():

        stability_rows.append([

            record["ticker"],

            record["baseline_score"],

            record["minimum_scenario_score"],

            record["maximum_scenario_score"],

            record["score_range_points"],

            record["sensitivity_level"],
        ])

    write_summary_table(

        ws,
        125,

        [
            "Ticker",
            "Baseline",
            "Minimum",
            "Maximum",
            "Score Range",
            "Sensitivity",
        ],

        stability_rows,
    )

    chart = BarChart()

    chart.type = "col"

    chart.title = "Score Sensitivity Range"

    chart.y_axis.title = "Score Range (Points)"

    chart.y_axis.scaling.min = 0

    chart.width = 25

    chart.height = 11

    chart.style = 10

    chart.add_data(

        Reference(
            ws,
            min_col=5,
            min_row=125,
            max_row=128,
        ),

        titles_from_data=True,
    )

    chart.set_categories(

        Reference(
            ws,
            min_col=1,
            min_row=126,
            max_row=128,
        )
    )

    chart.legend = None

    chart.series[0].graphicalProperties.solidFill = TEAL

    ws.add_chart(chart, "A131")

    section_title(
        ws,
        156,
        "07 | Methodology and Limitations",
    )

    notes = [

        "Scores are calculated using 12 weighted KPIs "
        "across six financial categories.",

        "FY2021 overall scores are unavailable because "
        "required previous-year information is outside scope.",

        "Missing values are not treated as zero.",

        "Five underlying financial source warnings "
        "remain unresolved.",

        "Debt-sensitive KPIs are excluded from "
        "the scoring model.",

        "Scenario weights and scoring thresholds "
        "are illustrative, not statistically calibrated.",

        "Companies have different fiscal year-end dates.",

        "Successful software tests do not establish "
        "predictive accuracy.",

        "Independent educational project. "
        "Not an official credit rating or investment advice.",
    ]

    for row, note in enumerate(
        notes,
        start=157,
    ):

        ws.merge_cells(

            start_row=row,
            start_column=1,
            end_row=row,
            end_column=12,
        )

        cell = ws.cell(row, 1, note)

        cell.font = Font(
            name="Calibri",
            size=11,
            color=DARK,
        )

        cell.alignment = Alignment(
            wrap_text=True,
            vertical="center",
        )

        ws.row_dimensions[row].height = 25

    ws.freeze_panes = "A4"


# ============================================================
# 9. VALIDATE GENERATED WORKBOOK
# ============================================================

def validate_workbook(path, reports, tests):

    wb = load_workbook(path)

    try:

        if wb.sheetnames != SHEET_ORDER:

            raise ValueError(
                "Unexpected workbook worksheet order."
            )

        verified_cells = 0

        for sheet_name, data in reports.items():

            ws = wb[sheet_name]

            if ws.max_row != len(data) + 1:

                raise ValueError(
                    f"Row count mismatch: {sheet_name}"
                )

            if ws.max_column != len(data.columns):

                raise ValueError(
                    f"Column count mismatch: {sheet_name}"
                )

            headers = [
                cell.value for cell in ws[1]
            ]

            if headers != list(data.columns):

                raise ValueError(
                    f"Header mismatch: {sheet_name}"
                )

            for row_index, source_row in enumerate(

                data.itertuples(
                    index=False,
                    name=None,
                ),

                start=2,
            ):

                for col_index, value in enumerate(
                    source_row,
                    start=1,
                ):

                    expected = excel_value(value)

                    actual = ws.cell(
                        row_index,
                        col_index,
                    ).value

                    if isinstance(expected, float):

                        if actual is None or not math.isclose(

                            float(actual),

                            expected,

                            rel_tol=1e-12,

                            abs_tol=1e-9,
                        ):

                            raise ValueError(
                                f"Numeric mismatch: "
                                f"{sheet_name} "
                                f"row {row_index}, "
                                f"column {col_index}"
                            )

                    elif actual != expected:

                        raise ValueError(
                            f"Value mismatch: "
                            f"{sheet_name} "
                            f"row {row_index}, "
                            f"column {col_index}"
                        )

                    verified_cells += 1

        if wb["Unit Test Results"].max_row != len(tests) + 1:

            raise ValueError(
                "Unit test worksheet row mismatch."
            )

        chart_count = sum(

            len(ws._charts)

            for ws in wb.worksheets
        )

        if chart_count != 4:

            raise ValueError(
                f"Expected 4 charts, found {chart_count}."
            )

        if wb["Executive Summary"]["C6"].value is None:

            raise ValueError(
                "Missing executive health score."
            )

        return verified_cells, chart_count

    finally:

        wb.close()


# ============================================================
# 10. GENERATE WORKBOOK
# ============================================================

def main():

    print("=" * 75)

    print("FINANCIAL HEALTH SCORING EXCEL REPORT")

    print("=" * 75)

    reports = load_reports()

    scoring_tests = read_test_results(
        "scoring_pytest_results.xml",
        174,
    )

    project_tests = read_test_results(
        "project_pytest_results.xml",
        269,
    )

    print(
        f"CSV input reports verified : {len(reports)}"
    )

    print(
        f"Scoring tests verified     : {len(scoring_tests)}"
    )

    print(
        f"Project tests verified     : {len(project_tests)}"
    )

    EXCEL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    wb = Workbook()

    wb.remove(wb.active)

    for sheet_name in SHEET_ORDER:

        ws = wb.create_sheet(sheet_name)

        if sheet_name == "Executive Summary":

            create_executive_summary(
                ws,
                reports,
                project_tests,
            )

        elif sheet_name == "Model Configuration":

            create_model_configuration(ws)

        elif sheet_name == "Unit Test Results":

            write_dataframe(
                ws,
                project_tests,
            )

            ws.sheet_properties.tabColor = TEAL

        else:

            write_dataframe(
                ws,
                reports[sheet_name],
            )

        print(f"Created worksheet: {sheet_name}")

    wb.active = 0

    wb.properties.title = (
        "Financial Health Scoring Report"
    )

    wb.properties.subject = (
        "Financial health and sensitivity analysis"
    )

    wb.properties.creator = (
        "Financial Health Early Warning System"
    )

    wb.properties.description = (
        f"Educational scoring model v{MODEL_VERSION}. "
        "Financial source status: Conditional Pass."
    )

    try:

        wb.save(TEMP_FILE)

        wb.close()

        verified_cells, chart_count = validate_workbook(

            TEMP_FILE,

            reports,

            project_tests,
        )

        TEMP_FILE.replace(OUTPUT_FILE)

    finally:

        wb.close()

        if TEMP_FILE.exists():

            TEMP_FILE.unlink()

    size_kb = OUTPUT_FILE.stat().st_size / 1024

    print()

    print("WORKBOOK GENERATION SUMMARY")

    print("-" * 75)

    print(f"Model name          : {MODEL_NAME}")

    print(f"Model version       : {MODEL_VERSION}")

    print(f"Worksheets          : {len(SHEET_ORDER)}")

    print(f"Executive charts    : {chart_count}")

    print(f"Verified data cells : {verified_cells}")

    print(f"Automated tests     : {len(project_tests)}")

    print("Failed tests        : 0")

    print("Source warnings     : 5")

    print(f"Workbook size       : {size_kb:,.2f} KB")

    print(
        f"Output file         : "
        f"{OUTPUT_FILE.relative_to(BASE_DIR)}"
    )

    print()

    print("Workbook validation : PASSED")

    print("Execution status    : SUCCESS")

    print("Financial source    : CONDITIONAL PASS")

    print("=" * 75)


if __name__ == "__main__":

    main()
