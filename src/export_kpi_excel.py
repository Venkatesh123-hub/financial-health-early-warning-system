
"""
Project: Financial Health & Early Warning System
File: export_kpi_excel.py

Purpose:
    Generate a professional Excel financial KPI workbook
    with executive reporting, financial analysis,
    peer benchmarking, and automated quality reports.
"""

import math
import xml.etree.ElementTree as ET

from pathlib import Path
from datetime import datetime

import pandas as pd

from openpyxl import Workbook, load_workbook
from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment,
    Border,
    Side,
)
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter

from kpi_config import (
    KPI_COLUMNS,
    KPI_DEFINITIONS,
    KPI_CATEGORIES,
    START_YEAR,
    END_YEAR,
    COMPANIES,
    DEBT_SENSITIVE_KPIS,
)


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

KPI_DIR = BASE_DIR / "data" / "kpi"

EXCEL_DIR = BASE_DIR / "excel"

OUTPUT_PATH = EXCEL_DIR / "financial_kpi_report.xlsx"

INPUT_FILES = {

    "kpis": KPI_DIR / "financial_kpis.csv",

    "dictionary": KPI_DIR / "kpi_data_dictionary.csv",

    "summary": KPI_DIR / "kpi_calculation_summary.csv",

    "quality": KPI_DIR / "kpi_data_quality.csv",

    "validation": KPI_DIR / "kpi_validation_report.csv",

    "tests": KPI_DIR / "pytest_results.xml",
}


# ============================================================
# 2. EXCEL DESIGN CONFIGURATION
# ============================================================

NAVY = "17365D"
BLUE = "4472C4"
LIGHT_BLUE = "EAF1F8"
WHITE = "FFFFFF"
DARK = "243447"
GRAY = "64748B"

GREEN = "E2F0D9"
GREEN_TEXT = "375623"

AMBER = "FFF2CC"
AMBER_TEXT = "9C6500"

RED = "FCE4D6"
RED_TEXT = "9C0006"

BORDER_COLOR = "D9E2F3"

PERCENT_FORMAT = '0.00%;[Red](0.00%);0.00%'

RATIO_FORMAT = '0.00"x";[Red](0.00"x");0.00"x"'

CURRENCY_FORMAT = '#,##0;[Red](#,##0);"-"'

BILLION_FORMAT = '$0.00" B";[Red]($0.00" B");"-"'

DECIMAL_FORMAT = "0.00"

DATE_FORMAT = "yyyy-mm-dd"

CATEGORY_SHEETS = {

    "Growth": "Growth Analysis",

    "Profitability": "Profitability",

    "Liquidity": "Liquidity",

    "Solvency": "Solvency",

    "Efficiency": "Efficiency",

    "Cash Flow": "Cash Flow",
}

COMPANY_COLORS = {

    "AAPL": "64748B",

    "GOOGL": "4472C4",

    "MSFT": "21966C",
}

EXPECTED_SHEETS = [

    "Executive Summary",
    "Financial KPIs",
    "Growth Analysis",
    "Profitability",
    "Liquidity",
    "Solvency",
    "Efficiency",
    "Cash Flow",
    "Peer Benchmarking",
    "KPI Dictionary",
    "Calculation Summary",
    "Data Quality",
    "Validation Results",
    "Unit Test Results",
]


# ============================================================
# 3. LOAD AND VALIDATE INPUT REPORTS
# ============================================================

def load_input_reports():

    for name, path in INPUT_FILES.items():

        if not path.is_file():

            raise FileNotFoundError(
                f"Missing required report: {path.name}"
            )

        print(f"Input verified: {path.name}")

    reports = {

        name: pd.read_csv(path)

        for name, path in INPUT_FILES.items()

        if name != "tests"
    }

    kpis = reports["kpis"]

    expected_records = (
        len(COMPANIES)
        * (END_YEAR - START_YEAR + 1)
    )

    if len(kpis) != expected_records:

        raise ValueError(
            "Unexpected financial KPI record count."
        )

    if not set(KPI_COLUMNS).issubset(kpis.columns):

        raise ValueError(
            "Financial KPI columns are incomplete."
        )

    if kpis.duplicated(
        ["ticker", "fiscal_year"]
    ).any():

        raise ValueError(
            "Duplicate company-year records detected."
        )

    expected_keys = {

        (ticker, year)

        for ticker in COMPANIES

        for year in range(START_YEAR, END_YEAR + 1)
    }

    actual_keys = set(
        zip(kpis["ticker"], kpis["fiscal_year"])
    )

    if actual_keys != expected_keys:

        raise ValueError(
            "Company-year coverage is incomplete."
        )

    if reports["validation"]["status"].eq("FAIL").any():

        raise ValueError(
            "KPI validation failures must be resolved."
        )

    if reports["summary"]["calculation_status"].ne(
        "PASS"
    ).any():

        raise ValueError(
            "KPI calculation failures detected."
        )

    if reports["quality"]["status"].eq("FAIL").any():

        raise ValueError(
            "Unresolved KPI quality failures detected."
        )

    reports["kpis"] = kpis.sort_values(
        ["ticker", "fiscal_year"]
    ).reset_index(drop=True)

    print("Input report validation: PASSED")

    return reports


# ============================================================
# 4. READ PYTEST XML REPORT
# ============================================================

def load_unit_test_results():

    root = ET.parse(
        INPUT_FILES["tests"]
    ).getroot()

    records = []

    for test in root.iter("testcase"):

        status = "PASS"

        details = ""

        for tag, label in [

            ("failure", "FAIL"),

            ("error", "ERROR"),

            ("skipped", "SKIPPED"),
        ]:

            element = test.find(tag)

            if element is not None:

                status = label

                details = element.get(
                    "message",
                    ""
                )

                break

        records.append({

            "test_class": test.get(
                "classname",
                ""
            ),

            "test_name": test.get(
                "name",
                ""
            ),

            "execution_seconds": float(
                test.get("time", 0)
            ),

            "status": status,

            "details": details,
        })

    if not records:

        raise ValueError(
            "No unit test results found."
        )

    results = pd.DataFrame(records)

    if results["status"].isin(
        ["FAIL", "ERROR"]
    ).any():

        raise ValueError(
            "Unit test failures must be resolved."
        )

    print(
        f"Unit test records loaded: {len(results)}"
    )

    return results


# ============================================================
# 5. EXCEL VALUE CONVERSION
# ============================================================

def excel_value(value):

    if pd.isna(value):

        return None

    if hasattr(value, "item"):

        value = value.item()

    if isinstance(value, float):

        if not math.isfinite(value):

            raise ValueError(
                "Non-finite Excel value detected."
            )

    return value


def format_kpi_value(value, kpi):

    value = excel_value(value)

    if value is None:

        return None

    unit = KPI_DEFINITIONS[kpi]["unit"]

    if unit == "Percentage":

        return float(value) / 100

    if unit == "USD":

        return int(value)

    return float(value)


def kpi_number_format(kpi):

    unit = KPI_DEFINITIONS[kpi]["unit"]

    if unit == "Percentage":

        return PERCENT_FORMAT

    if unit == "USD":

        return CURRENCY_FORMAT

    return RATIO_FORMAT


# ============================================================
# 6. EXCEL STYLING HELPERS
# ============================================================

def style_header(cell):

    cell.fill = PatternFill(
        "solid",
        fgColor=NAVY
    )

    cell.font = Font(
        name="Calibri",
        size=11,
        bold=True,
        color=WHITE
    )

    cell.alignment = Alignment(
        horizontal="center",
        vertical="center",
        wrap_text=True
    )


def style_status(cell):

    if cell.value is None:

        return

    value = str(cell.value).upper()

    if value in ("PASS", "PASSED", "SUCCESS"):

        fill = GREEN
        color = GREEN_TEXT

    elif value in ("FAIL", "FAILED", "ERROR"):

        fill = RED
        color = RED_TEXT

    elif any(

        word in value

        for word in [

            "WARNING",
            "PROVISIONAL",
            "CONDITIONAL",
            "REVIEW REQUIRED",
            "EXPECTED_NULL",
            "SKIPPED",
        ]
    ):

        fill = AMBER
        color = AMBER_TEXT

    else:

        return

    cell.fill = PatternFill(
        "solid",
        fgColor=fill
    )

    cell.font = Font(
        name="Calibri",
        bold=True,
        color=color
    )


def style_table(
    worksheet,
    header_row=1,
    freeze="A2",
    last_row=None,
    last_column=None,
):

    last_row = last_row or worksheet.max_row

    last_column = (
        last_column or worksheet.max_column
    )

    worksheet.sheet_view.showGridLines = False

    worksheet.sheet_view.zoomScale = 90

    worksheet.freeze_panes = freeze

    worksheet.row_dimensions[
        header_row
    ].height = 36

    for column in range(1, last_column + 1):

        style_header(
            worksheet.cell(header_row, column)
        )

    for row_number in range(
        header_row + 1,
        last_row + 1
    ):

        worksheet.row_dimensions[
            row_number
        ].height = 22

        for column in range(
            1,
            last_column + 1
        ):

            cell = worksheet.cell(
                row_number,
                column
            )

            cell.fill = PatternFill(

                "solid",

                fgColor=(
                    LIGHT_BLUE
                    if row_number % 2 == 0
                    else WHITE
                )
            )

            cell.font = Font(
                name="Calibri",
                size=11,
                color=DARK
            )

            cell.alignment = Alignment(

                vertical="center",

                horizontal=(
                    "right"
                    if isinstance(
                        cell.value,
                        (int, float)
                    )
                    else "left"
                ),

                wrap_text=True
            )

            cell.border = Border(

                bottom=Side(
                    style="hair",
                    color=BORDER_COLOR
                )
            )

            header = str(
                worksheet.cell(
                    header_row,
                    column
                ).value
            ).lower()

            if "status" in header:

                style_status(cell)

    worksheet.auto_filter.ref = (

        f"A{header_row}:"

        f"{get_column_letter(last_column)}"

        f"{last_row}"
    )

    for column in range(
        1,
        last_column + 1
    ):

        values = [

            str(
                worksheet.cell(row, column).value
                or ""
            )

            for row in range(
                header_row,
                last_row + 1
            )
        ]

        width = min(

            max(
                max(map(len, values), default=0)
                + 3,
                15
            ),

            48
        )

        worksheet.column_dimensions[
            get_column_letter(column)
        ].width = width

    worksheet.sheet_properties.tabColor = BLUE


def write_dataframe(worksheet, dataframe):

    worksheet.append(
        list(dataframe.columns)
    )

    for row in dataframe.itertuples(
        index=False,
        name=None
    ):

        worksheet.append([
            excel_value(value)
            for value in row
        ])

    style_table(worksheet)


# ============================================================
# 7. FINANCIAL KPI DATA SHEETS
# ============================================================

def write_kpi_sheet(
    worksheet,
    dataframe,
    kpi_keys
):

    metadata = [

        "ticker",
        "company_name",
        "fiscal_year",
        "fiscal_year_end",
        "currency",
    ]

    quality_columns = [

        "debt_data_quality_status",

        "source_warning_count",

        "financial_data_status",
    ]

    headers = (

        metadata

        + list(kpi_keys)

        + quality_columns
    )

    worksheet.append(headers)

    for record in dataframe.to_dict(
        orient="records"
    ):

        values = [

            excel_value(record[key])

            for key in metadata
        ]

        values[3] = datetime.strptime(
            str(values[3]),
            "%Y-%m-%d"
        )

        values.extend(

            format_kpi_value(
                record[key],
                key
            )

            for key in kpi_keys
        )

        values.extend(

            excel_value(record[key])

            for key in quality_columns
        )

        worksheet.append(values)

    style_table(
        worksheet,
        freeze="F2"
    )

    worksheet.column_dimensions["A"].width = 12

    worksheet.column_dimensions["B"].width = 18

    worksheet.column_dimensions["C"].width = 14

    worksheet.column_dimensions["D"].width = 17

    worksheet.column_dimensions["E"].width = 12

    for row in range(
        2,
        worksheet.max_row + 1
    ):

        worksheet.cell(
            row,
            4
        ).number_format = DATE_FORMAT

    for index, key in enumerate(
        kpi_keys,
        start=6
    ):

        worksheet.column_dimensions[
            get_column_letter(index)
        ].width = 24

        for row in range(
            2,
            worksheet.max_row + 1
        ):

            cell = worksheet.cell(
                row,
                index
            )

            cell.number_format = (
                kpi_number_format(key)
            )

            if key in DEBT_SENSITIVE_KPIS:

                cell.fill = PatternFill(
                    "solid",
                    fgColor=AMBER
                )

    worksheet.column_dimensions[
        get_column_letter(len(headers) - 2)
    ].width = 48

    worksheet.column_dimensions[
        get_column_letter(len(headers) - 1)
    ].width = 20

    worksheet.column_dimensions[
        get_column_letter(len(headers))
    ].width = 24

    for row in range(
        2,
        worksheet.max_row + 1
    ):

        worksheet.row_dimensions[row].height = 32


# ============================================================
# 8. TREND CHARTS
# ============================================================

def add_trend_chart(
    worksheet,
    dataframe,
    kpi,
    anchor,
    start_column
):

    definition = KPI_DEFINITIONS[kpi]

    unit = definition["unit"]

    tickers = sorted(COMPANIES)

    worksheet.cell(
        1,
        start_column,
        "Fiscal Year"
    )

    for offset, ticker in enumerate(
        tickers,
        start=1
    ):

        worksheet.cell(
            1,
            start_column + offset,
            ticker
        )

    lookup = dataframe.set_index(
        ["ticker", "fiscal_year"]
    )

    for row_number, year in enumerate(

        range(START_YEAR, END_YEAR + 1),

        start=2
    ):

        worksheet.cell(
            row_number,
            start_column,
            year
        )

        for offset, ticker in enumerate(
            tickers,
            start=1
        ):

            raw = lookup.loc[
                (ticker, year),
                kpi
            ]

            value = format_kpi_value(
                raw,
                kpi
            )

            if value is not None and unit == "USD":

                value /= 1_000_000_000

            cell = worksheet.cell(

                row_number,

                start_column + offset,

                value
            )

            cell.number_format = (

                BILLION_FORMAT

                if unit == "USD"

                else kpi_number_format(kpi)
            )

    chart = LineChart()

    chart.title = definition["name"]

    chart.x_axis.title = "Fiscal Year"

    chart.y_axis.title = (

        "USD Billions"

        if unit == "USD"

        else unit
    )

    if unit == "Percentage":

        chart.y_axis.numFmt = "0.0%"

    chart.style = 13

    chart.height = 8

    chart.width = 17

    chart.display_blanks = "gap"

    chart.legend.position = "b"

    last_row = END_YEAR - START_YEAR + 2

    chart.add_data(

        Reference(

            worksheet,

            min_col=start_column + 1,

            max_col=start_column + len(tickers),

            min_row=1,

            max_row=last_row
        ),

        titles_from_data=True
    )

    chart.set_categories(

        Reference(

            worksheet,

            min_col=start_column,

            min_row=2,

            max_row=last_row
        )
    )

    for series, ticker in zip(
        chart.series,
        tickers
    ):

        series.graphicalProperties.line.solidFill = (
            COMPANY_COLORS[ticker]
        )

        series.graphicalProperties.line.width = 28000

        series.marker.symbol = "circle"

        series.marker.size = 5

    worksheet.add_chart(
        chart,
        anchor
    )

    # Keep the chart source data separate from
    # the visible financial reporting table.

    for column in range(

        start_column,

        start_column + len(tickers) + 1
    ):

        worksheet.column_dimensions[
            get_column_letter(column)
        ].hidden = True

    chart.visible_cells_only = False


# ============================================================
# 9. EXECUTIVE SUMMARY
# ============================================================

def create_executive_summary(
    worksheet,
    reports,
    tests
):

    worksheet.sheet_view.showGridLines = False

    worksheet.sheet_view.zoomScale = 90

    worksheet.sheet_properties.tabColor = NAVY

    worksheet.merge_cells("A1:L2")

    title = worksheet["A1"]

    title.value = (
        "FINANCIAL HEALTH | KPI EXECUTIVE SUMMARY"
    )

    title.fill = PatternFill(
        "solid",
        fgColor=NAVY
    )

    title.font = Font(
        name="Calibri",
        size=21,
        bold=True,
        color=WHITE
    )

    title.alignment = Alignment(
        horizontal="left",
        vertical="center",
        indent=1
    )

    worksheet.merge_cells("A3:L3")

    worksheet["A3"] = (

        f"Microsoft, Apple and Alphabet | "

        f"FY{START_YEAR}-{END_YEAR} | USD"
    )

    worksheet["A3"].font = Font(
        size=11,
        color=GRAY,
        italic=True
    )

    for column in range(1, 13):

        worksheet.column_dimensions[
            get_column_letter(column)
        ].width = 13

    summary = reports["summary"]

    validation = reports["validation"]

    cards = [

        (
            "A5:C5",
            "A6:C7",
            "COMPANIES",
            len(COMPANIES)
        ),

        (
            "D5:F5",
            "D6:F7",
            "FINANCIAL KPIs",
            len(KPI_COLUMNS)
        ),

        (
            "G5:I5",
            "G6:I7",
            "VALIDATION CHECKS PASSED",
            int(
                validation["status"].eq(
                    "PASS"
                ).sum()
            )
        ),

        (
            "J5:L5",
            "J6:L7",
            "UNIT TESTS PASSED",
            int(
                tests["status"].eq(
                    "PASS"
                ).sum()
            )
        ),
    ]

    for label_range, value_range, label, value in cards:

        worksheet.merge_cells(label_range)

        worksheet.merge_cells(value_range)

        label_cell = worksheet[
            label_range.split(":")[0]
        ]

        value_cell = worksheet[
            value_range.split(":")[0]
        ]

        label_cell.value = label

        label_cell.font = Font(
            size=10,
            bold=True,
            color=GRAY
        )

        value_cell.value = value

        value_cell.font = Font(
            size=24,
            bold=True,
            color=NAVY
        )

        for cell in (label_cell, value_cell):

            cell.fill = PatternFill(
                "solid",
                fgColor=LIGHT_BLUE
            )

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
                wrap_text=True
            )

    worksheet.row_dimensions[5].height = 30

    worksheet.row_dimensions[6].height = 26

    worksheet.row_dimensions[7].height = 26

    worksheet.merge_cells("A9:L9")

    worksheet["A9"] = (
        f"FY{END_YEAR} PEER PERFORMANCE"
    )

    worksheet["A9"].font = Font(
        size=14,
        bold=True,
        color=NAVY
    )

    latest = reports["kpis"].loc[

        reports["kpis"]["fiscal_year"].eq(
            END_YEAR
        )

    ].set_index("ticker")

    selected_kpis = [

        "revenue_growth_yoy",

        "revenue_cagr",

        "net_profit_margin",

        "current_ratio",

        "return_on_assets",

        "return_on_equity",

        "free_cash_flow_margin",
    ]

    worksheet.cell(11, 1, "Financial KPI")

    tickers = sorted(COMPANIES)

    for column, ticker in enumerate(
        tickers,
        start=2
    ):

        worksheet.cell(
            11,
            column,
            ticker
        )

    for row_number, key in enumerate(
        selected_kpis,
        start=12
    ):

        worksheet.cell(

            row_number,

            1,

            KPI_DEFINITIONS[key]["name"]
        )

        for column, ticker in enumerate(
            tickers,
            start=2
        ):

            cell = worksheet.cell(

                row_number,

                column,

                format_kpi_value(
                    latest.loc[ticker, key],
                    key
                )
            )

            cell.number_format = (
                kpi_number_format(key)
            )

    style_table(

        worksheet,

        header_row=11,

        freeze="B12",

        last_row=18,

        last_column=4
    )

    worksheet.column_dimensions["A"].width = 31

    for column in ["B", "C", "D"]:

        worksheet.column_dimensions[
            column
        ].width = 16

    total_positions = int(
        summary["total_positions"].sum()
    )

    calculated = int(
        summary["calculated_values"].sum()
    )

    expected_nulls = int(
        summary["expected_null_values"].sum()
    )

    warning_count = int(
        validation["status"].eq("WARNING").sum()
    )

    notes = [

        (
            21,
            f"KPI availability: "
            f"{calculated}/{total_positions} "
            f"({calculated / total_positions:.2%})"
        ),

        (
            22,
            f"Expected historical NULL values: "
            f"{expected_nulls}"
        ),

        (
            23,
            f"Financial source warnings: "
            f"{warning_count}"
        ),

        (
            24,
            "Financial data status: "
            + (
                "CONDITIONAL PASS"
                if warning_count
                else "NO RECORDED WARNINGS"
            )
        ),

        (
            26,
            "Debt-sensitive KPIs remain subject "
            "to source verification and definition review."
        ),

        (
            27,
            "Fiscal year-end dates differ across companies."
        ),

        (
            28,
            "Independent educational analysis; "
            "not investment advice or a certified credit rating."
        ),
    ]

    for row_number, message in notes:

        worksheet.merge_cells(
            f"A{row_number}:L{row_number}"
        )

        cell = worksheet.cell(
            row_number,
            1,
            message
        )

        cell.font = Font(
            size=11,
            color=DARK
        )

        cell.alignment = Alignment(
            wrap_text=True,
            vertical="center"
        )

        worksheet.row_dimensions[
            row_number
        ].height = 25

        if row_number in (23, 24, 26):

            cell.fill = PatternFill(
                "solid",
                fgColor=AMBER
            )

    add_trend_chart(

        worksheet,

        reports["kpis"],

        "net_profit_margin",

        "F10",

        20
    )

    worksheet.sheet_properties.tabColor = NAVY


# ============================================================
# 10. PEER BENCHMARKING
# ============================================================

def create_peer_benchmarking(
    worksheet,
    dataframe
):

    latest = dataframe.loc[

        dataframe["fiscal_year"].eq(END_YEAR)

    ].set_index("ticker")

    tickers = sorted(COMPANIES)

    worksheet.append([

        "Category",

        "Financial KPI",

        "Unit",

        *tickers,

        "Interpretation",

        "Data Quality",
    ])

    for key in KPI_COLUMNS:

        definition = KPI_DEFINITIONS[key]

        values = []

        for ticker in tickers:

            value = format_kpi_value(

                latest.loc[ticker, key],

                key
            )

            if (
                definition["unit"] == "USD"
                and value is not None
            ):

                value /= 1_000_000_000

            values.append(value)

        worksheet.append([

            definition["category"],

            definition["name"],

            (
                "USD Billions"
                if definition["unit"] == "USD"
                else definition["unit"]
            ),

            *values,

            definition["interpretation"],

            (
                "Debt Definition Review Required"
                if key in DEBT_SENSITIVE_KPIS
                else "See source validation report"
            ),
        ])

    style_table(
        worksheet,
        freeze="D2"
    )

    for row_number, key in enumerate(
        KPI_COLUMNS,
        start=2
    ):

        definition = KPI_DEFINITIONS[key]

        number_format = (

            BILLION_FORMAT

            if definition["unit"] == "USD"

            else kpi_number_format(key)
        )

        for column in range(4, 7):

            worksheet.cell(

                row_number,

                column

            ).number_format = number_format

        # Avoid implying that a high or low
        # context-dependent KPI is automatically good.

        direction = definition["direction"]

        if key not in DEBT_SENSITIVE_KPIS:

            if direction == "higher_preferred":

                colors = (
                    "F8CBAD",
                    "FFF2CC",
                    "C6E0B4"
                )

            elif direction == "lower_preferred":

                colors = (
                    "C6E0B4",
                    "FFF2CC",
                    "F8CBAD"
                )

            else:

                colors = None

            if colors:

                worksheet.conditional_formatting.add(

                    f"D{row_number}:F{row_number}",

                    ColorScaleRule(

                        start_type="min",

                        start_color=colors[0],

                        mid_type="percentile",

                        mid_value=50,

                        mid_color=colors[1],

                        end_type="max",

                        end_color=colors[2]
                    )
                )

        else:

            for column in range(4, 7):

                worksheet.cell(
                    row_number,
                    column
                ).fill = PatternFill(
                    "solid",
                    fgColor=AMBER
                )

        worksheet.row_dimensions[
            row_number
        ].height = 45

    worksheet.column_dimensions["A"].width = 20

    worksheet.column_dimensions["B"].width = 32

    worksheet.column_dimensions["G"].width = 65

    worksheet.column_dimensions["H"].width = 40

    # Create a comparable percentage-based chart.

    chart_keys = [

        "revenue_growth_yoy",

        "net_profit_margin",

        "free_cash_flow_margin",
    ]

    start_column = 10

    worksheet.cell(
        1,
        start_column,
        "Financial KPI"
    )

    for offset, ticker in enumerate(
        tickers,
        start=1
    ):

        worksheet.cell(
            1,
            start_column + offset,
            ticker
        )

    for row_number, key in enumerate(
        chart_keys,
        start=2
    ):

        worksheet.cell(

            row_number,

            start_column,

            KPI_DEFINITIONS[key]["name"]
        )

        for offset, ticker in enumerate(
            tickers,
            start=1
        ):

            cell = worksheet.cell(

                row_number,

                start_column + offset,

                format_kpi_value(
                    latest.loc[ticker, key],
                    key
                )
            )

            cell.number_format = PERCENT_FORMAT

    chart = BarChart()

    chart.type = "col"

    chart.grouping = "clustered"

    chart.overlap = 0

    chart.title = (
        f"FY{END_YEAR} Peer Performance"
    )

    chart.y_axis.title = "Percentage"

    chart.y_axis.numFmt = "0%"

    chart.height = 10

    chart.width = 21

    chart.legend.position = "b"

    chart.add_data(

        Reference(

            worksheet,

            min_col=start_column + 1,

            max_col=start_column + 3,

            min_row=1,

            max_row=4
        ),

        titles_from_data=True
    )

    chart.set_categories(

        Reference(

            worksheet,

            min_col=start_column,

            min_row=2,

            max_row=4
        )
    )

    for series, ticker in zip(
        chart.series,
        tickers
    ):

        series.graphicalProperties.solidFill = (
            COMPANY_COLORS[ticker]
        )

    chart.dataLabels = DataLabelList()

    chart.dataLabels.showVal = True

    chart.dataLabels.numFmt = "0.0%"

    chart.visible_cells_only = False

    worksheet.add_chart(
        chart,
        "A35"
    )

    for column in range(10, 14):

        worksheet.column_dimensions[
            get_column_letter(column)
        ].hidden = True


# ============================================================
# 11. AUDIT AND QUALITY REPORT SHEETS
# ============================================================

def create_audit_sheet(
    worksheet,
    dataframe
):

    write_dataframe(
        worksheet,
        dataframe
    )

    long_text_columns = {

        "details",
        "formula",
        "interpretation",
        "dependencies",
        "calculation_rule",
        "test_name",
    }

    for index, column in enumerate(
        dataframe.columns,
        start=1
    ):

        letter = get_column_letter(index)

        if column in long_text_columns:

            worksheet.column_dimensions[
                letter
            ].width = 65

        if column == "availability_pct":

            for row in range(
                2,
                worksheet.max_row + 1
            ):

                cell = worksheet.cell(
                    row,
                    index
                )

                if cell.value is not None:

                    cell.value /= 100

                    cell.number_format = (
                        PERCENT_FORMAT
                    )

        if column == "execution_seconds":

            for row in range(
                2,
                worksheet.max_row + 1
            ):

                worksheet.cell(

                    row,

                    index

                ).number_format = "0.000"

    for row in range(
        2,
        worksheet.max_row + 1
    ):

        worksheet.row_dimensions[
            row
        ].height = 42

    if worksheet.title == "Data Quality":

        worksheet.sheet_properties.tabColor = "E0A12B"

    elif worksheet.title in [

        "Validation Results",

        "Unit Test Results"
    ]:

        worksheet.sheet_properties.tabColor = "21966C"


# ============================================================
# 12. CREATE COMPLETE EXCEL WORKBOOK
# ============================================================

def create_workbook(
    reports,
    tests
):

    workbook = Workbook()

    executive = workbook.active

    executive.title = "Executive Summary"

    create_executive_summary(

        executive,

        reports,

        tests
    )

    financial_sheet = workbook.create_sheet(
        "Financial KPIs"
    )

    write_kpi_sheet(

        financial_sheet,

        reports["kpis"],

        KPI_COLUMNS
    )

    trend_config = {

        "Growth": [

            "revenue_growth_yoy",

            "net_income_growth_yoy",
        ],

        "Profitability": [

            "net_profit_margin",

            "return_on_equity",
        ],

        "Liquidity": [

            "current_ratio",

            "working_capital",
        ],

        "Solvency": [

            "liabilities_to_assets_ratio",

            "equity_to_assets_ratio",
        ],

        "Efficiency": [

            "asset_turnover_ratio",

            "operating_expense_ratio",
        ],

        "Cash Flow": [

            "free_cash_flow",

            "free_cash_flow_margin",
        ],
    }

    for category in KPI_CATEGORIES:

        sheet_name = CATEGORY_SHEETS[
            category
        ]

        worksheet = workbook.create_sheet(
            sheet_name
        )

        keys = [

            key

            for key in KPI_COLUMNS

            if KPI_DEFINITIONS[key]["category"]
            == category
        ]

        write_kpi_sheet(

            worksheet,

            reports["kpis"],

            keys
        )

        for index, key in enumerate(
            trend_config[category]
        ):

            add_trend_chart(

                worksheet,

                reports["kpis"],

                key,

                anchor=(
                    "A19"
                    if index == 0
                    else "A36"
                ),

                start_column=20 + index * 5
            )

    peer_sheet = workbook.create_sheet(
        "Peer Benchmarking"
    )

    create_peer_benchmarking(

        peer_sheet,

        reports["kpis"]
    )

    audit_reports = [

        (
            "KPI Dictionary",
            reports["dictionary"]
        ),

        (
            "Calculation Summary",
            reports["summary"]
        ),

        (
            "Data Quality",
            reports["quality"]
        ),

        (
            "Validation Results",
            reports["validation"]
        ),

        (
            "Unit Test Results",
            tests
        ),
    ]

    for sheet_name, dataframe in audit_reports:

        worksheet = workbook.create_sheet(
            sheet_name
        )

        create_audit_sheet(

            worksheet,

            dataframe
        )

    workbook.active = 0

    workbook.properties.title = (
        "Financial Health and Early Warning System"
    )

    workbook.properties.subject = (
        "Financial KPI Analysis and Peer Benchmarking"
    )

    workbook.properties.creator = (
        "Financial Health Analytics Project"
    )

    return workbook


# ============================================================
# 13. WORKBOOK VALIDATION
# ============================================================

def validate_workbook(
    path,
    reports,
    tests
):

    workbook = load_workbook(path)

    try:

        if workbook.sheetnames != EXPECTED_SHEETS:

            raise ValueError(
                "Unexpected Excel worksheet structure."
            )

        expected_counts = {

            "Financial KPIs":
                len(reports["kpis"]),

            "KPI Dictionary":
                len(reports["dictionary"]),

            "Calculation Summary":
                len(reports["summary"]),

            "Data Quality":
                len(reports["quality"]),

            "Validation Results":
                len(reports["validation"]),

            "Unit Test Results":
                len(tests),
        }

        for sheet_name, expected in expected_counts.items():

            actual = (
                workbook[sheet_name].max_row - 1
            )

            if actual != expected:

                raise ValueError(

                    f"{sheet_name}: expected "

                    f"{expected} rows, found {actual}."
                )

        worksheet = workbook["Financial KPIs"]

        headers = {

            cell.value: cell.column

            for cell in worksheet[1]
        }

        source = reports["kpis"].set_index(
            ["ticker", "fiscal_year"]
        )

        verified_positions = 0

        null_positions = 0

        for row in range(
            2,
            worksheet.max_row + 1
        ):

            ticker = worksheet.cell(

                row,

                headers["ticker"]

            ).value

            year = worksheet.cell(

                row,

                headers["fiscal_year"]

            ).value

            for key in KPI_COLUMNS:

                actual = worksheet.cell(

                    row,

                    headers[key]

                ).value

                expected = format_kpi_value(

                    source.loc[(ticker, year), key],

                    key
                )

                if expected is None:

                    if actual is not None:

                        raise ValueError(
                            f"NULL mismatch: {ticker} "
                            f"{year} {key}"
                        )

                    null_positions += 1

                elif actual is None:

                    raise ValueError(
                        f"Missing Excel KPI: {key}"
                    )

                elif not math.isclose(

                    actual,

                    expected,

                    rel_tol=1e-12,

                    abs_tol=1e-12
                ):

                    raise ValueError(
                        f"Excel value mismatch: "
                        f"{ticker} {year} {key}"
                    )

                verified_positions += 1

        chart_count = sum(

            len(sheet._charts)

            for sheet in workbook.worksheets
        )

        if chart_count != 14:

            raise ValueError(
                f"Expected 14 charts, "
                f"found {chart_count}."
            )

        print("\nWORKBOOK VALIDATION")

        print("-" * 70)

        print(
            f"Worksheets verified : "
            f"{len(workbook.sheetnames)}"
        )

        print(
            f"Charts verified     : "
            f"{chart_count}"
        )

        print(
            f"KPI positions checked: "
            f"{verified_positions}"
        )

        print(
            f"Blank KPI positions : "
            f"{null_positions}"
        )

        print("Workbook validation : PASSED")

        return chart_count

    finally:

        workbook.close()


# ============================================================
# 14. MAIN EXCEL REPORTING PIPELINE
# ============================================================

def main():

    print("=" * 70)

    print("FINANCIAL KPI EXCEL REPORTING ENGINE")

    print("=" * 70)

    print("\n1. Loading financial KPI reports...")

    reports = load_input_reports()

    print("\n2. Loading automated unit test results...")

    tests = load_unit_test_results()

    print("\n3. Creating professional Excel workbook...")

    workbook = create_workbook(

        reports,

        tests
    )

    EXCEL_DIR.mkdir(

        parents=True,

        exist_ok=True
    )

    temporary_path = EXCEL_DIR / (
        "financial_kpi_report.tmp.xlsx"
    )

    print("\n4. Saving and validating workbook...")

    try:

        workbook.save(temporary_path)

        workbook.close()

        chart_count = validate_workbook(

            temporary_path,

            reports,

            tests
        )

        temporary_path.replace(
            OUTPUT_PATH
        )

    finally:

        workbook.close()

        if temporary_path.exists():

            temporary_path.unlink()

    validation = reports["validation"]

    print("\nFINAL EXCEL REPORTING SUMMARY")

    print("-" * 70)

    print(
        f"Companies             : "
        f"{len(COMPANIES)}"
    )

    print(
        f"Financial KPIs        : "
        f"{len(KPI_COLUMNS)}"
    )

    print(
        f"Financial records     : "
        f"{len(reports['kpis'])}"
    )

    print(
        f"Excel worksheets      : "
        f"{len(EXPECTED_SHEETS)}"
    )

    print(
        f"Financial charts      : "
        f"{chart_count}"
    )

    print(
        f"Validation checks     : "
        f"{len(validation)}"
    )

    print(
        f"Passed checks         : "
        f"{validation['status'].eq('PASS').sum()}"
    )

    print(
        f"Financial warnings    : "
        f"{validation['status'].eq('WARNING').sum()}"
    )

    print(
        f"Unit tests passed     : "
        f"{tests['status'].eq('PASS').sum()}"
    )

    print(
        f"Workbook size         : "
        f"{OUTPUT_PATH.stat().st_size / 1024:.2f} KB"
    )

    print(
        "Output file           : "
        + OUTPUT_PATH.relative_to(
            BASE_DIR
        ).as_posix()
    )

    print("Excel reporting status: SUCCESS")

    print("=" * 70)


if __name__ == "__main__":

    main()
