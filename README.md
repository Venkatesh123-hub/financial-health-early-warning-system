
# Financial Health & Early Warning System

### Financial Analytics | Risk Assessment | Stress Testing | Business Intelligence

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite)
![Excel](https://img.shields.io/badge/Microsoft-Excel-217346)
![Power BI](https://img.shields.io/badge/Power-BI-F2C811)
![Tests](https://img.shields.io/badge/Tests-1153_Passed-brightgreen)
![Validation](https://img.shields.io/badge/Validation-27113_Checks-blue)
![Status](https://img.shields.io/badge/Development-Completed-brightgreen)

**Developed by Venkatesh Singamsetty**

[Professional Project Report](docs/Financial_Health_Project_Report.pdf) |
[Dashboard Gallery](docs/dashboard_gallery.md) |
[Installation Guide](docs/installation_guide.md) |
[Technical Documentation](docs/technical_documentation.md)

---

## Table of Contents

- [Project Overview](#project-overview)
- [Executive Dashboard](#executive-dashboard)
- [Business Problem](#business-problem)
- [Project Highlights](#project-highlights)
- [Companies Under Analysis](#companies-under-analysis)
- [Data Source](#data-source)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Data Engineering Pipeline](#data-engineering-pipeline)
- [Financial KPI Framework](#financial-kpi-framework)
- [Financial Health Scoring](#financial-health-scoring)
- [Early Warning and Risk Analysis](#early-warning-and-risk-analysis)
- [Key Financial Findings](#key-financial-findings)
- [Financial Stress Testing](#financial-stress-testing)
- [Business Insights and Recommendations](#business-insights-and-recommendations)
- [Power BI Dashboard](#power-bi-dashboard)
- [Excel Financial Reports](#excel-financial-reports)
- [Testing and Validation](#testing-and-validation)
- [Repository Structure](#repository-structure)
- [Installation and Execution](#installation-and-execution)
- [Project Documentation](#project-documentation)
- [Limitations](#limitations)
- [Future Enhancements](#future-enhancements)
- [Author](#author)
- [Disclaimer](#disclaimer)

---

## Project Overview

The Financial Health & Early Warning System is an independent, end-to-end financial analytics and business intelligence portfolio project designed to evaluate corporate financial performance, identify financial risk indicators, assess financial resilience, and support data-driven management decisions.

The system analyzes publicly available financial statements of Microsoft, Apple, and Alphabet across five fiscal years, from FY2021 to FY2025.

It integrates financial statement analysis, automated data engineering, SQL analytics, financial KPI modeling, weighted health scoring, rule-based risk detection, peer benchmarking, financial stress testing, and interactive Power BI reporting.

The project demonstrates the practical application of financial analysis and data analytics technologies to corporate financial monitoring and business decision support.

---

## Executive Dashboard

![Executive Overview](screenshots/01_executive_overview.png)

[Explore All 10 Dashboard Pages](docs/dashboard_gallery.md)

[Download the Professional Project Report](docs/Financial_Health_Project_Report.pdf)

---

## Business Problem

Organizations require more than traditional financial statements to understand financial performance and identify potential financial risks.

Financial management teams need an integrated analytical framework that can:

- Monitor financial performance over time.
- Evaluate profitability, liquidity, solvency, and cash flow.
- Identify emerging financial risk indicators.
- Compare performance against industry peers.
- Evaluate hypothetical adverse business conditions.
- Assess financial resilience.
- Prioritize potential management actions.
- Communicate analytical findings through executive dashboards.

This project addresses these requirements through a unified financial analytics and business intelligence solution.

---

## Project Highlights

| Component | Achievement |
|---|---:|
| Companies analyzed | 3 |
| Fiscal years analyzed | 2021–2025 |
| Company-year financial records | 15 |
| Core financial metrics | 20 |
| Financial metric positions | 300 |
| Financial KPIs | 30 |
| SQL analytical queries | 18 |
| Financial health scoring indicators | 12 |
| Financial health categories | 6 |
| Weight sensitivity configurations | 5 |
| Early warning rules | 17 |
| Historical warning evaluations | 255 |
| Financial stress scenarios | 16 |
| Company-level stress simulations | 48 |
| Stressed KPI positions | 1,440 |
| Stressed warning evaluations | 816 |
| Power BI dashboard pages | 10 |
| Power BI prepared datasets | 26 |
| Excel financial reports | 5 |
| Documented CSV datasets | 155 |
| Documented dataset columns | 3,272 |
| Automated tests passed | 1,153 |
| Cumulative validation checks | 27,113 |
| Failed validation checks | 0 |

Five underlying financial source-quality issues remain explicitly documented.

---

## Companies Under Analysis

| Company | Ticker | Role |
|---|---|---|
| Microsoft Corporation | MSFT | Primary company |
| Apple Inc. | AAPL | Benchmark company |
| Alphabet Inc. | GOOGL | Benchmark company |

### Analysis Period

- FY2021
- FY2022
- FY2023
- FY2024
- FY2025

Financial amounts are standardized to USD.

Company fiscal year-end dates differ and are retained in the underlying financial datasets.

---

## Data Source

The project uses publicly available financial information from the U.S. Securities and Exchange Commission.

**Primary source:** SEC EDGAR Company Facts API

- [SEC EDGAR](https://www.sec.gov/edgar)
- [SEC EDGAR API Documentation](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)

Financial data is extracted from annual financial reporting records associated with Form 10-K filings.

### Financial Statement Coverage

| Statement | Metrics |
|---|---:|
| Income Statement | 6 |
| Balance Sheet | 9 |
| Cash Flow Statement | 4 |
| Calculated Free Cash Flow | 1 |
| Total | 20 |

Raw SEC JSON files are excluded from Git version control and can be regenerated using the extraction pipeline.

---

## System Architecture

```mermaid
flowchart TD
    A["SEC EDGAR Company Facts API"]
    B["Python ETL and Financial Data Cleaning"]
    C["Financial Reconciliation and Validation"]
    D["SQLite Database and Structured CSV Data"]
    E["Financial KPI Engine"]
    F["Financial Health Scoring"]
    G["Early Warning and Risk Analysis"]
    H["Financial Stress Testing"]
    I["Excel Financial Reporting"]
    J["Power BI and DAX Dashboard"]
    K["Business Insights and Management Actions"]

    A --> B --> C --> D
    D --> E
    D --> H
    E --> F
    E --> G
    F --> G
    E --> H
    F --> H
    G --> H
    E --> I
    F --> I
    G --> I
    H --> I
    E --> J
    F --> J
    G --> J
    H --> J
    I --> K
    J --> K

    classDef source fill:#DBEAFE,stroke:#2563EB,color:#172554
    classDef engineering fill:#CCFBF1,stroke:#0D9488,color:#134E4A
    classDef storage fill:#EDE9FE,stroke:#7C3AED,color:#3B0764
    classDef analytics fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef reporting fill:#DBEAFE,stroke:#2563EB,color:#172554
    classDef business fill:#DCFCE7,stroke:#16A34A,color:#14532D

    class A source
    class B,C engineering
    class D storage
    class E,F,G,H analytics
    class I,J reporting
    class K business
```

The diagram represents the logical analytical workflow. Automated testing and validation are applied throughout the pipeline.

[View Detailed System Architecture](docs/system_architecture.md)

---

## Technology Stack

| Technology | Application |
|---|---|
| Python 3.12 | Financial analytics and automation |
| Pandas | Data transformation and analysis |
| NumPy | Numerical calculations |
| Requests | SEC EDGAR API integration |
| SQL | Financial queries and analysis |
| SQLite | Relational database management |
| Microsoft Excel | Detailed financial reporting |
| OpenPyXL | Automated Excel report generation |
| Power BI Desktop | Interactive business intelligence |
| Power Query | Reporting data preparation |
| DAX | Analytical measures and calculations |
| Matplotlib | Analytical visualization |
| Seaborn | Statistical visualization support |
| Pytest | Automated software testing |
| Git | Source code version control |
| GitHub | Repository management and documentation |
| VS Code | Development environment |
| Mermaid | System architecture documentation |

---

## Data Engineering Pipeline

The financial data pipeline follows a structured extraction, transformation, validation, and reporting process.

### 1. Data Extraction

- Retrieve company financial data from SEC EDGAR.
- Store raw financial records in JSON format.
- Inspect available financial reporting taxonomies.

### 2. Data Transformation

- Standardize financial metric names.
- Identify annual financial reporting periods.
- Align company-specific fiscal year-end dates.
- Resolve alternative financial reporting tags.
- Calculate applicable missing financial metrics.

### 3. Financial Reconciliation

- Apply accounting-based reconciliation rules.
- Maintain financial metric source mappings.
- Document unresolved source-quality issues.
- Preserve debt reconciliation audit records.

### 4. Financial Validation

- Check financial statement completeness.
- Verify accounting relationships.
- Detect duplicate records.
- Validate financial calculations.
- Track financial data-quality warnings.

### 5. Database Integration

- Create a structured SQLite database.
- Implement primary and foreign keys.
- Load validated financial datasets.
- Execute 18 SQL analytical queries.

### 6. Analytical Processing

- Calculate financial KPIs.
- Generate financial health scores.
- Detect financial warning indicators.
- Evaluate financial stress scenarios.
- Generate management recommendations.

### 7. Reporting

- Generate Excel financial workbooks.
- Prepare Power BI dimensional datasets.
- Develop interactive analytical dashboards.
- Generate technical documentation.

---

## Financial KPI Framework

The project calculates 30 financial KPIs across six analytical categories.

### Growth Analysis

1. Revenue Growth YoY
2. Net Income Growth YoY
3. Operating Income Growth YoY
4. Revenue CAGR
5. Total Assets Growth YoY

### Profitability Analysis

6. Gross Profit Margin
7. Operating Profit Margin
8. Net Profit Margin
9. Return on Assets
10. Return on Equity

### Liquidity Analysis

11. Current Ratio
12. Cash Ratio
13. Working Capital
14. Working Capital to Revenue
15. Operating Cash Flow Ratio

### Solvency Analysis

16. Total Debt
17. Debt to Equity Ratio
18. Debt to Assets Ratio
19. Liabilities to Assets Ratio
20. Equity to Assets Ratio

### Efficiency Analysis

21. Asset Turnover Ratio
22. Equity Multiplier
23. Operating Expense Ratio
24. Cost of Revenue Ratio

### Cash Flow Analysis

25. Free Cash Flow
26. Free Cash Flow Margin
27. Operating Cash Flow Margin
28. Free Cash Flow Growth
29. Capital Expenditure to Revenue
30. Cash Conversion Ratio

### Historical KPI Coverage

| Indicator | Result |
|---|---:|
| Total KPI positions | 450 |
| Available KPI values | 411 |
| Expected missing values | 39 |
| Unexpected missing values | 0 |
| KPI coverage | 91.33% |

Expected missing values result from historical comparison requirements and the period-specific CAGR calculation.

[View Financial Methodology](docs/financial_methodology.md)

[View KPI Data Dictionary](data/kpi/kpi_data_dictionary.csv)

---

## Financial Health Scoring

The financial health scoring engine evaluates 12 selected financial indicators using configurable normalization thresholds and weighted analytical categories.

Financial indicators are normalized to a scale of 0–100.

### Category Weights

| Category | Weight |
|---|---:|
| Growth | 15% |
| Profitability | 20% |
| Liquidity | 20% |
| Solvency | 15% |
| Efficiency | 10% |
| Cash Flow | 20% |
| Total | 100% |

### Selected Scoring Indicators

| Indicator | Weight |
|---|---:|
| Revenue Growth YoY | 10% |
| Operating Income Growth YoY | 5% |
| Operating Profit Margin | 12% |
| Return on Assets | 8% |
| Current Ratio | 12% |
| Cash Ratio | 8% |
| Liabilities to Assets Ratio | 15% |
| Asset Turnover Ratio | 10% |
| Free Cash Flow Margin | 8% |
| Operating Cash Flow Margin | 5% |
| Free Cash Flow Growth | 4% |
| Cash Conversion Ratio | 3% |
| Total | 100% |

### Financial Health Classifications

| Score Range | Classification |
|---|---|
| 90–100 | Excellent |
| 80 to below 90 | Strong |
| 60 to below 80 | Moderate |
| 40 to below 60 | Weak |
| Below 40 | Critical |
| Insufficient coverage | Insufficient Data |

### Model Features

- Configurable indicator thresholds.
- Weighted category aggregation.
- Piecewise linear normalization.
- Minimum overall weight coverage of 80%.
- Minimum category coverage of 50%.
- Missing-value handling.
- Historical trend analysis.
- Peer ranking.
- Weight sensitivity analysis.

The FY2021 overall financial health scores remain unavailable because the minimum historical coverage requirements are not satisfied.

The scoring model is illustrative and is not a statistically calibrated credit rating.

![Financial Health Score](screenshots/05_financial_health_score.png)

---

## Early Warning and Risk Analysis

The early warning system evaluates 17 configurable financial warning rules.

| Rule | Warning Indicator |
|---|---|
| EW001 | Revenue Contraction |
| EW002 | Revenue Growth Slowdown |
| EW003 | Operating Income Contraction |
| EW004 | Operating Margin Deterioration |
| EW005 | Low Net Profit Margin |
| EW006 | Liquidity Pressure |
| EW007 | Low Cash Ratio |
| EW008 | Working Capital Deficit |
| EW009 | High Liabilities to Assets |
| EW010 | Increasing Liabilities Ratio |
| EW011 | Asset Turnover Deterioration |
| EW012 | Rising Operating Expense Ratio |
| EW013 | Negative Free Cash Flow |
| EW014 | Free Cash Flow Deterioration |
| EW015 | Low Cash Conversion |
| EW016 | Low Financial Health Score |
| EW017 | Financial Health Deterioration |

### Historical Warning Results

| Indicator | Result |
|---|---:|
| Total warning evaluations | 255 |
| Evaluated rules | 216 |
| Normal evaluations | 189 |
| Triggered warnings | 27 |
| High-severity warnings | 20 |
| Medium-severity warnings | 7 |
| Unavailable evaluations | 39 |

### Risk Monitoring Features

- Financial warning severity classification.
- Company-level risk classification.
- Persistent financial risk detection.
- Warning lifecycle tracking.
- Historical risk trend analysis.
- Management action prioritization.

The warning system is a rule-based screening framework, not a predictive financial distress model.

![Early Warning and Risk](screenshots/06_early_warning_risk.png)

---

## Key Financial Findings

### FY2025 Financial Performance

Financial amounts are expressed in USD billions unless otherwise specified.

| Indicator | Microsoft | Apple | Alphabet |
|---|---:|---:|---:|
| Revenue | 281.72 | 416.16 | 402.84 |
| Net Income | 101.83 | 112.01 | 132.17 |
| Free Cash Flow | 71.61 | 98.77 | 73.27 |
| Revenue Growth | 14.93% | 6.43% | 15.09% |
| Gross Profit Margin | 68.82% | 46.91% | 59.65% |
| Operating Margin | 45.62% | 31.97% | 32.03% |
| Net Profit Margin | 36.15% | 26.92% | 32.81% |
| Current Ratio | 1.35 | 0.89 | 2.01 |
| Financial Health Score | 73.47 | 61.03 | 83.10 |
| Health Classification | Moderate | Moderate | Strong |
| Risk Level | Normal | High | Normal |
| Triggered Warnings | 0 | 3 | 0 |

### Financial Health Ranking

| Rank | Company | Score |
|---:|---|---:|
| 1 | Alphabet | 83.10 |
| 2 | Microsoft | 73.47 |
| 3 | Apple | 61.03 |

Rankings are based on the project's custom analytical scoring methodology.

![Peer Benchmarking](screenshots/07_peer_benchmarking.png)

---

## Financial Stress Testing

The financial stress testing framework evaluates hypothetical adverse financial conditions using predefined scenario assumptions.

### Stress Scenario Configuration

| Stress Factor | Mild | Moderate | Severe |
|---|---:|---:|---:|
| Revenue Decline | 5% | 10% | 20% |
| Operating Expense Increase | 5% | 10% | 15% |
| Gross Margin Compression | 2 pp | 5 pp | 10 pp |
| Operating Cash Flow Reduction | 10% | 20% | 30% |

The framework includes:

- One historical baseline.
- Twelve individual stress scenarios.
- Three combined stress scenarios.
- Sixteen total scenarios.
- Forty-eight company-level simulations.

### Severe Combined Stress Results

| Indicator | Microsoft | Apple | Alphabet |
|---|---:|---:|---:|
| Baseline Health Score | 73.47 | 61.03 | 83.10 |
| Stressed Health Score | 50.60 | 40.78 | 55.14 |
| Stressed Classification | Weak | Weak | Weak |
| Triggered Warnings | 9 | 13 | 9 |
| Financial Resilience Score | 50.86 | 46.29 | 45.28 |

Microsoft maintains the highest financial resilience score under the specified severe combined stress assumptions.

### Additional Stress Analytics

- Stressed financial statement calculations.
- Financial KPI deterioration.
- Financial health score impact.
- Newly triggered warning indicators.
- Break-even revenue analysis.
- Margin of safety analysis.
- Operating leverage analysis.
- Financial resilience scoring.
- Scenario-specific management recommendations.

Stress simulations are hypothetical sensitivity analyses rather than financial forecasts. Balance sheet values remain fixed under the implemented assumptions.

![Financial Stress Testing](screenshots/08_financial_stress_testing.png)

[View Stress Scenario Dictionary](data/stress_testing/stress_scenario_dictionary.csv)

---

## Business Insights and Recommendations

### Microsoft

Microsoft demonstrates the highest operating and net profit margins among the analyzed companies.

Illustrative management considerations:

- Maintain operating efficiency.
- Monitor capital expenditure and cash flow generation.
- Evaluate resilience under adverse revenue conditions.
- Continue monitoring liquidity and financial risk indicators.

### Apple

Apple demonstrates the highest revenue and free cash flow among the analyzed companies in FY2025.

However, the warning system identifies three high-severity indicators:

- Liquidity pressure.
- Working capital deficit.
- High liabilities relative to assets.

The system generates two consolidated priority management actions:

- Liquidity and working capital management.
- Capital structure review.

These warnings require business-context interpretation and do not establish financial distress.

### Alphabet

Alphabet achieves the highest baseline financial health score and current ratio under the implemented scoring framework.

Illustrative management considerations:

- Maintain financial flexibility.
- Monitor operating expense growth.
- Evaluate capital expenditure efficiency.
- Assess sensitivity to combined adverse financial conditions.

### Management Recommendation Framework

| Priority | Review Timeline |
|---|---|
| P1 — Immediate | Within 7 days |
| P2 — Priority | Within 30 days |
| P3 — Monitor | Within 90 days |
| P4 — Routine | Routine monitoring |

These priorities are illustrative outputs of the project's management recommendation rules.

![Management Recommendations](screenshots/09_management_recommendations.png)

[View Complete Financial Insights Report](docs/financial_insights_report.md)

---

## Power BI Dashboard

The interactive Power BI dashboard provides an integrated view of financial performance, financial health, financial risk, peer benchmarking, and financial stress scenarios.

### Reporting Data Model

| Component | Count |
|---|---:|
| Dimension datasets | 5 |
| Prepared fact datasets | 18 |
| Imported fact tables | 16 |
| Supporting metadata datasets | 3 |
| Total prepared CSV datasets | 26 |
| Dashboard pages | 10 |

### Dashboard Pages

| Page | Dashboard | Preview |
|---|---|---|
| 00 | Model Validation | [View](screenshots/00_model_validation.png) |
| 01 | Executive Overview | [View](screenshots/01_executive_overview.png) |
| 02 | Financial Performance | [View](screenshots/02_financial_performance.png) |
| 03 | Liquidity & Solvency | [View](screenshots/03_liquidity_solvency.png) |
| 04 | Cash Flow Analysis | [View](screenshots/04_cash_flow_analysis.png) |
| 05 | Financial Health Score | [View](screenshots/05_financial_health_score.png) |
| 06 | Early Warning & Risk | [View](screenshots/06_early_warning_risk.png) |
| 07 | Peer Benchmarking | [View](screenshots/07_peer_benchmarking.png) |
| 08 | Financial Stress Testing | [View](screenshots/08_financial_stress_testing.png) |
| 09 | Management Recommendations | [View](screenshots/09_management_recommendations.png) |

### Dashboard Features

- Interactive company selection.
- Fiscal year filtering.
- Stress scenario selection.
- Financial KPI cards.
- Historical financial trends.
- Financial health score visualization.
- Financial risk indicators.
- Peer performance comparison.
- Management recommendation tables.
- Model validation reporting.

[Open Power BI Dashboard File](dashboard/financial_health_dashboard_v2.pbix)

[View Complete Dashboard Gallery](docs/dashboard_gallery.md)

---

## Excel Financial Reports

Five automated Excel financial reporting workbooks are included.

| Workbook | Purpose |
|---|---|
| [Annual Financial Data](excel/annual_financial_data.xlsx) | Financial statements and source validation |
| [Financial KPI Report](excel/financial_kpi_report.xlsx) | Financial ratio and performance analysis |
| [Financial Health Scoring](excel/financial_health_scoring_report.xlsx) | Weighted health scoring and sensitivity analysis |
| [Financial Early Warning](excel/financial_early_warning_report.xlsx) | Financial warning and persistent risk analysis |
| [Financial Stress Testing](excel/financial_stress_testing_report.xlsx) | Stress scenarios, break-even and resilience analysis |

The workbooks provide detailed analytical tables, applicable charts, financial calculations, and supporting validation information.

---

## Testing and Validation

Automated testing and validation were implemented throughout the financial analytics pipeline.

### Validation Results

| Validation Stage | Total | Passed | Failed | Warnings |
|---|---:|---:|---:|---:|
| Financial Data | 209 | 204 | 0 | 5 |
| SQLite Database | 1,217 | 1,212 | 0 | 5 |
| Financial KPIs | 1,340 | 1,335 | 0 | 5 |
| Financial Health Scoring | 5,314 | 5,309 | 0 | 5 |
| Early Warning System | 10,278 | 10,273 | 0 | 5 |
| Financial Stress Testing | 8,619 | 8,614 | 0 | 5 |
| Power BI Datasets | 136 | 136 | 0 | 0 |
| **Total** | **27,113** | **27,083** | **0** | **30** |

The 30 warning entries represent repeated reporting of five underlying financial source-quality issues across six validation stages.

### Automated Pytest Results

| Test Module | Passed |
|---|---:|
| Financial KPI Engine | 95 |
| Financial Health Scoring | 174 |
| Financial Early Warning | 251 |
| Financial Stress Testing | 633 |
| **Total** | **1,153** |

### Final Automated Test Execution

**Date:** December 14, 2026

```text
1153 passed in 6.82s
```

Pytest results are reported separately from the cumulative validation checks.

### Data Quality and Validation Limitations

- Four historical debt reconciliation values remain subject to independent source verification.
- Cross-company debt-definition comparability remains a documented limitation.
- Debt-sensitive KPIs retain applicable source-quality warnings.
- Debt-sensitive KPIs are excluded from the financial health scoring model.
- Passing automated tests does not independently certify all source financial values.

![Model Validation](screenshots/00_model_validation.png)

[View Testing and Validation Documentation](docs/testing_validation.md)

[View Financial Data Quality Notes](data/processed/financial_data_quality_notes.csv)

---

## Repository Structure

```text
financial-health-early-warning-system/
|
|-- dashboard/
|   `-- financial_health_dashboard_v2.pbix
|
|-- data/
|   |-- raw/
|   |-- processed/
|   |-- analytics/
|   |-- kpi/
|   |-- scoring/
|   |-- warnings/
|   |-- stress_testing/
|   `-- powerbi/
|
|-- database/
|   `-- financial_health.db
|
|-- docs/
|   |-- Financial_Health_Project_Report.pdf
|   |-- technical_documentation.md
|   |-- system_architecture.md
|   |-- dashboard_gallery.md
|   |-- financial_methodology.md
|   |-- data_dictionary.md
|   |-- dataset_column_dictionary.csv
|   |-- installation_guide.md
|   |-- testing_validation.md
|   `-- financial_insights_report.md
|
|-- excel/
|   |-- annual_financial_data.xlsx
|   |-- financial_kpi_report.xlsx
|   |-- financial_health_scoring_report.xlsx
|   |-- financial_early_warning_report.xlsx
|   `-- financial_stress_testing_report.xlsx
|
|-- screenshots/
|   `-- 10 dashboard screenshots
|
|-- sql/
|   |-- schema.sql
|   `-- analytical_queries.sql
|
|-- src/
|   `-- Python financial analytics pipeline
|
|-- tests/
|   |-- test_financial_kpis.py
|   |-- test_health_scoring.py
|   |-- test_financial_warnings.py
|   `-- test_financial_stress.py
|
|-- .env.example
|-- .gitignore
|-- requirements.txt
`-- README.md
```

Raw SEC datasets and private environment configuration files are excluded from version control.

---

## Installation and Execution

### Prerequisites

- Python 3.12 recommended.
- Git.
- Microsoft Excel for workbook exploration.
- Power BI Desktop for interactive dashboard exploration.
- VS Code or another code editor.

### 1. Clone the Repository

```powershell
git clone https://github.com/Venkatesh123-hub/financial-health-early-warning-system.git
cd financial-health-early-warning-system
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

### 3. Activate the Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

### 5. Configure SEC EDGAR Access

```powershell
Copy-Item .env.example .env
```

Open the local `.env` file and configure a valid contact email.

```text
SEC_EMAIL=your_email@example.com
```

Never commit the `.env` file to GitHub.

### 6. Extract Financial Data

```powershell
python src/fetch_financial_data.py
```

Follow the complete installation guide to execute the remaining financial data preparation, database, KPI, scoring, warning, stress testing, and reporting stages in dependency order.

[Complete Installation and Execution Guide](docs/installation_guide.md)

### 7. Execute Automated Tests

```powershell
python -m pytest tests -q
```

### 8. Generate the Data Dictionary

```powershell
python src/generate_data_dictionary.py
```

### 9. Open the Power BI Dashboard

Open:

```text
dashboard/financial_health_dashboard_v2.pbix
```

Configure the reporting data source:

1. Open the PBIX file in Power BI Desktop.
2. Select Transform Data.
3. Open Manage Parameters.
4. Select DataFolderPath.
5. Enter the absolute path to your local data/powerbi directory.
6. Select Close & Apply.
7. Refresh the dashboard.

Previously generated analytical datasets and Excel reports are available for direct exploration.

Cross-computer installation and Power BI refresh have not been independently verified.

---

## Project Documentation

### Professional and Technical Documentation

| Document | Description |
|---|---|
| [Professional Project Report](docs/Financial_Health_Project_Report.pdf) | Complete professional portfolio PDF |
| [Technical Documentation](docs/technical_documentation.md) | Detailed technical implementation |
| [System Architecture](docs/system_architecture.md) | Architecture and data flow diagrams |
| [Dashboard Gallery](docs/dashboard_gallery.md) | All 10 Power BI dashboard screenshots |
| [Financial Methodology](docs/financial_methodology.md) | Financial formulas and analytical methodology |
| [Data Dictionary](docs/data_dictionary.md) | CSV dataset inventory and SQLite schemas |
| [Dataset Column Dictionary](docs/dataset_column_dictionary.csv) | 3,272 column definitions across 155 CSV datasets |
| [Installation Guide](docs/installation_guide.md) | Installation and execution instructions |
| [Testing and Validation](docs/testing_validation.md) | Testing results and validation methodology |
| [Financial Insights Report](docs/financial_insights_report.md) | Business insights and recommendations |

### Supporting Analytical Resources

- [Financial KPI Data Dictionary](data/kpi/kpi_data_dictionary.csv)
- [Financial Data Quality Notes](data/processed/financial_data_quality_notes.csv)
- [Debt Reconciliation Log](data/processed/debt_reconciliation_log.csv)
- [Database Validation Report](data/analytics/database_validation_report.csv)
- [Stress Scenario Dictionary](data/stress_testing/stress_scenario_dictionary.csv)
- [Stress Testing Validation Report](data/stress_testing/stress_testing_validation_report.csv)
- [Power BI Dataset Manifest](data/powerbi/powerbi_dataset_manifest.csv)
- [Power BI Validation Report](data/powerbi/powerbi_validation_report.csv)

The generated physical data dictionary reflects the CSV files available during documentation generation. Inferred column types are not enforced database schemas.

---

## Skills Demonstrated

### Financial Analysis

- Financial statement analysis.
- Financial ratio analysis.
- Profitability analysis.
- Liquidity and solvency assessment.
- Cash flow analysis.
- Financial performance benchmarking.
- Financial risk assessment.
- Scenario and sensitivity analysis.
- Break-even analysis.
- Management decision support.

### Data Analytics

- Data extraction and transformation.
- Data cleaning and reconciliation.
- Exploratory financial data analysis.
- SQL analytical queries.
- Relational database management.
- Data quality validation.
- KPI development.
- Data visualization.
- Business intelligence reporting.

### Technical Development

- Python programming.
- API integration.
- Modular analytical pipelines.
- Automated testing.
- Excel reporting automation.
- Power BI dimensional modeling.
- Power Query and DAX.
- Git version control.
- Technical documentation.

---

## Limitations

The project has the following documented limitations:

- Analysis is limited to three technology companies.
- Financial analysis covers five annual fiscal periods.
- Company fiscal year-end dates differ.
- Financial data may include subsequently restated values.
- The dataset is not a point-in-time historical financial database.
- Four historical debt values require independent source verification.
- Cross-company debt-definition comparability remains a limitation.
- Financial health scoring weights are illustrative.
- Warning thresholds are not statistically calibrated.
- Financial stress testing uses simplified assumptions.
- Balance sheet values remain fixed during stress simulations.
- Stress scenarios are not probability-weighted forecasts.
- Financial resilience scores are custom analytical indicators.
- The Power BI dashboard requires local data-folder configuration.
- Cross-computer installation and refresh remain unverified.
- Automated validation does not establish independent financial auditing.

---

## Future Enhancements

Potential future improvements include:

- Quarterly financial statement analysis.
- Automated scheduled financial data refresh.
- Additional companies and industry coverage.
- Industry-specific financial benchmarks.
- Integrated three-statement financial forecasting.
- Macroeconomic indicator integration.
- Statistically calibrated financial risk models.
- Historical point-in-time financial datasets.
- Cloud-based financial data processing.
- Automated dashboard refresh.
- Improved dashboard portability.
- Additional financial source verification.

---

## Author

### Venkatesh Singamsetty

Independent Financial Analytics and Business Intelligence Portfolio Project

**Areas of Focus**

Financial Analysis | Data Analytics | Business Intelligence | Financial Modeling | Python | SQL | Excel | Power BI

**GitHub:** [Venkatesh123-hub](https://github.com/Venkatesh123-hub)

**Project Repository:** [Financial Health & Early Warning System](https://github.com/Venkatesh123-hub/financial-health-early-warning-system)

---

## Disclaimer

This project was developed independently for educational, analytical, and professional portfolio purposes with AI-assisted development guidance.

Financial information is derived from publicly available SEC EDGAR records and processed using documented analytical methodologies.

Financial health scores, early warning indicators, financial resilience scores, stress simulations, and management recommendations are custom analytical outputs based on illustrative assumptions.

They do not constitute audited financial assessments, certified credit ratings, investment recommendations, or predictions of future financial performance.

This project is not affiliated with or endorsed by Microsoft, Apple, Alphabet, or the U.S. Securities and Exchange Commission.

---

**Financial Health & Early Warning System**

*Transforming financial data into actionable analytical insights.*
