
"""
Project: Financial Health & Early Warning System
File: kpi_config.py

Purpose:
    Centralized configuration for financial KPI definitions,
    formulas, dependencies, units and interpretation rules.
"""

from collections import Counter


# ============================================================
# 1. GENERAL CONFIGURATION
# ============================================================

START_YEAR = 2021
END_YEAR = 2025

CURRENCY = "USD"

COMPANIES = {
    "MSFT": "Microsoft",
    "AAPL": "Apple",
    "GOOGL": "Alphabet",
}

KPI_CATEGORIES = (
    "Growth",
    "Profitability",
    "Liquidity",
    "Solvency",
    "Efficiency",
    "Cash Flow",
)

EXPECTED_CATEGORY_COUNTS = {
    "Growth": 5,
    "Profitability": 5,
    "Liquidity": 5,
    "Solvency": 5,
    "Efficiency": 4,
    "Cash Flow": 6,
}

EXPECTED_KPI_COUNT = 30

DISPLAY_DECIMALS = 2

ROUNDING_TOLERANCE = 0.0050001

MISSING_VALUE = None


# ============================================================
# 2. FINANCIAL SOURCE METRICS
# ============================================================

SOURCE_METRICS = (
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
)


# ============================================================
# 3. KPI DEFINITION HELPER
# ============================================================

def define_kpi(
    name,
    category,
    formula,
    unit,
    dependencies,
    interpretation,
    direction="context_dependent",
    requires_previous_year=False,
    debt_sensitive=False,
    calculation_rule="Use available source values.",
    frequency="annual",
):

    return {
        "name": name,
        "category": category,
        "formula": formula,
        "unit": unit,
        "dependencies": tuple(dependencies),
        "interpretation": interpretation,
        "direction": direction,
        "requires_previous_year": requires_previous_year,
        "debt_sensitive": debt_sensitive,
        "calculation_rule": calculation_rule,
        "frequency": frequency,
    }


# ============================================================
# 4. GROWTH KPIs
# ============================================================

GROWTH_KPIS = {

    "revenue_growth_yoy": define_kpi(
        name="Revenue Growth YoY",
        category="Growth",
        formula=(
            "(Current Revenue - Previous Revenue) "
            "/ Previous Revenue * 100"
        ),
        unit="Percentage",
        dependencies=["revenue"],
        interpretation=(
            "Measures annual growth in company revenue."
        ),
        direction="higher_preferred",
        requires_previous_year=True,
        calculation_rule=(
            "Previous-year revenue must be positive."
        ),
    ),

    "net_income_growth_yoy": define_kpi(
        name="Net Income Growth YoY",
        category="Growth",
        formula=(
            "(Current Net Income - Previous Net Income) "
            "/ Previous Net Income * 100"
        ),
        unit="Percentage",
        dependencies=["net_income"],
        interpretation=(
            "Measures annual growth in net profitability."
        ),
        direction="higher_preferred",
        requires_previous_year=True,
        calculation_rule=(
            "Previous-year net income must be positive."
        ),
    ),

    "operating_income_growth_yoy": define_kpi(
        name="Operating Income Growth YoY",
        category="Growth",
        formula=(
            "(Current Operating Income - Previous Operating Income) "
            "/ Previous Operating Income * 100"
        ),
        unit="Percentage",
        dependencies=["operating_income"],
        interpretation=(
            "Measures growth in operating profitability."
        ),
        direction="higher_preferred",
        requires_previous_year=True,
        calculation_rule=(
            "Previous-year operating income must be positive."
        ),
    ),

    "revenue_cagr": define_kpi(
        name="Revenue CAGR",
        category="Growth",
        formula=(
            "((Ending Revenue / Beginning Revenue) "
            "** (1 / Number of Years) - 1) * 100"
        ),
        unit="Percentage",
        dependencies=["revenue"],
        interpretation=(
            "Measures annualized revenue growth "
            "over the 2021-2025 analysis period."
        ),
        direction="higher_preferred",
        calculation_rule=(
            "Use positive beginning and ending revenue. "
            "The 2021-2025 period contains four annual intervals. "
            "Store the full-period result only for fiscal year 2025."
        ),
        frequency="period_end",
    ),

    "total_assets_growth_yoy": define_kpi(
        name="Total Assets Growth YoY",
        category="Growth",
        formula=(
            "(Current Total Assets - Previous Total Assets) "
            "/ Previous Total Assets * 100"
        ),
        unit="Percentage",
        dependencies=["total_assets"],
        interpretation=(
            "Measures expansion or contraction "
            "of the company asset base."
        ),
        requires_previous_year=True,
        calculation_rule=(
            "Previous-year total assets must be positive."
        ),
    ),
}


# ============================================================
# 5. PROFITABILITY KPIs
# ============================================================

PROFITABILITY_KPIS = {

    "gross_profit_margin": define_kpi(
        name="Gross Profit Margin",
        category="Profitability",
        formula="Gross Profit / Revenue * 100",
        unit="Percentage",
        dependencies=["gross_profit", "revenue"],
        interpretation=(
            "Measures profitability after direct revenue costs."
        ),
        direction="higher_preferred",
        calculation_rule="Revenue must be positive.",
    ),

    "operating_profit_margin": define_kpi(
        name="Operating Profit Margin",
        category="Profitability",
        formula="Operating Income / Revenue * 100",
        unit="Percentage",
        dependencies=["operating_income", "revenue"],
        interpretation=(
            "Measures profitability from business operations."
        ),
        direction="higher_preferred",
        calculation_rule="Revenue must be positive.",
    ),

    "net_profit_margin": define_kpi(
        name="Net Profit Margin",
        category="Profitability",
        formula="Net Income / Revenue * 100",
        unit="Percentage",
        dependencies=["net_income", "revenue"],
        interpretation=(
            "Measures net profit generated per dollar of revenue."
        ),
        direction="higher_preferred",
        calculation_rule="Revenue must be positive.",
    ),

    "return_on_assets": define_kpi(
        name="Return on Assets",
        category="Profitability",
        formula="Net Income / Average Total Assets * 100",
        unit="Percentage",
        dependencies=["net_income", "total_assets"],
        interpretation=(
            "Measures profitability relative to the average asset base."
        ),
        direction="higher_preferred",
        requires_previous_year=True,
        calculation_rule=(
            "Average assets equal current plus previous "
            "year-end assets divided by two. "
            "Average assets must be positive."
        ),
    ),

    "return_on_equity": define_kpi(
        name="Return on Equity",
        category="Profitability",
        formula="Net Income / Average Shareholders Equity * 100",
        unit="Percentage",
        dependencies=["net_income", "shareholders_equity"],
        interpretation=(
            "Measures profitability relative to average book equity. "
            "Interpret alongside financial leverage."
        ),
        requires_previous_year=True,
        calculation_rule=(
            "Average equity equals current plus previous "
            "year-end equity divided by two. "
            "Average equity must be positive."
        ),
    ),
}


# ============================================================
# 6. LIQUIDITY KPIs
# ============================================================

LIQUIDITY_KPIS = {

    "current_ratio": define_kpi(
        name="Current Ratio",
        category="Liquidity",
        formula="Current Assets / Current Liabilities",
        unit="Ratio",
        dependencies=["current_assets", "current_liabilities"],
        interpretation=(
            "Measures short-term asset coverage "
            "of current liabilities."
        ),
        calculation_rule="Current liabilities must be positive.",
    ),

    "cash_ratio": define_kpi(
        name="Cash Ratio",
        category="Liquidity",
        formula="Cash and Cash Equivalents / Current Liabilities",
        unit="Ratio",
        dependencies=[
            "cash_and_equivalents",
            "current_liabilities",
        ],
        interpretation=(
            "Measures immediate cash coverage of current liabilities."
        ),
        calculation_rule=(
            "Current liabilities must be positive. "
            "This conservative definition excludes "
            "short-term marketable securities."
        ),
    ),

    "working_capital": define_kpi(
        name="Working Capital",
        category="Liquidity",
        formula="Current Assets - Current Liabilities",
        unit="USD",
        dependencies=["current_assets", "current_liabilities"],
        interpretation=(
            "Measures the difference between short-term "
            "assets and liabilities."
        ),
    ),

    "working_capital_to_revenue": define_kpi(
        name="Working Capital to Revenue",
        category="Liquidity",
        formula="Working Capital / Revenue * 100",
        unit="Percentage",
        dependencies=[
            "current_assets",
            "current_liabilities",
            "revenue",
        ],
        interpretation=(
            "Measures working capital relative to annual revenue."
        ),
        calculation_rule="Revenue must be positive.",
    ),

    "operating_cash_flow_ratio": define_kpi(
        name="Operating Cash Flow Ratio",
        category="Liquidity",
        formula="Operating Cash Flow / Current Liabilities",
        unit="Ratio",
        dependencies=[
            "operating_cash_flow",
            "current_liabilities",
        ],
        interpretation=(
            "Measures annual operating cash generation "
            "relative to year-end current liabilities."
        ),
        direction="higher_preferred",
        calculation_rule="Current liabilities must be positive.",
    ),
}


# ============================================================
# 7. SOLVENCY KPIs
# ============================================================

SOLVENCY_KPIS = {

    "total_debt": define_kpi(
        name="Total Debt",
        category="Solvency",
        formula="Short-Term Debt + Long-Term Debt",
        unit="USD",
        dependencies=["short_term_debt", "long_term_debt"],
        interpretation=(
            "Measures total borrowing under the project debt definition."
        ),
        debt_sensitive=True,
        calculation_rule=(
            "Exclude finance lease liabilities under the intended "
            "project definition. Preserve source verification warnings."
        ),
    ),

    "debt_to_equity_ratio": define_kpi(
        name="Debt-to-Equity Ratio",
        category="Solvency",
        formula="Total Debt / Shareholders Equity",
        unit="Ratio",
        dependencies=[
            "short_term_debt",
            "long_term_debt",
            "shareholders_equity",
        ],
        interpretation=(
            "Measures borrowing relative to book equity."
        ),
        debt_sensitive=True,
        calculation_rule="Shareholders equity must be positive.",
    ),

    "debt_to_assets_ratio": define_kpi(
        name="Debt-to-Assets Ratio",
        category="Solvency",
        formula="Total Debt / Total Assets * 100",
        unit="Percentage",
        dependencies=[
            "short_term_debt",
            "long_term_debt",
            "total_assets",
        ],
        interpretation=(
            "Measures borrowing relative to the company asset base."
        ),
        debt_sensitive=True,
        calculation_rule="Total assets must be positive.",
    ),

    "liabilities_to_assets_ratio": define_kpi(
        name="Liabilities-to-Assets Ratio",
        category="Solvency",
        formula="Total Liabilities / Total Assets * 100",
        unit="Percentage",
        dependencies=["total_liabilities", "total_assets"],
        interpretation=(
            "Measures total accounting liabilities "
            "relative to total assets."
        ),
        calculation_rule="Total assets must be positive.",
    ),

    "equity_to_assets_ratio": define_kpi(
        name="Equity-to-Assets Ratio",
        category="Solvency",
        formula="Shareholders Equity / Total Assets * 100",
        unit="Percentage",
        dependencies=["shareholders_equity", "total_assets"],
        interpretation=(
            "Measures book equity relative to total assets."
        ),
        calculation_rule="Total assets must be positive.",
    ),
}


# ============================================================
# 8. EFFICIENCY KPIs
# ============================================================

EFFICIENCY_KPIS = {

    "asset_turnover_ratio": define_kpi(
        name="Asset Turnover Ratio",
        category="Efficiency",
        formula="Revenue / Average Total Assets",
        unit="Ratio",
        dependencies=["revenue", "total_assets"],
        interpretation=(
            "Measures revenue generated per dollar of average assets."
        ),
        direction="higher_preferred",
        requires_previous_year=True,
        calculation_rule="Average total assets must be positive.",
    ),

    "equity_multiplier": define_kpi(
        name="Equity Multiplier",
        category="Efficiency",
        formula="Average Total Assets / Average Shareholders Equity",
        unit="Ratio",
        dependencies=["total_assets", "shareholders_equity"],
        interpretation=(
            "Measures financial leverage using average "
            "assets and average equity."
        ),
        requires_previous_year=True,
        calculation_rule=(
            "Average total assets and average equity must be positive."
        ),
    ),

    "operating_expense_ratio": define_kpi(
        name="Operating Expense Ratio",
        category="Efficiency",
        formula="Operating Expenses / Revenue * 100",
        unit="Percentage",
        dependencies=["operating_expenses", "revenue"],
        interpretation=(
            "Measures operating expenses relative to revenue."
        ),
        direction="lower_preferred",
        calculation_rule="Revenue must be positive.",
    ),

    "cost_of_revenue_ratio": define_kpi(
        name="Cost of Revenue Ratio",
        category="Efficiency",
        formula="Cost of Revenue / Revenue * 100",
        unit="Percentage",
        dependencies=["cost_of_revenue", "revenue"],
        interpretation=(
            "Measures direct revenue costs as a percentage of revenue."
        ),
        direction="lower_preferred",
        calculation_rule="Revenue must be positive.",
    ),
}


# ============================================================
# 9. CASH FLOW KPIs
# ============================================================

CASH_FLOW_KPIS = {

    "free_cash_flow": define_kpi(
        name="Free Cash Flow",
        category="Cash Flow",
        formula="Operating Cash Flow - Capital Expenditure",
        unit="USD",
        dependencies=[
            "operating_cash_flow",
            "capital_expenditure",
        ],
        interpretation=(
            "Measures cash remaining after capital expenditure."
        ),
        direction="higher_preferred",
        calculation_rule=(
            "Capital expenditure is represented as a positive outflow."
        ),
    ),

    "free_cash_flow_margin": define_kpi(
        name="Free Cash Flow Margin",
        category="Cash Flow",
        formula="Free Cash Flow / Revenue * 100",
        unit="Percentage",
        dependencies=[
            "operating_cash_flow",
            "capital_expenditure",
            "revenue",
        ],
        interpretation=(
            "Measures free cash flow generated per dollar of revenue."
        ),
        direction="higher_preferred",
        calculation_rule="Revenue must be positive.",
    ),

    "operating_cash_flow_margin": define_kpi(
        name="Operating Cash Flow Margin",
        category="Cash Flow",
        formula="Operating Cash Flow / Revenue * 100",
        unit="Percentage",
        dependencies=["operating_cash_flow", "revenue"],
        interpretation=(
            "Measures operating cash generation relative to revenue."
        ),
        direction="higher_preferred",
        calculation_rule="Revenue must be positive.",
    ),

    "free_cash_flow_growth": define_kpi(
        name="Free Cash Flow Growth",
        category="Cash Flow",
        formula=(
            "(Current Free Cash Flow - Previous Free Cash Flow) "
            "/ Previous Free Cash Flow * 100"
        ),
        unit="Percentage",
        dependencies=[
            "operating_cash_flow",
            "capital_expenditure",
        ],
        interpretation=(
            "Measures annual growth in free cash flow."
        ),
        direction="higher_preferred",
        requires_previous_year=True,
        calculation_rule="Previous-year free cash flow must be positive.",
    ),

    "capital_expenditure_to_revenue": define_kpi(
        name="Capital Expenditure to Revenue",
        category="Cash Flow",
        formula="Capital Expenditure / Revenue * 100",
        unit="Percentage",
        dependencies=["capital_expenditure", "revenue"],
        interpretation=(
            "Measures capital investment intensity relative to revenue."
        ),
        calculation_rule="Revenue must be positive.",
    ),

    "cash_conversion_ratio": define_kpi(
        name="Cash Conversion Ratio",
        category="Cash Flow",
        formula="Operating Cash Flow / Net Income",
        unit="Ratio",
        dependencies=["operating_cash_flow", "net_income"],
        interpretation=(
            "Measures operating cash generation relative "
            "to reported net income."
        ),
        calculation_rule="Net income must be positive.",
    ),
}


# ============================================================
# 10. COMBINED KPI CONFIGURATION
# ============================================================

KPI_GROUPS = (
    GROWTH_KPIS,
    PROFITABILITY_KPIS,
    LIQUIDITY_KPIS,
    SOLVENCY_KPIS,
    EFFICIENCY_KPIS,
    CASH_FLOW_KPIS,
)

KPI_DEFINITIONS = {
    key: definition
    for group in KPI_GROUPS
    for key, definition in group.items()
}

KPI_COLUMNS = tuple(KPI_DEFINITIONS.keys())

HISTORICAL_KPIS = tuple(
    key
    for key, definition in KPI_DEFINITIONS.items()
    if definition["requires_previous_year"]
)

DEBT_SENSITIVE_KPIS = tuple(
    key
    for key, definition in KPI_DEFINITIONS.items()
    if definition["debt_sensitive"]
)

PERIOD_END_KPIS = tuple(
    key
    for key, definition in KPI_DEFINITIONS.items()
    if definition["frequency"] == "period_end"
)


# ============================================================
# 11. DATA QUALITY RULES
# ============================================================

DATA_QUALITY_RULES = {

    "missing_source_value": (
        "Return NULL when a required financial value is unavailable."
    ),

    "zero_denominator": (
        "Return NULL when a denominator is zero."
    ),

    "invalid_denominator": (
        "Return NULL when a positive denominator is required "
        "but the denominator is negative or zero."
    ),

    "missing_previous_year": (
        "Return NULL when the immediately preceding "
        "fiscal year is unavailable."
    ),

    "first_year_calculation": (
        "Historical KPIs for 2021 remain NULL "
        "because 2020 data is outside the project scope."
    ),

    "debt_source_warning": (
        "Propagate company-specific and global debt warnings "
        "from the database validation results."
    ),

    "cross_company_comparison": (
        "Preserve actual fiscal year-end dates. "
        "Fiscal years across companies do not necessarily "
        "cover identical calendar periods."
    ),

    "rounding": (
        "Calculate using full available precision. "
        "Round only for display or reporting."
    ),

    "scoring_direction": (
        "Direction labels are descriptive preferences, "
        "not automatic financial risk thresholds."
    ),

    "financial_disclaimer": (
        "This is an independent educational analytics project. "
        "It is not an audited financial assessment, "
        "credit rating or investment recommendation."
    ),
}


# ============================================================
# 12. SQL CROSS-VALIDATION MAPPING
# ============================================================

SQL_VALIDATION_MAP = {

    "revenue_growth_yoy": (
        "03_revenue_growth_yoy.csv",
        "revenue_growth_pct",
    ),

    "revenue_cagr": (
        "04_revenue_cagr.csv",
        "revenue_cagr_pct",
    ),

    "gross_profit_margin": (
        "05_gross_profit_margin.csv",
        "gross_profit_margin_pct",
    ),

    "operating_profit_margin": (
        "06_operating_profit_margin.csv",
        "operating_margin_pct",
    ),

    "net_profit_margin": (
        "07_net_profit_margin.csv",
        "net_profit_margin_pct",
    ),

    "current_ratio": (
        "08_current_ratio.csv",
        "current_ratio",
    ),

    "working_capital": (
        "09_working_capital.csv",
        "working_capital_billions",
    ),

    "total_debt": (
        "10_debt_to_equity_ratio.csv",
        "total_debt_billions",
    ),

    "debt_to_equity_ratio": (
        "10_debt_to_equity_ratio.csv",
        "debt_to_equity_ratio",
    ),

    "debt_to_assets_ratio": (
        "11_debt_to_assets_ratio.csv",
        "debt_to_assets_pct",
    ),

    "return_on_assets": (
        "12_return_on_assets.csv",
        "return_on_assets_pct",
    ),

    "return_on_equity": (
        "13_return_on_equity.csv",
        "return_on_equity_pct",
    ),

    "free_cash_flow": (
        "14_free_cash_flow.csv",
        "free_cash_flow_billions",
    ),

    "free_cash_flow_growth": (
        "15_free_cash_flow_growth.csv",
        "fcf_growth_pct",
    ),
}

SQL_BILLION_SCALE_KPIS = (
    "working_capital",
    "total_debt",
    "free_cash_flow",
)


# ============================================================
# 13. CONFIGURATION VALIDATION
# ============================================================

def validate_configuration():

    errors = []

    all_keys = [
        key
        for group in KPI_GROUPS
        for key in group
    ]

    if len(all_keys) != len(set(all_keys)):
        errors.append("Duplicate KPI definitions detected.")

    if len(KPI_DEFINITIONS) != EXPECTED_KPI_COUNT:
        errors.append("Unexpected total KPI count.")

    category_counts = Counter(
        definition["category"]
        for definition in KPI_DEFINITIONS.values()
    )

    if dict(category_counts) != EXPECTED_CATEGORY_COUNTS:
        errors.append("Incorrect KPI category distribution.")

    valid_units = {
        "USD",
        "Percentage",
        "Ratio",
    }

    valid_directions = {
        "higher_preferred",
        "lower_preferred",
        "context_dependent",
    }

    valid_frequencies = {
        "annual",
        "period_end",
    }

    for key, definition in KPI_DEFINITIONS.items():

        if definition["unit"] not in valid_units:
            errors.append(f"Invalid unit: {key}")

        if definition["direction"] not in valid_directions:
            errors.append(f"Invalid direction: {key}")

        if definition["frequency"] not in valid_frequencies:
            errors.append(f"Invalid frequency: {key}")

        if not definition["formula"]:
            errors.append(f"Missing formula: {key}")

        if not definition["dependencies"]:
            errors.append(f"Missing dependencies: {key}")

        unknown_dependencies = (
            set(definition["dependencies"])
            - set(SOURCE_METRICS)
        )

        if unknown_dependencies:
            errors.append(
                f"Unknown dependencies for {key}: "
                f"{unknown_dependencies}"
            )

    if not set(SQL_VALIDATION_MAP).issubset(KPI_DEFINITIONS):
        errors.append("Unknown KPI in SQL validation mapping.")

    if not set(SQL_BILLION_SCALE_KPIS).issubset(
        SQL_VALIDATION_MAP
    ):
        errors.append("Invalid SQL unit conversion mapping.")

    if errors:
        raise ValueError(
            "KPI configuration validation failed:\n"
            + "\n".join(errors)
        )

    return category_counts


# ============================================================
# 14. CONFIGURATION SUMMARY
# ============================================================

def main():

    category_counts = validate_configuration()

    print("=" * 65)
    print("FINANCIAL KPI CONFIGURATION")
    print("=" * 65)

    print(f"Companies              : {len(COMPANIES)}")
    print(f"Fiscal years           : {START_YEAR}-{END_YEAR}")
    print(f"Currency               : {CURRENCY}")
    print(f"Source metrics         : {len(SOURCE_METRICS)}")
    print(f"Financial categories   : {len(KPI_CATEGORIES)}")

    print("\nKPI CATEGORY DISTRIBUTION")
    print("-" * 65)

    for category in KPI_CATEGORIES:
        print(
            f"{category:<25}: "
            f"{category_counts[category]}"
        )

    print("-" * 65)

    print(f"Total financial KPIs   : {len(KPI_DEFINITIONS)}")
    print(f"Historical KPIs        : {len(HISTORICAL_KPIS)}")
    print(f"Debt-sensitive KPIs    : {len(DEBT_SENSITIVE_KPIS)}")
    print(f"Period-end KPIs        : {len(PERIOD_END_KPIS)}")
    print(f"SQL-mapped KPIs        : {len(SQL_VALIDATION_MAP)}")
    print(f"Data quality rules     : {len(DATA_QUALITY_RULES)}")

    print("\nFINANCIAL KPI DEFINITIONS")
    print("-" * 65)

    for number, definition in enumerate(
        KPI_DEFINITIONS.values(),
        start=1
    ):

        print(
            f"{number:02d}. "
            f"{definition['name']} "
            f"[{definition['unit']}]"
        )

    print("\nConfiguration validation: PASSED")
    print("Financial KPI configuration is ready.")
    print("=" * 65)


if __name__ == "__main__":
    main()
