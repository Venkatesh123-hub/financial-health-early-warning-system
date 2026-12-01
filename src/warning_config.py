
"""
Financial Early Warning System
Centralized financial risk configuration.

Thresholds are illustrative analytical assumptions,
not validated bankruptcy or credit risk standards.
"""

from collections import Counter
import math

from kpi_config import (
    COMPANIES,
    START_YEAR,
    END_YEAR,
    KPI_DEFINITIONS,
    DEBT_SENSITIVE_KPIS,
)


# ==================================================
# 1. MODEL CONFIGURATION
# ==================================================

MODEL_NAME = "Financial Early Warning System"
MODEL_VERSION = "1.0.0"

EXPECTED_RULE_COUNT = 17

RISK_CATEGORIES = (
    "Growth",
    "Profitability",
    "Liquidity",
    "Solvency",
    "Efficiency",
    "Cash Flow",
    "Financial Health",
)

SEVERITY_LEVELS = {
    "Normal": 0,
    "Low": 1,
    "Medium": 2,
    "High": 3,
    "Critical": 4,
}

NOT_EVALUATED = "Not Evaluated"

PERSISTENCE_MINIMUM_YEARS = 2

DISPLAY_DECIMALS = 2

VALID_OPERATORS = ("lt", "le", "gt", "ge")

VALID_COMPARISONS = (
    "current",
    "absolute_change",
    "relative_change_pct",
)

ADDITIONAL_METRICS = {
    "financial_health_score",
}


# ==================================================
# 2. RULE DEFINITION FUNCTION
# ==================================================

def define_rule(
    name,
    category,
    metric,
    comparison,
    operator,
    threshold,
    severity,
    unit,
    description,
    recommendation,
):
    return {
        "name": name,
        "category": category,
        "metric": metric,
        "comparison": comparison,
        "operator": operator,
        "threshold": threshold,
        "severity": severity,
        "unit": unit,
        "description": description,
        "recommendation": recommendation,
        "requires_previous_year": comparison != "current",
    }


# ==================================================
# 3. FINANCIAL RISK RULES
# ==================================================

WARNING_RULES = {

    # ---------------- GROWTH ----------------

    "EW001": define_rule(
        "Revenue Contraction",
        "Growth",
        "revenue_growth_yoy",
        "current",
        "lt",
        0.0,
        "High",
        "Percentage",
        "Annual revenue has declined.",
        "Review customer demand, pricing, sales performance "
        "and revenue concentration.",
    ),

    "EW002": define_rule(
        "Revenue Growth Slowdown",
        "Growth",
        "revenue_growth_yoy",
        "absolute_change",
        "le",
        -5.0,
        "Medium",
        "Percentage Points",
        "Revenue growth has slowed significantly.",
        "Investigate growth drivers and revise revenue forecasts.",
    ),

    "EW003": define_rule(
        "Operating Income Contraction",
        "Growth",
        "operating_income_growth_yoy",
        "current",
        "lt",
        0.0,
        "High",
        "Percentage",
        "Annual operating income has declined.",
        "Review operating costs, revenue performance "
        "and business segment profitability.",
    ),

    # ------------- PROFITABILITY -------------

    "EW004": define_rule(
        "Operating Margin Deterioration",
        "Profitability",
        "operating_profit_margin",
        "absolute_change",
        "le",
        -3.0,
        "High",
        "Percentage Points",
        "Operating profitability has deteriorated.",
        "Investigate cost increases, pricing pressure "
        "and operating efficiency.",
    ),

    "EW005": define_rule(
        "Low Net Profit Margin",
        "Profitability",
        "net_profit_margin",
        "current",
        "lt",
        10.0,
        "Medium",
        "Percentage",
        "Net profit margin is below the model threshold.",
        "Review expense structure, financing costs "
        "and non-operating expenses.",
    ),

    # ---------------- LIQUIDITY --------------

    "EW006": define_rule(
        "Liquidity Pressure",
        "Liquidity",
        "current_ratio",
        "current",
        "lt",
        1.0,
        "High",
        "Ratio",
        "Current liabilities exceed current assets.",
        "Review short-term obligations, cash generation "
        "and available credit facilities.",
    ),

    "EW007": define_rule(
        "Low Cash Ratio",
        "Liquidity",
        "cash_ratio",
        "current",
        "lt",
        0.20,
        "Medium",
        "Ratio",
        "Cash coverage of current liabilities is low.",
        "Review cash reserves, payment schedules "
        "and short-term funding options.",
    ),

    "EW008": define_rule(
        "Working Capital Deficit",
        "Liquidity",
        "working_capital",
        "current",
        "lt",
        0.0,
        "High",
        "USD",
        "Working capital is negative.",
        "Review receivables, inventory, payables "
        "and working capital requirements.",
    ),

    # ---------------- SOLVENCY ---------------

    "EW009": define_rule(
        "High Liabilities to Assets",
        "Solvency",
        "liabilities_to_assets_ratio",
        "current",
        "gt",
        75.0,
        "High",
        "Percentage",
        "Liabilities represent more than 75% of assets.",
        "Review capital structure, financial obligations "
        "and long-term funding capacity.",
    ),

    "EW010": define_rule(
        "Increasing Liabilities Ratio",
        "Solvency",
        "liabilities_to_assets_ratio",
        "absolute_change",
        "ge",
        5.0,
        "Medium",
        "Percentage Points",
        "Liabilities relative to assets have increased.",
        "Investigate liability growth and changes "
        "in the company's asset base.",
    ),

    # ---------------- EFFICIENCY -------------

    "EW011": define_rule(
        "Asset Turnover Deterioration",
        "Efficiency",
        "asset_turnover_ratio",
        "relative_change_pct",
        "le",
        -10.0,
        "Medium",
        "Percentage",
        "Revenue generation relative to assets has declined.",
        "Review asset utilization, capital investments "
        "and operational productivity.",
    ),

    "EW012": define_rule(
        "Rising Operating Expense Ratio",
        "Efficiency",
        "operating_expense_ratio",
        "absolute_change",
        "ge",
        3.0,
        "Medium",
        "Percentage Points",
        "Operating expenses consume a larger share of revenue.",
        "Investigate expense drivers and identify "
        "cost optimization opportunities.",
    ),

    # ---------------- CASH FLOW --------------

    "EW013": define_rule(
        "Negative Free Cash Flow",
        "Cash Flow",
        "free_cash_flow",
        "current",
        "lt",
        0.0,
        "Critical",
        "USD",
        "Capital expenditure exceeds operating cash flow.",
        "Review cash generation, capital expenditure "
        "commitments and financing requirements.",
    ),

    "EW014": define_rule(
        "Free Cash Flow Deterioration",
        "Cash Flow",
        "free_cash_flow_growth",
        "current",
        "le",
        -15.0,
        "High",
        "Percentage",
        "Annual free cash flow has declined significantly.",
        "Investigate operating cash flow changes "
        "and capital expenditure growth.",
    ),

    "EW015": define_rule(
        "Low Cash Conversion",
        "Cash Flow",
        "cash_conversion_ratio",
        "current",
        "lt",
        0.80,
        "Medium",
        "Ratio",
        "Operating cash flow is low relative to net income.",
        "Review earnings quality, non-cash adjustments "
        "and working capital movements.",
    ),

    # ------------- FINANCIAL HEALTH ----------

    "EW016": define_rule(
        "Low Financial Health Score",
        "Financial Health",
        "financial_health_score",
        "current",
        "lt",
        60.0,
        "High",
        "Score Points",
        "Overall financial health is below the model threshold.",
        "Review category-level scores and prioritize "
        "the weakest financial areas.",
    ),

    "EW017": define_rule(
        "Financial Health Deterioration",
        "Financial Health",
        "financial_health_score",
        "absolute_change",
        "le",
        -5.0,
        "High",
        "Score Points",
        "Overall financial health has deteriorated.",
        "Investigate declining category scores "
        "and develop corrective action plans.",
    ),
}


# ==================================================
# 4. DATA QUALITY AND EVALUATION POLICIES
# ==================================================

DATA_QUALITY_RULES = {
    "missing_value": (
        "Missing or unavailable values must not be "
        "treated as zero or normal risk."
    ),
    "previous_year": (
        "Historical comparisons require the immediately "
        "preceding fiscal year."
    ),
    "relative_change": (
        "Relative percentage changes require a positive "
        "previous-period value."
    ),
    "health_score": (
        "Financial health rules require complete "
        "and available health scores."
    ),
    "health_score_comparison": (
        "Historical score comparisons require matching "
        "scoring model versions."
    ),
    "debt_quality": (
        "Unverified debt-sensitive KPIs are excluded "
        "from warning rules."
    ),
    "source_warnings": (
        "Existing financial source warnings must remain visible."
    ),
    "validation_failure": (
        "Failed upstream validation checks must block "
        "warning generation."
    ),
    "precision": (
        "Evaluate thresholds using full-precision values."
    ),
    "persistence": (
        "Persistent risks require the same warning "
        "in consecutive fiscal years."
    ),
    "overlapping_rules": (
        "Related warnings must not be interpreted "
        "as independent evidence of financial distress."
    ),
    "interpretation": (
        "Warnings are analytical screening signals, "
        "not predictions of bankruptcy."
    ),
}


# ==================================================
# 5. CONFIGURATION VALIDATION
# ==================================================

def validate_warning_configuration():

    if len(WARNING_RULES) != EXPECTED_RULE_COUNT:
        raise ValueError("Unexpected warning rule count.")

    valid_metrics = (
        set(KPI_DEFINITIONS) | ADDITIONAL_METRICS
    )

    category_counts = Counter()
    severity_counts = Counter()
    rule_names = set()

    for rule_id, rule in WARNING_RULES.items():

        if rule["name"] in rule_names:
            raise ValueError(
                f"{rule_id}: Duplicate rule name."
            )

        rule_names.add(rule["name"])

        if rule["category"] not in RISK_CATEGORIES:
            raise ValueError(
                f"{rule_id}: Invalid risk category."
            )

        if rule["metric"] not in valid_metrics:
            raise ValueError(
                f"{rule_id}: Unknown financial metric."
            )

        if rule["metric"] in DEBT_SENSITIVE_KPIS:
            raise ValueError(
                f"{rule_id}: Unverified debt metric."
            )

        if rule["operator"] not in VALID_OPERATORS:
            raise ValueError(
                f"{rule_id}: Invalid comparison operator."
            )

        if rule["comparison"] not in VALID_COMPARISONS:
            raise ValueError(
                f"{rule_id}: Invalid comparison type."
            )

        if rule["severity"] not in SEVERITY_LEVELS:
            raise ValueError(
                f"{rule_id}: Invalid severity level."
            )

        if rule["severity"] == "Normal":
            raise ValueError(
                f"{rule_id}: Warning severity cannot be Normal."
            )

        if not math.isfinite(rule["threshold"]):
            raise ValueError(
                f"{rule_id}: Invalid threshold."
            )

        expected_history = (
            rule["comparison"] != "current"
        )

        if rule["requires_previous_year"] != expected_history:
            raise ValueError(
                f"{rule_id}: Invalid historical dependency."
            )

        if not rule["description"].strip():
            raise ValueError(
                f"{rule_id}: Missing description."
            )

        if not rule["recommendation"].strip():
            raise ValueError(
                f"{rule_id}: Missing recommendation."
            )

        category_counts[rule["category"]] += 1
        severity_counts[rule["severity"]] += 1

    if set(category_counts) != set(RISK_CATEGORIES):
        raise ValueError("Missing financial risk category.")

    return category_counts, severity_counts


# ==================================================
# 6. CONFIGURATION SUMMARY
# ==================================================

def main():

    category_counts, severity_counts = (
        validate_warning_configuration()
    )

    total_company_years = (
        len(COMPANIES) * (END_YEAR - START_YEAR + 1)
    )

    historical_rules = sum(
        rule["requires_previous_year"]
        for rule in WARNING_RULES.values()
    )

    print("=" * 65)
    print("FINANCIAL EARLY WARNING SYSTEM CONFIGURATION")
    print("=" * 65)

    print(f"Model version: {MODEL_VERSION}")
    print(f"Companies: {len(COMPANIES)}")
    print(f"Fiscal years: {START_YEAR}-{END_YEAR}")
    print(f"Company-year records: {total_company_years}")
    print(f"Risk categories: {len(RISK_CATEGORIES)}")
    print(f"Warning rules: {len(WARNING_RULES)}")
    print(f"Historical comparison rules: {historical_rules}")

    print(
        f"Total rule evaluation positions: "
        f"{total_company_years * len(WARNING_RULES)}"
    )

    print("\nRISK CATEGORY DISTRIBUTION")
    print("-" * 65)

    for category in RISK_CATEGORIES:
        print(f"{category:<25} {category_counts[category]}")

    print("\nWARNING SEVERITY DISTRIBUTION")
    print("-" * 65)

    for severity in ("Critical", "High", "Medium", "Low"):
        print(f"{severity:<25} {severity_counts[severity]}")

    print("\nDATA QUALITY POLICIES")
    print("-" * 65)

    print(f"Configured policies: {len(DATA_QUALITY_RULES)}")
    print(
        f"Minimum persistence period: "
        f"{PERSISTENCE_MINIMUM_YEARS} consecutive years"
    )

    print(
        f"Excluded debt-sensitive KPIs: "
        f"{len(DEBT_SENSITIVE_KPIS)}"
    )

    print("\nConfiguration validation: PASSED")

    print("=" * 65)


if __name__ == "__main__":
    main()
