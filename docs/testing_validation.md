
# Testing and Validation Documentation

## Financial Health & Early Warning System

**Author:** Venkatesh Singamsetty

**Version:** 1.0.0

---

## 1. Testing Objectives

The testing framework evaluates financial data integrity, calculation accuracy, database consistency, scoring methodology, warning detection, stress simulations and reporting dataset quality.

The primary objectives are:

- Validate financial statement completeness.
- Verify accounting relationships.
- Ensure financial KPI calculation consistency.
- Validate financial health scoring.
- Verify warning thresholds and classifications.
- Validate hypothetical stress simulations.
- Ensure consistent reporting datasets.
- Identify and document source-quality limitations.

## 2. Testing Technologies

| Technology | Purpose |
|---|---|
| Python | Automated validation |
| Pytest | Unit and functional testing |
| Pandas | Dataset validation |
| SQLite | Database integrity testing |
| Decimal | Independent numerical verification |
| OpenPyXL | Excel workbook validation |
| Power BI | Dashboard and reporting verification |

## 3. Validation Results

| Validation Stage | Total | Passed | Failed | Warnings |
|---|---:|---:|---:|---:|
| Financial Data | 209 | 204 | 0 | 5 |
| SQLite Database | 1217 | 1212 | 0 | 5 |
| Financial KPIs | 1340 | 1335 | 0 | 5 |
| Financial Health Scoring | 5314 | 5309 | 0 | 5 |
| Early Warning System | 10278 | 10273 | 0 | 5 |
| Financial Stress Testing | 8619 | 8614 | 0 | 5 |
| Power BI Dataset | 136 | 136 | 0 | 0 |
| Total | 27113 | 27083 | 0 | 30 |

These are recorded validation results from the development environment.

The 30 warning entries represent repeated reporting of five underlying source-quality issues across six validation stages.

## 4. Automated Test Results

| Test Module | Passed | Failed |
|---|---:|---:|
| Financial KPIs | 95 | 0 |
| Financial Health Scoring | 174 | 0 |
| Financial Early Warnings | 251 | 0 |
| Financial Stress Testing | 633 | 0 |
| Total | 1153 | 0 |

Automated pytest results are counted separately from cumulative validation checks.

## 5. Financial Data Validation

Validation coverage includes:

- Company and fiscal year completeness.
- Financial metric availability.
- Duplicate record detection.
- Fiscal year-end alignment.
- Currency consistency.
- Accounting equation verification.
- Gross profit reconciliation.
- Operating income reconciliation.
- Free cash flow calculation.
- Financial source-quality tracking.

Expected financial statement coverage:

| Metric | Expected |
|---|---:|
| Companies | 3 |
| Fiscal Years | 5 |
| Financial Records | 15 |
| Financial Metrics | 20 |
| Financial Metric Positions | 300 |
| Populated Positions | 300 |

Populated financial values are not necessarily independently verified source values.

## 6. Database Validation

Database validation evaluates:

- Table structure.
- Primary key integrity.
- Foreign key relationships.
- Record counts.
- Financial source reconciliation.
- SQL analytical calculations.
- Data consistency.
- Query output completeness.

| Database Table | Expected Records |
|---|---:|
| companies | 3 |
| income_statements | 15 |
| balance_sheets | 15 |
| cash_flow_statements | 15 |
| data_quality_notes | 6 |
| validation_results | 209 |
| Total | 263 |

## 7. Financial KPI Testing

KPI testing covers:

- Growth calculations.
- Profitability ratios.
- Liquidity ratios.
- Solvency ratios.
- Efficiency ratios.
- Cash flow calculations.
- Missing historical values.
- Invalid denominators.
- Numerical precision.
- Source-quality propagation.

| Metric | Result |
|---|---:|
| Financial KPIs | 30 |
| Total KPI Positions | 450 |
| Available Values | 411 |
| Expected Missing Values | 39 |
| Unexpected Missing Values | 0 |
| Data Coverage | 91.33% |

## 8. Financial Health Scoring Tests

Testing covers:

- KPI normalization.
- Higher-is-better indicators.
- Lower-is-better indicators.
- Score boundaries.
- Category weights.
- KPI weights.
- Missing indicator handling.
- Minimum coverage requirements.
- Financial health classifications.
- Peer ranking.
- Weight sensitivity analysis.

Financial health scores are bounded between 0 and 100.

The FY2021 overall scores remain unavailable because the minimum historical scoring coverage requirements are not satisfied.

## 9. Financial Early Warning Tests

Testing covers:

- Warning threshold comparisons.
- Exact threshold boundaries.
- Historical change calculations.
- Missing financial indicators.
- Severity classifications.
- Company risk classification.
- Persistent warning detection.
- Warning lifecycle transitions.
- Management recommendation priorities.

| Metric | Result |
|---|---:|
| Warning Rules | 17 |
| Total Evaluations | 255 |
| Evaluated Rules | 216 |
| Normal Evaluations | 189 |
| Triggered Warnings | 27 |
| Unavailable Evaluations | 39 |

## 10. Financial Stress Testing

Stress validation covers:

- Scenario configuration.
- Historical baseline reconciliation.
- Revenue shocks.
- Operating expense shocks.
- Gross margin compression.
- Operating cash flow shocks.
- Stressed financial statements.
- Stressed KPI calculations.
- Financial health deterioration.
- Warning and risk classifications.
- Break-even calculations.
- Financial resilience scoring.
- Management recommendation generation.

| Metric | Result |
|---|---:|
| Stress Scenarios | 16 |
| Company Simulations | 48 |
| Stressed KPI Positions | 1440 |
| Stressed Warning Evaluations | 816 |

The historical baseline is reconciled against the original financial statements, KPIs, health scores and warning results.

## 11. Power BI Validation

| Metric | Result |
|---|---:|
| Dimension Datasets | 5 |
| Fact Datasets | 18 |
| Supporting Metadata Datasets | 3 |
| Total CSV Datasets | 26 |
| Imported Fact Tables | 16 |
| Dashboard Pages | 10 |
| Dataset Validation Checks | 136 |
| Failed Dataset Checks | 0 |

Manual dashboard checks included:

- Company filter behavior.
- Fiscal year filter behavior.
- Stress scenario filter behavior.
- Financial KPI presentation.
- Historical trend visualization.
- Financial health classifications.
- Risk indicator presentation.
- Peer benchmarking.
- Management action filtering.
- Missing historical score presentation.

Cross-computer dashboard refresh remains unverified.

## 12. Excel Reporting Validation

Five Excel workbooks were generated:

- Annual Financial Data.
- Financial KPI Report.
- Financial Health Scoring Report.
- Financial Early Warning Report.
- Financial Stress Testing Report.

Workbook validation included applicable structural checks, worksheet availability, data export consistency and chart generation.

Not every individual chart has been independently reviewed.

## 13. Known Data Quality Warnings

Five underlying source-quality issues remain documented:

| Company | Fiscal Year | Issue |
|---|---:|---|
| Microsoft | 2021 | Short-term debt reconciliation |
| Microsoft | 2022 | Short-term debt reconciliation |
| Alphabet | 2021 | Long-term debt reconciliation |
| Alphabet | 2022 | Long-term debt reconciliation |
| All Companies | Applicable Years | Cross-company debt-definition comparability |

Four reconciled historical debt values remain subject to final source verification.

Debt-sensitive KPIs retain applicable quality warnings and are excluded from the financial health scoring model.

## 14. Reproduce Automated Tests

Execute from the repository root:

```powershell
python -m pytest tests -q
```

Individual test modules:

```powershell
python -m pytest tests/test_financial_kpis.py -q
python -m pytest tests/test_health_scoring.py -q
python -m pytest tests/test_financial_warnings.py -q
python -m pytest tests/test_financial_stress.py -q
```

## 15. Reproduce Validation Checks

Run the relevant pipeline stages before executing their validation scripts.

```powershell
python src/validate_financial_data.py
python src/validate_database.py
python src/validate_financial_kpis.py
python src/validate_health_scores.py
python src/validate_warning_system.py
python src/validate_stress_testing.py
python src/prepare_powerbi_data.py
```

Review generated validation reports and investigate unexpected failures.

## 16. Acceptance Criteria

| Acceptance Criterion | Recorded Result |
|---|---|
| No unexpected missing financial metrics | Met |
| No unexpected missing historical KPIs | Met |
| No failed automated validation checks | Met |
| All recorded pytest tests passed | Met |
| Historical stress baseline reconciled | Met |
| Power BI dataset validation passed | Met |
| Source-quality warnings documented | Met |
| Independent debt source verification | Pending |
| Independent installation on another computer | Pending |
| Cross-computer Power BI refresh | Pending |

## 17. Validation Limitations

Passing automated tests confirms consistency with the implemented analytical requirements.

It does not establish:

- Independent financial auditing.
- Complete source-data accuracy.
- Statistical prediction accuracy.
- Investment suitability.
- Regulatory compliance certification.
- Production readiness.
- Universal software compatibility.

The financial health and resilience models use illustrative analytical thresholds and weights.

## 18. Supporting Resources

- [Installation Guide](installation_guide.md)
- [Financial Methodology](financial_methodology.md)
- [Data Dictionary](data_dictionary.md)
- [System Architecture](system_architecture.md)
- [Dashboard Gallery](dashboard_gallery.md)
- [Automated Tests](../tests/)
- [Financial Data Quality Notes](../data/processed/financial_data_quality_notes.csv)
- [Database Validation Report](../data/analytics/database_validation_report.csv)
- [Power BI Validation Report](../data/powerbi/powerbi_validation_report.csv)
- [Stress Testing Validation Report](../data/stress_testing/stress_testing_validation_report.csv)

## 19. Conclusion

The recorded development results demonstrate:

- 27,113 cumulative automated validation checks.
- 27,083 passed validation checks.
- Zero failed validation checks.
- 30 repeated source-quality warning entries.
- 1,153 passed automated pytest tests.
- 136 passed Power BI dataset validation checks, included in the cumulative validation total.

The remaining source-quality and reproducibility limitations are explicitly documented.

---

**Author:** Venkatesh Singamsetty

**Project:** Financial Health & Early Warning System
