
"""
Project: Financial Health & Early Warning System
File: scoring_config.py

Purpose:
    Define financial health scoring methodology,
    KPI weights, normalization thresholds,
    classifications and data quality safeguards.
"""

import math
from collections import Counter, defaultdict

from kpi_config import (
    COMPANIES,
    START_YEAR,
    END_YEAR,
    KPI_DEFINITIONS,
    KPI_CATEGORIES,
    DEBT_SENSITIVE_KPIS,
)


# ============================================================
# 1. MODEL CONFIGURATION
# ============================================================

MODEL_NAME = "Financial Health Scoring Model"

MODEL_VERSION = "1.0.0"

MIN_SCORE = 0.0

MAX_SCORE = 100.0

EXPECTED_KPI_COUNT = 12

DISPLAY_DECIMALS = 2

MINIMUM_WEIGHT_COVERAGE = 0.80

MINIMUM_CATEGORY_COVERAGE = 0.50

WEIGHT_TOLERANCE = 1e-9

CATEGORY_WEIGHTS = {
    "Growth": 15.0,
    "Profitability": 20.0,
    "Liquidity": 20.0,
    "Solvency": 15.0,
    "Efficiency": 10.0,
    "Cash Flow": 20.0,
}


# ============================================================
# 2. KPI SCORING DEFINITION
# ============================================================

def define_scoring_kpi(
    category,
    weight,
    direction,
    score_zero,
    score_fifty,
    score_hundred,
    rationale,
):

    return {
        "category": category,
        "weight": float(weight),
        "direction": direction,
        "score_zero": float(score_zero),
        "score_fifty": float(score_fifty),
        "score_hundred": float(score_hundred),
        "rationale": rationale,
    }


# ============================================================
# 3. GROWTH SCORING
# ============================================================

GROWTH_SCORING = {

    "revenue_growth_yoy": define_scoring_kpi(
        category="Growth",
        weight=10,
        direction="higher",
        score_zero=-10,
        score_fifty=5,
        score_hundred=20,
        rationale=(
            "Measures annual revenue expansion "
            "or contraction."
        ),
    ),

    "operating_income_growth_yoy": define_scoring_kpi(
        category="Growth",
        weight=5,
        direction="higher",
        score_zero=-15,
        score_fifty=5,
        score_hundred=25,
        rationale=(
            "Measures growth in core operating earnings."
        ),
    ),
}


# ============================================================
# 4. PROFITABILITY SCORING
# ============================================================

PROFITABILITY_SCORING = {

    "operating_profit_margin": define_scoring_kpi(
        category="Profitability",
        weight=12,
        direction="higher",
        score_zero=0,
        score_fifty=15,
        score_hundred=35,
        rationale=(
            "Measures profitability from core operations."
        ),
    ),

    "return_on_assets": define_scoring_kpi(
        category="Profitability",
        weight=8,
        direction="higher",
        score_zero=0,
        score_fifty=10,
        score_hundred=25,
        rationale=(
            "Measures earnings relative to average assets."
        ),
    ),
}


# ============================================================
# 5. LIQUIDITY SCORING
# ============================================================

LIQUIDITY_SCORING = {

    "current_ratio": define_scoring_kpi(
        category="Liquidity",
        weight=12,
        direction="higher",
        score_zero=0.5,
        score_fifty=1.0,
        score_hundred=2.0,
        rationale=(
            "Measures current asset coverage "
            "of current liabilities."
        ),
    ),

    "cash_ratio": define_scoring_kpi(
        category="Liquidity",
        weight=8,
        direction="higher",
        score_zero=0,
        score_fifty=0.25,
        score_hundred=1.0,
        rationale=(
            "Measures immediate cash coverage "
            "of current liabilities."
        ),
    ),
}


# ============================================================
# 6. SOLVENCY SCORING
# ============================================================

SOLVENCY_SCORING = {

    "liabilities_to_assets_ratio": define_scoring_kpi(
        category="Solvency",
        weight=15,
        direction="lower",
        score_zero=100,
        score_fifty=60,
        score_hundred=30,
        rationale=(
            "Measures the proportion of assets "
            "financed by total liabilities."
        ),
    ),
}


# ============================================================
# 7. EFFICIENCY SCORING
# ============================================================

EFFICIENCY_SCORING = {

    "asset_turnover_ratio": define_scoring_kpi(
        category="Efficiency",
        weight=10,
        direction="higher",
        score_zero=0.1,
        score_fifty=0.6,
        score_hundred=1.5,
        rationale=(
            "Measures revenue generation relative "
            "to average assets."
        ),
    ),
}


# ============================================================
# 8. CASH FLOW SCORING
# ============================================================

CASH_FLOW_SCORING = {

    "free_cash_flow_margin": define_scoring_kpi(
        category="Cash Flow",
        weight=8,
        direction="higher",
        score_zero=-10,
        score_fifty=10,
        score_hundred=30,
        rationale=(
            "Measures free cash flow generated "
            "per unit of revenue."
        ),
    ),

    "operating_cash_flow_margin": define_scoring_kpi(
    category="Cash Flow",
    weight=5,
    direction="higher",
    score_zero=0,
    score_fifty=15,
    score_hundred=35,
    rationale=(
        "Measures operating cash flow generated "
        "per unit of revenue."
    ),
),

    "free_cash_flow_growth": define_scoring_kpi(
        category="Cash Flow",
        weight=4,
        direction="higher",
        score_zero=-20,
        score_fifty=5,
        score_hundred=30,
        rationale=(
            "Measures annual improvement or deterioration "
            "in free cash flow."
        ),
    ),

    "cash_conversion_ratio": define_scoring_kpi(
        category="Cash Flow",
        weight=3,
        direction="higher",
        score_zero=0,
        score_fifty=0.8,
        score_hundred=1.5,
        rationale=(
            "Measures operating cash flow "
            "relative to net income."
        ),
    ),
}


# ============================================================
# 9. COMBINED SCORING CONFIGURATION
# ============================================================

SCORING_KPIS = {
    **GROWTH_SCORING,
    **PROFITABILITY_SCORING,
    **LIQUIDITY_SCORING,
    **SOLVENCY_SCORING,
    **EFFICIENCY_SCORING,
    **CASH_FLOW_SCORING,
}

SCORING_KPI_COLUMNS = tuple(SCORING_KPIS.keys())

HISTORICAL_SCORING_KPIS = tuple(
    key
    for key in SCORING_KPI_COLUMNS
    if KPI_DEFINITIONS[key]["requires_previous_year"]
)

EXCLUDED_DEBT_KPIS = tuple(DEBT_SENSITIVE_KPIS)


# ============================================================
# 10. FINANCIAL HEALTH CLASSIFICATIONS
# ============================================================

HEALTH_CLASSIFICATIONS = (
    (90.0, "Excellent"),
    (80.0, "Strong"),
    (60.0, "Moderate"),
    (40.0, "Weak"),
    (0.0, "Critical"),
)

UNAVAILABLE_CLASSIFICATION = "Insufficient Data"


def classify_score(score):

    if score is None:

        return UNAVAILABLE_CLASSIFICATION

    score = float(score)

    if math.isnan(score):

        return UNAVAILABLE_CLASSIFICATION

    if not math.isfinite(score):

        raise ValueError(
            "Financial health score must be finite."
        )

    if not MIN_SCORE <= score <= MAX_SCORE:

        raise ValueError(
            "Financial health score must be between 0 and 100."
        )

    for minimum_score, classification in HEALTH_CLASSIFICATIONS:

        if score >= minimum_score:

            return classification

    return UNAVAILABLE_CLASSIFICATION


# ============================================================
# 11. DATA QUALITY AND MISSING VALUE RULES
# ============================================================

DATA_QUALITY_RULES = {

    "missing_values": (
        "Missing financial KPI values must not "
        "be replaced with zero."
    ),

    "minimum_weight_coverage": (
        "At least 80 percent of configured KPI weight "
        "must be available before assigning an overall score."
    ),

    "minimum_category_coverage": (
        "At least 50 percent of each category's weight "
        "must be available before assigning an overall score."
    ),

    "missing_category": (
        "An entirely unavailable financial category "
        "prevents overall score publication."
    ),

    "partial_coverage": (
        "Eligible partial category scores are normalized "
        "using available KPI weights and flagged as partial."
    ),

    "historical_data": (
        "Historical metrics require the immediately "
        "preceding fiscal year."
    ),

    "debt_sensitive_metrics": (
        "Unverified debt-sensitive KPIs are excluded "
        "from this scoring model."
    ),

    "source_warnings": (
        "Existing financial source warnings must remain "
        "visible alongside the calculated score."
    ),

    "validation_failures": (
        "Failed source validation checks prevent scoring."
    ),

    "future_data_leakage": (
        "Scoring must not use future fiscal year "
        "financial values."
    ),

    "precision": (
        "Use full precision for calculations and "
        "classification. Round only for display."
    ),

    "model_limitations": (
        "Thresholds and weights are illustrative, "
        "not statistically calibrated credit risk standards."
    ),
}


# ============================================================
# 12. CONFIGURATION VALIDATION
# ============================================================

def validate_scoring_configuration():

    if len(SCORING_KPIS) != EXPECTED_KPI_COUNT:

        raise ValueError(
            "Unexpected scoring KPI count."
        )

    if set(CATEGORY_WEIGHTS) != set(KPI_CATEGORIES):

        raise ValueError(
            "Scoring category mismatch."
        )

    total_category_weight = sum(
        CATEGORY_WEIGHTS.values()
    )

    if not math.isclose(
        total_category_weight,
        100.0,
        rel_tol=0,
        abs_tol=WEIGHT_TOLERANCE,
    ):

        raise ValueError(
            "Category weights must total 100."
        )

    category_totals = defaultdict(float)

    category_counts = Counter()

    for key, config in SCORING_KPIS.items():

        if key not in KPI_DEFINITIONS:

            raise ValueError(
                f"Unknown scoring KPI: {key}"
            )

        if key in DEBT_SENSITIVE_KPIS:

            raise ValueError(
                f"Unverified debt KPI selected: {key}"
            )

        category = config["category"]

        weight = config["weight"]

        direction = config["direction"]

        zero = config["score_zero"]

        fifty = config["score_fifty"]

        hundred = config["score_hundred"]

        if category not in CATEGORY_WEIGHTS:

            raise ValueError(
                f"Invalid category: {category}"
            )

        if category != KPI_DEFINITIONS[key]["category"]:

            raise ValueError(
                f"KPI category mismatch: {key}"
            )

        if not all(
            math.isfinite(value)
            for value in (weight, zero, fifty, hundred)
        ):

            raise ValueError(
                f"Non-finite scoring configuration: {key}"
            )

        if weight <= 0:

            raise ValueError(
                f"Invalid KPI weight: {key}"
            )

        if direction not in {"higher", "lower"}:

            raise ValueError(
                f"Invalid scoring direction: {key}"
            )

        if direction == "higher":

            if not zero < fifty < hundred:

                raise ValueError(
                    f"Invalid increasing thresholds: {key}"
                )

        if direction == "lower":

            if not zero > fifty > hundred:

                raise ValueError(
                    f"Invalid decreasing thresholds: {key}"
                )

        category_totals[category] += weight

        category_counts[category] += 1

    for category, expected_weight in CATEGORY_WEIGHTS.items():

        actual_weight = category_totals[category]

        if not math.isclose(
            actual_weight,
            expected_weight,
            rel_tol=0,
            abs_tol=WEIGHT_TOLERANCE,
        ):

            raise ValueError(
                f"Category weight mismatch: {category}"
            )

    total_kpi_weight = sum(
        config["weight"]
        for config in SCORING_KPIS.values()
    )

    if not math.isclose(
        total_kpi_weight,
        100.0,
        rel_tol=0,
        abs_tol=WEIGHT_TOLERANCE,
    ):

        raise ValueError(
            "Total KPI weights must equal 100."
        )

    if not 0 < MINIMUM_WEIGHT_COVERAGE <= 1:

        raise ValueError(
            "Invalid minimum overall coverage."
        )

    if not 0 < MINIMUM_CATEGORY_COVERAGE <= 1:

        raise ValueError(
            "Invalid minimum category coverage."
        )

    classification_thresholds = [
        threshold
        for threshold, _ in HEALTH_CLASSIFICATIONS
    ]

    if classification_thresholds != sorted(
        classification_thresholds,
        reverse=True,
    ):

        raise ValueError(
            "Classification thresholds are not descending."
        )

    if len(set(classification_thresholds)) != len(
        classification_thresholds
    ):

        raise ValueError(
            "Duplicate classification thresholds."
        )

    if classification_thresholds[-1] != MIN_SCORE:

        raise ValueError(
            "Classification must cover minimum score."
        )

    if classification_thresholds[0] > MAX_SCORE:

        raise ValueError(
            "Classification exceeds maximum score."
        )

    return category_counts, category_totals


# ============================================================
# 13. DISPLAY CONFIGURATION SUMMARY
# ============================================================

def display_configuration():

    category_counts, category_totals = (
        validate_scoring_configuration()
    )

    print("=" * 75)

    print("FINANCIAL HEALTH SCORING CONFIGURATION")

    print("=" * 75)

    print(f"Model name              : {MODEL_NAME}")

    print(f"Model version           : {MODEL_VERSION}")

    print(f"Companies               : {len(COMPANIES)}")

    print(f"Fiscal years            : {START_YEAR}-{END_YEAR}")

    print(f"Financial categories    : {len(CATEGORY_WEIGHTS)}")

    print(f"Selected scoring KPIs   : {len(SCORING_KPIS)}")

    print(f"Historical scoring KPIs : {len(HISTORICAL_SCORING_KPIS)}")

    print(f"Excluded debt KPIs      : {len(EXCLUDED_DEBT_KPIS)}")

    print(f"Minimum score           : {MIN_SCORE:.0f}")

    print(f"Maximum score           : {MAX_SCORE:.0f}")

    print(
        f"Minimum overall coverage: "
        f"{MINIMUM_WEIGHT_COVERAGE:.0%}"
    )

    print(
        f"Minimum category coverage: "
        f"{MINIMUM_CATEGORY_COVERAGE:.0%}"
    )

    print("\nCATEGORY WEIGHT ALLOCATION")

    print("-" * 75)

    for category in CATEGORY_WEIGHTS:

        print(
            f"{category:<20}"
            f"KPIs: {category_counts[category]:<3}"
            f"Weight: {category_totals[category]:>6.2f}%"
        )

    print("-" * 75)

    print(
        f"Total weight: "
        f"{sum(category_totals.values()):.2f}%"
    )

    print("\nSELECTED SCORING KPIs")

    print("-" * 75)

    for index, (key, config) in enumerate(
        SCORING_KPIS.items(),
        start=1,
    ):

        print(
            f"{index:02d}. "
            f"{key:<35}"
            f"{config['weight']:>6.2f}%"
        )

    print("\nEXCLUDED DEBT-SENSITIVE KPIs")

    print("-" * 75)

    for key in EXCLUDED_DEBT_KPIS:

        print(f"- {key}")

    print("\nFINANCIAL HEALTH CLASSIFICATIONS")

    print("-" * 75)

    for score in [100, 90, 80, 60, 40, 0]:

        print(
            f"Score {score:>3}: "
            f"{classify_score(score)}"
        )

    print("\nDATA QUALITY RULES")

    print("-" * 75)

    print(
        f"Configured quality rules: "
        f"{len(DATA_QUALITY_RULES)}"
    )

    print("\nConfiguration validation: PASSED")

    print("=" * 75)


if __name__ == "__main__":

    display_configuration()
