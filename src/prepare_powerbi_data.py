
"""
Power BI Source Dataset Preparation.

Financial Health Early Warning System
Phase 10 - Power BI Dashboard Development

Responsibilities:
- Prepare dimension tables.
- Prepare financial fact tables.
- Transform wide KPI datasets into long format.
- Validate primary and foreign keys.
- Validate expected record counts.
- Preserve source data quality warnings.
- Export Power BI-ready CSV datasets.
- Generate a dataset manifest.
"""

from pathlib import Path
import pandas as pd

from kpi_config import KPI_DEFINITIONS
from warning_config import WARNING_RULES


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"

OUTPUT_DIR = DATA_DIR / "powerbi"

COMPANIES = {
    "MSFT": "Microsoft",
    "AAPL": "Apple",
    "GOOGL": "Alphabet",
}

FISCAL_YEARS = list(range(2021, 2026))

SCENARIO_IDS = [
    f"ST{i:03d}"
    for i in range(16)
]

EXPECTED_COMPANY_COUNT = 3

EXPECTED_YEAR_COUNT = 5

EXPECTED_SCENARIO_COUNT = 16

EXPECTED_KPI_COUNT = 30

EXPECTED_WARNING_RULE_COUNT = 17

VALIDATION_RESULTS = []

TABLES = {}

TABLE_METADATA = {}


# ==================================================
# 2. SOURCE DATA CONFIGURATION
# ==================================================

SOURCE_FILES = {
    "financials":
        "processed/annual_financial_data.csv",

    "financial_kpis":
        "kpi/financial_kpis.csv",

    "health_scores":
        "scoring/financial_health_scores.csv",

    "category_scores":
        "scoring/category_health_scores.csv",

    "warning_evaluations":
        "warnings/financial_warning_evaluations.csv",

    "risk_profiles":
        "warnings/company_risk_profiles.csv",

    "persistent_risks":
        "warnings/persistent_financial_risks.csv",

    "management_actions":
        "warnings/consolidated_management_actions.csv",

    "data_quality":
        "processed/financial_data_quality_notes.csv",

    "scenarios":
        "stress_testing/stress_scenario_dictionary.csv",

    "stress_financials":
        "stress_testing/stressed_financial_statements.csv",

    "stress_kpis":
        "stress_testing/stressed_financial_kpis.csv",

    "stress_health":
        "stress_testing/stressed_financial_health_scores.csv",

    "stress_warnings":
        "stress_testing/stress_warning_evaluations.csv",

    "stress_risk":
        "stress_testing/stress_scenario_risk_profiles.csv",

    "stress_break_even":
        "stress_testing/stress_break_even_results.csv",

    "stress_resilience":
        "stress_testing/stress_financial_resilience_scores.csv",

    "stress_rankings":
        "stress_testing/stress_resilience_peer_rankings.csv",

    "stress_actions":
        "stress_testing/stress_consolidated_management_actions.csv",
}


# ==================================================
# 3. VALIDATION HELPERS
# ==================================================

def record_validation(
    table_name,
    check_name,
    passed,
    details,
):

    VALIDATION_RESULTS.append({
        "table_name": table_name,
        "validation_check": check_name,
        "status": "PASS" if passed else "FAIL",
        "details": details,
    })


def require_columns(data, columns, table_name):

    missing = [
        column
        for column in columns
        if column not in data.columns
    ]

    if missing:

        raise ValueError(
            f"{table_name}: Missing columns: {missing}"
        )


def validate_row_count(
    data,
    expected,
    table_name,
):

    actual = len(data)

    record_validation(
        table_name,
        "Expected record count",
        actual == expected,
        f"Expected={expected}; Actual={actual}",
    )


def validate_primary_key(
    data,
    columns,
    table_name,
):

    require_columns(
        data,
        columns,
        table_name,
    )

    null_count = int(
        data[columns]
        .isna()
        .any(axis=1)
        .sum()
    )

    duplicate_count = int(
        data.duplicated(columns).sum()
    )

    record_validation(
        table_name,
        "Primary key completeness",
        null_count == 0,
        f"Null key rows: {null_count}",
    )

    record_validation(
        table_name,
        "Primary key uniqueness",
        duplicate_count == 0,
        f"Duplicate keys: {duplicate_count}",
    )


def validate_foreign_key(
    fact,
    fact_column,
    dimension,
    dimension_column,
    table_name,
):

    require_columns(
        fact,
        [fact_column],
        table_name,
    )

    allowed = set(
        dimension[dimension_column].dropna()
    )

    actual = set(
        fact[fact_column].dropna()
    )

    invalid = actual - allowed

    null_count = int(
        fact[fact_column].isna().sum()
    )

    record_validation(
        table_name,
        f"Foreign key: {fact_column}",
        len(invalid) == 0 and null_count == 0,
        (
            f"Invalid keys: {sorted(map(str, invalid))}; "
            f"Null keys: {null_count}"
        ),
    )


def validate_expected_keys(
    data,
    columns,
    expected_keys,
    table_name,
):

    require_columns(
        data,
        columns,
        table_name,
    )

    actual_keys = set(
        data[columns].itertuples(
            index=False,
            name=None,
        )
    )

    missing = expected_keys - actual_keys

    unexpected = actual_keys - expected_keys

    record_validation(
        table_name,
        "Expected key coverage",
        not missing and not unexpected,
        (
            f"Missing keys: {len(missing)}; "
            f"Unexpected keys: {len(unexpected)}"
        ),
    )


# ==================================================
# 4. LOAD SOURCE REPORTS
# ==================================================

def load_sources():

    sources = {}

    print("\nLOADING SOURCE REPORTS")
    print("-" * 75)

    for source_name, relative_path in SOURCE_FILES.items():

        path = DATA_DIR / relative_path

        if not path.exists():

            raise FileNotFoundError(
                f"Required source missing: {relative_path}"
            )

        data = pd.read_csv(path)

        sources[source_name] = data

        print(
            f"{source_name:<35}"
            f"{len(data):>8,} records"
        )

    return sources


# ==================================================
# 5. REGISTER POWER BI TABLES
# ==================================================

def register_table(
    name,
    data,
    table_type,
    grain,
    primary_key,
    source,
):

    if name in TABLES:

        raise ValueError(
            f"Table already registered: {name}"
        )

    data = data.copy()

    validate_primary_key(
        data,
        primary_key,
        name,
    )

    TABLES[name] = data

    TABLE_METADATA[name] = {
        "table_name": name,
        "table_type": table_type,
        "grain": grain,
        "primary_key": ", ".join(primary_key),
        "source": source,
    }


# ==================================================
# 6. CREATE DIMENSION TABLES
# ==================================================

def create_dimensions(sources):

    # Company dimension
    dim_company = pd.DataFrame([
        {
            "ticker": ticker,
            "company_name": company,
            "currency": "USD",
        }
        for ticker, company in COMPANIES.items()
    ])

    register_table(
        "DimCompany",
        dim_company,
        "Dimension",
        "One row per company",
        ["ticker"],
        "Project company configuration",
    )

    validate_row_count(
        dim_company,
        EXPECTED_COMPANY_COUNT,
        "DimCompany",
    )

    # Fiscal year dimension
    dim_year = pd.DataFrame({
        "fiscal_year": FISCAL_YEARS,
        "fiscal_year_label": [
            f"FY{year}"
            for year in FISCAL_YEARS
        ],
        "year_sort_order": FISCAL_YEARS,
    })

    register_table(
        "DimFiscalYear",
        dim_year,
        "Dimension",
        "One row per fiscal year",
        ["fiscal_year"],
        "Project fiscal year configuration",
    )

    validate_row_count(
        dim_year,
        EXPECTED_YEAR_COUNT,
        "DimFiscalYear",
    )

    # Stress scenario dimension
    dim_scenario = sources["scenarios"].copy()

    require_columns(
        dim_scenario,
        ["scenario_id"],
        "DimScenario",
    )

    dim_scenario["scenario_sort_order"] = (
        dim_scenario["scenario_id"]
        .str.replace("ST", "", regex=False)
        .astype(int)
    )

    dim_scenario = dim_scenario.sort_values(
        "scenario_sort_order"
    )

    register_table(
        "DimScenario",
        dim_scenario,
        "Dimension",
        "One row per stress scenario",
        ["scenario_id"],
        SOURCE_FILES["scenarios"],
    )

    validate_row_count(
        dim_scenario,
        EXPECTED_SCENARIO_COUNT,
        "DimScenario",
    )

    validate_expected_keys(
        dim_scenario,
        ["scenario_id"],
        {(scenario,) for scenario in SCENARIO_IDS},
        "DimScenario",
    )

    # Financial KPI dimension
    kpi_rows = []

    for sort_order, (key, definition) in enumerate(
        KPI_DEFINITIONS.items(),
        start=1,
    ):

        kpi_rows.append({
            "kpi_key": key,
            "kpi_name": definition["name"],
            "kpi_category": definition["category"],
            "unit": definition["unit"],
            "formula": definition["formula"],
            "interpretation": definition["interpretation"],
            "direction": definition["direction"],
            "requires_previous_year":
                definition["requires_previous_year"],
            "debt_sensitive":
                definition["debt_sensitive"],
            "kpi_sort_order": sort_order,
        })

    dim_kpi = pd.DataFrame(kpi_rows)

    register_table(
        "DimKPI",
        dim_kpi,
        "Dimension",
        "One row per financial KPI",
        ["kpi_key"],
        "src/kpi_config.py",
    )

    validate_row_count(
        dim_kpi,
        EXPECTED_KPI_COUNT,
        "DimKPI",
    )

    # Early warning rule dimension
    warning_rows = []

    for sort_order, (rule_id, rule) in enumerate(
        WARNING_RULES.items(),
        start=1,
    ):

        warning_rows.append({
            "rule_id": rule_id,
            "rule_name": rule["name"],
            "risk_category": rule["category"],
            "metric": rule["metric"],
            "comparison_type": rule["comparison"],
            "operator": rule["operator"],
            "threshold": rule["threshold"],
            "configured_severity": rule["severity"],
            "unit": rule["unit"],
            "description": rule["description"],
            "recommendation": rule["recommendation"],
            "rule_sort_order": sort_order,
        })

    dim_warning = pd.DataFrame(warning_rows)

    register_table(
        "DimWarningRule",
        dim_warning,
        "Dimension",
        "One row per early warning rule",
        ["rule_id"],
        "src/warning_config.py",
    )

    validate_row_count(
        dim_warning,
        EXPECTED_WARNING_RULE_COUNT,
        "DimWarningRule",
    )


# ==================================================
# 7. PREPARE LONG-FORMAT KPI TABLES
# ==================================================

def prepare_kpi_fact(
    data,
    table_name,
    stressed=False,
):

    kpi_columns = list(KPI_DEFINITIONS.keys())

    key_columns = [
        "ticker",
        "fiscal_year",
    ]

    if stressed:

        key_columns.append("scenario_id")

    require_columns(
        data,
        key_columns + kpi_columns,
        table_name,
    )

    quality_columns = [
        column
        for column in [
            "financial_data_status",
            "debt_data_quality_status",
            "source_warning_count",
        ]
        if column in data.columns
    ]

    fact = data.melt(
        id_vars=key_columns + quality_columns,
        value_vars=kpi_columns,
        var_name="kpi_key",
        value_name="kpi_value",
    )

    fact["value_available"] = (
        fact["kpi_value"].notna()
    )

    fact["kpi_value"] = pd.to_numeric(
        fact["kpi_value"],
        errors="raise",
    )

    fact = fact.sort_values(
        key_columns + ["kpi_key"]
    ).reset_index(drop=True)

    return fact


# ==================================================
# 8. CREATE HISTORICAL FACT TABLES
# ==================================================

def create_historical_facts(sources):

    annual_keys = [
        "ticker",
        "fiscal_year",
    ]

    expected_annual_keys = {
        (ticker, year)
        for ticker in COMPANIES
        for year in FISCAL_YEARS
    }

    annual_tables = [
        ("FactFinancials", "financials"),
        ("FactHealthScore", "health_scores"),
        ("FactRiskProfile", "risk_profiles"),
    ]

    for table_name, source_name in annual_tables:

        data = sources[source_name].copy()

        register_table(
            table_name,
            data,
            "Fact",
            "One row per company and fiscal year",
            annual_keys,
            SOURCE_FILES[source_name],
        )

        validate_row_count(
            data,
            15,
            table_name,
        )

        validate_expected_keys(
            data,
            annual_keys,
            expected_annual_keys,
            table_name,
        )

    # Historical financial KPIs
    fact_kpi = prepare_kpi_fact(
        sources["financial_kpis"],
        "FactKPI",
    )

    register_table(
        "FactKPI",
        fact_kpi,
        "Fact",
        "One row per company, fiscal year and KPI",
        annual_keys + ["kpi_key"],
        SOURCE_FILES["financial_kpis"],
    )

    validate_row_count(
        fact_kpi,
        450,
        "FactKPI",
    )

    validate_expected_keys(
        fact_kpi,
        annual_keys + ["kpi_key"],
        {
            (ticker, year, kpi)
            for ticker in COMPANIES
            for year in FISCAL_YEARS
            for kpi in KPI_DEFINITIONS
        },
        "FactKPI",
    )

    # Category-level financial health scores
    fact_category = sources["category_scores"].copy()

    register_table(
        "FactCategoryScore",
        fact_category,
        "Fact",
        "One row per company, year and scoring category",
        annual_keys + ["category"],
        SOURCE_FILES["category_scores"],
    )

    validate_row_count(
        fact_category,
        90,
        "FactCategoryScore",
    )

    # Historical early warning evaluations
    fact_warnings = sources["warning_evaluations"].copy()

    register_table(
        "FactWarnings",
        fact_warnings,
        "Fact",
        "One row per company, year and warning rule",
        annual_keys + ["rule_id"],
        SOURCE_FILES["warning_evaluations"],
    )

    validate_row_count(
        fact_warnings,
        255,
        "FactWarnings",
    )

    validate_expected_keys(
        fact_warnings,
        annual_keys + ["rule_id"],
        {
            (ticker, year, rule_id)
            for ticker in COMPANIES
            for year in FISCAL_YEARS
            for rule_id in WARNING_RULES
        },
        "FactWarnings",
    )

    # Persistent financial risks
    fact_persistent = sources["persistent_risks"].copy()

    register_table(
        "FactPersistentRisk",
        fact_persistent,
        "Fact",
        "One row per persistent company-year warning",
        annual_keys + ["rule_id"],
        SOURCE_FILES["persistent_risks"],
    )

    validate_row_count(
        fact_persistent,
        11,
        "FactPersistentRisk",
    )

    # Historical management recommendations
    fact_actions = sources["management_actions"].copy()

    fact_actions.insert(
        0,
        "action_key",
        [
            f"HA{i:04d}"
            for i in range(1, len(fact_actions) + 1)
        ],
    )

    register_table(
        "FactManagementActions",
        fact_actions,
        "Fact",
        "One row per consolidated historical action",
        ["action_key"],
        SOURCE_FILES["management_actions"],
    )

    validate_row_count(
        fact_actions,
        23,
        "FactManagementActions",
    )

    # Source data quality notes
    fact_quality = sources["data_quality"].copy()

    fact_quality.insert(
        0,
        "quality_note_key",
        [
            f"DQ{i:04d}"
            for i in range(1, len(fact_quality) + 1)
        ],
    )

    register_table(
        "FactDataQuality",
        fact_quality,
        "Fact",
        "One row per source data quality note",
        ["quality_note_key"],
        SOURCE_FILES["data_quality"],
    )

    validate_row_count(
        fact_quality,
        6,
        "FactDataQuality",
    )


# ==================================================
# 9. CREATE STRESS TESTING FACT TABLES
# ==================================================

def create_stress_facts(sources):

    scenario_keys = [
        "ticker",
        "fiscal_year",
        "scenario_id",
    ]

    expected_stress_keys = {
        (ticker, 2025, scenario)
        for ticker in COMPANIES
        for scenario in SCENARIO_IDS
    }

    stress_tables = [
        ("FactStressFinancials", "stress_financials"),
        ("FactStressHealth", "stress_health"),
        ("FactStressRisk", "stress_risk"),
        ("FactStressBreakEven", "stress_break_even"),
        ("FactStressResilience", "stress_resilience"),
        ("FactStressRankings", "stress_rankings"),
    ]

    for table_name, source_name in stress_tables:

        data = sources[source_name].copy()

        register_table(
            table_name,
            data,
            "Fact",
            "One row per company, fiscal year and scenario",
            scenario_keys,
            SOURCE_FILES[source_name],
        )

        validate_row_count(
            data,
            48,
            table_name,
        )

        validate_expected_keys(
            data,
            scenario_keys,
            expected_stress_keys,
            table_name,
        )

    # Stressed financial KPIs
    stress_kpi = prepare_kpi_fact(
        sources["stress_kpis"],
        "FactStressKPI",
        stressed=True,
    )

    register_table(
        "FactStressKPI",
        stress_kpi,
        "Fact",
        "One row per company, year, scenario and KPI",
        scenario_keys + ["kpi_key"],
        SOURCE_FILES["stress_kpis"],
    )

    validate_row_count(
        stress_kpi,
        1440,
        "FactStressKPI",
    )

    validate_expected_keys(
        stress_kpi,
        scenario_keys + ["kpi_key"],
        {
            (ticker, 2025, scenario, kpi)
            for ticker in COMPANIES
            for scenario in SCENARIO_IDS
            for kpi in KPI_DEFINITIONS
        },
        "FactStressKPI",
    )

    # Stressed early warning evaluations
    stress_warnings = sources["stress_warnings"].copy()

    register_table(
        "FactStressWarnings",
        stress_warnings,
        "Fact",
        "One row per company, year, scenario and warning rule",
        scenario_keys + ["rule_id"],
        SOURCE_FILES["stress_warnings"],
    )

    validate_row_count(
        stress_warnings,
        816,
        "FactStressWarnings",
    )

    validate_expected_keys(
        stress_warnings,
        scenario_keys + ["rule_id"],
        {
            (ticker, 2025, scenario, rule_id)
            for ticker in COMPANIES
            for scenario in SCENARIO_IDS
            for rule_id in WARNING_RULES
        },
        "FactStressWarnings",
    )

    # Stress management recommendations
    stress_actions = sources["stress_actions"].copy()

    stress_actions.insert(
        0,
        "action_key",
        [
            f"SA{i:04d}"
            for i in range(1, len(stress_actions) + 1)
        ],
    )

    register_table(
        "FactStressActions",
        stress_actions,
        "Fact",
        "One row per consolidated scenario action",
        ["action_key"],
        SOURCE_FILES["stress_actions"],
    )

    validate_row_count(
        stress_actions,
        146,
        "FactStressActions",
    )


# ==================================================
# 10. VALIDATE TABLE RELATIONSHIPS
# ==================================================

def validate_relationships():

    relationships = []

    dimension_mapping = {
        "ticker": "DimCompany",
        "fiscal_year": "DimFiscalYear",
        "scenario_id": "DimScenario",
        "kpi_key": "DimKPI",
        "rule_id": "DimWarningRule",
    }

    for table_name, data in TABLES.items():

        if not table_name.startswith("Fact"):

            continue

        # Global quality notes can contain ALL or
        # missing company/year values.
        # Keep this table disconnected in Power BI.
        if table_name == "FactDataQuality":

            continue

        for key, dimension_name in dimension_mapping.items():

            if key not in data.columns:

                continue

            validate_foreign_key(
                data,
                key,
                TABLES[dimension_name],
                key,
                table_name,
            )

            relationships.append({
                "dimension_table": dimension_name,
                "dimension_column": key,
                "fact_table": table_name,
                "fact_column": key,
                "cardinality": "One-to-many",
                "cross_filter_direction": "Single",
                "active": True,
            })

    return pd.DataFrame(relationships)


# ==================================================
# 11. VALIDATE FINANCIAL DATA COVERAGE
# ==================================================

def validate_financial_coverage():

    historical_kpis = TABLES["FactKPI"]

    missing_count = int(
        historical_kpis["kpi_value"].isna().sum()
    )

    record_validation(
        "FactKPI",
        "Expected historical KPI missing values",
        missing_count == 39,
        f"Expected=39; Actual={missing_count}",
    )

    stress_kpis = TABLES["FactStressKPI"]

    stress_missing = int(
        stress_kpis["kpi_value"].isna().sum()
    )

    record_validation(
        "FactStressKPI",
        "Stressed KPI completeness",
        stress_missing == 0,
        f"Missing KPI values: {stress_missing}",
    )

    historical_health = TABLES["FactHealthScore"]

    require_columns(
        historical_health,
        ["financial_health_score"],
        "FactHealthScore",
    )

    available_scores = int(
        historical_health[
            "financial_health_score"
        ].notna().sum()
    )

    record_validation(
        "FactHealthScore",
        "Available historical health scores",
        available_scores == 12,
        f"Expected=12; Actual={available_scores}",
    )

    stress_health = TABLES["FactStressHealth"]

    require_columns(
        stress_health,
        ["financial_health_score"],
        "FactStressHealth",
    )

    valid_scores = stress_health[
        "financial_health_score"
    ].between(0, 100).all()

    record_validation(
        "FactStressHealth",
        "Stress health score range",
        bool(valid_scores),
        "All stress health scores must be between 0 and 100",
    )

    # Reconcile baseline stress KPI values with FY2025.
    historical = historical_kpis[
        historical_kpis["fiscal_year"].eq(2025)
    ]

    baseline = stress_kpis[
        stress_kpis["scenario_id"].eq("ST000")
    ]

    merged = historical.merge(
        baseline,
        on=["ticker", "fiscal_year", "kpi_key"],
        suffixes=("_historical", "_baseline"),
        validate="one_to_one",
    )

    historical_values = merged["kpi_value_historical"]

    baseline_values = merged["kpi_value_baseline"]

    tolerance = (
        historical_values.abs() * 1e-9
    ).clip(lower=1e-8)

    mismatches = (
        (historical_values - baseline_values).abs()
        > tolerance
    )

    mismatch_count = int(mismatches.sum())

    complete = (
        historical_values.notna().all()
        and baseline_values.notna().all()
    )

    record_validation(
        "FactStressKPI",
        "Historical and stress baseline reconciliation",
        (
            len(merged) == 90
            and mismatch_count == 0
            and complete
        ),
        (
            f"Compared={len(merged)}; "
            f"Mismatches={mismatch_count}"
        ),
    )


# ==================================================
# 12. GENERATE DATASET MANIFEST
# ==================================================

def create_manifest():

    manifest_rows = []

    for table_name, data in TABLES.items():

        metadata = TABLE_METADATA[table_name]

        manifest_rows.append({
            **metadata,
            "filename": f"{table_name}.csv",
            "row_count": len(data),
            "column_count": len(data.columns),
            "null_cells": int(
                data.isna().sum().sum()
            ),
        })

    return pd.DataFrame(manifest_rows)


# ==================================================
# 13. EXPORT POWER BI DATASETS
# ==================================================

def export_datasets(relationships):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    validation = pd.DataFrame(
        VALIDATION_RESULTS
    )

    validation.to_csv(
        OUTPUT_DIR / "powerbi_validation_report.csv",
        index=False,
    )

    failures = validation[
        validation["status"].eq("FAIL")
    ]

    if not failures.empty:

        print("\nVALIDATION FAILURES")

        print(
            failures.to_string(index=False)
        )

        raise ValueError(
            "Power BI export blocked by validation failures."
        )

    print("\nEXPORTING POWER BI TABLES")
    print("-" * 75)

    for table_name, data in TABLES.items():

        path = OUTPUT_DIR / f"{table_name}.csv"

        data.to_csv(
            path,
            index=False,
            encoding="utf-8-sig",
        )

        print(
            f"{table_name:<35}"
            f"{len(data):>8,} records"
        )

    manifest = create_manifest()

    manifest.to_csv(
        OUTPUT_DIR / "powerbi_dataset_manifest.csv",
        index=False,
    )

    relationships.to_csv(
        OUTPUT_DIR / "powerbi_relationships.csv",
        index=False,
    )

    return validation, manifest


# ==================================================
# 14. DISPLAY FINAL SUMMARY
# ==================================================

def display_summary(
    validation,
    manifest,
    relationships,
):

    dimension_count = int(
        manifest["table_type"]
        .eq("Dimension")
        .sum()
    )

    fact_count = int(
        manifest["table_type"]
        .eq("Fact")
        .sum()
    )

    passed = int(
        validation["status"].eq("PASS").sum()
    )

    failed = int(
        validation["status"].eq("FAIL").sum()
    )

    print("\nPOWER BI DATA MODEL SUMMARY")
    print("-" * 75)

    print(f"Dimension tables: {dimension_count}")

    print(f"Fact tables: {fact_count}")

    print(f"Total model tables: {len(TABLES)}")

    print(
        f"Total dataset records: "
        f"{manifest['row_count'].sum():,}"
    )

    print(
        f"Proposed relationships: "
        f"{len(relationships)}"
    )

    print(f"Validation checks: {len(validation)}")

    print(f"Passed checks: {passed}")

    print(f"Failed checks: {failed}")

    print("\nHISTORICAL KPI COVERAGE")
    print("-" * 75)

    historical_kpi = TABLES["FactKPI"]

    print(f"Total KPI records: {len(historical_kpi)}")

    print(
        "Available KPI values: "
        f"{historical_kpi['kpi_value'].notna().sum()}"
    )

    print(
        "Expected missing KPI values: "
        f"{historical_kpi['kpi_value'].isna().sum()}"
    )

    print("\nSTRESS KPI COVERAGE")
    print("-" * 75)

    stress_kpi = TABLES["FactStressKPI"]

    print(f"Total stressed KPI records: {len(stress_kpi)}")

    print(
        "Available stressed KPI values: "
        f"{stress_kpi['kpi_value'].notna().sum()}"
    )

    print(
        "Missing stressed KPI values: "
        f"{stress_kpi['kpi_value'].isna().sum()}"
    )

    print("\nSUPPORTING REPORTS")
    print("-" * 75)

    print("powerbi_dataset_manifest.csv")

    print("powerbi_relationships.csv")

    print("powerbi_validation_report.csv")

    print("\nOutput directory: data/powerbi")

    print("Source quality notes preserved.")

    print(
        "Historical missing values are preserved, "
        "not replaced with zero."
    )

    print(
        "Stress scenarios are hypothetical, "
        "not predictive forecasts."
    )

    print("\nPower BI dataset preparation: SUCCESSFUL")

    print("=" * 75)


# ==================================================
# 15. MAIN EXECUTION
# ==================================================

def main():

    TABLES.clear()

    TABLE_METADATA.clear()

    VALIDATION_RESULTS.clear()

    print("=" * 75)

    print("POWER BI SOURCE DATASET PREPARATION")

    print("=" * 75)

    sources = load_sources()

    create_dimensions(sources)

    create_historical_facts(sources)

    create_stress_facts(sources)

    relationships = validate_relationships()

    validate_financial_coverage()

    validation, manifest = export_datasets(
        relationships
    )

    display_summary(
        validation,
        manifest,
        relationships,
    )


if __name__ == "__main__":

    main()
