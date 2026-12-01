
"""
Professional Financial Stress Testing Excel Report.

Financial Health Early Warning System
Phase 9 - Financial Stress Testing

Includes:
- Executive dashboard
- Financial scenario heatmaps
- Financial statements and KPI analysis
- Financial health and risk analysis
- Break-even and resilience analysis
- Management recommendations
- Independent validation
- Automated testing summary
"""

from pathlib import Path
from collections import Counter
import xml.etree.ElementTree as ET
import math

import pandas as pd

from openpyxl import Workbook, load_workbook
from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment,
)
from openpyxl.chart import (
    BarChart,
    Reference,
)
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "stress_testing"

EXCEL_DIR = BASE_DIR / "excel"

OUTPUT_FILE = (
    EXCEL_DIR / "financial_stress_testing_report.xlsx"
)

NAVY = "17365D"
BLUE = "4472C4"
LIGHT_BLUE = "EAF1F8"
WHITE = "FFFFFF"
GREEN = "C6EFCE"
RED = "FFC7CE"
YELLOW = "FFEB9C"
GRAY = "F2F2F2"

FONT_NAME = "Calibri"

COMPANIES = ["MSFT", "AAPL", "GOOGL"]

SCENARIOS = [
    f"ST{i:03d}"
    for i in range(16)
]

REPORTS = {
    "Scenario Dictionary":
        "stress_scenario_dictionary.csv",

    "Financial Statements":
        "stressed_financial_statements.csv",

    "Financial Impact":
        "financial_stress_impact.csv",

    "Financial Summary":
        "stress_scenario_summary.csv",

    "Stressed KPIs":
        "stressed_financial_kpis.csv",

    "KPI Impact":
        "stress_kpi_impact.csv",

    "Health Scores":
        "stressed_financial_health_scores.csv",

    "Health Score Impact":
        "stress_health_score_impact.csv",

    "Category Score Impact":
        "stress_category_score_impact.csv",

    "Warning Evaluations":
        "stress_warning_evaluations.csv",

    "Triggered Warnings":
        "stress_triggered_warnings.csv",

    "New Warnings":
        "stress_newly_triggered_warnings.csv",

    "Risk Profiles":
        "stress_scenario_risk_profiles.csv",

    "Risk Impact":
        "stress_risk_impact.csv",

    "Break-even Analysis":
        "stress_break_even_results.csv",

    "Break-even Impact":
        "stress_break_even_impact.csv",

    "Cost Sensitivity":
        "stress_cost_structure_sensitivity.csv",

    "Resilience Scores":
        "stress_financial_resilience_scores.csv",

    "Resilience Rankings":
        "stress_resilience_peer_rankings.csv",

    "Resilience Dimensions":
        "stress_resilience_dimension_contributions.csv",

    "Management Recommendations":
        "stress_management_recommendations.csv",

    "Consolidated Actions":
        "stress_consolidated_management_actions.csv",

    "Severe Action Plan":
        "stress_severe_management_action_plan.csv",

    "Management Summary":
        "stress_scenario_management_summary.csv",

    "Validation Report":
        "stress_testing_validation_report.csv",

    "Simulation Policies":
        "stress_simulation_policies.csv",

    "Break-even Assumptions":
        "stress_break_even_assumptions.csv",

    "Resilience Methodology":
        "stress_resilience_methodology.csv",

    "Recommendation Rules":
        "stress_recommendation_rule_dictionary.csv",
}

STATUS_COLORS = {
    "PASS": GREEN,
    "FAIL": RED,
    "WARNING": YELLOW,
    "Complete": GREEN,
    "Normal": GREEN,
    "Stable": GREEN,
    "Improved": GREEN,
    "Improvement": GREEN,
    "Excellent": GREEN,
    "Strong": GREEN,
    "Very High": GREEN,
    "Moderate": YELLOW,
    "High": YELLOW,
    "Critical": RED,
    "Deteriorated": RED,
    "Weak": RED,
    "Very Low": RED,
    "Insufficient Data": YELLOW,
    "Not Evaluated": YELLOW,
    "P1 - Immediate Review": RED,
    "P2 - Priority Review": YELLOW,
    "P3 - Monitor": LIGHT_BLUE,
    "P4 - Routine Review": GRAY,
    "Severe Deterioration": RED,
    "High Deterioration": RED,
    "Moderate Deterioration": YELLOW,
    "Above Break-even": GREEN,
    "Below Break-even": RED,
    "Adverse": RED,
    "Favorable": GREEN,
}

INTEGER_FORMAT = "#,##0"

DECIMAL_FORMAT = (
    '#,##0.00;[Red](#,##0.00);0.00'
)

PERCENTAGE_FORMAT = (
    '0.00"%";[Red](0.00"%");0.00"%"'
)

PERCENTAGE_POINT_FORMAT = (
    '0.00" pp";[Red](0.00" pp");0.00" pp"'
)

CURRENCY_FORMAT = (
    '"$"#,##0.00;[Red]("$"#,##0.00);"$"0.00'
)

FINANCIAL_METRICS = {
    "revenue",
    "cost_of_revenue",
    "gross_profit",
    "operating_expenses",
    "operating_income",
    "net_income",
    "total_assets",
    "total_liabilities",
    "shareholders_equity",
    "current_assets",
    "current_liabilities",
    "cash_and_equivalents",
    "short_term_debt",
    "long_term_debt",
    "retained_earnings",
    "operating_cash_flow",
    "investing_cash_flow",
    "financing_cash_flow",
    "capital_expenditure",
    "free_cash_flow",
    "working_capital",
    "total_debt",
    "estimated_variable_costs",
    "estimated_fixed_costs",
    "contribution_margin",
    "modeled_operating_income",
    "break_even_revenue",
    "margin_of_safety",
    "break_even_operating_income",
}

PERCENTAGE_METRICS = {
    "revenue_growth_yoy",
    "net_income_growth_yoy",
    "operating_income_growth_yoy",
    "total_assets_growth_yoy",
    "revenue_cagr",
    "gross_profit_margin",
    "operating_profit_margin",
    "net_profit_margin",
    "return_on_assets",
    "return_on_equity",
    "working_capital_to_revenue",
    "debt_to_assets_ratio",
    "liabilities_to_assets_ratio",
    "equity_to_assets_ratio",
    "operating_expense_ratio",
    "cost_of_revenue_ratio",
    "free_cash_flow_margin",
    "operating_cash_flow_margin",
    "free_cash_flow_growth",
    "capital_expenditure_to_revenue",
}


# ==================================================
# 2. LOAD AND VALIDATE INPUT REPORTS
# ==================================================

def load_reports():

    reports = {}

    for sheet_name, filename in REPORTS.items():

        path = DATA_DIR / filename

        if not path.exists():

            raise FileNotFoundError(
                f"Required report missing: {filename}"
            )

        reports[sheet_name] = pd.read_csv(path)

    validation = reports["Validation Report"]

    if validation.empty:

        raise ValueError(
            "Independent validation report is empty."
        )

    valid_statuses = {"PASS", "FAIL", "WARNING"}

    if not validation["status"].isin(
        valid_statuses
    ).all():

        raise ValueError(
            "Unknown validation status detected."
        )

    if validation["status"].eq("FAIL").any():

        raise ValueError(
            "Excel export blocked: validation failures."
        )

    expected_keys = {
        (ticker, scenario)
        for ticker in COMPANIES
        for scenario in SCENARIOS
    }

    scenario_reports = [
        "Financial Statements",
        "Stressed KPIs",
        "Health Scores",
        "Risk Profiles",
        "Break-even Analysis",
        "Resilience Rankings",
        "Management Summary",
    ]

    for name in scenario_reports:

        data = reports[name]

        if data.duplicated(
            ["ticker", "scenario_id"]
        ).any():

            raise ValueError(
                f"Duplicate scenario keys: {name}"
            )

        actual_keys = set(
            data[
                ["ticker", "scenario_id"]
            ].itertuples(index=False, name=None)
        )

        if actual_keys != expected_keys:

            raise ValueError(
                f"Incomplete scenario coverage: {name}"
            )

    return reports


# ==================================================
# 3. EXCEL FORMATTING HELPERS
# ==================================================

def fill(color):

    return PatternFill(
        fill_type="solid",
        fgColor=color,
    )


def format_header(cell):

    cell.fill = fill(NAVY)

    cell.font = Font(
        name=FONT_NAME,
        color=WHITE,
        bold=True,
        size=11,
    )

    cell.alignment = Alignment(
        vertical="center",
        wrap_text=True,
    )


def write_safe_value(cell, value):

    if pd.isna(value):

        cell.value = None

        return

    if hasattr(value, "item"):

        value = value.item()

    if isinstance(value, float):

        if not math.isfinite(value):

            raise ValueError(
                "Non-finite numeric value detected."
            )

    cell.value = value

    # Prevent CSV text from becoming Excel formulas.
    if isinstance(value, str):

        cell.data_type = "s"


def get_unit_format(unit):

    unit = str(unit).lower().strip()

    if unit == "usd":

        return CURRENCY_FORMAT

    if unit in {
        "percentage",
        "percent",
        "%",
    }:

        return PERCENTAGE_FORMAT

    if unit in {
        "percentage points",
        "percentage point",
        "pp",
    }:

        return PERCENTAGE_POINT_FORMAT

    if unit in {
        "count",
        "integer",
        "rank",
    }:

        return INTEGER_FORMAT

    return DECIMAL_FORMAT


def get_number_format(column, value, row_data=None):

    name = column.lower().strip()

    row_data = row_data or {}

    if isinstance(value, bool):

        return "General"

    # Mixed-unit columns must use their row-specific units.
    if name in {
        "baseline_value",
        "stressed_value",
        "current_value",
        "previous_value",
        "original_value",
        "metric_value",
        "evaluated_value",
        "baseline_evaluated_value",
        "stressed_evaluated_value",
        "evaluated_value_change",
        "threshold",
        "matched_threshold",
    }:

        return get_unit_format(
            row_data.get("unit", "")
        )

    if name == "absolute_change":

        return get_unit_format(
            row_data.get(
                "change_unit",
                row_data.get("unit", ""),
            )
        )

    # Integer counts, priorities and ranks.
    if (
        name.endswith("_year")
        or name.endswith("_rank")
        or name.endswith("_count")
        or name.endswith("_rules")
        or name.endswith("_actions")
        or name.endswith("_warnings")
        or name.endswith("_kpis")
        or name.endswith("_dimensions")
        or name.endswith("_scenarios")
        or name.endswith("_evaluations")
        or name in {
            "fiscal_year",
            "priority_score",
            "highest_priority_score",
            "peer_rank_change",
            "severity_score",
            "risk_severity_score",
            "triggered_warnings",
            "source_warning_count",
            "available_dimensions",
            "total_rules",
            "evaluated_rules",
            "result",
            "stress_scenarios",
            "available_kpis",
            "configured_kpis",
        }
    ):

        return INTEGER_FORMAT

    # Percentage-point changes.
    if name.endswith("_pp"):

        return PERCENTAGE_POINT_FORMAT

    if name in {
        "margin_of_safety_change_points",
        "operating_margin_decline_pp",
    }:

        return PERCENTAGE_POINT_FORMAT

    # Health and resilience score-point changes.
    if "points" in name:

        return DECIMAL_FORMAT

    # Percentages are already stored on a 0-100 scale.
    if (
        name.endswith("_pct")
        or "percentage_change" in name
    ):

        return PERCENTAGE_FORMAT

    # Identify baseline and stressed financial metrics.
    metric_name = name

    for prefix in (
        "baseline_",
        "stressed_",
        "historical_",
        "recalculated_",
    ):

        if metric_name.startswith(prefix):

            metric_name = metric_name[len(prefix):]

            break

    if metric_name in PERCENTAGE_METRICS:

        return PERCENTAGE_FORMAT

    # Monetary amounts and monetary changes.
    if metric_name in FINANCIAL_METRICS:

        return CURRENCY_FORMAT

    if metric_name.endswith("_change"):

        base_metric = metric_name[:-7]

        if base_metric in FINANCIAL_METRICS:

            return CURRENCY_FORMAT

    # Scores and ratios.
    if (
        "score" in name
        or "ratio" in name
        or "multiplier" in name
        or "leverage" in name
    ):

        return DECIMAL_FORMAT

    if isinstance(value, int):

        return INTEGER_FORMAT

    return DECIMAL_FORMAT


def format_data_sheet(ws, data):

    ws.sheet_view.showGridLines = False

    ws.freeze_panes = "C2"

    ws.sheet_properties.pageSetUpPr.fitToPage = True

    ws.sheet_properties.tabColor = BLUE

    columns = list(data.columns)

    for col_index, column in enumerate(
        columns,
        start=1,
    ):

        cell = ws.cell(
            row=1,
            column=col_index,
            value=column,
        )

        format_header(cell)

    ws.row_dimensions[1].height = 42

    for row_index, row in enumerate(
        data.itertuples(index=False, name=None),
        start=2,
    ):

        row_data = dict(zip(columns, row))

        for col_index, value in enumerate(
            row,
            start=1,
        ):

            cell = ws.cell(
                row=row_index,
                column=col_index,
            )

            write_safe_value(cell, value)

            cell.font = Font(
                name=FONT_NAME,
                size=10,
                color=NAVY,
            )

            cell.alignment = Alignment(
                vertical="center",
            )

            if row_index % 2 == 0:

                cell.fill = fill(LIGHT_BLUE)

            if isinstance(cell.value, (int, float)):

                cell.number_format = get_number_format(
                    columns[col_index - 1],
                    cell.value,
                    row_data,
                )

            if isinstance(cell.value, str):

                if cell.value in STATUS_COLORS:

                    cell.fill = fill(
                        STATUS_COLORS[cell.value]
                    )

    # Improve column widths and header readability.
    for index, column in enumerate(
        columns,
        start=1,
    ):

        samples = (
            data[column]
            .dropna()
            .astype(str)
            .head(250)
        )

        max_length = max(
            [len(column)]
            + [len(value) for value in samples]
        )

        width = min(
            max(
                max_length + 4,
                len(column) + 5,
                16,
            ),
            60,
        )

        ws.column_dimensions[
            get_column_letter(index)
        ].width = width

        if max_length > 55:

            for row_number in range(
                2,
                ws.max_row + 1,
            ):

                cell = ws.cell(
                    row_number,
                    index,
                )

                cell.alignment = Alignment(
                    vertical="center",
                    wrap_text=True,
                )

    ws.auto_filter.ref = ws.dimensions

    ws.sheet_properties.outlinePr.summaryRight = True


# ==================================================
# 4. EXECUTIVE DASHBOARD HELPERS
# ==================================================

def section_title(ws, row, title):

    ws.merge_cells(
        start_row=row,
        start_column=1,
        end_row=row,
        end_column=8,
    )

    cell = ws.cell(row, 1, title)

    format_header(cell)

    ws.row_dimensions[row].height = 25


def write_dashboard_table(
    ws,
    start_row,
    headers,
    rows,
    number_format="0.00",
):

    for col, header in enumerate(
        headers,
        start=1,
    ):

        format_header(
            ws.cell(start_row, col, header)
        )

    ws.row_dimensions[start_row].height = 26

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
            )

            write_safe_value(cell, value)

            cell.font = Font(
                name=FONT_NAME,
                color=NAVY,
                size=11,
            )

            cell.alignment = Alignment(
                vertical="center",
            )

            if row_index % 2 == 0:

                cell.fill = fill(LIGHT_BLUE)

            if isinstance(cell.value, (int, float)):

                cell.number_format = number_format

            if isinstance(cell.value, str):

                if cell.value in STATUS_COLORS:

                    cell.fill = fill(
                        STATUS_COLORS[cell.value]
                    )


def add_comparison_chart(
    ws,
    title,
    header_row,
    anchor,
    y_title,
    maximum=None,
    number_format="0",
):

    chart = BarChart()

    chart.type = "col"

    chart.grouping = "clustered"

    chart.overlap = 0

    chart.gapWidth = 100

    chart.style = 10

    chart.title = title

    # Remove the overlapping vertical axis title.
    # The chart title identifies the financial metric.
    chart.y_axis.title = None

    chart.y_axis.scaling.min = 0

    if maximum is not None:

        chart.y_axis.scaling.max = maximum

    chart.y_axis.majorUnit = (
        20 if maximum == 100 else 2
    )

    chart.y_axis.numFmt = number_format

    chart.x_axis.delete = False

    chart.y_axis.delete = False

    chart.x_axis.tickLblPos = "low"

    chart.y_axis.tickLblPos = "low"

    chart.width = 23

    chart.height = 10

    data = Reference(
        ws,
        min_col=2,
        max_col=3,
        min_row=header_row,
        max_row=header_row + 3,
    )

    categories = Reference(
        ws,
        min_col=1,
        min_row=header_row + 1,
        max_row=header_row + 3,
    )

    chart.add_data(
        data,
        titles_from_data=True,
    )

    chart.set_categories(categories)

    chart.series[0].graphicalProperties.solidFill = BLUE

    chart.series[1].graphicalProperties.solidFill = (
        "C0504D"
    )

    chart.legend.position = "b"

    ws.add_chart(chart, anchor)


# ==================================================
# 5. CREATE EXECUTIVE DASHBOARD
# ==================================================

def create_executive_dashboard(wb, reports):

    ws = wb.active

    ws.title = "Executive Dashboard"

    ws.sheet_view.showGridLines = False

    ws.sheet_properties.tabColor = NAVY

    ws.freeze_panes = "A4"

    ws.column_dimensions["A"].width = 34

    for col in range(2, 9):

        ws.column_dimensions[
            get_column_letter(col)
        ].width = 23

    ws.merge_cells("A1:H2")

    ws["A1"] = "FINANCIAL STRESS TESTING DASHBOARD"

    ws["A1"].font = Font(
        name=FONT_NAME,
        size=22,
        bold=True,
        color=WHITE,
    )

    ws["A1"].fill = fill(NAVY)

    ws["A1"].alignment = Alignment(
        vertical="center",
    )

    ws.row_dimensions[1].height = 24

    ws.row_dimensions[2].height = 24

    ws.merge_cells("A3:H3")

    ws["A3"] = (
        "FY2025 | Microsoft, Apple and Alphabet | "
        "Illustrative financial stress analysis"
    )

    ws["A3"].font = Font(
        name=FONT_NAME,
        size=11,
        color=NAVY,
        italic=True,
    )

    financial = reports["Financial Statements"]

    validation = reports["Validation Report"]

    resilience = reports["Resilience Rankings"]

    health = reports["Health Scores"]

    break_even = reports["Break-even Analysis"]

    risk = reports["Risk Profiles"]

    actions = reports["Consolidated Actions"]

    section_title(
        ws,
        5,
        "MODEL PERFORMANCE SUMMARY",
    )

    summary = [
        (
            "Companies",
            financial["ticker"].nunique(),
        ),
        (
            "Scenarios",
            financial["scenario_id"].nunique(),
        ),
        (
            "Company simulations",
            len(financial),
        ),
        (
            "Financial KPIs",
            30,
        ),
        (
            "Early warning rules",
            reports[
                "Warning Evaluations"
            ]["rule_id"].nunique(),
        ),
        (
            "Resilience dimensions",
            len(reports["Resilience Methodology"]),
        ),
        (
            "Consolidated actions",
            len(actions),
        ),
        (
            "Validation checks",
            len(validation),
        ),
        (
            "Passed checks",
            int(validation["status"].eq("PASS").sum()),
        ),
        (
            "Failed checks",
            int(validation["status"].eq("FAIL").sum()),
        ),
        (
            "Source warning checks",
            int(
                validation["status"]
                .eq("WARNING")
                .sum()
            ),
        ),
    ]

    write_dashboard_table(
        ws,
        6,
        ["Performance Indicator", "Result"],
        summary,
        INTEGER_FORMAT,
    )

    def comparison_rows(data, metric):

        result = []

        for ticker in COMPANIES:

            company = data[
                data["ticker"].eq(ticker)
            ].set_index("scenario_id")

            result.append([
                ticker,
                float(company.loc["ST000", metric]),
                float(company.loc["ST015", metric]),
            ])

        return result

    # Financial health score comparison.
    section_title(
        ws,
        19,
        "FINANCIAL HEALTH SCORES",
    )

    write_dashboard_table(
        ws,
        20,
        ["Company", "Baseline", "Severe Stress"],
        comparison_rows(
            health,
            "financial_health_score",
        ),
    )

    add_comparison_chart(
        ws,
        "Financial Health Score Comparison",
        20,
        "A26",
        "Health score",
        100,
    )

    # Financial resilience comparison.
    section_title(
        ws,
        47,
        "FINANCIAL RESILIENCE SCORES",
    )

    write_dashboard_table(
        ws,
        48,
        ["Company", "Baseline", "Severe Stress"],
        comparison_rows(
            resilience,
            "financial_resilience_score",
        ),
    )

    add_comparison_chart(
        ws,
        "Financial Resilience Comparison",
        48,
        "A54",
        "Resilience score",
        100,
    )

    # Operating margin of safety.
    section_title(
        ws,
        75,
        "OPERATING MARGIN OF SAFETY",
    )

    write_dashboard_table(
        ws,
        76,
        ["Company", "Baseline", "Severe Stress"],
        comparison_rows(
            break_even,
            "margin_of_safety_pct",
        ),
        PERCENTAGE_FORMAT,
    )

    add_comparison_chart(
        ws,
        "Operating Margin of Safety (%)",
        76,
        "A82",
        "Margin of safety (%)",
        100,
        '0"%"',
    )

    # Early warning comparison.
    section_title(
        ws,
        103,
        "EARLY WARNING COMPARISON",
    )

    write_dashboard_table(
        ws,
        104,
        ["Company", "Baseline", "Severe Stress"],
        comparison_rows(
            risk,
            "triggered_warnings",
        ),
        INTEGER_FORMAT,
    )

    add_comparison_chart(
        ws,
        "Triggered Early Warning Rules",
        104,
        "A110",
        "Warning count",
        17,
    )

    # Model limitations.
    section_title(
        ws,
        131,
        "MODEL LIMITATIONS",
    )

    limitations = [
        "Stress scenarios are hypothetical, not forecasts.",
        "Balance sheet values are held constant.",
        "Operating cash flow is shocked independently.",
        "Net income uses a simplified baseline adjustment.",
        "Break-even cost behavior assumptions are illustrative.",
        "Resilience weights and thresholds are illustrative.",
        "Peer rankings cover only the three selected companies.",
        "Existing source data warnings remain unresolved.",
        "Validation confirms consistency, not predictive accuracy.",
        "Recommendations are hypothetical management proposals.",
        "Financial amounts are expressed in USD.",
    ]

    for row, note in enumerate(
        limitations,
        start=132,
    ):

        ws.merge_cells(
            start_row=row,
            start_column=1,
            end_row=row,
            end_column=8,
        )

        cell = ws.cell(row, 1, note)

        cell.fill = fill(LIGHT_BLUE)

        cell.font = Font(
            name=FONT_NAME,
            color=NAVY,
            size=11,
        )

        cell.alignment = Alignment(
            wrap_text=True,
            vertical="center",
        )

        ws.row_dimensions[row].height = 23


# ==================================================
# 6. CREATE SCENARIO HEATMAPS
# ==================================================

def create_heatmaps(wb, reports):

    ws = wb.create_sheet("Scenario Heatmaps")

    ws.sheet_view.showGridLines = False

    ws.sheet_properties.tabColor = "C0504D"

    # Freeze only the scenario column.
    # Avoid displaying unrelated frozen headings.
    ws.freeze_panes = "B1"

    configurations = [
        (
            "Financial Health Score",
            "Health Scores",
            "financial_health_score",
            True,
        ),
        (
            "Financial Resilience Score",
            "Resilience Rankings",
            "financial_resilience_score",
            True,
        ),
        (
            "Triggered Early Warnings",
            "Risk Profiles",
            "triggered_warnings",
            False,
        ),
        (
            "Operating Margin of Safety (%)",
            "Break-even Analysis",
            "margin_of_safety_pct",
            True,
        ),
    ]

    ws.column_dimensions["A"].width = 38

    for col in range(2, 5):

        ws.column_dimensions[
            get_column_letter(col)
        ].width = 22

    for index, configuration in enumerate(
        configurations
    ):

        title, report, metric, higher_better = (
            configuration
        )

        start_row = 1 + index * 22

        ws.merge_cells(
            start_row=start_row,
            start_column=1,
            end_row=start_row,
            end_column=4,
        )

        format_header(
            ws.cell(start_row, 1, title)
        )

        ws.row_dimensions[start_row].height = 25

        pivot = reports[report].pivot(
            index="scenario_id",
            columns="ticker",
            values=metric,
        ).reindex(
            index=SCENARIOS,
            columns=COMPANIES,
        )

        if pivot.isna().any().any():

            raise ValueError(
                f"Missing heatmap values: {title}"
            )

        rows = [
            [scenario] + pivot.loc[scenario].tolist()
            for scenario in SCENARIOS
        ]

        if metric == "triggered_warnings":

            number_format = INTEGER_FORMAT

        elif metric == "margin_of_safety_pct":

            number_format = PERCENTAGE_FORMAT

        else:

            number_format = "0.00"

        write_dashboard_table(
            ws,
            start_row + 2,
            ["Scenario"] + COMPANIES,
            rows,
            number_format,
        )

        start_color = (
            "F8696B"
            if higher_better
            else "63BE7B"
        )

        end_color = (
            "63BE7B"
            if higher_better
            else "F8696B"
        )

        maximum = (
            17
            if metric == "triggered_warnings"
            else 100
        )

        rule = ColorScaleRule(
            start_type="num",
            start_value=0,
            start_color=start_color,
            mid_type="num",
            mid_value=maximum / 2,
            mid_color="FFEB84",
            end_type="num",
            end_value=maximum,
            end_color=end_color,
        )

        ws.conditional_formatting.add(
            f"B{start_row + 3}:D{start_row + 18}",
            rule,
        )

    ws.merge_cells("A89:D89")

    ws["A89"] = (
        "Green = favorable | Yellow = intermediate | "
        "Red = unfavorable"
    )

    ws["A89"].font = Font(
        name=FONT_NAME,
        size=11,
        italic=True,
        color=NAVY,
    )

    ws["A89"].alignment = Alignment(
        wrap_text=True,
        vertical="center",
    )

    ws.row_dimensions[89].height = 30


# ==================================================
# 7. CREATE AUTOMATED TESTING SUMMARY
# ==================================================

def create_testing_summary(wb):

    path = DATA_DIR / "project_pytest_results.xml"

    if not path.exists():

        raise FileNotFoundError(
            "Project Pytest XML report is missing."
        )

    root = ET.parse(path).getroot()

    if any(
        "hostname" in element.attrib
        for element in root.iter()
    ):

        raise ValueError(
            "Remove hostname from XML before export."
        )

    testcases = list(root.iter("testcase"))

    counts = Counter()

    for testcase in testcases:

        if testcase.find("failure") is not None:

            counts["Failed"] += 1

        elif testcase.find("error") is not None:

            counts["Errors"] += 1

        elif testcase.find("skipped") is not None:

            counts["Skipped"] += 1

        else:

            counts["Passed"] += 1

    if counts["Failed"] or counts["Errors"]:

        raise ValueError(
            "Excel export blocked: automated test failures."
        )

    if not testcases:

        raise ValueError(
            "No automated test cases found."
        )

    if sum(counts.values()) != len(testcases):

        raise ValueError(
            "Automated testing count mismatch."
        )

    rows = [
        ["Total Tests", len(testcases)],
        ["Passed", counts["Passed"]],
        ["Failed", counts["Failed"]],
        ["Errors", counts["Errors"]],
        ["Skipped", counts["Skipped"]],
    ]

    summary = pd.DataFrame(
        rows,
        columns=["Test Metric", "Result"],
    )

    ws = wb.create_sheet("Automated Testing")

    format_data_sheet(ws, summary)

    ws.freeze_panes = "A2"

    ws.column_dimensions["A"].width = 35

    ws.column_dimensions["B"].width = 20

    ws["B3"].fill = fill(GREEN)

    ws["B4"].fill = fill(
        GREEN if counts["Failed"] == 0 else RED
    )

    ws["B5"].fill = fill(
        GREEN if counts["Errors"] == 0 else RED
    )

    ws["B6"].fill = fill(
        GREEN if counts["Skipped"] == 0 else YELLOW
    )

    return counts, len(testcases)


# ==================================================
# 8. VALIDATE GENERATED WORKBOOK
# ==================================================

def validate_workbook(path, reports):

    wb = load_workbook(path)

    try:

        expected_sheets = len(REPORTS) + 3

        if len(wb.sheetnames) != expected_sheets:

            raise ValueError(
                "Workbook sheet count mismatch."
            )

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

            actual_headers = [
                cell.value
                for cell in ws[1]
            ]

            if actual_headers != list(data.columns):

                raise ValueError(
                    f"Header mismatch: {sheet_name}"
                )

            if not ws.auto_filter.ref:

                raise ValueError(
                    f"Missing filter: {sheet_name}"
                )

        chart_count = sum(
            len(ws._charts)
            for ws in wb.worksheets
        )

        if chart_count != 4:

            raise ValueError(
                "Expected four executive dashboard charts."
            )

        if wb.active.title != "Executive Dashboard":

            raise ValueError(
                "Incorrect active worksheet."
            )

        heatmap = wb["Scenario Heatmaps"]

        if heatmap.freeze_panes != "B1":

            raise ValueError(
                "Incorrect heatmap freeze panes."
            )

        if len(heatmap.conditional_formatting) != 4:

            raise ValueError(
                "Expected four scenario heatmaps."
            )

        for chart in wb["Executive Dashboard"]._charts:

            if chart.y_axis.title is not None:

                raise ValueError(
                    "Unexpected vertical chart axis title."
                )

        # Verify integer priority formatting.
        priority_sheet = wb["Recommendation Rules"]

        headers = [
            cell.value
            for cell in priority_sheet[1]
        ]

        priority_column = (
            headers.index("priority_score") + 1
        )

        for row in range(
            2,
            priority_sheet.max_row + 1,
        ):

            cell = priority_sheet.cell(
                row,
                priority_column,
            )

            if cell.number_format != INTEGER_FORMAT:

                raise ValueError(
                    "Incorrect priority score formatting."
                )

        sheet_count = len(wb.sheetnames)

        return sheet_count, chart_count

    finally:

        wb.close()


# ==================================================
# 9. EXPORT EXCEL WORKBOOK
# ==================================================

def export_workbook():

    print("=" * 75)

    print(
        "PROFESSIONAL FINANCIAL STRESS TESTING "
        "EXCEL REPORT"
    )

    print("=" * 75)

    reports = load_reports()

    EXCEL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    wb = Workbook()

    temporary_file = (
        EXCEL_DIR / "financial_stress_testing_temp.xlsx"
    )

    try:

        create_executive_dashboard(
            wb,
            reports,
        )

        create_heatmaps(
            wb,
            reports,
        )

        for sheet_name, data in reports.items():

            ws = wb.create_sheet(sheet_name)

            format_data_sheet(ws, data)

        counts, total_tests = (
            create_testing_summary(wb)
        )

        wb.active = 0

        wb.save(temporary_file)

        wb.close()

        sheet_count, chart_count = validate_workbook(
            temporary_file,
            reports,
        )

        temporary_file.replace(OUTPUT_FILE)

    except PermissionError as exc:

        raise PermissionError(
            "Close the Excel workbook completely "
            "and run the export again."
        ) from exc

    finally:

        wb.close()

        if temporary_file.exists():

            temporary_file.unlink()

    print("\nGENERATED WORKSHEETS")

    print("-" * 75)

    print("Executive Dashboard")

    print("Scenario Heatmaps")

    for sheet_name, data in reports.items():

        print(
            f"{sheet_name:<40}"
            f"{len(data):>8,} records"
        )

    print("Automated Testing")

    print("\nWORKBOOK SUMMARY")

    print("-" * 75)

    print(f"Total worksheets: {sheet_count}")

    print(f"Total charts: {chart_count}")

    print("Scenario heatmaps: 4")

    print(f"Source CSV reports: {len(reports)}")

    print(f"Automated tests: {total_tests}")

    print(f"Passed tests: {counts['Passed']}")

    print(f"Failed tests: {counts['Failed']}")

    print(f"Test errors: {counts['Errors']}")

    print(f"Skipped tests: {counts['Skipped']}")

    print(
        f"Workbook size: "
        f"{OUTPUT_FILE.stat().st_size / 1024:,.2f} KB"
    )

    print(
        "Output file: "
        f"{OUTPUT_FILE.relative_to(BASE_DIR).as_posix()}"
    )

    print("\nFORMATTING VALIDATION")

    print("-" * 75)

    print("Priority integer formatting: PASSED")

    print("Heatmap freeze panes: PASSED")

    print("Heatmap conditional formatting count: PASSED")

    print("Chart axis title removal: PASSED")

    print("Worksheet headers and filters: PASSED")

    print("\nWorkbook structural validation: PASSED")

    print("Financial stress Excel export: SUCCESSFUL")

    print(
        "Note: Existing source data warnings "
        "remain unresolved."
    )

    print(
        "Stress scenarios are illustrative, "
        "not predictive forecasts."
    )

    print("=" * 75)


# ==================================================
# 10. MAIN EXECUTION
# ==================================================

if __name__ == "__main__":

    export_workbook()
