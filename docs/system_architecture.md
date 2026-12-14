
# System Architecture and Data Flow

## Financial Health & Early Warning System

**Author:** Venkatesh Singamsetty

**Project Type:** Independent Financial Analytics and Business Intelligence Portfolio Project

**Analysis Period:** FY2021–FY2025

---

## 1. Architecture Overview

The Financial Health & Early Warning System follows a modular architecture that integrates financial data engineering, relational database management, financial analytics, risk assessment, scenario modeling, automated validation, and business intelligence.

The architecture is designed to support:

- Financial data traceability.
- Modular analytical processing.
- Reproducible financial calculations.
- Automated data-quality monitoring.
- Configurable financial risk assessment.
- Interactive financial reporting.
- Future analytical enhancements.

---

## 2. High-Level System Architecture

```mermaid
flowchart TD
    A["SEC EDGAR Company Facts API"]
    B["Python Data Engineering"]
    C["SQLite and Structured CSV Storage"]
    D["Financial Analytics Engine"]
    E["Business Intelligence and Reporting"]
    F["Business Insights and Decision Support"]

    A --> B --> C --> D --> E --> F

    D --- G["Financial KPIs and Health Scoring"]
    D --- H["Early Warning and Risk Monitoring"]
    D --- I["Stress Testing and Resilience"]

    classDef source fill:#DBEAFE,stroke:#2563EB,color:#172554
    classDef engineering fill:#CCFBF1,stroke:#0D9488,color:#134E4A
    classDef storage fill:#EDE9FE,stroke:#7C3AED,color:#3B0764
    classDef analytics fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef reporting fill:#DBEAFE,stroke:#2563EB,color:#172554
    classDef business fill:#DCFCE7,stroke:#16A34A,color:#14532D

    class A source
    class B engineering
    class C storage
    class D,G,H,I analytics
    class E reporting
    class F business
```

### Architecture Layers

| Layer | Responsibility | Technologies |
|---|---|---|
| Data Source | Public corporate financial information | SEC EDGAR API |
| Data Engineering | Extraction, cleaning, transformation and reconciliation | Python, Pandas, Requests |
| Data Storage | Structured financial datasets and relational storage | SQLite, CSV |
| Financial Analytics | KPI calculations and financial modeling | Python, NumPy, SQL |
| Risk Analytics | Financial scoring, warnings and scenario analysis | Python |
| Reporting | Financial reports and interactive dashboards | Excel, Power BI, DAX |
| Quality Assurance | Automated testing and validation | Pytest, Python |

---

## 3. Data Engineering Pipeline

The data engineering pipeline converts raw SEC financial records into structured and validated financial datasets.

```mermaid
flowchart TD
    A["SEC EDGAR API"]
    B["Raw JSON Files"]
    C["Taxonomy and Metric Inspection"]
    D["Annual Financial Metric Extraction"]
    E["Missing Metric Investigation"]
    F["Financial Transformation"]
    G["Debt Reconciliation"]
    H{"Financial Validation"}
    I["Investigate and Correct Failures"]
    J["Processed Financial Data"]
    K["SQLite Database"]
    L["Excel Financial Report"]
    M["Source and Quality Logs"]

    A --> B --> C --> D --> E --> F --> G --> H
    H -->|Failed Checks| I
    I --> H
    H -->|No Failed Checks| J
    J --> K
    J --> L
    D --> M
    F --> M
    G --> M
    H --> M

    classDef source fill:#DBEAFE,stroke:#2563EB,color:#172554
    classDef process fill:#CCFBF1,stroke:#0D9488,color:#134E4A
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef error fill:#FEE2E2,stroke:#DC2626,color:#7F1D1D
    classDef output fill:#DCFCE7,stroke:#16A34A,color:#14532D

    class A,B source
    class C,D,E,F,G process
    class H decision
    class I error
    class J,K,L,M output
```

### Data Engineering Components

| Processing Stage | Python Script |
|---|---|
| Financial Data Extraction | fetch_financial_data.py |
| Taxonomy Inspection | inspect_financial_data.py |
| Financial Metric Configuration | financial_metrics.py |
| Data Cleaning | clean_financial_data.py |
| Missing Metric Investigation | investigate_missing_metrics.py |
| Metric Transformation | resolve_financial_metrics.py |
| Debt Reconciliation | reconcile_debt.py |
| Financial Validation | validate_financial_data.py |
| Financial Data Export | export_financial_data.py |
| Excel Formatting | format_excel_workbook.py |
| Database Initialization | initialize_database.py |
| Database Loading | load_financial_data.py |
| Database Validation | validate_database.py |

### Data Processing Controls

- Company-specific fiscal year-end alignment.
- Annual financial filing selection.
- Financial metric source tracking.
- Missing-value investigation.
- Financial statement reconciliation.
- Accounting identity validation.
- Financial data-quality reporting.
- Database integrity checks.

Unresolved source-quality warnings are retained and propagated to downstream analytical outputs.

---

## 4. SQLite Database Architecture

The relational database separates corporate financial information into structured tables.

```mermaid
erDiagram
    COMPANIES ||--o{ INCOME_STATEMENTS : contains
    COMPANIES ||--o{ BALANCE_SHEETS : contains
    COMPANIES ||--o{ CASH_FLOW_STATEMENTS : contains
    COMPANIES o|--o{ DATA_QUALITY_NOTES : references
    COMPANIES o|--o{ VALIDATION_RESULTS : references

    COMPANIES {
        string ticker PK
        string company_name
        string currency
    }

    INCOME_STATEMENTS {
        string ticker PK, FK
        int fiscal_year PK
        string fiscal_year_end
        int revenue
        int gross_profit
        int operating_income
        int net_income
    }

    BALANCE_SHEETS {
        string ticker PK, FK
        int fiscal_year PK
        string fiscal_year_end
        int total_assets
        int total_liabilities
        int shareholders_equity
    }

    CASH_FLOW_STATEMENTS {
        string ticker PK, FK
        int fiscal_year PK
        string fiscal_year_end
        int operating_cash_flow
        int capital_expenditure
        int free_cash_flow
    }

    DATA_QUALITY_NOTES {
        int note_id PK
        string ticker
        int fiscal_year
        string metric
        string status
    }

    VALIDATION_RESULTS {
        int validation_id PK
        string ticker
        int fiscal_year
        string check_name
        string status
    }
```

The diagram presents selected database columns for readability.

The three financial statement tables use ticker and fiscal year as composite primary keys.

Data-quality and validation records can contain company-specific or global observations. Global observations do not require a company identifier.

### Database Resources

- [Database Schema](../sql/schema.sql)
- [SQL Analytical Queries](../sql/analytical_queries.sql)
- [SQLite Database](../database/financial_health.db)
- [Database Validation Report](../data/analytics/database_validation_report.csv)

---

## 5. Financial Analytics Engine

The financial analytics engine combines historical financial analysis with configurable risk assessment and hypothetical scenario analysis.

```mermaid
flowchart TD
    A["Validated Financial Statements"]
    B["SQLite Financial Database"]
    C["SQL Financial Analytics"]
    D["Python KPI Engine"]
    E["Financial Health Scoring"]
    F["Early Warning Evaluation"]
    G["Persistent Risk Analysis"]
    H["Historical Management Recommendations"]
    I["Financial Stress Simulation"]
    J["Stressed Financial KPIs"]
    K["Stressed Health Scores"]
    L["Stressed Warning Evaluation"]
    M["Break-Even Analysis"]
    N["Financial Resilience Analysis"]
    O["Scenario Management Recommendations"]
    P["Power BI Dataset Preparation"]
    Q["Excel and Power BI Reporting"]

    A --> B
    B --> C
    B --> D
    D --> E
    D --> F
    E --> F
    F --> G --> H

    A --> I
    I --> J --> K --> L
    I --> M
    J --> L
    K --> N
    L --> N
    M --> N
    N --> O
    L --> O

    C --> P
    D --> P
    E --> P
    F --> P
    G --> P
    H --> P
    I --> P
    J --> P
    K --> P
    L --> P
    M --> P
    N --> P
    O --> P
    P --> Q

    classDef storage fill:#EDE9FE,stroke:#7C3AED,color:#3B0764
    classDef analytics fill:#DBEAFE,stroke:#2563EB,color:#172554
    classDef risk fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef stress fill:#FCE7F3,stroke:#DB2777,color:#831843
    classDef output fill:#DCFCE7,stroke:#16A34A,color:#14532D

    class A,B storage
    class C,D,E analytics
    class F,G,H risk
    class I,J,K,L,M,N,O stress
    class P,Q output
```

### Financial Analytics Modules

| Module | Output |
|---|---|
| SQL Analytics | 18 analytical queries |
| Financial KPI Engine | 30 financial KPIs |
| Financial Health Scoring | Weighted scores across six categories |
| Early Warning System | 17 configurable financial warning rules |
| Persistent Risk Analysis | Historical risk lifecycle and persistence |
| Financial Stress Testing | 48 company-level scenario simulations |
| Break-Even Analysis | Break-even revenue and margin of safety |
| Financial Resilience | Comparative resilience scores |
| Management Recommendations | Prioritized analytical action plans |

Historical analysis and hypothetical stress testing are separate analytical branches.

The stress-testing branch uses historical financial statements as its baseline and reuses the KPI, scoring, and warning methodologies.

---

## 6. Financial Health Scoring Architecture

```mermaid
flowchart TD
    A["30 Financial KPIs"]
    B["12 Selected Scoring Indicators"]
    C["KPI Normalization: 0 to 100"]
    D["Data Coverage Evaluation"]
    E{"Minimum Coverage Satisfied?"}
    F["Insufficient Data"]
    G["Weighted Category Scores"]
    H["Overall Financial Health Score"]
    I["Health Classification"]
    J["Historical Trends and Peer Ranking"]
    K["Weight Sensitivity Analysis"]

    A --> B --> C --> D --> E
    E -->|No| F
    E -->|Yes| G --> H --> I --> J
    G --> K

    classDef process fill:#DBEAFE,stroke:#2563EB,color:#172554
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef unavailable fill:#FEE2E2,stroke:#DC2626,color:#7F1D1D
    classDef output fill:#DCFCE7,stroke:#16A34A,color:#14532D

    class A,B,C,D,G process
    class E decision
    class F unavailable
    class H,I,J,K output
```

### Scoring Controls

- Twelve selected financial indicators.
- Six weighted financial categories.
- Piecewise linear normalization.
- Minimum overall weight coverage of 80%.
- Minimum category coverage of 50%.
- Missing values are not automatically treated as zero.
- Debt-sensitive KPIs are excluded from scoring.
- Configurable scoring thresholds.
- Weight sensitivity analysis.

The scoring methodology is illustrative and is not a calibrated credit-risk model.

---

## 7. Power BI Data Model Architecture

The Power BI dashboard uses a dimensional analytical model containing five dimension tables and 16 imported fact tables.

Two additional fact datasets are available for supporting analysis but are not currently imported into the dashboard.

### Dimension Tables

| Dimension | Primary Identifier | Purpose |
|---|---|---|
| DimCompany | ticker | Company information |
| DimFiscalYear | fiscal_year | Annual reporting periods |
| DimKPI | kpi_key | Financial KPI definitions |
| DimScenario | scenario_id | Stress scenario definitions |
| DimWarningRule | rule_id | Financial warning rule definitions |

### Imported Fact Tables

| Fact Table | Analytical Purpose |
|---|---|
| FactFinancials | Historical financial statements |
| FactKPI | Financial KPI values |
| FactHealthScore | Financial health scores |
| FactCategoryScore | Financial category scores |
| FactWarnings | Historical warning evaluations |
| FactRiskProfile | Financial risk classifications |
| FactPersistentRisk | Persistent financial risks |
| FactManagementActions | Historical management recommendations |
| FactStressFinancials | Stressed financial statements |
| FactStressKPI | Stressed financial KPIs |
| FactStressHealth | Stressed health scores |
| FactStressWarnings | Scenario warning evaluations |
| FactStressRisk | Scenario risk classifications |
| FactStressBreakEven | Break-even analysis |
| FactStressResilience | Financial resilience analysis |
| FactDataQuality | Financial source-quality observations |

### Supporting Fact Datasets

- FactStressActions
- FactStressRankings

### Logical Relationship Architecture

```mermaid
flowchart TD
    A["DimCompany"]
    B["DimFiscalYear"]
    C["DimKPI"]
    D["DimScenario"]
    E["DimWarningRule"]

    F["Historical Financial and Risk Facts"]
    G["Stress Scenario Facts"]
    H["Historical and Stressed KPI Facts"]
    I["Historical and Stressed Warning Facts"]
    J["FactDataQuality: Disconnected"]
    K["DAX Measures"]
    L["Power BI Dashboard Pages"]

    A --> F
    B --> F
    A --> G
    B --> G
    D --> G
    C --> H
    E --> I

    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    K --> L

    classDef dimension fill:#DBEAFE,stroke:#2563EB,color:#172554
    classDef fact fill:#CCFBF1,stroke:#0D9488,color:#134E4A
    classDef quality fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef output fill:#DCFCE7,stroke:#16A34A,color:#14532D

    class A,B,C,D,E dimension
    class F,G,H,I fact
    class J quality
    class K,L output
```

This is a simplified logical representation. Fact groups overlap where tables share multiple dimensions.

### Relationship Design Principles

- One-to-many dimensional relationships.
- Single-direction filtering from dimensions to related facts.
- Shared company and fiscal year dimensions.
- Scenario-specific filtering for stress datasets.
- KPI-specific filtering for KPI datasets.
- Warning-rule filtering for applicable warning datasets.
- Disconnected data-quality table for global and company-specific observations.
- Dedicated DAX measures for analytical reporting.

### Power BI Resources

- [Dataset Manifest](../data/powerbi/powerbi_dataset_manifest.csv)
- [Relationship Specifications](../data/powerbi/powerbi_relationships.csv)
- [Dataset Validation Report](../data/powerbi/powerbi_validation_report.csv)
- [Power BI Dashboard](../dashboard/financial_health_dashboard_v2.pbix)

---

## 8. Automated Testing and Validation Architecture

```mermaid
flowchart TD
    A["Financial Data Validation"]
    B["Database Validation"]
    C["Financial KPI Validation"]
    D["Health Score Validation"]
    E["Early Warning Validation"]
    F["Stress Testing Validation"]
    G["Power BI Dataset Validation"]
    H["Consolidated Validation Results"]
    I["27,113 Validation Checks"]
    J["27,083 Passed"]
    K["0 Failed"]
    L["30 Warning Entries"]
    M["1,153 Automated Tests Passed"]

    A --> H
    B --> H
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I
    I --> J
    I --> K
    I --> L
    M --> H

    classDef validation fill:#DBEAFE,stroke:#2563EB,color:#172554
    classDef success fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef warning fill:#FEF3C7,stroke:#D97706,color:#78350F

    class A,B,C,D,E,F,G,H,I validation
    class J,K,M success
    class L warning
```

The automated test count is separate from the cumulative validation-check count.

The 30 warning entries represent repeated reporting of five underlying financial source-quality issues.

Validation results demonstrate consistency with implemented requirements and assumptions rather than independent certification of financial source accuracy.

---

## 9. Project Data Flow Summary

| Stage | Input | Processing | Output |
|---|---|---|---|
| Extraction | SEC EDGAR API | Financial data retrieval | Raw JSON |
| Transformation | Raw JSON | Cleaning and reconciliation | Structured financial CSVs |
| Validation | Financial CSVs | Accounting and completeness checks | Validation reports |
| Storage | Validated financial data | Relational database loading | SQLite database |
| SQL Analytics | SQLite database | Analytical queries | Financial analysis CSVs |
| KPI Analysis | Financial statements | Financial formulas | 30 financial KPIs |
| Health Scoring | Selected KPIs | Normalization and weighting | Financial health scores |
| Early Warning | KPIs and health scores | Configurable rules | Financial warning indicators |
| Risk Persistence | Historical warnings | Lifecycle analysis | Persistent risk profiles |
| Stress Testing | FY2025 financial baseline | Hypothetical financial shocks | Stressed financial statements |
| Resilience | Stress outputs | Comparative financial modeling | Resilience scores |
| Recommendations | Risk and stress results | Priority-based rules | Management action plans |
| Business Intelligence | Analytical CSV datasets | Power Query and DAX | Power BI dashboard |
| Reporting | Analytical outputs | Excel report generation | Five financial workbooks |

---

## 10. Security and Configuration

The project uses local environment configuration to manage the contact information required for SEC EDGAR API requests.

### Configuration Controls

- Local .env file excluded from version control.
- Example environment configuration provided.
- Python virtual environment excluded from version control.
- Raw SEC JSON files excluded from version control.
- Public repository contains processed analytical datasets.
- Power BI uses a configurable data-folder parameter.

The published Power BI file may retain its original local folder parameter. Users should update this parameter to their own repository location.

Cross-computer dashboard refresh has not been independently verified.

---

## 11. Architecture Limitations

- The architecture uses annual historical financial data.
- Analysis is limited to three companies.
- Five underlying financial source-quality issues remain documented.
- Financial scoring thresholds are illustrative.
- Warning rules are not calibrated predictors of financial distress.
- Stress testing uses fixed balance sheet assumptions.
- Stress simulations are not integrated three-statement forecasts.
- Financial resilience dimensions may contain overlapping information.
- Dashboard refresh requires local data-folder configuration.
- The architecture does not currently implement real-time monitoring or cloud deployment.

---

## 12. Future Architecture Enhancements

- Automated quarterly financial data ingestion.
- Scheduled financial data refresh pipelines.
- Cloud-based financial database infrastructure.
- Integrated three-statement forecasting.
- Macroeconomic data integration.
- Statistically calibrated financial risk models.
- Automated financial warning notifications.
- Enhanced dashboard deployment and portability.
- Continuous integration and automated pipeline execution.

---

## 13. Conclusion

The Financial Health & Early Warning System demonstrates an integrated architecture combining financial analysis, data engineering, relational databases, financial modeling, risk analytics, automated testing, and business intelligence.

Its modular design supports transparent financial calculations, traceable analytical outputs, configurable methodologies, and future analytical enhancements.

---

**Author:** Venkatesh Singamsetty

**Project:** Financial Health & Early Warning System

[Return to Project README](../README.md)
