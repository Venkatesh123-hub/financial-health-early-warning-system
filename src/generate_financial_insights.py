
"""
Project: Financial Health & Early Warning System
File: generate_financial_insights.py

Purpose:
    Generate automated financial insights, peer benchmarking,
    business recommendations, and management reporting.

Analysis period:
    FY2021-FY2025

Companies:
    Apple, Alphabet, Microsoft
"""

import math

from pathlib import Path

import pandas as pd

from kpi_config import (
    COMPANIES,
    START_YEAR,
    END_YEAR,
    KPI_DEFINITIONS,
    KPI_COLUMNS,
    KPI_CATEGORIES,
    DEBT_SENSITIVE_KPIS,
)


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

KPI_DIR = BASE_DIR / "data" / "kpi"

DOCS_DIR = BASE_DIR / "docs"

KPI_PATH = KPI_DIR / "financial_kpis.csv"

VALIDATION_PATH = KPI_DIR / "kpi_validation_report.csv"

QUALITY_PATH = KPI_DIR / "kpi_data_quality.csv"

INSIGHTS_PATH = KPI_DIR / "financial_insights.csv"

PEER_PATH = KPI_DIR / "peer_performance_summary.csv"

RECOMMENDATIONS_PATH = (
    KPI_DIR / "business_recommendations.csv"
)

REPORT_PATH = DOCS_DIR / "financial_insights_report.md"


# ============================================================
# 2. ANALYSIS CONFIGURATION
# ============================================================

LATEST_YEAR = END_YEAR

EXPECTED_COMPANIES = len(COMPANIES)

EXPECTED_KPIS = len(KPI_COLUMNS)

EXPECTED_RECORDS = (
    EXPECTED_COMPANIES
    * (END_YEAR - START_YEAR + 1)
)

# Illustrative screening thresholds.
# These are not universal industry standards or credit ratings.

CURRENT_RATIO_REVIEW_THRESHOLD = 1.0

NEGATIVE_GROWTH_THRESHOLD = 0.0

MINIMUM_POSITIVE_CASH_FLOW = 0.0

ROE_REVIEW_THRESHOLD = 100.0

INSIGHT_COLUMNS = [
    "insight_id",
    "ticker",
    "company_name",
    "fiscal_year",
    "category",
    "kpi_key",
    "kpi_name",
    "current_value",
    "previous_value",
    "change",
    "change_unit",
    "unit",
    "assessment",
    "insight",
    "data_quality_status",
]

PEER_COLUMNS = [
    "fiscal_year",
    "category",
    "kpi_key",
    "kpi_name",
    "unit",
    "AAPL",
    "GOOGL",
    "MSFT",
    "highest_value",
    "highest_company",
    "lowest_value",
    "lowest_company",
    "preferred_direction",
    "preferred_company",
    "comparison_status",
    "data_quality_status",
]

RECOMMENDATION_COLUMNS = [
    "recommendation_id",
    "ticker",
    "company_name",
    "fiscal_year",
    "category",
    "priority",
    "related_kpi",
    "observed_value",
    "unit",
    "business_observation",
    "recommended_action",
    "monitoring_frequency",
    "data_quality_status",
]

INSIGHTS = []

RECOMMENDATIONS = []


# ============================================================
# 3. LOAD AND VALIDATE SOURCE DATA
# ============================================================

def load_source_data():

    required_files = [
        KPI_PATH,
        VALIDATION_PATH,
        QUALITY_PATH,
    ]

    for path in required_files:

        if not path.is_file():

            raise FileNotFoundError(
                f"Required input missing: {path.name}"
            )

        print(f"Input verified: {path.name}")

    data = pd.read_csv(KPI_PATH)

    validation = pd.read_csv(VALIDATION_PATH)

    quality = pd.read_csv(QUALITY_PATH)

    required_columns = {

        "ticker",
        "company_name",
        "fiscal_year",
        "fiscal_year_end",
        "currency",
        "debt_data_quality_status",
        "source_warning_count",
        "financial_data_status",

        *KPI_COLUMNS,
    }

    missing_columns = (
        required_columns - set(data.columns)
    )

    if missing_columns:

        raise ValueError(
            f"Missing columns: {sorted(missing_columns)}"
        )

    if len(data) != EXPECTED_RECORDS:

        raise ValueError(
            f"Expected {EXPECTED_RECORDS} financial records."
        )

    if data.duplicated(
        ["ticker", "fiscal_year"]
    ).any():

        raise ValueError(
            "Duplicate company-year records detected."
        )

    expected_keys = {

        (ticker, year)

        for ticker in COMPANIES

        for year in range(
            START_YEAR,
            END_YEAR + 1
        )
    }

    actual_keys = set(

        zip(
            data["ticker"],
            data["fiscal_year"]
        )
    )

    if actual_keys != expected_keys:

        raise ValueError(
            "Unexpected company-year coverage."
        )

    if not data["currency"].eq("USD").all():

        raise ValueError(
            "Unexpected financial currency."
        )

    if validation.empty:

        raise ValueError(
            "KPI validation report is empty."
        )

    if not validation["status"].isin(
        ["PASS", "FAIL", "WARNING"]
    ).all():

        raise ValueError(
            "Unknown validation status."
        )

    if validation["status"].eq("FAIL").any():

        raise ValueError(
            "Failed KPI validation checks detected."
        )

    if quality["status"].eq("FAIL").any():

        raise ValueError(
            "Unexpected KPI quality failures detected."
        )

    for column in KPI_COLUMNS:

        data[column] = pd.to_numeric(
            data[column],
            errors="raise"
        )

        if data[column].dropna().map(
            lambda value: not math.isfinite(value)
        ).any():

            raise ValueError(
                f"Non-finite KPI values: {column}"
            )

    for ticker, company in COMPANIES.items():

        company_rows = data[
            data["ticker"] == ticker
        ]

        if not company_rows["company_name"].eq(
            company
        ).all():

            raise ValueError(
                f"Company name mismatch: {ticker}"
            )

    latest = data[
        data["fiscal_year"] == LATEST_YEAR
    ]

    if latest[list(KPI_COLUMNS)].isna().any().any():

        raise ValueError(
            "Latest fiscal year contains missing KPIs."
        )

    print("Source data validation: PASSED")

    return (

        data.sort_values(
            ["ticker", "fiscal_year"]
        ).reset_index(drop=True),

        validation,

        quality,
    )


# ============================================================
# 4. FINANCIAL FORMATTING HELPERS
# ============================================================

def format_value(value, unit):

    if pd.isna(value):

        return "Not available"

    if unit == "Percentage":

        return f"{value:,.2f}%"

    if unit == "Ratio":

        return f"{value:,.2f}x"

    if unit == "USD":

        billions = value / 1_000_000_000

        if billions < 0:

            return f"-${abs(billions):,.2f}B"

        return f"${billions:,.2f}B"

    return f"{value:,.2f}"


def get_change_unit(unit):

    if unit == "Percentage":

        return "Percentage points"

    if unit == "Ratio":

        return "Ratio points"

    return unit


def get_quality_status(row, kpi_key):

    if kpi_key in DEBT_SENSITIVE_KPIS:

        return row["debt_data_quality_status"]

    return row["financial_data_status"]


def get_company_year(data, ticker, year):

    records = data[

        (data["ticker"] == ticker)

        & (data["fiscal_year"] == year)
    ]

    if len(records) != 1:

        raise ValueError(
            f"Missing or duplicate record: {ticker} {year}"
        )

    return records.iloc[0]


# ============================================================
# 5. GENERATE INDIVIDUAL KPI INSIGHTS
# ============================================================

def generate_kpi_insight(current, previous, kpi_key):

    definition = KPI_DEFINITIONS[kpi_key]

    name = definition["name"]

    category = definition["category"]

    unit = definition["unit"]

    direction = definition["direction"]

    value = current[kpi_key]

    previous_value = previous[kpi_key]

    quality_status = get_quality_status(
        current,
        kpi_key
    )

    change = None

    assessment = "Context Required"

    company = current["company_name"]

    current_text = format_value(value, unit)

    insight = (

        f"{company} reported {name} of "

        f"{current_text} in FY{LATEST_YEAR}."
    )

    if pd.notna(previous_value):

        change = value - previous_value

        previous_text = format_value(
            previous_value,
            unit
        )

        if abs(change) < 1e-10:

            assessment = "Stable"

            insight += (
                " The metric remained unchanged "
                "from the previous fiscal year."
            )

        else:

            movement = (
                "increased"
                if change > 0
                else "decreased"
            )

            if unit == "Percentage":

                change_text = (
                    f"{abs(change):,.2f} percentage points"
                )

            elif unit == "Ratio":

                change_text = (
                    f"{abs(change):,.2f} ratio points"
                )

            else:

                change_text = format_value(
                    abs(change),
                    unit
                )

            insight += (

                f" It {movement} by {change_text} "

                f"from {previous_text} in "

                f"FY{LATEST_YEAR - 1}."
            )

            if direction == "higher_preferred":

                assessment = (

                    "Favorable Movement"

                    if change > 0

                    else "Unfavorable Movement"
                )

            elif direction == "lower_preferred":

                assessment = (

                    "Favorable Movement"

                    if change < 0

                    else "Unfavorable Movement"
                )

    elif kpi_key == "revenue_cagr":

        assessment = "Full-Period Analysis"

        insight += (

            f" This represents annualized growth "

            f"from FY{START_YEAR} to FY{END_YEAR} "

            f"over {END_YEAR - START_YEAR} "

            "compounding intervals."
        )

    else:

        assessment = "Historical Comparison Unavailable"

    # Apply business-context observations.

    if kpi_key == "current_ratio":

        if value < CURRENT_RATIO_REVIEW_THRESHOLD:

            assessment = "Liquidity Review"

            insight += (

                " Current assets are below current "

                "liabilities. Review cash generation, "

                "working capital and payment timing. "

                "This does not establish financial distress."
            )

    elif kpi_key == "working_capital":

        if value < 0:

            assessment = "Liquidity Review"

            insight += (

                " Negative working capital requires "

                "evaluation of the operating cycle "

                "and available liquidity."
            )

    elif kpi_key in {

        "revenue_growth_yoy",

        "net_income_growth_yoy",

        "operating_income_growth_yoy",

        "free_cash_flow_growth",
    }:

        if value < NEGATIVE_GROWTH_THRESHOLD:

            assessment = "Growth Review"

            insight += (

                " The negative growth rate warrants "

                "investigation of its underlying drivers."
            )

    elif kpi_key == "return_on_equity":

        if value > ROE_REVIEW_THRESHOLD:

            assessment = "Equity Base Review"

            insight += (

                " Elevated ROE should be interpreted "

                "alongside book equity, leverage and "

                "share repurchase activity."
            )

    elif kpi_key == "free_cash_flow":

        if value <= MINIMUM_POSITIVE_CASH_FLOW:

            assessment = "Cash Flow Review"

            insight += (

                " Non-positive free cash flow warrants "

                "review of operating cash generation "

                "and capital investment."
            )

    # Do not treat provisional debt data as verified.

    if kpi_key in DEBT_SENSITIVE_KPIS:

        if quality_status != "No Recorded Debt Warning":

            assessment = "Source Verification Required"

            insight += (

                " Debt-sensitive interpretation remains "

                "provisional pending source verification "

                "and consistent debt definitions."
            )

    INSIGHTS.append({

        "insight_id": f"INS-{len(INSIGHTS) + 1:03d}",

        "ticker": current["ticker"],

        "company_name": company,

        "fiscal_year": LATEST_YEAR,

        "category": category,

        "kpi_key": kpi_key,

        "kpi_name": name,

        "current_value": value,

        "previous_value": previous_value,

        "change": change,

        "change_unit": get_change_unit(unit),

        "unit": unit,

        "assessment": assessment,

        "insight": insight,

        "data_quality_status": quality_status,
    })


def generate_all_insights(data):

    for ticker in sorted(COMPANIES):

        current = get_company_year(

            data,

            ticker,

            LATEST_YEAR
        )

        previous = get_company_year(

            data,

            ticker,

            LATEST_YEAR - 1
        )

        for kpi_key in KPI_COLUMNS:

            generate_kpi_insight(

                current,

                previous,

                kpi_key
            )

    return pd.DataFrame(
        INSIGHTS,
        columns=INSIGHT_COLUMNS
    )


# ============================================================
# 6. PEER BENCHMARKING
# ============================================================

def generate_peer_benchmarking(data):

    latest = data[

        data["fiscal_year"] == LATEST_YEAR

    ].set_index("ticker")

    records = []

    for kpi_key in KPI_COLUMNS:

        definition = KPI_DEFINITIONS[kpi_key]

        values = latest[kpi_key].dropna()

        direction = definition["direction"]

        highest_value = values.max()

        lowest_value = values.min()

        highest_company = " | ".join(

            sorted(

                values[
                    values == highest_value
                ].index
            )
        )

        lowest_company = " | ".join(

            sorted(

                values[
                    values == lowest_value
                ].index
            )
        )

        preferred_company = "Context Dependent"

        comparison_status = "Comparable"

        quality_status = "Conditional Pass"

        if direction == "higher_preferred":

            preferred_company = highest_company

        elif direction == "lower_preferred":

            preferred_company = lowest_company

        else:

            comparison_status = "Context Required"

        if kpi_key in DEBT_SENSITIVE_KPIS:

            debt_warnings = latest[
                "debt_data_quality_status"
            ].ne(
                "No Recorded Debt Warning"
            ).any()

            if debt_warnings:

                preferred_company = "Not Assigned"

                comparison_status = (

                    "Provisional Comparison"
                )

                quality_status = (

                    "Debt Definition Review Required"
                )

        records.append({

            "fiscal_year": LATEST_YEAR,

            "category": definition["category"],

            "kpi_key": kpi_key,

            "kpi_name": definition["name"],

            "unit": definition["unit"],

            "AAPL": latest.loc["AAPL", kpi_key],

            "GOOGL": latest.loc["GOOGL", kpi_key],

            "MSFT": latest.loc["MSFT", kpi_key],

            "highest_value": highest_value,

            "highest_company": highest_company,

            "lowest_value": lowest_value,

            "lowest_company": lowest_company,

            "preferred_direction": direction,

            "preferred_company": preferred_company,

            "comparison_status": comparison_status,

            "data_quality_status": quality_status,
        })

    return pd.DataFrame(
        records,
        columns=PEER_COLUMNS
    )


# ============================================================
# 7. BUSINESS RECOMMENDATION HELPER
# ============================================================

def add_recommendation(

    row,

    category,

    priority,

    kpi_key,

    observation,

    action,

    frequency="Quarterly",
):

    RECOMMENDATIONS.append({

        "recommendation_id": (

            f"REC-{len(RECOMMENDATIONS) + 1:03d}"
        ),

        "ticker": row["ticker"],

        "company_name": row["company_name"],

        "fiscal_year": LATEST_YEAR,

        "category": category,

        "priority": priority,

        "related_kpi": kpi_key,

        "observed_value": row[kpi_key],

        "unit": KPI_DEFINITIONS[kpi_key]["unit"],

        "business_observation": observation,

        "recommended_action": action,

        "monitoring_frequency": frequency,

        "data_quality_status": get_quality_status(

            row,

            kpi_key
        ),
    })


# ============================================================
# 8. GENERATE BUSINESS RECOMMENDATIONS
# ============================================================

def generate_business_recommendations(data):

    for ticker in sorted(COMPANIES):

        row = get_company_year(

            data,

            ticker,

            LATEST_YEAR
        )

        previous = get_company_year(

            data,

            ticker,

            LATEST_YEAR - 1
        )

        # ----------------------------------------------------
        # Growth
        # ----------------------------------------------------

        growth = row["revenue_growth_yoy"]

        previous_growth = previous["revenue_growth_yoy"]

        if growth < 0:

            growth_priority = "High"

            growth_action = (

                "Investigate revenue contraction by "

                "product, geography and customer segment."
            )

        elif growth < previous_growth:

            growth_priority = "Medium"

            growth_action = (

                "Investigate growth deceleration and "

                "evaluate pricing, demand and sales mix."
            )

        else:

            growth_priority = "Routine"

            growth_action = (

                "Monitor revenue growth sustainability "

                "and evaluate its contribution to margins "

                "and cash flow."
            )

        add_recommendation(

            row,

            "Growth",

            growth_priority,

            "revenue_growth_yoy",

            f"Annual revenue growth is {growth:.2f}%.",

            growth_action,
        )

        # ----------------------------------------------------
        # Profitability
        # ----------------------------------------------------

        margin = row["operating_profit_margin"]

        previous_margin = previous[
            "operating_profit_margin"
        ]

        margin_change = margin - previous_margin

        if margin_change < 0:

            profitability_priority = "Medium"

            profitability_action = (

                "Investigate margin compression using "

                "revenue mix, direct costs and operating "

                "expense variance analysis."
            )

        else:

            profitability_priority = "Routine"

            profitability_action = (

                "Monitor margin sustainability and "

                "evaluate incremental operating costs."
            )

        add_recommendation(

            row,

            "Profitability",

            profitability_priority,

            "operating_profit_margin",

            f"Operating margin is {margin:.2f}%, "

            f"with a year-over-year change of "

            f"{margin_change:+.2f} percentage points.",

            profitability_action,
        )

        # ----------------------------------------------------
        # Liquidity
        # ----------------------------------------------------

        current_ratio = row["current_ratio"]

        if current_ratio < CURRENT_RATIO_REVIEW_THRESHOLD:

            liquidity_priority = "High"

            liquidity_action = (

                "Review short-term obligations, "

                "cash flow forecasts, supplier payment "

                "terms and available credit facilities."
            )

        else:

            liquidity_priority = "Routine"

            liquidity_action = (

                "Monitor working capital requirements "

                "and the efficiency of liquidity allocation."
            )

        add_recommendation(

            row,

            "Liquidity",

            liquidity_priority,

            "current_ratio",

            f"Current ratio is {current_ratio:.2f}x.",

            liquidity_action,
        )

        # ----------------------------------------------------
        # Solvency
        # ----------------------------------------------------

        debt_status = row[
            "debt_data_quality_status"
        ]

        debt_priority = (

            "High"

            if debt_status != "No Recorded Debt Warning"

            else "Routine"
        )

        add_recommendation(

            row,

            "Solvency",

            debt_priority,

            "debt_to_equity_ratio",

            f"Debt-to-equity ratio is "

            f"{row['debt_to_equity_ratio']:.2f}x. "

            f"Source status: {debt_status}.",

            (

                "Reconcile debt components against "

                "original annual reports, confirm the "

                "treatment of finance leases, and review "

                "debt maturities before assigning risk."
            ),

            frequency="Before Risk Assessment",
        )

        # ----------------------------------------------------
        # Efficiency
        # ----------------------------------------------------

        turnover = row["asset_turnover_ratio"]

        previous_turnover = previous[
            "asset_turnover_ratio"
        ]

        efficiency_priority = (

            "Medium"

            if turnover < previous_turnover

            else "Routine"
        )

        add_recommendation(

            row,

            "Efficiency",

            efficiency_priority,

            "asset_turnover_ratio",

            f"Asset turnover is {turnover:.2f}x, "

            f"compared with {previous_turnover:.2f}x "

            "in the previous fiscal year.",

            (

                "Evaluate asset utilization and revenue "

                "generation relative to capital investment."
            ),
        )

        # ----------------------------------------------------
        # Cash Flow
        # ----------------------------------------------------

        fcf = row["free_cash_flow"]

        fcf_margin = row["free_cash_flow_margin"]

        previous_fcf_margin = previous[
            "free_cash_flow_margin"
        ]

        if fcf <= 0:

            cash_priority = "High"

        elif fcf_margin < previous_fcf_margin:

            cash_priority = "Medium"

        else:

            cash_priority = "Routine"

        add_recommendation(

            row,

            "Cash Flow",

            cash_priority,

            "free_cash_flow_margin",

            f"Free cash flow is "

            f"{format_value(fcf, 'USD')} "

            f"with a margin of {fcf_margin:.2f}%.",

            (

                "Monitor operating cash generation, "

                "capital expenditure commitments and "

                "free cash flow conversion."
            ),
        )

        # ----------------------------------------------------
        # Additional context for elevated ROE
        # ----------------------------------------------------

        roe = row["return_on_equity"]

        if roe > ROE_REVIEW_THRESHOLD:

            add_recommendation(

                row,

                "Profitability",

                "Medium",

                "return_on_equity",

                f"Return on equity is {roe:.2f}%.",

                (

                    "Perform DuPont analysis and review "

                    "the equity base, leverage and share "

                    "repurchase history before interpreting "

                    "elevated ROE as superior performance."
                ),
            )

    return pd.DataFrame(

        RECOMMENDATIONS,

        columns=RECOMMENDATION_COLUMNS
    )


# ============================================================
# 9. VALIDATE GENERATED OUTPUTS
# ============================================================

def validate_outputs(

    insights,

    peers,

    recommendations,
):

    expected_insights = (

        EXPECTED_COMPANIES * EXPECTED_KPIS
    )

    if len(insights) != expected_insights:

        raise ValueError(
            "Unexpected financial insight count."
        )

    if len(peers) != EXPECTED_KPIS:

        raise ValueError(
            "Unexpected peer benchmarking count."
        )

    if insights["insight_id"].duplicated().any():

        raise ValueError(
            "Duplicate insight identifiers."
        )

    if insights.duplicated(
        ["ticker", "kpi_key"]
    ).any():

        raise ValueError(
            "Duplicate company-KPI insights."
        )

    if peers["kpi_key"].duplicated().any():

        raise ValueError(
            "Duplicate peer benchmarking metrics."
        )

    if recommendations[
        "recommendation_id"
    ].duplicated().any():

        raise ValueError(
            "Duplicate recommendation identifiers."
        )

    if set(insights["category"]) != set(KPI_CATEGORIES):

        raise ValueError(
            "Financial category coverage mismatch."
        )

    if not recommendations["priority"].isin(

        ["High", "Medium", "Routine"]

    ).all():

        raise ValueError(
            "Invalid recommendation priority."
        )

    expected_coverage = {

        (ticker, category)

        for ticker in COMPANIES

        for category in KPI_CATEGORIES
    }

    actual_coverage = set(

        zip(

            recommendations["ticker"],

            recommendations["category"]
        )
    )

    if actual_coverage != expected_coverage:

        raise ValueError(
            "Incomplete recommendation coverage."
        )

    if insights["current_value"].isna().any():

        raise ValueError(
            "Missing latest-year insight values."
        )

    if peers[["AAPL", "GOOGL", "MSFT"]].isna().any().any():

        raise ValueError(
            "Missing peer comparison values."
        )

    debt_peers = peers[

        peers["kpi_key"].isin(DEBT_SENSITIVE_KPIS)

        & peers["comparison_status"].eq(
            "Provisional Comparison"
        )
    ]

    if not debt_peers["preferred_company"].eq(
        "Not Assigned"
    ).all():

        raise ValueError(
            "Provisional debt KPI assigned a preferred peer."
        )

    debt_insights = insights[

        insights["kpi_key"].isin(DEBT_SENSITIVE_KPIS)

        & insights["data_quality_status"].ne(
            "No Recorded Debt Warning"
        )
    ]

    if not debt_insights["assessment"].eq(
        "Source Verification Required"
    ).all():

        raise ValueError(
            "Debt warning propagation failed."
        )

    print("Generated report validation: PASSED")


# ============================================================
# 10. MARKDOWN REPORT GENERATION
# ============================================================

def generate_markdown_report(

    data,

    insights,

    peers,

    recommendations,

    validation,

    quality,
):

    passed = int(
        validation["status"].eq("PASS").sum()
    )

    warnings = int(
        validation["status"].eq("WARNING").sum()
    )

    expected_nulls = int(
        quality["status"].eq("EXPECTED_NULL").sum()
    )

    lines = [

        "# Financial Health and Early Warning System",

        "",

        "## Financial Insights Report",

        "",

        f"**Analysis period:** FY{START_YEAR}-FY{END_YEAR}",

        "",

        f"**Reporting year:** FY{LATEST_YEAR}",

        "",

        "**Currency:** USD",

        "",

        "## 1. Executive Summary",

        "",

        "This report evaluates the financial performance "

        "of Apple, Alphabet and Microsoft using annual "

        "financial statement data sourced from SEC EDGAR.",

        "",

        f"- Companies analyzed: {EXPECTED_COMPANIES}",

        f"- Financial records: {len(data)}",

        f"- Financial KPIs: {EXPECTED_KPIS}",

        f"- Automated insights: {len(insights)}",

        f"- Peer comparisons: {len(peers)}",

        f"- Business recommendations: {len(recommendations)}",

        f"- Passed KPI validation checks: {passed:,}",

        f"- Original financial source warnings: {warnings}",

        f"- Expected missing KPI positions: {expected_nulls}",

        "",

        "## 2. Latest-Year Peer Performance",

        "",

        "| Financial KPI | Apple | Alphabet | Microsoft |",

        "|---|---:|---:|---:|",
    ]

    selected_kpis = [

        "revenue_growth_yoy",

        "revenue_cagr",

        "gross_profit_margin",

        "operating_profit_margin",

        "net_profit_margin",

        "current_ratio",

        "working_capital",

        "return_on_assets",

        "return_on_equity",

        "free_cash_flow",

        "free_cash_flow_margin",
    ]

    for kpi_key in selected_kpis:

        row = peers.loc[

            peers["kpi_key"] == kpi_key

        ].iloc[0]

        unit = row["unit"]

        lines.append(

            f"| {row['kpi_name']} "

            f"| {format_value(row['AAPL'], unit)} "

            f"| {format_value(row['GOOGL'], unit)} "

            f"| {format_value(row['MSFT'], unit)} |"
        )

    lines.extend([

        "",

        "## 3. Company Financial Insights",

        "",
    ])

    for ticker in sorted(COMPANIES):

        company = COMPANIES[ticker]

        lines.extend([

            f"### {company} ({ticker})",

            "",
        ])

        company_insights = insights[

            insights["ticker"] == ticker
        ]

        for category in KPI_CATEGORIES:

            lines.extend([

                f"#### {category}",

                "",
            ])

            category_rows = company_insights[

                company_insights["category"] == category
            ]

            for _, row in category_rows.iterrows():

                lines.append(

                    f"- **{row['kpi_name']}:** "

                    f"{row['insight']}"
                )

            lines.append("")

    lines.extend([

        "## 4. Business Recommendations",

        "",

        "Priorities indicate analytical follow-up urgency, "

        "not company credit risk or investment ratings.",

        "",
    ])

    priority_order = {

        "High": 0,

        "Medium": 1,

        "Routine": 2,
    }

    ordered = recommendations.assign(

        priority_order=recommendations[
            "priority"
        ].map(priority_order)

    ).sort_values(

        ["priority_order", "ticker", "category"]
    )

    for _, row in ordered.iterrows():

        lines.extend([

            f"### {row['recommendation_id']} - "

            f"{row['company_name']} / {row['category']}",

            "",

            f"- **Priority:** {row['priority']}",

            f"- **Observation:** "

            f"{row['business_observation']}",

            f"- **Recommended action:** "

            f"{row['recommended_action']}",

            f"- **Monitoring frequency:** "

            f"{row['monitoring_frequency']}",

            f"- **Data quality:** "

            f"{row['data_quality_status']}",

            "",
        ])

    lines.extend([

        "## 5. Financial Source Warnings",

        "",
    ])

    source_warnings = validation[

        validation["status"] == "WARNING"
    ]

    for _, row in source_warnings.iterrows():

        lines.append(

            f"- **{row['ticker']} / "

            f"{row['fiscal_year']} / "

            f"{row['check_name']}:** "

            f"{row['details']}"
        )

    lines.extend([

        "",

        "## 6. Methodology and Limitations",

        "",

        "- Financial KPIs are calculated using annual "

        "financial statement data.",

        "- Company fiscal year-end dates differ; peer "

        "comparisons are not identical calendar periods.",

        "- Revenue CAGR uses four compounding intervals "

        "between FY2021 and FY2025.",

        "- Percentage changes between percentage-based "

        "KPIs are expressed in percentage points.",

        "- Historical KPI values outside the available "

        "analysis period remain missing, not zero.",

        "- Peer preferences follow configured KPI "

        "directions and do not represent overall rankings.",

        "- Provisional debt-sensitive metrics are excluded "

        "from preferred-peer assignments.",

        "- Screening thresholds are illustrative and "

        "require industry-specific calibration.",

        "- Recommendations are generated using deterministic "

        "rules and require analyst review.",

        "- Quarterly monitoring is recommended as a future "

        "activity; this report uses annual data only.",

        "- Automated validation confirms internal consistency, "

        "not independent verification of all source filings.",

        "",

        "## 7. Data Sources",

        "",

        "- SEC EDGAR Company Facts API",

        "- Project SQLite financial database",

        "- Validated financial KPI dataset",

        "- Financial KPI validation and quality reports",

        "",

        "## 8. Disclaimer",

        "",

        "This independent educational portfolio project "

        "is not affiliated with the analyzed companies. "

        "It does not constitute investment advice, "

        "an audit opinion or a certified credit rating.",

        "",
    ])

    REPORT_PATH.write_text(

        "\n".join(lines),

        encoding="utf-8"
    )


# ============================================================
# 11. EXPORT GENERATED REPORTS
# ============================================================

def export_reports(

    data,

    insights,

    peers,

    recommendations,

    validation,

    quality,
):

    KPI_DIR.mkdir(

        parents=True,

        exist_ok=True
    )

    DOCS_DIR.mkdir(

        parents=True,

        exist_ok=True
    )

    insights.to_csv(

        INSIGHTS_PATH,

        index=False,

        encoding="utf-8"
    )

    peers.to_csv(

        PEER_PATH,

        index=False,

        encoding="utf-8"
    )

    recommendations.to_csv(

        RECOMMENDATIONS_PATH,

        index=False,

        encoding="utf-8"
    )

    generate_markdown_report(

        data,

        insights,

        peers,

        recommendations,

        validation,

        quality
    )

    for path in [

        INSIGHTS_PATH,

        PEER_PATH,

        RECOMMENDATIONS_PATH,

        REPORT_PATH,
    ]:

        if not path.is_file():

            raise FileNotFoundError(
                f"Output not generated: {path.name}"
            )

        if path.stat().st_size == 0:

            raise ValueError(
                f"Empty output file: {path.name}"
            )

        print(

            "Generated: "

            + path.relative_to(BASE_DIR).as_posix()
        )


# ============================================================
# 12. DISPLAY FINANCIAL SUMMARY
# ============================================================

def display_summary(

    insights,

    peers,

    recommendations,

    validation,
):

    print("\nFINANCIAL INSIGHTS BY CATEGORY")

    print("-" * 75)

    for category in KPI_CATEGORIES:

        count = int(

            insights["category"].eq(category).sum()
        )

        print(f"{category:<20}: {count}")

    print("\nBUSINESS RECOMMENDATIONS BY PRIORITY")

    print("-" * 75)

    for priority in ["High", "Medium", "Routine"]:

        count = int(

            recommendations["priority"].eq(
                priority
            ).sum()
        )

        print(f"{priority:<20}: {count}")

    print("\nSELECTED FY2025 PEER LEADERS")

    print("-" * 75)

    selected = [

        "revenue_growth_yoy",

        "revenue_cagr",

        "net_profit_margin",

        "current_ratio",

        "return_on_assets",

        "free_cash_flow_margin",
    ]

    for kpi_key in selected:

        row = peers.loc[

            peers["kpi_key"] == kpi_key

        ].iloc[0]

        value = format_value(

            row["highest_value"],

            row["unit"]
        )

        print(

            f"{row['kpi_name']:<30} "

            f"{row['highest_company']:<10} "

            f"{value}"
        )

    warnings = int(

        validation["status"].eq("WARNING").sum()
    )

    debt_comparisons = int(

        peers["comparison_status"].eq(

            "Provisional Comparison"

        ).sum()
    )

    print("\nFINAL FINANCIAL INSIGHTS SUMMARY")

    print("-" * 75)

    print(
        f"Companies analyzed       : {EXPECTED_COMPANIES}"
    )

    print(
        f"Financial categories     : {len(KPI_CATEGORIES)}"
    )

    print(
        f"Financial KPIs           : {EXPECTED_KPIS}"
    )

    print(
        f"Automated insights       : {len(insights)}"
    )

    print(
        f"Peer comparisons          : {len(peers)}"
    )

    print(
        f"Business recommendations : {len(recommendations)}"
    )

    print(
        f"Provisional debt KPIs    : {debt_comparisons}"
    )

    print(
        f"Original source warnings : {warnings}"
    )

    print(
        "Generated reports        : 4"
    )

    print(
        "Financial data status    : "

        + (
            "CONDITIONAL PASS"

            if warnings

            else "PASS"
        )
    )

    print(
        "Insights engine status   : SUCCESS"
    )

    print("=" * 75)


# ============================================================
# 13. MAIN EXECUTION
# ============================================================

def main():

    INSIGHTS.clear()

    RECOMMENDATIONS.clear()

    print("=" * 75)

    print("AUTOMATED FINANCIAL INSIGHTS ENGINE")

    print("=" * 75)

    print("\n1. Loading validated financial KPI data...")

    data, validation, quality = load_source_data()

    print("\n2. Generating financial insights...")

    insights = generate_all_insights(data)

    print("\n3. Generating peer benchmarking...")

    peers = generate_peer_benchmarking(data)

    print("\n4. Generating business recommendations...")

    recommendations = generate_business_recommendations(
        data
    )

    print("\n5. Validating generated outputs...")

    validate_outputs(

        insights,

        peers,

        recommendations
    )

    print("\n6. Exporting financial reports...")

    export_reports(

        data,

        insights,

        peers,

        recommendations,

        validation,

        quality
    )

    display_summary(

        insights,

        peers,

        recommendations,

        validation
    )


if __name__ == "__main__":

    main()
