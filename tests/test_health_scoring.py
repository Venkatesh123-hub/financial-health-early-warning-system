
"""
Project: Financial Health & Early Warning System
File: test_health_scoring.py

Purpose:
    Automated unit and regression testing for
    financial health scoring and sensitivity analysis.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

SRC_DIR = BASE_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


from scoring_config import (
    SCORING_KPIS,
    CATEGORY_WEIGHTS,
    HISTORICAL_SCORING_KPIS,
    EXCLUDED_DEBT_KPIS,
    COMPANIES,
    classify_score,
    validate_scoring_configuration,
)

from normalize_financial_kpis import (
    normalize_kpi,
    calculate_weighted_contribution,
    get_expected_missing_reason,
)

from calculate_health_scores import (
    calculate_category_score,
    generate_score_trends,
    generate_peer_rankings,
)

from analyze_score_sensitivity import (
    SCENARIOS,
    validate_scenarios,
    calculate_scenario_score,
)

from validate_health_scores import (
    independent_normalization,
    independent_classification,
)


# ============================================================
# 2. TEST SCORING CONFIGURATION
# ============================================================

def test_configuration_validation():

    validate_scoring_configuration()


def test_selected_kpi_count():

    assert len(SCORING_KPIS) == 12


def test_category_count():

    assert len(CATEGORY_WEIGHTS) == 6


def test_total_category_weight():

    assert sum(CATEGORY_WEIGHTS.values()) == (
        pytest.approx(100)
    )


def test_total_kpi_weight():

    assert sum(
        config["weight"]
        for config in SCORING_KPIS.values()
    ) == pytest.approx(100)


def test_historical_kpi_count():

    assert len(HISTORICAL_SCORING_KPIS) == 5


def test_debt_sensitive_kpis_excluded():

    assert not (
        set(SCORING_KPIS)
        & set(EXCLUDED_DEBT_KPIS)
    )


@pytest.mark.parametrize(
    "category",
    list(CATEGORY_WEIGHTS),
)
def test_category_weight_reconciliation(category):

    total = sum(
        config["weight"]
        for config in SCORING_KPIS.values()
        if config["category"] == category
    )

    assert total == pytest.approx(
        CATEGORY_WEIGHTS[category]
    )


# ============================================================
# 3. TEST NORMALIZATION THRESHOLDS
# ============================================================

@pytest.mark.parametrize(
    "kpi_key",
    list(SCORING_KPIS),
)
@pytest.mark.parametrize(
    "threshold, expected",
    [
        ("score_zero", 0),
        ("score_fifty", 50),
        ("score_hundred", 100),
    ],
)
def test_normalization_anchors(
    kpi_key,
    threshold,
    expected,
):

    config = SCORING_KPIS[kpi_key]

    result = normalize_kpi(
        config[threshold],
        config,
    )

    assert result == pytest.approx(expected)


@pytest.mark.parametrize(
    "value, expected",
    [
        (-30, 0),
        (-10, 0),
        (-2.5, 25),
        (5, 50),
        (12.5, 75),
        (20, 100),
        (35, 100),
    ],
)
def test_higher_is_better(value, expected):

    config = SCORING_KPIS[
        "revenue_growth_yoy"
    ]

    assert normalize_kpi(
        value,
        config,
    ) == pytest.approx(expected)


@pytest.mark.parametrize(
    "value, expected",
    [
        (120, 0),
        (100, 0),
        (80, 25),
        (60, 50),
        (45, 75),
        (30, 100),
        (10, 100),
    ],
)
def test_lower_is_better(value, expected):

    config = SCORING_KPIS[
        "liabilities_to_assets_ratio"
    ]

    assert normalize_kpi(
        value,
        config,
    ) == pytest.approx(expected)


@pytest.mark.parametrize(
    "value",
    [None, np.nan],
)
def test_missing_normalization(value):

    config = SCORING_KPIS[
        "revenue_growth_yoy"
    ]

    assert pd.isna(
        normalize_kpi(value, config)
    )


@pytest.mark.parametrize(
    "value",
    [np.inf, -np.inf, "invalid"],
)
def test_invalid_normalization(value):

    config = SCORING_KPIS[
        "revenue_growth_yoy"
    ]

    with pytest.raises(ValueError):

        normalize_kpi(value, config)


def test_invalid_normalization_direction():

    config = dict(
        SCORING_KPIS["revenue_growth_yoy"]
    )

    config["direction"] = "invalid"

    with pytest.raises(ValueError):

        normalize_kpi(10, config)


def test_invalid_normalization_thresholds():

    config = dict(
        SCORING_KPIS["revenue_growth_yoy"]
    )

    config["score_fifty"] = (
        config["score_zero"]
    )

    with pytest.raises(ValueError):

        normalize_kpi(10, config)


# ============================================================
# 4. TEST INDEPENDENT NORMALIZATION
# ============================================================

@pytest.mark.parametrize(
    "kpi_key",
    list(SCORING_KPIS),
)
def test_independent_normalization(kpi_key):

    config = SCORING_KPIS[kpi_key]

    values = np.linspace(
        min(
            config["score_zero"],
            config["score_hundred"],
        ) - 10,

        max(
            config["score_zero"],
            config["score_hundred"],
        ) + 10,

        21,
    )

    for value in values:

        production = normalize_kpi(
            value,
            config,
        )

        independent = independent_normalization(
            value,
            config,
        )

        assert production == pytest.approx(
            float(independent),
            abs=1e-8,
        )


# ============================================================
# 5. TEST WEIGHTED CONTRIBUTIONS
# ============================================================

@pytest.mark.parametrize(
    "score, weight, expected",
    [
        (100, 10, 10),
        (50, 20, 10),
        (0, 15, 0),
        (75, 12, 9),
        (83.11, 10, 8.311),
        (100, 100, 100),
        (50, 0, 0),
    ],
)
def test_weighted_contribution(
    score,
    weight,
    expected,
):

    assert calculate_weighted_contribution(
        score,
        weight,
    ) == pytest.approx(expected)


def test_missing_weighted_contribution():

    assert pd.isna(
        calculate_weighted_contribution(
            np.nan,
            10,
        )
    )


# ============================================================
# 6. TEST HEALTH CLASSIFICATION
# ============================================================

@pytest.mark.parametrize(
    "score, expected",
    [
        (100, "Excellent"),
        (90, "Excellent"),
        (89.999, "Strong"),
        (80, "Strong"),
        (79.999, "Moderate"),
        (60, "Moderate"),
        (59.999, "Weak"),
        (40, "Weak"),
        (39.999, "Critical"),
        (0, "Critical"),
        (None, "Insufficient Data"),
        (np.nan, "Insufficient Data"),
    ],
)
def test_health_classification(
    score,
    expected,
):

    assert classify_score(score) == expected


@pytest.mark.parametrize(
    "score",
    [-1, 101, np.inf, -np.inf],
)
def test_invalid_health_classification(score):

    with pytest.raises(ValueError):

        classify_score(score)


@pytest.mark.parametrize(
    "score",
    [0, 20, 40, 60, 80, 90, 100],
)
def test_independent_classification(score):

    from decimal import Decimal

    assert classify_score(score) == (
        independent_classification(
            Decimal(str(score))
        )
    )


# ============================================================
# 7. TEST HISTORICAL MISSING VALUES
# ============================================================

@pytest.mark.parametrize(
    "kpi_key",
    list(HISTORICAL_SCORING_KPIS),
)
def test_first_year_historical_missing(kpi_key):

    assert get_expected_missing_reason(
        kpi_key,
        2021,
    ) is not None


@pytest.mark.parametrize(
    "kpi_key",
    list(HISTORICAL_SCORING_KPIS),
)
def test_later_year_historical_available(kpi_key):

    assert get_expected_missing_reason(
        kpi_key,
        2022,
    ) is None


def test_nonhistorical_first_year_available():

    assert get_expected_missing_reason(
        "current_ratio",
        2021,
    ) is None


# ============================================================
# 8. TEST CATEGORY SCORE CALCULATIONS
# ============================================================

def create_category_data(scores, weights):

    return pd.DataFrame({

        "normalized_score": scores,

        "configured_weight": weights,
    })


def test_complete_growth_category():

    group = create_category_data(
        [80, 60],
        [10, 5],
    )

    result = calculate_category_score(
        group,
        "Growth",
    )

    assert result["category_score"] == (
        pytest.approx(73.3333333333)
    )

    assert result["weighted_points"] == (
        pytest.approx(11)
    )

    assert result["coverage_pct"] == 100

    assert result["category_status"] == "Complete"


def test_partial_growth_category():

    group = create_category_data(
        [80, np.nan],
        [10, 5],
    )

    result = calculate_category_score(
        group,
        "Growth",
    )

    assert result["category_score"] == 80

    assert result["weighted_points"] == (
        pytest.approx(12)
    )

    assert result["coverage_pct"] == (
        pytest.approx(66.6666666667)
    )

    assert result["category_status"] == "Partial"


def test_insufficient_growth_category():

    group = create_category_data(
        [np.nan, 60],
        [10, 5],
    )

    result = calculate_category_score(
        group,
        "Growth",
    )

    assert pd.isna(result["category_score"])

    assert pd.isna(result["weighted_points"])

    assert result["category_status"] == (
        "Insufficient Data"
    )


def test_entire_category_missing():

    group = create_category_data(
        [np.nan, np.nan],
        [10, 5],
    )

    result = calculate_category_score(
        group,
        "Growth",
    )

    assert result["coverage_pct"] == 0

    assert pd.isna(result["category_score"])


def test_zero_score_is_not_missing():

    group = create_category_data(
        [0, 0],
        [10, 5],
    )

    result = calculate_category_score(
        group,
        "Growth",
    )

    assert result["category_score"] == 0

    assert result["coverage_pct"] == 100

    assert result["category_status"] == "Complete"


def test_exact_minimum_category_coverage():

    group = create_category_data(
        [80, np.nan],
        [10, 10],
    )

    result = calculate_category_score(
        group,
        "Profitability",
    )

    assert result["coverage_pct"] == 50

    assert result["category_score"] == 80

    assert result["category_status"] == "Partial"


# ============================================================
# 9. TEST HISTORICAL SCORE TRENDS
# ============================================================

def create_health_record(
    ticker,
    year,
    score,
    status="Complete",
):

    return {

        "ticker": ticker,

        "company_name": COMPANIES[ticker],

        "fiscal_year": year,

        "fiscal_year_end": f"{year}-12-31",

        "financial_health_score": score,

        "health_classification":
            classify_score(score),

        "coverage_pct":
            100 if status == "Complete" else 63,

        "score_status": status,

        "financial_data_status":
            "Conditional Pass",
    }


@pytest.mark.parametrize(
    "previous, current, expected_trend",
    [
        (60, 70, "Improving"),
        (70, 60, "Deteriorating"),
        (70, 70, "Stable"),
    ],
)
def test_historical_trend(
    previous,
    current,
    expected_trend,
):

    data = pd.DataFrame([

        create_health_record(
            "GOOGL", 2022, previous
        ),

        create_health_record(
            "GOOGL", 2023, current
        ),
    ])

    result = generate_score_trends(data)

    latest = result.iloc[1]

    assert latest["trend"] == expected_trend

    assert latest["score_change_points"] == (
        pytest.approx(current - previous)
    )


def test_missing_previous_score():

    data = pd.DataFrame([

        create_health_record(
            "GOOGL",
            2021,
            np.nan,
            "Insufficient Data",
        ),

        create_health_record(
            "GOOGL",
            2022,
            75,
        ),
    ])

    result = generate_score_trends(data)

    assert result.iloc[1]["trend"] == (
        "Not Comparable"
    )

    assert pd.isna(
        result.iloc[1]["score_change_points"]
    )


def test_nonconsecutive_years():

    data = pd.DataFrame([

        create_health_record(
            "GOOGL", 2022, 70
        ),

        create_health_record(
            "GOOGL", 2024, 80
        ),
    ])

    result = generate_score_trends(data)

    assert result.iloc[1]["trend"] == (
        "Not Comparable"
    )


def test_partial_score_not_comparable():

    data = pd.DataFrame([

        create_health_record(
            "GOOGL", 2022, 70
        ),

        create_health_record(
            "GOOGL", 2023, 80, "Partial"
        ),
    ])

    result = generate_score_trends(data)

    assert result.iloc[1]["trend"] == (
        "Not Comparable"
    )


# ============================================================
# 10. TEST PEER RANKINGS
# ============================================================

def create_peer_data(scores):

    from scoring_config import MODEL_VERSION

    data = pd.DataFrame([

        create_health_record(
            ticker,
            2025,
            score,
        )

        for ticker, score in scores.items()
    ])

    data["model_version"] = MODEL_VERSION

    return data


def test_peer_ranking_order():

    data = create_peer_data({

        "AAPL": 60,

        "GOOGL": 85,

        "MSFT": 75,
    })

    result = generate_peer_rankings(data)

    assert result["ticker"].tolist() == [
        "GOOGL", "MSFT", "AAPL"
    ]

    assert result["peer_rank"].tolist() == [
        1, 2, 3
    ]


def test_peer_ranking_ties():

    data = create_peer_data({

        "AAPL": 60,

        "GOOGL": 85,

        "MSFT": 85,
    })

    result = generate_peer_rankings(data)

    assert result["peer_rank"].tolist() == [
        1, 1, 3
    ]


def test_incomplete_peer_group():

    data = create_peer_data({

        "AAPL": 60,

        "GOOGL": 85,
    })

    result = generate_peer_rankings(data)

    assert result["peer_rank"].isna().all()


def test_missing_peer_score():

    data = create_peer_data({

        "AAPL": np.nan,

        "GOOGL": 85,

        "MSFT": 75,
    })

    result = generate_peer_rankings(data)

    assert result["peer_rank"].isna().all()


# ============================================================
# 11. TEST SENSITIVITY ANALYSIS
# ============================================================

def test_scenario_configuration():

    validate_scenarios()


def test_scenario_count():

    assert len(SCENARIOS) == 5


@pytest.mark.parametrize(
    "scenario",
    list(SCENARIOS),
)
def test_scenario_weight_total(scenario):

    assert sum(
        SCENARIOS[scenario].values()
    ) == pytest.approx(100)


@pytest.mark.parametrize(
    "scenario",
    list(SCENARIOS),
)
@pytest.mark.parametrize(
    "uniform_score",
    [0, 50, 100],
)
def test_uniform_category_scores(
    scenario,
    uniform_score,
):

    scores = {

        category: uniform_score

        for category in CATEGORY_WEIGHTS
    }

    result = calculate_scenario_score(
        scores,
        SCENARIOS[scenario],
    )

    assert result == pytest.approx(
        uniform_score
    )


def test_missing_sensitivity_category():

    scores = {

        category: 75

        for category in CATEGORY_WEIGHTS
    }

    scores["Growth"] = np.nan

    result = calculate_scenario_score(
        scores,
        SCENARIOS["Baseline"],
    )

    assert pd.isna(result)


def test_invalid_sensitivity_category():

    scores = {

        category: 75

        for category in CATEGORY_WEIGHTS
    }

    scores.pop("Growth")

    with pytest.raises(ValueError):

        calculate_scenario_score(
            scores,
            SCENARIOS["Baseline"],
        )


@pytest.mark.parametrize(
    "invalid_score",
    [-1, 101, np.inf],
)
def test_invalid_sensitivity_score(
    invalid_score,
):

    scores = {

        category: 75

        for category in CATEGORY_WEIGHTS
    }

    scores["Growth"] = invalid_score

    with pytest.raises(ValueError):

        calculate_scenario_score(
            scores,
            SCENARIOS["Baseline"],
        )


# ============================================================
# 12. REGRESSION TESTS
# ============================================================

@pytest.mark.parametrize(
    "ticker, expected",
    [
        ("AAPL", 61.03),
        ("GOOGL", 83.10),
        ("MSFT", 73.47),
    ],
)
def test_fy2025_baseline_regression(
    ticker,
    expected,
):

    path = (
        BASE_DIR
        / "data"
        / "scoring"
        / "financial_health_scores.csv"
    )

    data = pd.read_csv(path)

    row = data[

        data["ticker"].eq(ticker)

        & data["fiscal_year"].eq(2025)

    ].iloc[0]

    assert row["financial_health_score"] == (
        pytest.approx(expected, abs=0.005001)
    )


def test_generated_health_score_count():

    path = (
        BASE_DIR
        / "data"
        / "scoring"
        / "financial_health_scores.csv"
    )

    data = pd.read_csv(path)

    assert len(data) == 15

    assert data[
        "financial_health_score"
    ].notna().sum() == 12


def test_generated_scenario_score_count():

    path = (
        BASE_DIR
        / "data"
        / "scoring"
        / "score_sensitivity_results.csv"
    )

    data = pd.read_csv(path)

    assert len(data) == 75

    assert data[
        "scenario_score"
    ].notna().sum() == 60


def test_independent_validation_report():

    path = (
        BASE_DIR
        / "data"
        / "scoring"
        / "health_score_validation_report.csv"
    )

    data = pd.read_csv(path)

    assert len(data) == 5314

    assert data["status"].eq("FAIL").sum() == 0

    assert data["status"].eq("WARNING").sum() == 5


def test_fy2025_scenario_ranking_stability():

    path = (
        BASE_DIR
        / "data"
        / "scoring"
        / "sensitivity_peer_rankings.csv"
    )

    data = pd.read_csv(path)

    latest = data[
        data["fiscal_year"].eq(2025)
    ]

    assert len(latest) == 15

    assert latest["rank_change"].eq(0).all()
