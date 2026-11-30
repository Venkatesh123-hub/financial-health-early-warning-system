
"""
Project: Financial Health & Early Warning System
File: test_financial_kpis.py

Purpose:
    Automated unit testing of financial KPI calculations,
    historical data handling, financial relationships,
    and financial source warning propagation.

All financial test inputs are synthetic.
"""

import sys

from pathlib import Path

import numpy as np
import pandas as pd
import pytest


# ============================================================
# 1. PROJECT IMPORT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

SRC_DIR = BASE_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


from kpi_config import (
    KPI_COLUMNS,
    KPI_DEFINITIONS,
    HISTORICAL_KPIS,
    DEBT_SENSITIVE_KPIS,
    PERIOD_END_KPIS,
    validate_configuration,
)

from calculate_financial_kpis import (
    safe_divide,
    calculate_growth,
    calculate_average,
    calculate_cagr,
    calculate_free_cash_flow,
    calculate_company_year_kpis,
    get_applicable_warnings,
    get_debt_quality_status,
    generate_kpi_dataset,
    generate_data_dictionary,
    generate_calculation_summary,
    generate_quality_report,
)


# ============================================================
# 2. SYNTHETIC FINANCIAL TEST DATA
# ============================================================

@pytest.fixture
def current_financial_data():

    return {

        "ticker": "MSFT",
        "company_name": "Microsoft",
        "fiscal_year": 2025,
        "fiscal_year_end": "2025-06-30",
        "currency": "USD",

        "revenue": 1000,
        "cost_of_revenue": 400,
        "gross_profit": 600,
        "operating_expenses": 300,
        "operating_income": 300,
        "net_income": 200,

        "total_assets": 2000,
        "total_liabilities": 1200,
        "shareholders_equity": 800,

        "current_assets": 600,
        "current_liabilities": 300,
        "cash_and_equivalents": 150,

        "short_term_debt": 100,
        "long_term_debt": 400,
        "retained_earnings": 500,

        "operating_cash_flow": 250,
        "investing_cash_flow": -100,
        "financing_cash_flow": -50,
        "capital_expenditure": 100,
        "free_cash_flow": 150,
    }


@pytest.fixture
def previous_financial_data(current_financial_data):

    previous = current_financial_data.copy()

    previous.update({

        "fiscal_year": 2024,
        "fiscal_year_end": "2024-06-30",

        "revenue": 800,
        "cost_of_revenue": 320,
        "gross_profit": 480,
        "operating_expenses": 240,
        "operating_income": 240,
        "net_income": 160,

        "total_assets": 1600,
        "total_liabilities": 1000,
        "shareholders_equity": 600,

        "operating_cash_flow": 200,
        "capital_expenditure": 80,
        "free_cash_flow": 120,
    })

    return previous


@pytest.fixture
def beginning_financial_data(current_financial_data):

    beginning = current_financial_data.copy()

    beginning.update({

        "fiscal_year": 2021,
        "fiscal_year_end": "2021-06-30",
        "revenue": 500,
    })

    return beginning


@pytest.fixture
def calculated_kpis(
    current_financial_data,
    previous_financial_data,
    beginning_financial_data,
):

    return calculate_company_year_kpis(
        current_financial_data,
        previous_financial_data,
        beginning_financial_data,
    )


@pytest.fixture
def source_warnings():

    return pd.DataFrame([

        {
            "ticker": "MSFT",
            "fiscal_year": 2021,
            "check_name": "Debt Source Verification",
            "status": "WARNING",
            "details": "Synthetic debt verification warning.",
        },

        {
            "ticker": None,
            "fiscal_year": None,
            "check_name": (
                "Cross-Company Debt Definition Review"
            ),
            "status": "WARNING",
            "details": "Synthetic global debt warning.",
        },
    ])


@pytest.fixture
def empty_warnings():

    return pd.DataFrame(
        columns=[
            "ticker",
            "fiscal_year",
            "check_name",
            "status",
            "details",
        ]
    )


@pytest.fixture
def sample_kpi_dataset(
    current_financial_data,
    previous_financial_data,
    beginning_financial_data,
    source_warnings,
):

    financial_data = pd.DataFrame([

        beginning_financial_data,
        previous_financial_data,
        current_financial_data,
    ])

    return generate_kpi_dataset(
        financial_data,
        source_warnings
    )


# ============================================================
# 3. KPI CONFIGURATION TESTS
# Total: 4 tests
# ============================================================

def test_configuration_validation():

    category_counts = validate_configuration()

    assert sum(category_counts.values()) == 30


def test_total_kpi_count():

    assert len(KPI_DEFINITIONS) == 30

    assert len(KPI_COLUMNS) == 30


def test_historical_kpi_count():

    assert len(HISTORICAL_KPIS) == 9

    assert len(PERIOD_END_KPIS) == 1


def test_debt_sensitive_kpi_count():

    assert set(DEBT_SENSITIVE_KPIS) == {

        "total_debt",
        "debt_to_equity_ratio",
        "debt_to_assets_ratio",
    }


# ============================================================
# 4. SAFE DIVISION TESTS
# Total: 10 tests
# ============================================================

@pytest.mark.parametrize(

    "numerator, denominator, multiplier, expected",

    [

        (100, 200, 1, 0.5),

        (100, 200, 100, 50),

        (0, 200, 1, 0),

        (-100, 200, 1, -0.5),

        (100, 0, 1, None),

        (100, -200, 1, None),

        (None, 200, 1, None),

        (100, None, 1, None),

        (np.nan, 200, 1, None),

        (np.inf, 200, 1, None),
    ],
)

def test_safe_division(
    numerator,
    denominator,
    multiplier,
    expected,
):

    result = safe_divide(
        numerator,
        denominator,
        multiplier
    )

    if expected is None:

        assert pd.isna(result)

    else:

        assert result == pytest.approx(expected)


# ============================================================
# 5. GROWTH CALCULATION TESTS
# Total: 8 tests
# ============================================================

@pytest.mark.parametrize(

    "current, previous, expected",

    [

        (120, 100, 20),

        (80, 100, -20),

        (100, 100, 0),

        (0, 100, -100),

        (-20, 100, -120),

        (100, 0, None),

        (100, -50, None),

        (100, None, None),
    ],
)

def test_growth_calculation(
    current,
    previous,
    expected,
):

    result = calculate_growth(
        current,
        previous
    )

    if expected is None:

        assert pd.isna(result)

    else:

        assert result == pytest.approx(expected)


# ============================================================
# 6. AVERAGE CALCULATION TESTS
# Total: 5 tests
# ============================================================

@pytest.mark.parametrize(

    "current, previous, expected",

    [

        (200, 100, 150),

        (100, 100, 100),

        (100, -100, 0),

        (None, 100, None),

        (100, np.nan, None),
    ],
)

def test_average_calculation(
    current,
    previous,
    expected,
):

    result = calculate_average(
        current,
        previous
    )

    if expected is None:

        assert pd.isna(result)

    else:

        assert result == pytest.approx(expected)


# ============================================================
# 7. CAGR CALCULATION TESTS
# Total: 8 tests
# ============================================================

@pytest.mark.parametrize(

    "beginning, ending, periods, expected",

    [

        (100, 121, 2, 10),

        (100, 81, 2, -10),

        (100, 100, 4, 0),

        (0, 100, 4, None),

        (-100, 100, 4, None),

        (100, 0, 4, None),

        (100, 200, 0, None),

        (None, 200, 4, None),
    ],
)

def test_cagr_calculation(
    beginning,
    ending,
    periods,
    expected,
):

    result = calculate_cagr(
        beginning,
        ending,
        periods
    )

    if expected is None:

        assert pd.isna(result)

    else:

        assert result == pytest.approx(expected)


# ============================================================
# 8. FREE CASH FLOW TESTS
# Total: 5 tests
# ============================================================

@pytest.mark.parametrize(

    "operating_cash_flow, capex, expected",

    [

        (250, 100, 150),

        (100, 100, 0),

        (100, 150, -50),

        (-100, 50, -150),

        (200, 0, 200),
    ],
)

def test_free_cash_flow(
    operating_cash_flow,
    capex,
    expected,
):

    row = {

        "operating_cash_flow": operating_cash_flow,

        "capital_expenditure": capex,
    }

    assert calculate_free_cash_flow(
        row
    ) == pytest.approx(expected)


# ============================================================
# 9. INDIVIDUAL FINANCIAL KPI TESTS
# Total: 30 tests
# ============================================================

EXPECTED_KPI_VALUES = {

    # Growth

    "revenue_growth_yoy": 25,

    "net_income_growth_yoy": 25,

    "operating_income_growth_yoy": 25,

    "revenue_cagr": 18.9207115002721,

    "total_assets_growth_yoy": 25,

    # Profitability

    "gross_profit_margin": 60,

    "operating_profit_margin": 30,

    "net_profit_margin": 20,

    "return_on_assets": 11.1111111111111,

    "return_on_equity": 28.5714285714286,

    # Liquidity

    "current_ratio": 2,

    "cash_ratio": 0.5,

    "working_capital": 300,

    "working_capital_to_revenue": 30,

    "operating_cash_flow_ratio": 0.8333333333333,

    # Solvency

    "total_debt": 500,

    "debt_to_equity_ratio": 0.625,

    "debt_to_assets_ratio": 25,

    "liabilities_to_assets_ratio": 60,

    "equity_to_assets_ratio": 40,

    # Efficiency

    "asset_turnover_ratio": 0.5555555555556,

    "equity_multiplier": 2.5714285714286,

    "operating_expense_ratio": 30,

    "cost_of_revenue_ratio": 40,

    # Cash Flow

    "free_cash_flow": 150,

    "free_cash_flow_margin": 15,

    "operating_cash_flow_margin": 25,

    "free_cash_flow_growth": 25,

    "capital_expenditure_to_revenue": 10,

    "cash_conversion_ratio": 1.25,
}


@pytest.mark.parametrize(

    "kpi_name, expected",

    list(EXPECTED_KPI_VALUES.items()),
)

def test_individual_financial_kpi(
    calculated_kpis,
    kpi_name,
    expected,
):

    actual = calculated_kpis[kpi_name]

    assert actual == pytest.approx(

        expected,

        rel=1e-9,

        abs=1e-9,
    )


# ============================================================
# 10. HISTORICAL NULL TESTS
# Total: 10 tests
# ============================================================

@pytest.mark.parametrize(

    "kpi_name",

    HISTORICAL_KPIS,
)

def test_missing_previous_year(
    beginning_financial_data,
    kpi_name,
):

    results = calculate_company_year_kpis(

        beginning_financial_data,

        previous=None,

        beginning=beginning_financial_data,
    )

    assert pd.isna(results[kpi_name])


def test_no_future_information_in_cagr(
    previous_financial_data,
    beginning_financial_data,
):

    results = calculate_company_year_kpis(

        previous_financial_data,

        previous=None,

        beginning=beginning_financial_data,
    )

    assert pd.isna(results["revenue_cagr"])


# ============================================================
# 11. FINANCIAL RELATIONSHIP TESTS
# Total: 4 tests
# ============================================================

def test_gross_margin_relationship(calculated_kpis):

    total = (

        calculated_kpis["gross_profit_margin"]

        + calculated_kpis["cost_of_revenue_ratio"]
    )

    assert total == pytest.approx(100)


def test_operating_margin_relationship(calculated_kpis):

    expected = (

        calculated_kpis["gross_profit_margin"]

        - calculated_kpis["operating_expense_ratio"]
    )

    assert calculated_kpis[
        "operating_profit_margin"
    ] == pytest.approx(expected)


def test_cash_flow_margin_relationship(calculated_kpis):

    expected = (

        calculated_kpis["operating_cash_flow_margin"]

        - calculated_kpis["capital_expenditure_to_revenue"]
    )

    assert calculated_kpis[
        "free_cash_flow_margin"
    ] == pytest.approx(expected)


def test_dupont_return_on_equity(calculated_kpis):

    expected = (

        calculated_kpis["net_profit_margin"]

        * calculated_kpis["asset_turnover_ratio"]

        * calculated_kpis["equity_multiplier"]
    )

    assert calculated_kpis[
        "return_on_equity"
    ] == pytest.approx(expected)


# ============================================================
# 12. WARNING PROPAGATION TESTS
# Total: 6 tests
# ============================================================

def test_specific_warning_selection(source_warnings):

    applicable = get_applicable_warnings(

        "MSFT",

        2021,

        source_warnings,
    )

    assert len(applicable) == 2


def test_global_warning_selection(source_warnings):

    applicable = get_applicable_warnings(

        "AAPL",

        2025,

        source_warnings,
    )

    assert len(applicable) == 1


def test_warning_does_not_leak_across_years(
    source_warnings
):

    applicable = get_applicable_warnings(

        "MSFT",

        2025,

        source_warnings,
    )

    assert len(applicable) == 1

    assert applicable.iloc[0]["check_name"] == (

        "Cross-Company Debt Definition Review"
    )


def test_provisional_debt_status(source_warnings):

    status = get_debt_quality_status(

        "MSFT",

        2021,

        source_warnings,
    )

    assert status == (

        "Provisional - Source Verification Required"
    )


def test_global_debt_review_status(source_warnings):

    status = get_debt_quality_status(

        "GOOGL",

        2025,

        source_warnings,
    )

    assert status == "Debt Definition Review Required"


def test_no_recorded_warning_status(empty_warnings):

    status = get_debt_quality_status(

        "MSFT",

        2025,

        empty_warnings,
    )

    assert status == "No Recorded Debt Warning"


# ============================================================
# 13. DATASET GENERATION TESTS
# Total: 5 tests
# ============================================================

def test_generated_dataset_structure(sample_kpi_dataset):

    assert len(sample_kpi_dataset) == 3

    assert len(sample_kpi_dataset.columns) == 38

    assert set(KPI_COLUMNS).issubset(
        sample_kpi_dataset.columns
    )


def test_generated_dictionary():

    dictionary = generate_data_dictionary()

    assert len(dictionary) == 30

    assert dictionary["kpi_key"].is_unique

    assert set(dictionary["kpi_key"]) == set(KPI_COLUMNS)


def test_generated_calculation_summary(sample_kpi_dataset):

    summary = generate_calculation_summary(
        sample_kpi_dataset
    )

    assert len(summary) == 30

    assert summary["total_positions"].sum() == 90

    # The synthetic dataset intentionally omits
    # fiscal years 2022 and 2023.
    # Therefore, historical KPIs for 2024 must
    # be identified as unexpected NULLs.

    assert summary[
        "unexpected_null_values"
    ].sum() == len(HISTORICAL_KPIS)

    assert (
        summary["calculated_values"].sum()

        + summary["null_values"].sum()

        == 90
    )


def test_generated_quality_report(
    sample_kpi_dataset,
    source_warnings,
):

    quality = generate_quality_report(

        sample_kpi_dataset,

        source_warnings,
    )

    original_warnings = quality[

        quality["kpi_key"].eq("SOURCE_DATA")
    ]

    assert len(original_warnings) == 2

    debt_warnings = quality[

        quality["issue_type"].eq("Debt Source Warning")
    ]

    assert len(debt_warnings) == 9

    unexpected_nulls = quality[

        quality["status"].eq("FAIL")
    ]

    assert len(unexpected_nulls) == 9


def test_missing_year_is_not_treated_as_previous_year(
    sample_kpi_dataset
):

    row_2024 = sample_kpi_dataset.loc[

        sample_kpi_dataset["fiscal_year"].eq(2024)

    ].iloc[0]

    # 2023 is missing. The engine must not
    # incorrectly use 2021 as the previous year.

    for kpi in HISTORICAL_KPIS:

        assert pd.isna(row_2024[kpi])


# ============================================================
# END OF FINANCIAL KPI TEST SUITE
# ============================================================
