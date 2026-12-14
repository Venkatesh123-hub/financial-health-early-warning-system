
# Installation and Execution Guide

## Financial Health & Early Warning System

**Author:** Venkatesh Singamsetty

## 1. System Requirements

| Software | Requirement |
|---|---|
| Operating System | Windows 10 or 11 |
| Python | 3.12 recommended |
| Git | Required |
| VS Code | Recommended |
| SQLite | Included with Python |
| Microsoft Excel | Recommended |
| Power BI Desktop | Required for interactive dashboard |

## 2. Clone the Repository

```powershell
git clone https://github.com/Venkatesh123-hub/financial-health-early-warning-system.git
cd financial-health-early-warning-system
```

## 3. Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

Then retry activation.

## 4. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

Required Python libraries include:

- pandas
- numpy
- requests
- openpyxl
- matplotlib
- seaborn
- python-dotenv
- pytest

## 5. Configure SEC EDGAR Access

```powershell
Copy-Item .env.example .env
code .env
```

Replace the example email with your valid contact email:

```text
SEC_EMAIL=your_email@example.com
```

Do not commit the .env file to GitHub.

Follow SEC EDGAR fair-access requirements when downloading financial data.

## 6. Financial Data Extraction

Execute each command separately from the repository root.

```powershell
python src/fetch_financial_data.py
python src/inspect_financial_data.py
```

Raw financial data is stored in data/raw/.

## 7. Financial Data Preparation

```powershell
python src/clean_financial_data.py
python src/resolve_financial_metrics.py
python src/reconcile_debt.py
python src/validate_financial_data.py
python src/export_financial_data.py
python src/format_excel_workbook.py
```

Review validation warnings before proceeding.

Four historical debt reconciliation values remain subject to final source verification.

## 8. SQLite Database and SQL Analytics

```powershell
python src/initialize_database.py
python src/load_financial_data.py
python src/run_analytical_queries.py
python src/validate_database.py
```

Database location:

database/financial_health.db

Open the database using Python:

```powershell
python -m sqlite3 database/financial_health.db
```

Example query:

```sql
SELECT * FROM companies;
```

Exit using:

```text
.quit
```

## 9. Financial KPI Analysis

```powershell
python src/calculate_financial_kpis.py
python src/validate_financial_kpis.py
python src/export_kpi_excel.py
python src/format_kpi_workbook.py
python src/generate_financial_insights.py
```

Expected historical KPI coverage:

- 30 financial KPIs.
- 450 KPI positions.
- 411 available values.
- 39 expected missing values.

## 10. Financial Health Scoring

```powershell
python src/normalize_financial_kpis.py
python src/calculate_health_scores.py
python src/validate_health_scores.py
python src/analyze_score_sensitivity.py
python src/export_scoring_excel.py
```

The financial health model produces illustrative scores between 0 and 100.

## 11. Financial Early Warning System

```powershell
python src/detect_financial_warnings.py
python src/classify_financial_risks.py
python src/analyze_persistent_risks.py
python src/generate_risk_recommendations.py
python src/validate_warning_system.py
python src/export_warning_excel.py
```

The warning engine evaluates 17 configurable financial rules.

## 12. Financial Stress Testing

```powershell
python src/simulate_financial_stress.py
python src/calculate_stressed_kpis.py
python src/calculate_stressed_health_scores.py
python src/analyze_stress_warnings.py
python src/analyze_break_even.py
python src/analyze_financial_resilience.py
python src/generate_stress_recommendations.py
python src/validate_stress_testing.py
python src/export_stress_excel.py
```

Expected scenario coverage:

- 16 scenarios.
- 3 companies.
- 48 company-level simulations.
- 1,440 stressed KPI positions.
- 816 stressed warning evaluations.

Stress simulations are hypothetical and are not financial forecasts.

## 13. Power BI Dataset Preparation

```powershell
python src/prepare_powerbi_data.py
```

Prepared datasets are located in:

data/powerbi/

Expected output:

- 5 dimension datasets.
- 18 fact datasets.
- 3 supporting metadata datasets.
- 26 total CSV files.

The dashboard imports 16 of the 18 prepared fact datasets.

## 14. Open the Power BI Dashboard

```powershell
Invoke-Item dashboard/financial_health_dashboard_v2.pbix
```

Configure the local dataset directory:

1. Open Power BI Desktop.
2. Select Transform Data.
3. Open Manage Parameters.
4. Select DataFolderPath.
5. Enter the absolute path to the local data/powerbi directory.
6. Select Close & Apply.
7. Refresh the dashboard.

Cross-computer refresh has not been independently verified.

## 15. Dashboard Pages

| Page | Description |
|---|---|
| 00 | Model Validation |
| 01 | Executive Overview |
| 02 | Financial Performance |
| 03 | Liquidity and Solvency |
| 04 | Cash Flow Analysis |
| 05 | Financial Health Score |
| 06 | Early Warning and Risk |
| 07 | Peer Benchmarking |
| 08 | Financial Stress Testing |
| 09 | Management Recommendations |

## 16. Automated Testing

Execute the complete test suite:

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

Previously recorded project results:

| Test Module | Passed |
|---|---:|
| Financial KPIs | 95 |
| Financial Health Scoring | 174 |
| Financial Warnings | 251 |
| Financial Stress Testing | 633 |
| Total | 1153 |

These are recorded results from the original development environment.

## 17. Generate the Data Dictionary

```powershell
python src/generate_data_dictionary.py
```

Generated documentation:

- docs/data_dictionary.md
- docs/dataset_column_dictionary.csv

The dictionary inventories available CSV datasets and SQLite table schemas.

## 18. Excel Reports

| Workbook | Purpose |
|---|---|
| annual_financial_data.xlsx | Financial statements |
| financial_kpi_report.xlsx | KPI analysis |
| financial_health_scoring_report.xlsx | Financial health assessment |
| financial_early_warning_report.xlsx | Financial risk analysis |
| financial_stress_testing_report.xlsx | Stress testing and resilience |

All workbooks are located in the excel directory.

Close existing Excel workbooks before regenerating them.

## 19. Troubleshooting

| Issue | Suggested Resolution |
|---|---|
| Python not recognized | Verify Python installation and PATH |
| Missing Python module | Install requirements inside the virtual environment |
| PowerShell activation blocked | Apply process-level execution policy |
| SEC request rejected | Verify contact email and request frequency |
| Excel permission error | Close the workbook and rerun the script |
| Power BI source error | Update DataFolderPath |
| Power BI refresh slow | Close unnecessary applications |
| Missing database | Initialize and load the SQLite database |
| Python file not found | Verify working directory and saved script |
| Validation failure | Review the relevant validation report |

Stop the pipeline and investigate unexpected errors before executing dependent stages.

## 20. Documentation Resources

- [Project README](../README.md)
- [System Architecture](system_architecture.md)
- [Technical Documentation](technical_documentation.md)
- [Financial Methodology](financial_methodology.md)
- [Data Dictionary](data_dictionary.md)
- [Dashboard Gallery](dashboard_gallery.md)
- [Financial Insights Report](financial_insights_report.md)

## 21. Reproducibility Notes

- Execute scripts in the documented dependency order.
- Run commands from the repository root.
- Review financial data-quality warnings.
- Do not expose private environment variables.
- SEC source records may change through subsequent filings.
- Dependency versions and software environments may affect reproducibility.
- The complete installation procedure has not been independently tested on a second computer.

## Disclaimer

This project is an independent educational and professional portfolio project. Financial scores, risk classifications and stress simulations are illustrative analytical outputs.

---

**Author:** Venkatesh Singamsetty

**Version:** 1.0.0
