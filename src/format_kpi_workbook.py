
"""
Project: Financial Health & Early Warning System
File: format_kpi_workbook.py

Purpose:
    Enhance Excel workbook presentation, improve financial
    charts, and preserve financial data integrity.
"""

import math

from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import LineChart, BarChart
from openpyxl.chart.axis import ChartLines
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.utils import get_column_letter

from export_kpi_excel import (
    load_input_reports,
    load_unit_test_results,
    validate_workbook,
)


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

WORKBOOK_PATH = (
    BASE_DIR
    / "excel"
    / "financial_kpi_report.xlsx"
)

TEMP_PATH = (
    BASE_DIR
    / "excel"
    / "financial_kpi_report.formatted.tmp.xlsx"
)


# ============================================================
# 2. DESIGN CONFIGURATION
# ============================================================

NAVY = "17365D"
BLUE = "4472C4"
DARK = "243447"
GRAY = "64748B"

WHITE = "FFFFFF"
LIGHT_BLUE = "EAF1F8"

LIGHT_GRAY = "F1F5F9"
GRAY_TEXT = "475569"

GRIDLINE_COLOR = "DCE3EB"

GREEN = "E2F0D9"
GREEN_TEXT = "375623"

AMBER = "FFF2CC"
AMBER_TEXT = "9C6500"

RED = "FCE4D6"
RED_TEXT = "9C0006"

COMPANY_COLORS = [

    "64748B",  # Apple

    "4472C4",  # Alphabet

    "21966C",  # Microsoft
]

COMPANY_MARKERS = [

    "circle",

    "diamond",

    "square",
]

EXPECTED_SHEET_COUNT = 14

EXPECTED_CHART_COUNT = 14


# ============================================================
# 3. EXECUTIVE SUMMARY FORMATTING
# ============================================================

def format_executive_summary(worksheet):

    worksheet.freeze_panes = None

    worksheet.sheet_view.showGridLines = False

    worksheet.sheet_view.zoomScale = 90

    worksheet.sheet_properties.tabColor = NAVY

    worksheet.auto_filter.ref = None

    worksheet.row_dimensions[1].height = 25

    worksheet.row_dimensions[2].height = 25

    worksheet.row_dimensions[3].height = 22

    worksheet.row_dimensions[5].height = 30

    worksheet.row_dimensions[6].height = 28

    worksheet.row_dimensions[7].height = 28

    worksheet.row_dimensions[9].height = 25

    worksheet["A1"].font = Font(

        name="Calibri",

        size=21,

        bold=True,

        color=WHITE,
    )

    worksheet["A1"].alignment = Alignment(

        horizontal="left",

        vertical="center",

        indent=1,
    )

    # Format executive summary KPI cards.

    for address in ["A6", "D6", "G6", "J6"]:

        cell = worksheet[address]

        cell.number_format = "#,##0"

        cell.font = Font(

            name="Calibri",

            size=26,

            bold=True,

            color=NAVY,
        )

        cell.alignment = Alignment(

            horizontal="center",

            vertical="center",
        )

    # Improve card label readability.

    for address in ["A5", "D5", "G5", "J5"]:

        cell = worksheet[address]

        cell.font = Font(

            name="Calibri",

            size=11,

            bold=True,

            color=GRAY,
        )

        cell.alignment = Alignment(

            horizontal="center",

            vertical="center",

            wrap_text=True,
        )

    # Improve financial comparison table.

    worksheet.column_dimensions["A"].width = 34

    for column in ["B", "C", "D"]:

        worksheet.column_dimensions[column].width = 17

    for column in range(5, 13):

        worksheet.column_dimensions[
            get_column_letter(column)
        ].width = 14

    for row in range(12, 19):

        worksheet.row_dimensions[row].height = 25

        for column in range(2, 5):

            worksheet.cell(
                row,
                column
            ).alignment = Alignment(

                horizontal="right",

                vertical="center",
            )

    # Improve financial disclosure presentation.

    for row in [23, 24, 26]:

        cell = worksheet.cell(row, 1)

        cell.fill = PatternFill(

            "solid",

            fgColor=AMBER,
        )

        cell.font = Font(

            name="Calibri",

            size=11,

            bold=True,

            color=AMBER_TEXT,
        )

    for row in [21, 22, 23, 24, 26, 27, 28]:

        worksheet.row_dimensions[row].height = 27

    # Move the chart slightly below the summary heading.

    for chart in worksheet._charts:

        chart.anchor = "F10"

        chart.width = 18

        chart.height = 9

    print("Executive Summary: enhanced")


# ============================================================
# 4. CHART FORMATTING
# ============================================================

def format_chart(chart):

    # Ensure data in hidden source columns remains visible.

    chart.visible_cells_only = False

    chart.display_blanks = "gap"

    # Remove the default chart theme styling.

    chart.style = None

    # Ensure the chart legend does not overlap the plot.

    if chart.legend is not None:

        chart.legend.position = "b"

        chart.legend.overlay = False

    # Restore visible horizontal axis labels.

    if chart.x_axis is not None:

        chart.x_axis.delete = False

        chart.x_axis.tickLblPos = "low"

        chart.x_axis.majorTickMark = "none"

        chart.x_axis.minorTickMark = "none"

        chart.x_axis.title = None

    # Restore visible vertical axis labels.

    if chart.y_axis is not None:

        chart.y_axis.delete = False

        chart.y_axis.tickLblPos = "nextTo"

        chart.y_axis.majorTickMark = "none"

        chart.y_axis.minorTickMark = "none"

        chart.y_axis.title = None

        chart.y_axis.majorGridlines = ChartLines(

            spPr=GraphicalProperties()
        )

        chart.y_axis.majorGridlines.spPr.line.solidFill = (
            GRIDLINE_COLOR
        )

        chart.y_axis.majorGridlines.spPr.line.width = 9525

        # Preserve existing percentage axis formatting.

        if chart.y_axis.numFmt is None:

            chart.y_axis.numFmt = "#,##0.00"

    # Improve financial trend charts.

    if isinstance(chart, LineChart):

        chart.smooth = False

        for index, series in enumerate(chart.series):

            color = COMPANY_COLORS[
                index % len(COMPANY_COLORS)
            ]

            marker = COMPANY_MARKERS[
                index % len(COMPANY_MARKERS)
            ]

            series.smooth = False

            series.graphicalProperties.line.solidFill = (
                color
            )

            series.graphicalProperties.line.width = 28575

            series.marker.symbol = marker

            series.marker.size = 6

            series.marker.graphicalProperties.solidFill = (
                color
            )

            series.marker.graphicalProperties.line.solidFill = (
                color
            )

    # Improve peer benchmarking bar charts.

    elif isinstance(chart, BarChart):

        chart.grouping = "clustered"

        chart.overlap = 0

        chart.gapWidth = 90

        for index, series in enumerate(chart.series):

            color = COMPANY_COLORS[
                index % len(COMPANY_COLORS)
            ]

            series.graphicalProperties.solidFill = color

            series.graphicalProperties.line.noFill = True

        if chart.dataLabels is not None:

            chart.dataLabels.showVal = True

            chart.dataLabels.dLblPos = "outEnd"

            chart.dataLabels.numFmt = "0.0%"


# ============================================================
# 5. FINANCIAL DATA WORKSHEET FORMATTING
# ============================================================

def format_financial_worksheet(worksheet):

    worksheet.sheet_view.showGridLines = False

    worksheet.sheet_view.zoomScale = 90

    worksheet.freeze_panes = "F2"

    worksheet.row_dimensions[1].height = 40

    for row in range(2, 17):

        worksheet.row_dimensions[row].height = 32

    worksheet.column_dimensions["A"].width = 13

    worksheet.column_dimensions["B"].width = 18

    worksheet.column_dimensions["C"].width = 15

    worksheet.column_dimensions["D"].width = 18

    worksheet.column_dimensions["E"].width = 12

    for row in range(2, 17):

        worksheet.cell(row, 3).alignment = Alignment(

            horizontal="center",

            vertical="center",
        )

        worksheet.cell(row, 4).alignment = Alignment(

            horizontal="center",

            vertical="center",
        )

        worksheet.cell(row, 5).alignment = Alignment(

            horizontal="center",

            vertical="center",
        )

    # Move charts below the financial data table.

    for index, chart in enumerate(worksheet._charts):

        chart.anchor = (

            "A19"

            if index == 0

            else "A40"
        )

        chart.width = 23

        chart.height = 10

    print(f"{worksheet.title}: enhanced")


# ============================================================
# 6. PEER BENCHMARKING FORMATTING
# ============================================================

def format_peer_benchmarking(worksheet):

    worksheet.freeze_panes = "D2"

    worksheet.sheet_view.showGridLines = False

    worksheet.sheet_view.zoomScale = 90

    worksheet.row_dimensions[1].height = 40

    worksheet.column_dimensions["A"].width = 20

    worksheet.column_dimensions["B"].width = 34

    worksheet.column_dimensions["C"].width = 17

    for column in ["D", "E", "F"]:

        worksheet.column_dimensions[column].width = 20

    worksheet.column_dimensions["G"].width = 68

    worksheet.column_dimensions["H"].width = 43

    for row in range(2, 32):

        worksheet.row_dimensions[row].height = 45

    # Add a heatmap interpretation note.

    worksheet.merge_cells("A33:H33")

    worksheet["A33"] = (

        "Heatmap colors indicate relative peer performance "
        "for directional KPIs, not absolute financial risk."
    )

    worksheet["A33"].font = Font(

        name="Calibri",

        size=11,

        italic=True,

        color=GRAY,
    )

    worksheet["A33"].alignment = Alignment(

        wrap_text=True,

        vertical="center",
    )

    worksheet.row_dimensions[33].height = 30

    for chart in worksheet._charts:

        chart.anchor = "A35"

        chart.width = 26

        chart.height = 12

    print("Peer Benchmarking: enhanced")


# ============================================================
# 7. STATUS CELL FORMATTING
# ============================================================

def format_status_cell(cell):

    if cell.value is None:

        return

    status = str(cell.value).strip().upper()

    if status == "EXPECTED_NULL":

        fill = LIGHT_GRAY

        color = GRAY_TEXT

    elif status in ["PASS", "PASSED", "SUCCESS"]:

        fill = GREEN

        color = GREEN_TEXT

    elif status in ["FAIL", "FAILED", "ERROR"]:

        fill = RED

        color = RED_TEXT

    elif any(

        word in status

        for word in [

            "WARNING",

            "PROVISIONAL",

            "CONDITIONAL",

            "REVIEW REQUIRED",

            "SKIPPED",
        ]
    ):

        fill = AMBER

        color = AMBER_TEXT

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

    cell.alignment = Alignment(

        horizontal="center",

        vertical="center",

        wrap_text=True,
    )


# ============================================================
# 8. AUDIT WORKSHEET FORMATTING
# ============================================================

def format_audit_worksheet(worksheet):

    worksheet.freeze_panes = "A2"

    worksheet.sheet_view.showGridLines = False

    worksheet.sheet_view.zoomScale = 90

    worksheet.row_dimensions[1].height = 40

    headers = {

        str(cell.value).strip().lower(): cell.column

        for cell in worksheet[1]

        if cell.value is not None
    }

    converted_years = 0

    neutral_nulls = 0

    # Convert numeric fiscal years from text to numbers.
    # Preserve global warning identifiers such as ALL.

    if "fiscal_year" in headers:

        column = headers["fiscal_year"]

        worksheet.column_dimensions[
            get_column_letter(column)
        ].width = 15

        for row in range(2, worksheet.max_row + 1):

            cell = worksheet.cell(row, column)

            if isinstance(cell.value, str):

                value = cell.value.strip()

                if value.isdigit():

                    year = int(value)

                    if 1900 <= year <= 2100:

                        cell.value = year

                        converted_years += 1

            cell.number_format = "0"

            cell.alignment = Alignment(

                horizontal="center",

                vertical="center",
            )

    # Apply status-specific formatting.

    for name, column in headers.items():

        if "status" in name:

            for row in range(2, worksheet.max_row + 1):

                cell = worksheet.cell(row, column)

                format_status_cell(cell)

                if cell.value == "EXPECTED_NULL":

                    neutral_nulls += 1

    # Improve long-text readability.

    long_text_columns = {

        "details",

        "formula",

        "interpretation",

        "dependencies",

        "calculation_rule",

        "test_name",
    }

    for name, column in headers.items():

        if name in long_text_columns:

            worksheet.column_dimensions[
                get_column_letter(column)
            ].width = 75

        elif name == "status":

            worksheet.column_dimensions[
                get_column_letter(column)
            ].width = 22

    # Estimate row height based on wrapped text length.

    for row in range(2, worksheet.max_row + 1):

        estimated_lines = 1

        for name, column in headers.items():

            if name not in long_text_columns:

                continue

            cell = worksheet.cell(row, column)

            if cell.value is None:

                continue

            text = str(cell.value)

            width = worksheet.column_dimensions[
                get_column_letter(column)
            ].width

            characters_per_line = max(
                int(width * 0.85),
                1
            )

            line_count = sum(

                max(
                    math.ceil(
                        len(line) / characters_per_line
                    ),
                    1
                )

                for line in text.splitlines()
            )

            estimated_lines = max(

                estimated_lines,

                line_count,
            )

            cell.alignment = Alignment(

                horizontal="left",

                vertical="center",

                wrap_text=True,
            )

        worksheet.row_dimensions[row].height = min(

            max(estimated_lines * 16 + 8, 30),

            409,
        )

    print(

        f"{worksheet.title}: enhanced | "

        f"Fiscal years converted: {converted_years} | "

        f"Expected NULL cells styled: {neutral_nulls}"
    )

    return converted_years, neutral_nulls


# ============================================================
# 9. PRESERVE WORKBOOK DATA
# ============================================================

def capture_workbook_values(workbook):

    snapshot = {}

    for worksheet in workbook.worksheets:

        values = {}

        for row in worksheet.iter_rows():

            for cell in row:

                if cell.value is not None:

                    values[cell.coordinate] = cell.value

        snapshot[worksheet.title] = values

    return snapshot


def validate_preserved_values(before, after):

    permitted_changes = 0

    verified_values = 0

    audit_sheets = {

        "KPI Dictionary",

        "Calculation Summary",

        "Data Quality",

        "Validation Results",

        "Unit Test Results",
    }

    if set(before) != set(after):

        raise ValueError(
            "Worksheet structure changed unexpectedly."
        )

    for sheet_name, original_values in before.items():

        updated_values = after[sheet_name]

        for address, original in original_values.items():

            updated = updated_values.get(address)

            if original == updated:

                verified_values += 1

                continue

            # Allow numeric fiscal-year text conversion
            # only in the fiscal_year column.

            column = "".join(

                character

                for character in address

                if character.isalpha()
            )

            header = original_values.get(
                f"{column}1"
            )

            if (

                sheet_name in audit_sheets

                and header == "fiscal_year"

                and isinstance(original, str)

                and original.strip().isdigit()

                and isinstance(updated, int)

                and 1900 <= updated <= 2100

                and int(original) == updated
            ):

                permitted_changes += 1

                continue

            raise ValueError(

                f"Unexpected value change: "

                f"{sheet_name}!{address} | "

                f"Original: {original} | "

                f"Updated: {updated}"
            )

        # Allow only the new peer benchmarking note.

        new_addresses = (

            set(updated_values)

            - set(original_values)
        )

        for address in new_addresses:

            if (

                sheet_name == "Peer Benchmarking"

                and address == "A33"
            ):

                continue

            raise ValueError(

                f"Unexpected new value: "

                f"{sheet_name}!{address}"
            )

    print("\nDATA PRESERVATION VALIDATION")

    print("-" * 70)

    print(
        f"Unchanged populated cells : {verified_values}"
    )

    print(
        f"Permitted type conversions: {permitted_changes}"
    )

    print("Unexpected value changes  : 0")

    print("Data preservation status  : PASSED")


# ============================================================
# 10. WORKBOOK FORMATTING PIPELINE
# ============================================================

def main():

    print("=" * 70)

    print("FINANCIAL KPI WORKBOOK FORMATTING ENGINE")

    print("=" * 70)

    if not WORKBOOK_PATH.is_file():

        raise FileNotFoundError(

            "Financial KPI workbook not found. "

            "Run export_kpi_excel.py first."
        )

    print("\n1. Loading existing Excel workbook...")

    workbook = load_workbook(WORKBOOK_PATH)

    try:

        if len(workbook.sheetnames) != EXPECTED_SHEET_COUNT:

            raise ValueError(
                "Unexpected worksheet count."
            )

        original_values = capture_workbook_values(
            workbook
        )

        print("\n2. Enhancing Executive Summary...")

        format_executive_summary(

            workbook["Executive Summary"]
        )

        print("\n3. Enhancing financial worksheets...")

        financial_sheets = [

            "Financial KPIs",

            "Growth Analysis",

            "Profitability",

            "Liquidity",

            "Solvency",

            "Efficiency",

            "Cash Flow",
        ]

        for sheet_name in financial_sheets:

            format_financial_worksheet(

                workbook[sheet_name]
            )

        print("\n4. Enhancing peer benchmarking...")

        format_peer_benchmarking(

            workbook["Peer Benchmarking"]
        )

        print("\n5. Enhancing audit worksheets...")

        audit_sheets = [

            "KPI Dictionary",

            "Calculation Summary",

            "Data Quality",

            "Validation Results",

            "Unit Test Results",
        ]

        total_years_converted = 0

        total_nulls_styled = 0

        for sheet_name in audit_sheets:

            years, nulls = format_audit_worksheet(

                workbook[sheet_name]
            )

            total_years_converted += years

            total_nulls_styled += nulls

        print("\n6. Enhancing all financial charts...")

        chart_count = 0

        for worksheet in workbook.worksheets:

            for chart in worksheet._charts:

                format_chart(chart)

                chart_count += 1

        if chart_count != EXPECTED_CHART_COUNT:

            raise ValueError(

                f"Expected {EXPECTED_CHART_COUNT} charts, "

                f"found {chart_count}."
            )

        workbook.active = 0

        print("\n7. Saving temporary enhanced workbook...")

        workbook.save(TEMP_PATH)

        workbook.close()

        print("\n8. Verifying financial data preservation...")

        enhanced_workbook = load_workbook(TEMP_PATH)

        try:

            updated_values = capture_workbook_values(

                enhanced_workbook
            )

            validate_preserved_values(

                original_values,

                updated_values
            )

        finally:

            enhanced_workbook.close()

        print("\n9. Revalidating financial KPI workbook...")

        reports = load_input_reports()

        tests = load_unit_test_results()

        validate_workbook(

            TEMP_PATH,

            reports,

            tests
        )

        # Replace the original workbook only after
        # all validation checks have passed.

        TEMP_PATH.replace(WORKBOOK_PATH)

        print("\nFINAL FORMATTING SUMMARY")

        print("-" * 70)

        print(
            f"Worksheets enhanced      : "
            f"{EXPECTED_SHEET_COUNT}"
        )

        print(
            f"Charts enhanced          : "
            f"{chart_count}"
        )

        print(
            f"Fiscal years converted   : "
            f"{total_years_converted}"
        )

        print(
            f"Expected NULL cells styled: "
            f"{total_nulls_styled}"
        )

        print(
            "Unexpected value changes : 0"
        )

        print(
            "Financial KPI validation : PASSED"
        )

        print(
            f"Workbook size            : "
            f"{WORKBOOK_PATH.stat().st_size / 1024:.2f} KB"
        )

        print(
            "Output file              : "
            + WORKBOOK_PATH.relative_to(
                BASE_DIR
            ).as_posix()
        )

        print(
            "Formatting status        : SUCCESS"
        )

        print("=" * 70)

    finally:

        workbook.close()

        if TEMP_PATH.exists():

            TEMP_PATH.unlink()


if __name__ == "__main__":

    main()
