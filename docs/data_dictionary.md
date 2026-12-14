# Project Data Dictionary

## Financial Health & Early Warning System

**Author:** Venkatesh Singamsetty

## 1. Dataset Standards

- Reporting currency: USD.
- Historical analysis period: FY2021–FY2025.
- Companies: Microsoft, Apple and Alphabet.
- Missing values are not automatically replaced with zero.
- Financial scores range from 0 to 100.
- CSV data types are inferred, not enforced schemas.

## 2. CSV Dataset Inventory

| Dataset | Rows | Columns |
|---|---:|---:|
| [data/analytics/01_company_financial_overview.csv](../data/analytics/01_company_financial_overview.csv) | 15 | 7 |
| [data/analytics/02_annual_revenue_trends.csv](../data/analytics/02_annual_revenue_trends.csv) | 15 | 3 |
| [data/analytics/03_revenue_growth_yoy.csv](../data/analytics/03_revenue_growth_yoy.csv) | 15 | 5 |
| [data/analytics/04_revenue_cagr.csv](../data/analytics/04_revenue_cagr.csv) | 3 | 4 |
| [data/analytics/05_gross_profit_margin.csv](../data/analytics/05_gross_profit_margin.csv) | 15 | 4 |
| [data/analytics/06_operating_profit_margin.csv](../data/analytics/06_operating_profit_margin.csv) | 15 | 4 |
| [data/analytics/07_net_profit_margin.csv](../data/analytics/07_net_profit_margin.csv) | 15 | 4 |
| [data/analytics/08_current_ratio.csv](../data/analytics/08_current_ratio.csv) | 15 | 4 |
| [data/analytics/09_working_capital.csv](../data/analytics/09_working_capital.csv) | 15 | 6 |
| [data/analytics/10_debt_to_equity_ratio.csv](../data/analytics/10_debt_to_equity_ratio.csv) | 15 | 7 |
| [data/analytics/11_debt_to_assets_ratio.csv](../data/analytics/11_debt_to_assets_ratio.csv) | 15 | 4 |
| [data/analytics/12_return_on_assets.csv](../data/analytics/12_return_on_assets.csv) | 15 | 4 |
| [data/analytics/13_return_on_equity.csv](../data/analytics/13_return_on_equity.csv) | 15 | 4 |
| [data/analytics/14_free_cash_flow.csv](../data/analytics/14_free_cash_flow.csv) | 15 | 6 |
| [data/analytics/15_free_cash_flow_growth.csv](../data/analytics/15_free_cash_flow_growth.csv) | 15 | 5 |
| [data/analytics/16_peer_benchmarking.csv](../data/analytics/16_peer_benchmarking.csv) | 15 | 7 |
| [data/analytics/17_consolidated_financial_performance.csv](../data/analytics/17_consolidated_financial_performance.csv) | 15 | 12 |
| [data/analytics/18_data_quality_warnings.csv](../data/analytics/18_data_quality_warnings.csv) | 5 | 6 |
| [data/analytics/analytical_query_summary.csv](../data/analytics/analytical_query_summary.csv) | 18 | 8 |
| [data/analytics/database_validation_report.csv](../data/analytics/database_validation_report.csv) | 1217 | 6 |
| [data/kpi/business_recommendations.csv](../data/kpi/business_recommendations.csv) | 19 | 13 |
| [data/kpi/financial_insights.csv](../data/kpi/financial_insights.csv) | 90 | 15 |
| [data/kpi/financial_kpis.csv](../data/kpi/financial_kpis.csv) | 15 | 38 |
| [data/kpi/kpi_calculation_summary.csv](../data/kpi/kpi_calculation_summary.csv) | 30 | 12 |
| [data/kpi/kpi_data_dictionary.csv](../data/kpi/kpi_data_dictionary.csv) | 30 | 12 |
| [data/kpi/kpi_data_quality.csv](../data/kpi/kpi_data_quality.csv) | 89 | 6 |
| [data/kpi/kpi_validation_report.csv](../data/kpi/kpi_validation_report.csv) | 1340 | 6 |
| [data/kpi/peer_performance_summary.csv](../data/kpi/peer_performance_summary.csv) | 30 | 16 |
| [data/powerbi/DimCompany.csv](../data/powerbi/DimCompany.csv) | 3 | 3 |
| [data/powerbi/DimFiscalYear.csv](../data/powerbi/DimFiscalYear.csv) | 5 | 3 |
| [data/powerbi/DimKPI.csv](../data/powerbi/DimKPI.csv) | 30 | 10 |
| [data/powerbi/DimScenario.csv](../data/powerbi/DimScenario.csv) | 16 | 11 |
| [data/powerbi/DimWarningRule.csv](../data/powerbi/DimWarningRule.csv) | 17 | 12 |
| [data/powerbi/FactCategoryScore.csv](../data/powerbi/FactCategoryScore.csv) | 90 | 13 |
| [data/powerbi/FactDataQuality.csv](../data/powerbi/FactDataQuality.csv) | 6 | 7 |
| [data/powerbi/FactFinancials.csv](../data/powerbi/FactFinancials.csv) | 15 | 25 |
| [data/powerbi/FactHealthScore.csv](../data/powerbi/FactHealthScore.csv) | 15 | 21 |
| [data/powerbi/FactKPI.csv](../data/powerbi/FactKPI.csv) | 450 | 8 |
| [data/powerbi/FactManagementActions.csv](../data/powerbi/FactManagementActions.csv) | 23 | 24 |
| [data/powerbi/FactPersistentRisk.csv](../data/powerbi/FactPersistentRisk.csv) | 11 | 29 |
| [data/powerbi/FactRiskProfile.csv](../data/powerbi/FactRiskProfile.csv) | 15 | 23 |
| [data/powerbi/FactStressActions.csv](../data/powerbi/FactStressActions.csv) | 146 | 23 |
| [data/powerbi/FactStressBreakEven.csv](../data/powerbi/FactStressBreakEven.csv) | 48 | 37 |
| [data/powerbi/FactStressFinancials.csv](../data/powerbi/FactStressFinancials.csv) | 48 | 44 |
| [data/powerbi/FactStressHealth.csv](../data/powerbi/FactStressHealth.csv) | 48 | 27 |
| [data/powerbi/FactStressKPI.csv](../data/powerbi/FactStressKPI.csv) | 1440 | 9 |
| [data/powerbi/FactStressRankings.csv](../data/powerbi/FactStressRankings.csv) | 48 | 103 |
| [data/powerbi/FactStressResilience.csv](../data/powerbi/FactStressResilience.csv) | 48 | 95 |
| [data/powerbi/FactStressRisk.csv](../data/powerbi/FactStressRisk.csv) | 48 | 30 |
| [data/powerbi/FactStressWarnings.csv](../data/powerbi/FactStressWarnings.csv) | 816 | 34 |
| [data/powerbi/FactWarnings.csv](../data/powerbi/FactWarnings.csv) | 255 | 28 |
| [data/powerbi/powerbi_dataset_manifest.csv](../data/powerbi/powerbi_dataset_manifest.csv) | 23 | 9 |
| [data/powerbi/powerbi_relationships.csv](../data/powerbi/powerbi_relationships.csv) | 48 | 7 |
| [data/powerbi/powerbi_validation_report.csv](../data/powerbi/powerbi_validation_report.csv) | 136 | 4 |
| [data/processed/annual_financial_data.csv](../data/processed/annual_financial_data.csv) | 15 | 25 |
| [data/processed/annual_financial_data_preliminary.csv](../data/processed/annual_financial_data_preliminary.csv) | 15 | 29 |
| [data/processed/annual_financial_data_reconciled.csv](../data/processed/annual_financial_data_reconciled.csv) | 15 | 30 |
| [data/processed/annual_financial_data_transformed.csv](../data/processed/annual_financial_data_transformed.csv) | 15 | 30 |
| [data/processed/debt_reconciliation_log.csv](../data/processed/debt_reconciliation_log.csv) | 4 | 14 |
| [data/processed/financial_data_quality_notes.csv](../data/processed/financial_data_quality_notes.csv) | 6 | 6 |
| [data/processed/financial_metric_sources.csv](../data/processed/financial_metric_sources.csv) | 360 | 7 |
| [data/processed/financial_transformation_log.csv](../data/processed/financial_transformation_log.csv) | 40 | 7 |
| [data/processed/financial_validation_report.csv](../data/processed/financial_validation_report.csv) | 209 | 5 |
| [data/processed/metric_availability.csv](../data/processed/metric_availability.csv) | 57 | 5 |
| [data/scoring/category_health_scores.csv](../data/scoring/category_health_scores.csv) | 90 | 13 |
| [data/scoring/financial_health_scores.csv](../data/scoring/financial_health_scores.csv) | 15 | 21 |
| [data/scoring/health_score_peer_rankings.csv](../data/scoring/health_score_peer_rankings.csv) | 15 | 13 |
| [data/scoring/health_score_trends.csv](../data/scoring/health_score_trends.csv) | 15 | 11 |
| [data/scoring/health_score_validation_report.csv](../data/scoring/health_score_validation_report.csv) | 5314 | 6 |
| [data/scoring/kpi_score_contributions.csv](../data/scoring/kpi_score_contributions.csv) | 180 | 11 |
| [data/scoring/normalization_summary.csv](../data/scoring/normalization_summary.csv) | 12 | 13 |
| [data/scoring/normalized_kpi_scores.csv](../data/scoring/normalized_kpi_scores.csv) | 180 | 21 |
| [data/scoring/score_sensitivity_results.csv](../data/scoring/score_sensitivity_results.csv) | 75 | 16 |
| [data/scoring/score_sensitivity_summary.csv](../data/scoring/score_sensitivity_summary.csv) | 15 | 14 |
| [data/scoring/scoring_coverage_report.csv](../data/scoring/scoring_coverage_report.csv) | 105 | 9 |
| [data/scoring/scoring_data_quality.csv](../data/scoring/scoring_data_quality.csv) | 29 | 6 |
| [data/scoring/sensitivity_peer_rankings.csv](../data/scoring/sensitivity_peer_rankings.csv) | 75 | 13 |
| [data/scoring/sensitivity_scenario_weights.csv](../data/scoring/sensitivity_scenario_weights.csv) | 30 | 7 |
| [data/stress_testing/financial_stress_impact.csv](../data/stress_testing/financial_stress_impact.csv) | 960 | 19 |
| [data/stress_testing/stress_baseline_financial_data.csv](../data/stress_testing/stress_baseline_financial_data.csv) | 3 | 28 |
| [data/stress_testing/stress_baseline_kpi_reconciliation.csv](../data/stress_testing/stress_baseline_kpi_reconciliation.csv) | 90 | 8 |
| [data/stress_testing/stress_baseline_risk_reconciliation.csv](../data/stress_testing/stress_baseline_risk_reconciliation.csv) | 42 | 7 |
| [data/stress_testing/stress_baseline_score_reconciliation.csv](../data/stress_testing/stress_baseline_score_reconciliation.csv) | 72 | 8 |
| [data/stress_testing/stress_baseline_warning_reconciliation.csv](../data/stress_testing/stress_baseline_warning_reconciliation.csv) | 357 | 9 |
| [data/stress_testing/stress_break_even_assumptions.csv](../data/stress_testing/stress_break_even_assumptions.csv) | 12 | 4 |
| [data/stress_testing/stress_break_even_impact.csv](../data/stress_testing/stress_break_even_impact.csv) | 48 | 45 |
| [data/stress_testing/stress_break_even_internal_validation.csv](../data/stress_testing/stress_break_even_internal_validation.csv) | 336 | 5 |
| [data/stress_testing/stress_break_even_results.csv](../data/stress_testing/stress_break_even_results.csv) | 48 | 37 |
| [data/stress_testing/stress_category_health_scores.csv](../data/stress_testing/stress_category_health_scores.csv) | 288 | 23 |
| [data/stress_testing/stress_category_score_impact.csv](../data/stress_testing/stress_category_score_impact.csv) | 288 | 29 |
| [data/stress_testing/stress_company_break_even_summary.csv](../data/stress_testing/stress_company_break_even_summary.csv) | 3 | 20 |
| [data/stress_testing/stress_company_management_summary.csv](../data/stress_testing/stress_company_management_summary.csv) | 3 | 14 |
| [data/stress_testing/stress_company_resilience_summary.csv](../data/stress_testing/stress_company_resilience_summary.csv) | 3 | 23 |
| [data/stress_testing/stress_company_score_summary.csv](../data/stress_testing/stress_company_score_summary.csv) | 3 | 20 |
| [data/stress_testing/stress_company_warning_summary.csv](../data/stress_testing/stress_company_warning_summary.csv) | 3 | 19 |
| [data/stress_testing/stress_consolidated_management_actions.csv](../data/stress_testing/stress_consolidated_management_actions.csv) | 146 | 22 |
| [data/stress_testing/stress_cost_structure_sensitivity.csv](../data/stress_testing/stress_cost_structure_sensitivity.csv) | 144 | 38 |
| [data/stress_testing/stress_financial_resilience_scores.csv](../data/stress_testing/stress_financial_resilience_scores.csv) | 48 | 95 |
| [data/stress_testing/stress_health_score_impact.csv](../data/stress_testing/stress_health_score_impact.csv) | 48 | 43 |
| [data/stress_testing/stress_kpi_calculation_summary.csv](../data/stress_testing/stress_kpi_calculation_summary.csv) | 30 | 12 |
| [data/stress_testing/stress_kpi_data_quality.csv](../data/stress_testing/stress_kpi_data_quality.csv) | 192 | 8 |
| [data/stress_testing/stress_kpi_impact.csv](../data/stress_testing/stress_kpi_impact.csv) | 960 | 23 |
| [data/stress_testing/stress_kpi_impact_summary.csv](../data/stress_testing/stress_kpi_impact_summary.csv) | 48 | 16 |
| [data/stress_testing/stress_kpi_score_contributions.csv](../data/stress_testing/stress_kpi_score_contributions.csv) | 576 | 23 |
| [data/stress_testing/stress_management_recommendations.csv](../data/stress_testing/stress_management_recommendations.csv) | 165 | 34 |
| [data/stress_testing/stress_newly_triggered_warnings.csv](../data/stress_testing/stress_newly_triggered_warnings.csv) | 147 | 40 |
| [data/stress_testing/stress_normalized_kpi_scores.csv](../data/stress_testing/stress_normalized_kpi_scores.csv) | 576 | 20 |
| [data/stress_testing/stress_recommendation_internal_validation.csv](../data/stress_testing/stress_recommendation_internal_validation.csv) | 628 | 5 |
| [data/stress_testing/stress_recommendation_rule_dictionary.csv](../data/stress_testing/stress_recommendation_rule_dictionary.csv) | 24 | 11 |
| [data/stress_testing/stress_recommendation_rule_evaluations.csv](../data/stress_testing/stress_recommendation_rule_evaluations.csv) | 384 | 30 |
| [data/stress_testing/stress_resilience_dimension_contributions.csv](../data/stress_testing/stress_resilience_dimension_contributions.csv) | 240 | 11 |
| [data/stress_testing/stress_resilience_impact.csv](../data/stress_testing/stress_resilience_impact.csv) | 48 | 99 |
| [data/stress_testing/stress_resilience_internal_validation.csv](../data/stress_testing/stress_resilience_internal_validation.csv) | 441 | 5 |
| [data/stress_testing/stress_resilience_methodology.csv](../data/stress_testing/stress_resilience_methodology.csv) | 5 | 5 |
| [data/stress_testing/stress_resilience_peer_rankings.csv](../data/stress_testing/stress_resilience_peer_rankings.csv) | 48 | 103 |
| [data/stress_testing/stress_risk_impact.csv](../data/stress_testing/stress_risk_impact.csv) | 48 | 41 |
| [data/stress_testing/stress_scenario_dictionary.csv](../data/stress_testing/stress_scenario_dictionary.csv) | 16 | 10 |
| [data/stress_testing/stress_scenario_management_summary.csv](../data/stress_testing/stress_scenario_management_summary.csv) | 48 | 25 |
| [data/stress_testing/stress_scenario_risk_profiles.csv](../data/stress_testing/stress_scenario_risk_profiles.csv) | 48 | 30 |
| [data/stress_testing/stress_scenario_summary.csv](../data/stress_testing/stress_scenario_summary.csv) | 48 | 50 |
| [data/stress_testing/stress_severe_break_even_comparison.csv](../data/stress_testing/stress_severe_break_even_comparison.csv) | 3 | 45 |
| [data/stress_testing/stress_severe_management_action_plan.csv](../data/stress_testing/stress_severe_management_action_plan.csv) | 17 | 22 |
| [data/stress_testing/stress_severe_management_summary.csv](../data/stress_testing/stress_severe_management_summary.csv) | 3 | 25 |
| [data/stress_testing/stress_severe_resilience_comparison.csv](../data/stress_testing/stress_severe_resilience_comparison.csv) | 3 | 103 |
| [data/stress_testing/stress_severe_risk_comparison.csv](../data/stress_testing/stress_severe_risk_comparison.csv) | 3 | 41 |
| [data/stress_testing/stress_simulation_policies.csv](../data/stress_testing/stress_simulation_policies.csv) | 24 | 3 |
| [data/stress_testing/stress_source_validation.csv](../data/stress_testing/stress_source_validation.csv) | 4 | 6 |
| [data/stress_testing/stress_testing_validation_failures.csv](../data/stress_testing/stress_testing_validation_failures.csv) | 0 | 7 |
| [data/stress_testing/stress_testing_validation_report.csv](../data/stress_testing/stress_testing_validation_report.csv) | 8619 | 7 |
| [data/stress_testing/stress_testing_validation_summary.csv](../data/stress_testing/stress_testing_validation_summary.csv) | 19 | 5 |
| [data/stress_testing/stress_triggered_warnings.csv](../data/stress_testing/stress_triggered_warnings.csv) | 195 | 34 |
| [data/stress_testing/stress_warning_evaluations.csv](../data/stress_testing/stress_warning_evaluations.csv) | 816 | 34 |
| [data/stress_testing/stress_warning_impact.csv](../data/stress_testing/stress_warning_impact.csv) | 816 | 40 |
| [data/stress_testing/stress_warnings_no_longer_triggered.csv](../data/stress_testing/stress_warnings_no_longer_triggered.csv) | 0 | 40 |
| [data/stress_testing/stressed_financial_health_scores.csv](../data/stress_testing/stressed_financial_health_scores.csv) | 48 | 27 |
| [data/stress_testing/stressed_financial_kpis.csv](../data/stress_testing/stressed_financial_kpis.csv) | 48 | 46 |
| [data/stress_testing/stressed_financial_statements.csv](../data/stress_testing/stressed_financial_statements.csv) | 48 | 44 |
| [data/warnings/annual_risk_summary.csv](../data/warnings/annual_risk_summary.csv) | 5 | 20 |
| [data/warnings/category_risk_profiles.csv](../data/warnings/category_risk_profiles.csv) | 105 | 24 |
| [data/warnings/company_management_review_summary.csv](../data/warnings/company_management_review_summary.csv) | 15 | 19 |
| [data/warnings/company_risk_profiles.csv](../data/warnings/company_risk_profiles.csv) | 15 | 23 |
| [data/warnings/company_risk_trends.csv](../data/warnings/company_risk_trends.csv) | 15 | 18 |
| [data/warnings/consolidated_management_actions.csv](../data/warnings/consolidated_management_actions.csv) | 23 | 23 |
| [data/warnings/financial_warning_evaluations.csv](../data/warnings/financial_warning_evaluations.csv) | 255 | 28 |
| [data/warnings/latest_company_risk_comparison.csv](../data/warnings/latest_company_risk_comparison.csv) | 3 | 23 |
| [data/warnings/latest_management_action_plan.csv](../data/warnings/latest_management_action_plan.csv) | 2 | 23 |
| [data/warnings/latest_persistent_risks.csv](../data/warnings/latest_persistent_risks.csv) | 3 | 29 |
| [data/warnings/persistent_financial_risks.csv](../data/warnings/persistent_financial_risks.csv) | 11 | 29 |
| [data/warnings/resolved_financial_warnings.csv](../data/warnings/resolved_financial_warnings.csv) | 13 | 29 |
| [data/warnings/risk_management_recommendations.csv](../data/warnings/risk_management_recommendations.csv) | 27 | 31 |
| [data/warnings/triggered_financial_warnings.csv](../data/warnings/triggered_financial_warnings.csv) | 27 | 28 |
| [data/warnings/unavailable_warning_evaluations.csv](../data/warnings/unavailable_warning_evaluations.csv) | 39 | 28 |
| [data/warnings/warning_lifecycle_history.csv](../data/warnings/warning_lifecycle_history.csv) | 255 | 29 |
| [data/warnings/warning_lifecycle_summary.csv](../data/warnings/warning_lifecycle_summary.csv) | 15 | 17 |
| [data/warnings/warning_system_validation_report.csv](../data/warnings/warning_system_validation_report.csv) | 10278 | 6 |

## 3. CSV Column Dictionary

### data/analytics/01_company_financial_overview.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| revenue_billions | float64 | 0 |
| net_income_billions | float64 | 0 |

### data/analytics/02_annual_revenue_trends.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| revenue_billions | float64 | 0 |

### data/analytics/03_revenue_growth_yoy.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| revenue_billions | float64 | 0 |
| previous_revenue_billions | float64 | 3 |
| revenue_growth_pct | float64 | 3 |

### data/analytics/04_revenue_cagr.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| starting_revenue_billions | float64 | 0 |
| ending_revenue_billions | float64 | 0 |
| revenue_cagr_pct | float64 | 0 |

### data/analytics/05_gross_profit_margin.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| gross_profit_billions | float64 | 0 |
| gross_profit_margin_pct | float64 | 0 |

### data/analytics/06_operating_profit_margin.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| operating_income_billions | float64 | 0 |
| operating_margin_pct | float64 | 0 |

### data/analytics/07_net_profit_margin.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| net_income_billions | float64 | 0 |
| net_profit_margin_pct | float64 | 0 |

### data/analytics/08_current_ratio.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| company_name | str | 0 |
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| current_ratio | float64 | 0 |

### data/analytics/09_working_capital.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| current_assets_billions | float64 | 0 |
| current_liabilities_billions | float64 | 0 |
| working_capital_billions | float64 | 0 |
| working_capital_status | str | 0 |

### data/analytics/10_debt_to_equity_ratio.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| total_debt_billions | float64 | 0 |
| equity_billions | float64 | 0 |
| debt_to_equity_ratio | float64 | 0 |
| data_quality_status | str | 0 |

### data/analytics/11_debt_to_assets_ratio.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| debt_to_assets_pct | float64 | 0 |
| data_quality_status | str | 0 |

### data/analytics/12_return_on_assets.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| average_assets_billions | float64 | 3 |
| return_on_assets_pct | float64 | 3 |

### data/analytics/13_return_on_equity.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| average_equity_billions | float64 | 3 |
| return_on_equity_pct | float64 | 3 |

### data/analytics/14_free_cash_flow.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| operating_cash_flow_billions | float64 | 0 |
| capital_expenditure_billions | float64 | 0 |
| free_cash_flow_billions | float64 | 0 |
| cash_flow_status | str | 0 |

### data/analytics/15_free_cash_flow_growth.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| free_cash_flow_billions | float64 | 0 |
| previous_fcf_billions | float64 | 3 |
| fcf_growth_pct | float64 | 3 |

### data/analytics/16_peer_benchmarking.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| revenue_billions | float64 | 0 |
| net_profit_margin_pct | float64 | 0 |
| revenue_rank | int64 | 0 |
| profitability_rank | int64 | 0 |

### data/analytics/17_consolidated_financial_performance.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| revenue_billions | float64 | 0 |
| net_income_billions | float64 | 0 |
| total_assets_billions | float64 | 0 |
| equity_billions | float64 | 0 |
| operating_cash_flow_billions | float64 | 0 |
| free_cash_flow_billions | float64 | 0 |
| net_profit_margin_pct | float64 | 0 |
| current_ratio | float64 | 0 |

### data/analytics/18_data_quality_warnings.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | str | 0 |
| warning_type | str | 0 |
| status | str | 0 |
| details | str | 0 |
| recommended_action | str | 0 |

### data/analytics/analytical_query_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| query_number | int64 | 0 |
| report_name | str | 0 |
| expected_rows | int64 | 0 |
| actual_rows | int64 | 0 |
| column_count | int64 | 0 |
| null_values | int64 | 0 |
| execution_status | str | 0 |
| output_file | str | 0 |

### data/analytics/database_validation_report.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| category | str | 0 |
| ticker | str | 0 |
| fiscal_year | str | 0 |
| check_name | str | 0 |
| status | str | 0 |
| details | str | 127 |

### data/kpi/business_recommendations.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| recommendation_id | str | 0 |
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| category | str | 0 |
| priority | str | 0 |
| related_kpi | str | 0 |
| observed_value | float64 | 0 |
| unit | str | 0 |
| business_observation | str | 0 |
| recommended_action | str | 0 |
| monitoring_frequency | str | 0 |
| data_quality_status | str | 0 |

### data/kpi/financial_insights.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| insight_id | str | 0 |
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| category | str | 0 |
| kpi_key | str | 0 |
| kpi_name | str | 0 |
| current_value | float64 | 0 |
| previous_value | float64 | 3 |
| change | float64 | 3 |
| change_unit | str | 0 |
| unit | str | 0 |
| assessment | str | 0 |
| insight | str | 0 |
| data_quality_status | str | 0 |

### data/kpi/financial_kpis.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| revenue_growth_yoy | float64 | 3 |
| net_income_growth_yoy | float64 | 3 |
| operating_income_growth_yoy | float64 | 3 |
| revenue_cagr | float64 | 12 |
| total_assets_growth_yoy | float64 | 3 |
| gross_profit_margin | float64 | 0 |
| operating_profit_margin | float64 | 0 |
| net_profit_margin | float64 | 0 |
| return_on_assets | float64 | 3 |
| return_on_equity | float64 | 3 |
| current_ratio | float64 | 0 |
| cash_ratio | float64 | 0 |
| working_capital | int64 | 0 |
| working_capital_to_revenue | float64 | 0 |
| operating_cash_flow_ratio | float64 | 0 |
| total_debt | int64 | 0 |
| debt_to_equity_ratio | float64 | 0 |
| debt_to_assets_ratio | float64 | 0 |
| liabilities_to_assets_ratio | float64 | 0 |
| equity_to_assets_ratio | float64 | 0 |
| asset_turnover_ratio | float64 | 3 |
| equity_multiplier | float64 | 3 |
| operating_expense_ratio | float64 | 0 |
| cost_of_revenue_ratio | float64 | 0 |
| free_cash_flow | int64 | 0 |
| free_cash_flow_margin | float64 | 0 |
| operating_cash_flow_margin | float64 | 0 |
| free_cash_flow_growth | float64 | 3 |
| capital_expenditure_to_revenue | float64 | 0 |
| cash_conversion_ratio | float64 | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| financial_data_status | str | 0 |

### data/kpi/kpi_calculation_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| kpi_key | str | 0 |
| kpi_name | str | 0 |
| category | str | 0 |
| unit | str | 0 |
| total_positions | int64 | 0 |
| calculated_values | int64 | 0 |
| null_values | int64 | 0 |
| expected_null_values | int64 | 0 |
| unexpected_null_values | int64 | 0 |
| unexpected_populated_values | int64 | 0 |
| availability_pct | float64 | 0 |
| calculation_status | str | 0 |

### data/kpi/kpi_data_dictionary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| kpi_key | str | 0 |
| kpi_name | str | 0 |
| category | str | 0 |
| formula | str | 0 |
| unit | str | 0 |
| dependencies | str | 0 |
| interpretation | str | 0 |
| direction | str | 0 |
| requires_previous_year | bool | 0 |
| debt_sensitive | bool | 0 |
| frequency | str | 0 |
| calculation_rule | str | 0 |

### data/kpi/kpi_data_quality.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | str | 0 |
| kpi_key | str | 0 |
| issue_type | str | 0 |
| status | str | 0 |
| details | str | 0 |

### data/kpi/kpi_validation_report.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| category | str | 0 |
| ticker | str | 0 |
| fiscal_year | str | 0 |
| check_name | str | 0 |
| status | str | 0 |
| details | str | 44 |

### data/kpi/peer_performance_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| fiscal_year | int64 | 0 |
| category | str | 0 |
| kpi_key | str | 0 |
| kpi_name | str | 0 |
| unit | str | 0 |
| AAPL | float64 | 0 |
| GOOGL | float64 | 0 |
| MSFT | float64 | 0 |
| highest_value | float64 | 0 |
| highest_company | str | 0 |
| lowest_value | float64 | 0 |
| lowest_company | str | 0 |
| preferred_direction | str | 0 |
| preferred_company | str | 0 |
| comparison_status | str | 0 |
| data_quality_status | str | 0 |

### data/powerbi/DimCompany.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| currency | str | 0 |

### data/powerbi/DimFiscalYear.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| fiscal_year | int64 | 0 |
| fiscal_year_label | str | 0 |
| year_sort_order | int64 | 0 |

### data/powerbi/DimKPI.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| kpi_key | str | 0 |
| kpi_name | str | 0 |
| kpi_category | str | 0 |
| unit | str | 0 |
| formula | str | 0 |
| interpretation | str | 0 |
| direction | str | 0 |
| requires_previous_year | bool | 0 |
| debt_sensitive | bool | 0 |
| kpi_sort_order | int64 | 0 |

### data/powerbi/DimScenario.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| revenue_decline_pct | float64 | 0 |
| operating_expense_increase_pct | float64 | 0 |
| gross_margin_compression_pp | float64 | 0 |
| operating_cash_flow_reduction_pct | float64 | 0 |
| description | str | 0 |
| stress_model_version | str | 0 |
| scenario_sort_order | int64 | 0 |

### data/powerbi/DimWarningRule.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| metric | str | 0 |
| comparison_type | str | 0 |
| operator | str | 0 |
| threshold | float64 | 0 |
| configured_severity | str | 0 |
| unit | str | 0 |
| description | str | 0 |
| recommendation | str | 0 |
| rule_sort_order | int64 | 0 |

### data/powerbi/FactCategoryScore.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| category | str | 0 |
| configured_weight | float64 | 0 |
| available_weight | float64 | 0 |
| coverage_pct | float64 | 0 |
| available_kpis | int64 | 0 |
| configured_kpis | int64 | 0 |
| category_score | float64 | 6 |
| weighted_points | float64 | 6 |
| category_status | str | 0 |
| model_version | str | 0 |

### data/powerbi/FactDataQuality.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| quality_note_key | str | 0 |
| ticker | str | 0 |
| fiscal_year | str | 0 |
| metric | str | 0 |
| status | str | 0 |
| details | str | 0 |
| source | str | 0 |

### data/powerbi/FactFinancials.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| revenue | int64 | 0 |
| cost_of_revenue | int64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | int64 | 0 |
| net_income | int64 | 0 |
| total_assets | int64 | 0 |
| total_liabilities | int64 | 0 |
| shareholders_equity | int64 | 0 |
| current_assets | int64 | 0 |
| current_liabilities | int64 | 0 |
| cash_and_equivalents | int64 | 0 |
| short_term_debt | float64 | 0 |
| long_term_debt | float64 | 0 |
| retained_earnings | int64 | 0 |
| operating_cash_flow | int64 | 0 |
| investing_cash_flow | int64 | 0 |
| financing_cash_flow | int64 | 0 |
| capital_expenditure | int64 | 0 |
| free_cash_flow | float64 | 0 |

### data/powerbi/FactHealthScore.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| financial_health_score | float64 | 3 |
| health_classification | str | 0 |
| available_kpis | int64 | 0 |
| configured_kpis | int64 | 0 |
| available_weight | float64 | 0 |
| coverage_pct | float64 | 0 |
| score_status | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| model_version | str | 0 |
| growth_score | float64 | 3 |
| profitability_score | float64 | 0 |
| liquidity_score | float64 | 0 |
| solvency_score | float64 | 0 |
| efficiency_score | float64 | 3 |
| cash_flow_score | float64 | 0 |

### data/powerbi/FactKPI.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| kpi_key | str | 0 |
| kpi_value | float64 | 39 |
| value_available | bool | 0 |

### data/powerbi/FactManagementActions.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| action_key | str | 0 |
| action_id | str | 0 |
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| risk_category | str | 0 |
| action_group | str | 0 |
| related_rule_ids | str | 0 |
| related_warning_count | int64 | 0 |
| persistent_warning_count | int64 | 0 |
| maximum_consecutive_years | int64 | 0 |
| priority_score | int64 | 0 |
| action_priority | str | 0 |
| suggested_review_window | str | 0 |
| suggested_owner | str | 0 |
| review_objective | str | 0 |
| management_recommendation | str | 0 |
| follow_up_metrics | str | 0 |
| supporting_evidence | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| action_status | str | 0 |
| warning_model_version | str | 0 |

### data/powerbi/FactPersistentRisk.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| evaluation_status | str | 0 |
| previous_evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | float64 | 0 |
| risk_lifecycle | str | 0 |
| consecutive_trigger_years | float64 | 0 |
| cumulative_trigger_count | int64 | 0 |
| longest_observed_streak | int64 | 0 |
| first_observed_trigger_year | float64 | 0 |
| last_observed_trigger_year | float64 | 0 |
| persistent_risk | bool | 0 |
| current_value | float64 | 0 |
| evaluated_value | float64 | 0 |
| threshold | float64 | 0 |
| operator | str | 0 |
| unit | str | 0 |
| evidence | str | 0 |
| recommendation | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |

### data/powerbi/FactRiskProfile.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| triggered_warnings | int64 | 0 |
| normal_evaluations | int64 | 0 |
| unavailable_evaluations | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| evaluation_coverage_pct | float64 | 0 |
| warning_trigger_rate_pct | float64 | 0 |
| risk_level | str | 0 |
| risk_severity_score | float64 | 1 |
| coverage_status | str | 0 |
| highest_priority_rules | str | 5 |

### data/powerbi/FactStressActions.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| action_key | str | 0 |
| action_id | str | 0 |
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| management_area | str | 0 |
| priority_score | int64 | 0 |
| action_priority | str | 0 |
| suggested_review_window | str | 0 |
| related_rule_ids | str | 0 |
| related_recommendation_count | int64 | 0 |
| suggested_owner | str | 0 |
| management_recommendation | str | 0 |
| follow_up_metrics | str | 0 |
| action_impact_status | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| action_status | str | 0 |
| stress_model_version | str | 0 |
| recommendation_model_version | str | 0 |

### data/powerbi/FactStressBreakEven.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| break_even_model_version | str | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| estimated_variable_costs | float64 | 0 |
| estimated_fixed_costs | float64 | 0 |
| variable_cost_ratio_pct | float64 | 0 |
| contribution_margin | float64 | 0 |
| contribution_margin_ratio_pct | float64 | 0 |
| modeled_operating_income | float64 | 0 |
| break_even_revenue | float64 | 0 |
| margin_of_safety | float64 | 0 |
| margin_of_safety_pct | float64 | 0 |
| maximum_additional_revenue_decline_pct | float64 | 0 |
| required_revenue_increase_pct | float64 | 0 |
| degree_of_operating_leverage | float64 | 0 |
| break_even_operating_income | float64 | 0 |
| operating_status | str | 0 |
| calculation_status | str | 0 |
| variable_cost_of_revenue_share_pct | float64 | 0 |
| variable_operating_expense_share_pct | float64 | 0 |
| cost_behavior_assumption | str | 0 |

### data/powerbi/FactStressFinancials.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| revenue_decline_pct | float64 | 0 |
| operating_expense_increase_pct | float64 | 0 |
| gross_margin_compression_pp | float64 | 0 |
| operating_cash_flow_reduction_pct | float64 | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| net_income | float64 | 0 |
| operating_cash_flow | float64 | 0 |
| free_cash_flow | float64 | 0 |
| total_assets | float64 | 0 |
| total_liabilities | float64 | 0 |
| shareholders_equity | float64 | 0 |
| current_assets | float64 | 0 |
| current_liabilities | float64 | 0 |
| cash_and_equivalents | float64 | 0 |
| short_term_debt | float64 | 0 |
| long_term_debt | float64 | 0 |
| retained_earnings | float64 | 0 |
| investing_cash_flow | float64 | 0 |
| financing_cash_flow | float64 | 0 |
| capital_expenditure | float64 | 0 |
| gross_margin_pct | float64 | 0 |
| operating_margin_pct | float64 | 0 |
| net_margin_pct | float64 | 0 |
| free_cash_flow_margin_pct | float64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| balance_sheet_assumption | str | 0 |
| cash_flow_assumption | str | 0 |
| stress_model_version | str | 0 |

### data/powerbi/FactStressHealth.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| scoring_model_version | str | 0 |
| financial_health_score | float64 | 0 |
| health_classification | str | 0 |
| available_kpis | int64 | 0 |
| configured_kpis | int64 | 0 |
| available_weight | float64 | 0 |
| coverage_pct | float64 | 0 |
| score_status | str | 0 |
| growth_score | float64 | 0 |
| profitability_score | float64 | 0 |
| liquidity_score | float64 | 0 |
| solvency_score | float64 | 0 |
| efficiency_score | float64 | 0 |
| cash_flow_score | float64 | 0 |

### data/powerbi/FactStressKPI.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| kpi_key | str | 0 |
| kpi_value | float64 | 0 |
| value_available | bool | 0 |

### data/powerbi/FactStressRankings.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| revenue_decline_pct | float64 | 0 |
| operating_expense_increase_pct | float64 | 0 |
| gross_margin_compression_pp | float64 | 0 |
| operating_cash_flow_reduction_pct | float64 | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| net_income | float64 | 0 |
| operating_cash_flow | float64 | 0 |
| free_cash_flow | float64 | 0 |
| total_assets | float64 | 0 |
| total_liabilities | float64 | 0 |
| shareholders_equity | float64 | 0 |
| current_assets | float64 | 0 |
| current_liabilities | float64 | 0 |
| cash_and_equivalents | float64 | 0 |
| short_term_debt | float64 | 0 |
| long_term_debt | float64 | 0 |
| retained_earnings | float64 | 0 |
| investing_cash_flow | float64 | 0 |
| financing_cash_flow | float64 | 0 |
| capital_expenditure | float64 | 0 |
| gross_margin_pct | float64 | 0 |
| operating_margin_pct | float64 | 0 |
| net_margin_pct | float64 | 0 |
| free_cash_flow_margin_pct | float64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| balance_sheet_assumption | str | 0 |
| cash_flow_assumption | str | 0 |
| stress_model_version | str | 0 |
| baseline_health_score | float64 | 0 |
| stressed_health_score | float64 | 0 |
| score_change_points | float64 | 0 |
| score_deterioration_points | float64 | 0 |
| baseline_classification | str | 0 |
| stressed_classification | str | 0 |
| score_status | str | 0 |
| coverage_pct | float64 | 0 |
| baseline_risk_level | str | 0 |
| stressed_risk_level | str | 0 |
| baseline_warning_count | int64 | 0 |
| stressed_warning_count | int64 | 0 |
| newly_triggered_warnings | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| coverage_status | str | 0 |
| risk_impact_status | str | 0 |
| break_even_revenue | float64 | 0 |
| margin_of_safety | float64 | 0 |
| margin_of_safety_pct | float64 | 0 |
| baseline_margin_of_safety_pct | float64 | 0 |
| margin_of_safety_change_points | float64 | 0 |
| degree_of_operating_leverage | float64 | 0 |
| operating_status | str | 0 |
| calculation_status | str | 0 |
| baseline_revenue | float64 | 0 |
| baseline_operating_income | float64 | 0 |
| baseline_net_income | float64 | 0 |
| baseline_free_cash_flow | float64 | 0 |
| financial_strength_score | float64 | 0 |
| health_retention_score | float64 | 0 |
| risk_resistance_score | float64 | 0 |
| operating_resilience_score | float64 | 0 |
| cash_flow_resilience_score | float64 | 0 |
| health_score_retention_pct | float64 | 0 |
| free_cash_flow_retention_pct | float64 | 0 |
| financial_resilience_score | float64 | 0 |
| resilience_classification | str | 0 |
| available_dimensions | int64 | 0 |
| resilience_coverage_pct | float64 | 0 |
| resilience_score_status | str | 0 |
| resilience_model_version | str | 0 |
| financial_strength_score_weighted_points | float64 | 0 |
| health_retention_score_weighted_points | float64 | 0 |
| risk_resistance_score_weighted_points | float64 | 0 |
| operating_resilience_score_weighted_points | float64 | 0 |
| cash_flow_resilience_score_weighted_points | float64 | 0 |
| baseline_resilience_score | float64 | 0 |
| resilience_score_change_points | float64 | 0 |
| baseline_resilience_classification | str | 0 |
| resilience_impact_status | str | 0 |
| resilience_peer_rank | int64 | 0 |
| ranking_status | str | 0 |
| baseline_peer_rank | int64 | 0 |
| peer_rank_change | int64 | 0 |

### data/powerbi/FactStressResilience.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| revenue_decline_pct | float64 | 0 |
| operating_expense_increase_pct | float64 | 0 |
| gross_margin_compression_pp | float64 | 0 |
| operating_cash_flow_reduction_pct | float64 | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| net_income | float64 | 0 |
| operating_cash_flow | float64 | 0 |
| free_cash_flow | float64 | 0 |
| total_assets | float64 | 0 |
| total_liabilities | float64 | 0 |
| shareholders_equity | float64 | 0 |
| current_assets | float64 | 0 |
| current_liabilities | float64 | 0 |
| cash_and_equivalents | float64 | 0 |
| short_term_debt | float64 | 0 |
| long_term_debt | float64 | 0 |
| retained_earnings | float64 | 0 |
| investing_cash_flow | float64 | 0 |
| financing_cash_flow | float64 | 0 |
| capital_expenditure | float64 | 0 |
| gross_margin_pct | float64 | 0 |
| operating_margin_pct | float64 | 0 |
| net_margin_pct | float64 | 0 |
| free_cash_flow_margin_pct | float64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| balance_sheet_assumption | str | 0 |
| cash_flow_assumption | str | 0 |
| stress_model_version | str | 0 |
| baseline_health_score | float64 | 0 |
| stressed_health_score | float64 | 0 |
| score_change_points | float64 | 0 |
| score_deterioration_points | float64 | 0 |
| baseline_classification | str | 0 |
| stressed_classification | str | 0 |
| score_status | str | 0 |
| coverage_pct | float64 | 0 |
| baseline_risk_level | str | 0 |
| stressed_risk_level | str | 0 |
| baseline_warning_count | int64 | 0 |
| stressed_warning_count | int64 | 0 |
| newly_triggered_warnings | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| coverage_status | str | 0 |
| risk_impact_status | str | 0 |
| break_even_revenue | float64 | 0 |
| margin_of_safety | float64 | 0 |
| margin_of_safety_pct | float64 | 0 |
| baseline_margin_of_safety_pct | float64 | 0 |
| margin_of_safety_change_points | float64 | 0 |
| degree_of_operating_leverage | float64 | 0 |
| operating_status | str | 0 |
| calculation_status | str | 0 |
| baseline_revenue | float64 | 0 |
| baseline_operating_income | float64 | 0 |
| baseline_net_income | float64 | 0 |
| baseline_free_cash_flow | float64 | 0 |
| financial_strength_score | float64 | 0 |
| health_retention_score | float64 | 0 |
| risk_resistance_score | float64 | 0 |
| operating_resilience_score | float64 | 0 |
| cash_flow_resilience_score | float64 | 0 |
| health_score_retention_pct | float64 | 0 |
| free_cash_flow_retention_pct | float64 | 0 |
| financial_resilience_score | float64 | 0 |
| resilience_classification | str | 0 |
| available_dimensions | int64 | 0 |
| resilience_coverage_pct | float64 | 0 |
| resilience_score_status | str | 0 |
| resilience_model_version | str | 0 |
| financial_strength_score_weighted_points | float64 | 0 |
| health_retention_score_weighted_points | float64 | 0 |
| risk_resistance_score_weighted_points | float64 | 0 |
| operating_resilience_score_weighted_points | float64 | 0 |
| cash_flow_resilience_score_weighted_points | float64 | 0 |

### data/powerbi/FactStressRisk.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| triggered_warnings | int64 | 0 |
| normal_evaluations | int64 | 0 |
| unavailable_evaluations | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| evaluation_coverage_pct | float64 | 0 |
| warning_trigger_rate_pct | float64 | 0 |
| risk_level | str | 0 |
| risk_severity_score | int64 | 0 |
| coverage_status | str | 0 |
| highest_priority_rules | str | 8 |

### data/powerbi/FactStressWarnings.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| metric | str | 0 |
| comparison_type | str | 0 |
| operator | str | 0 |
| threshold | float64 | 0 |
| unit | str | 0 |
| current_value | float64 | 0 |
| previous_value | float64 | 0 |
| evaluated_value | float64 | 0 |
| configured_severity | str | 0 |
| evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | int64 | 0 |
| triggered | bool | 0 |
| description | str | 0 |
| evidence | str | 0 |
| recommendation | str | 621 |

### data/powerbi/FactWarnings.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| metric | str | 0 |
| comparison_type | str | 0 |
| operator | str | 0 |
| threshold | float64 | 0 |
| unit | str | 0 |
| current_value | float64 | 21 |
| previous_value | float64 | 72 |
| evaluated_value | float64 | 39 |
| configured_severity | str | 0 |
| evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | float64 | 39 |
| triggered | object | 39 |
| description | str | 0 |
| evidence | str | 0 |
| recommendation | str | 228 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |

### data/powerbi/powerbi_dataset_manifest.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| table_name | str | 0 |
| table_type | str | 0 |
| grain | str | 0 |
| primary_key | str | 0 |
| source | str | 0 |
| filename | str | 0 |
| row_count | int64 | 0 |
| column_count | int64 | 0 |
| null_cells | int64 | 0 |

### data/powerbi/powerbi_relationships.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| dimension_table | str | 0 |
| dimension_column | str | 0 |
| fact_table | str | 0 |
| fact_column | str | 0 |
| cardinality | str | 0 |
| cross_filter_direction | str | 0 |
| active | bool | 0 |

### data/powerbi/powerbi_validation_report.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| table_name | str | 0 |
| validation_check | str | 0 |
| status | str | 0 |
| details | str | 0 |

### data/processed/annual_financial_data.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| revenue | int64 | 0 |
| cost_of_revenue | int64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | int64 | 0 |
| net_income | int64 | 0 |
| total_assets | int64 | 0 |
| total_liabilities | int64 | 0 |
| shareholders_equity | int64 | 0 |
| current_assets | int64 | 0 |
| current_liabilities | int64 | 0 |
| cash_and_equivalents | int64 | 0 |
| short_term_debt | float64 | 0 |
| long_term_debt | float64 | 0 |
| retained_earnings | int64 | 0 |
| operating_cash_flow | int64 | 0 |
| investing_cash_flow | int64 | 0 |
| financing_cash_flow | int64 | 0 |
| capital_expenditure | int64 | 0 |
| free_cash_flow | float64 | 0 |

### data/processed/annual_financial_data_preliminary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| revenue | int64 | 0 |
| cost_of_revenue | int64 | 0 |
| gross_profit | float64 | 5 |
| operating_expenses | float64 | 7 |
| operating_income | int64 | 0 |
| net_income | int64 | 0 |
| total_assets | int64 | 0 |
| total_liabilities | int64 | 0 |
| shareholders_equity | int64 | 0 |
| current_assets | int64 | 0 |
| current_liabilities | int64 | 0 |
| cash_and_equivalents | int64 | 0 |
| short_term_debt | float64 | 15 |
| long_term_debt | float64 | 2 |
| retained_earnings | int64 | 0 |
| operating_cash_flow | int64 | 0 |
| investing_cash_flow | int64 | 0 |
| financing_cash_flow | int64 | 0 |
| capital_expenditure | int64 | 0 |
| commercial_paper | float64 | 2 |
| current_long_term_debt | int64 | 0 |
| noncurrent_long_term_debt | float64 | 2 |
| other_short_term_borrowings | float64 | 15 |
| reported_total_long_term_debt | float64 | 1 |

### data/processed/annual_financial_data_reconciled.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| revenue | int64 | 0 |
| cost_of_revenue | int64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | int64 | 0 |
| net_income | int64 | 0 |
| total_assets | int64 | 0 |
| total_liabilities | int64 | 0 |
| shareholders_equity | int64 | 0 |
| current_assets | int64 | 0 |
| current_liabilities | int64 | 0 |
| cash_and_equivalents | int64 | 0 |
| short_term_debt | float64 | 0 |
| long_term_debt | float64 | 0 |
| retained_earnings | int64 | 0 |
| operating_cash_flow | int64 | 0 |
| investing_cash_flow | int64 | 0 |
| financing_cash_flow | int64 | 0 |
| capital_expenditure | int64 | 0 |
| commercial_paper | float64 | 2 |
| current_long_term_debt | int64 | 0 |
| noncurrent_long_term_debt | float64 | 2 |
| other_short_term_borrowings | float64 | 15 |
| reported_total_long_term_debt | float64 | 1 |
| free_cash_flow | float64 | 0 |

### data/processed/annual_financial_data_transformed.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| revenue | int64 | 0 |
| cost_of_revenue | int64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | int64 | 0 |
| net_income | int64 | 0 |
| total_assets | int64 | 0 |
| total_liabilities | int64 | 0 |
| shareholders_equity | int64 | 0 |
| current_assets | int64 | 0 |
| current_liabilities | int64 | 0 |
| cash_and_equivalents | int64 | 0 |
| short_term_debt | float64 | 2 |
| long_term_debt | float64 | 2 |
| retained_earnings | int64 | 0 |
| operating_cash_flow | int64 | 0 |
| investing_cash_flow | int64 | 0 |
| financing_cash_flow | int64 | 0 |
| capital_expenditure | int64 | 0 |
| commercial_paper | float64 | 2 |
| current_long_term_debt | int64 | 0 |
| noncurrent_long_term_debt | float64 | 2 |
| other_short_term_borrowings | float64 | 15 |
| reported_total_long_term_debt | float64 | 1 |
| free_cash_flow | float64 | 0 |

### data/processed/debt_reconciliation_log.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| metric | str | 0 |
| original_value | float64 | 4 |
| reconciled_value | float64 | 0 |
| method | str | 0 |
| formula | str | 0 |
| source | str | 0 |
| source_section | str | 0 |
| accession | str | 0 |
| source_url | str | 0 |
| validation | str | 0 |
| review_status | str | 0 |
| limitations | str | 0 |

### data/processed/financial_data_quality_notes.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | str | 0 |
| metric | str | 0 |
| status | str | 0 |
| details | str | 0 |
| source | str | 0 |

### data/processed/financial_metric_sources.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| metric | str | 0 |
| source_tag | str | 49 |
| value | float64 | 49 |
| status | str | 0 |

### data/processed/financial_transformation_log.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| metric | str | 0 |
| method | str | 0 |
| components | str | 0 |
| operation | str | 0 |
| value | float64 | 0 |

### data/processed/financial_validation_report.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | str | 0 |
| validation_check | str | 0 |
| status | str | 0 |
| details | str | 0 |

### data/processed/metric_availability.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company | str | 0 |
| metric | str | 0 |
| available_tags | str | 4 |
| status | str | 0 |

### data/scoring/category_health_scores.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| category | str | 0 |
| configured_weight | float64 | 0 |
| available_weight | float64 | 0 |
| coverage_pct | float64 | 0 |
| available_kpis | int64 | 0 |
| configured_kpis | int64 | 0 |
| category_score | float64 | 6 |
| weighted_points | float64 | 6 |
| category_status | str | 0 |
| model_version | str | 0 |

### data/scoring/financial_health_scores.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| financial_health_score | float64 | 3 |
| health_classification | str | 0 |
| available_kpis | int64 | 0 |
| configured_kpis | int64 | 0 |
| available_weight | float64 | 0 |
| coverage_pct | float64 | 0 |
| score_status | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| model_version | str | 0 |
| growth_score | float64 | 3 |
| profitability_score | float64 | 0 |
| liquidity_score | float64 | 0 |
| solvency_score | float64 | 0 |
| efficiency_score | float64 | 3 |
| cash_flow_score | float64 | 0 |

### data/scoring/health_score_peer_rankings.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| financial_health_score | float64 | 3 |
| health_classification | str | 0 |
| coverage_pct | float64 | 0 |
| score_status | str | 0 |
| financial_data_status | str | 0 |
| model_version | str | 0 |
| peer_rank | float64 | 3 |
| peer_group_size | int64 | 0 |
| ranking_status | str | 0 |

### data/scoring/health_score_trends.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| current_health_score | float64 | 3 |
| previous_health_score | float64 | 6 |
| score_change_points | float64 | 6 |
| trend | str | 0 |
| health_classification | str | 0 |
| score_status | str | 0 |
| financial_data_status | str | 0 |
| model_version | str | 0 |

### data/scoring/health_score_validation_report.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| category | str | 0 |
| ticker | str | 0 |
| fiscal_year | str | 0 |
| check_name | str | 0 |
| status | str | 0 |
| details | str | 0 |

### data/scoring/kpi_score_contributions.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| category | str | 0 |
| kpi_key | str | 0 |
| original_value | float64 | 15 |
| normalized_score | float64 | 15 |
| configured_weight | float64 | 0 |
| effective_weight | float64 | 36 |
| health_score_contribution | float64 | 36 |
| contribution_status | str | 0 |
| model_version | str | 0 |

### data/scoring/normalization_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| kpi_key | str | 0 |
| category | str | 0 |
| configured_weight | float64 | 0 |
| total_positions | int64 | 0 |
| normalized_values | int64 | 0 |
| missing_values | int64 | 0 |
| expected_null_values | int64 | 0 |
| failure_count | int64 | 0 |
| minimum_score | float64 | 0 |
| maximum_score | float64 | 0 |
| average_score | float64 | 0 |
| availability_pct | float64 | 0 |
| status | str | 0 |

### data/scoring/normalized_kpi_scores.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| category | str | 0 |
| kpi_key | str | 0 |
| original_value | float64 | 15 |
| direction | str | 0 |
| score_zero | float64 | 0 |
| score_fifty | float64 | 0 |
| score_hundred | float64 | 0 |
| configured_weight | float64 | 0 |
| normalized_score | float64 | 15 |
| weighted_contribution | float64 | 15 |
| normalization_status | str | 0 |
| details | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| model_version | str | 0 |

### data/scoring/score_sensitivity_results.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario | str | 0 |
| baseline_score | float64 | 15 |
| scenario_score | float64 | 15 |
| score_change_points | float64 | 15 |
| baseline_classification | str | 0 |
| scenario_classification | str | 0 |
| classification_changed | object | 15 |
| scenario_status | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| model_version | str | 0 |

### data/scoring/score_sensitivity_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| baseline_score | float64 | 3 |
| minimum_scenario_score | float64 | 3 |
| maximum_scenario_score | float64 | 3 |
| average_scenario_score | float64 | 3 |
| score_range_points | float64 | 3 |
| maximum_absolute_change | float64 | 3 |
| classification_changes | float64 | 3 |
| ranking_changes | float64 | 3 |
| sensitivity_level | str | 0 |
| best_scenario | str | 3 |
| worst_scenario | str | 3 |
| model_version | str | 0 |

### data/scoring/scoring_coverage_report.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| scope | str | 0 |
| configured_weight | float64 | 0 |
| available_weight | float64 | 0 |
| missing_weight | float64 | 0 |
| coverage_pct | float64 | 0 |
| minimum_required_pct | float64 | 0 |
| eligibility | str | 0 |

### data/scoring/scoring_data_quality.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | str | 0 |
| scope | str | 0 |
| issue_type | str | 0 |
| status | str | 0 |
| details | str | 0 |

### data/scoring/sensitivity_peer_rankings.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario | str | 0 |
| scenario_score | float64 | 15 |
| scenario_classification | str | 0 |
| financial_data_status | str | 0 |
| model_version | str | 0 |
| scenario_rank | float64 | 15 |
| baseline_rank | float64 | 15 |
| rank_change | float64 | 15 |
| ranking_status | str | 0 |

### data/scoring/sensitivity_scenario_weights.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| scenario | str | 0 |
| category | str | 0 |
| weight_pct | float64 | 0 |
| baseline_weight_pct | float64 | 0 |
| weight_change_points | float64 | 0 |
| description | str | 0 |
| model_version | str | 0 |

### data/stress_testing/financial_stress_impact.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| metric | str | 0 |
| metric_type | str | 0 |
| baseline_value | float64 | 0 |
| stressed_value | float64 | 0 |
| absolute_change | float64 | 0 |
| percentage_change | float64 | 96 |
| change_direction | str | 0 |
| unit | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |

### data/stress_testing/stress_baseline_financial_data.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| net_income | float64 | 0 |
| total_assets | float64 | 0 |
| total_liabilities | float64 | 0 |
| shareholders_equity | float64 | 0 |
| current_assets | float64 | 0 |
| current_liabilities | float64 | 0 |
| cash_and_equivalents | float64 | 0 |
| short_term_debt | float64 | 0 |
| long_term_debt | float64 | 0 |
| retained_earnings | float64 | 0 |
| operating_cash_flow | float64 | 0 |
| investing_cash_flow | float64 | 0 |
| financing_cash_flow | float64 | 0 |
| capital_expenditure | float64 | 0 |
| free_cash_flow | float64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |

### data/stress_testing/stress_baseline_kpi_reconciliation.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| kpi_key | str | 0 |
| historical_value | float64 | 0 |
| recalculated_value | float64 | 0 |
| difference | float64 | 0 |
| status | str | 0 |
| stress_model_version | str | 0 |

### data/stress_testing/stress_baseline_risk_reconciliation.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| check_name | str | 0 |
| historical_value | str | 0 |
| recalculated_value | str | 0 |
| status | str | 0 |
| stress_model_version | str | 0 |

### data/stress_testing/stress_baseline_score_reconciliation.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| check_name | str | 0 |
| historical_value | str | 0 |
| recalculated_value | str | 0 |
| status | str | 0 |
| stress_model_version | str | 0 |
| scoring_model_version | str | 0 |

### data/stress_testing/stress_baseline_warning_reconciliation.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| rule_id | str | 0 |
| check_name | str | 0 |
| historical_value | str | 0 |
| recalculated_value | str | 0 |
| status | str | 0 |
| stress_model_version | str | 0 |
| warning_model_version | str | 0 |

### data/stress_testing/stress_break_even_assumptions.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| assumption_id | str | 0 |
| assumption_name | str | 0 |
| description | str | 0 |
| break_even_model_version | str | 0 |

### data/stress_testing/stress_break_even_impact.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| break_even_model_version | str | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| estimated_variable_costs | float64 | 0 |
| estimated_fixed_costs | float64 | 0 |
| variable_cost_ratio_pct | float64 | 0 |
| contribution_margin | float64 | 0 |
| contribution_margin_ratio_pct | float64 | 0 |
| modeled_operating_income | float64 | 0 |
| break_even_revenue | float64 | 0 |
| margin_of_safety | float64 | 0 |
| margin_of_safety_pct | float64 | 0 |
| maximum_additional_revenue_decline_pct | float64 | 0 |
| required_revenue_increase_pct | float64 | 0 |
| degree_of_operating_leverage | float64 | 0 |
| break_even_operating_income | float64 | 0 |
| operating_status | str | 0 |
| calculation_status | str | 0 |
| variable_cost_of_revenue_share_pct | float64 | 0 |
| variable_operating_expense_share_pct | float64 | 0 |
| cost_behavior_assumption | str | 0 |
| baseline_break_even_revenue | float64 | 0 |
| break_even_revenue_change | float64 | 0 |
| baseline_margin_of_safety_pct | float64 | 0 |
| margin_of_safety_change_points | float64 | 0 |
| baseline_operating_income | float64 | 0 |
| operating_income_change | float64 | 0 |
| break_even_impact_status | str | 0 |
| comparison_status | str | 0 |

### data/stress_testing/stress_break_even_internal_validation.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| scenario_id | str | 0 |
| check_name | str | 0 |
| status | str | 0 |
| break_even_model_version | str | 0 |

### data/stress_testing/stress_break_even_results.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| break_even_model_version | str | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| estimated_variable_costs | float64 | 0 |
| estimated_fixed_costs | float64 | 0 |
| variable_cost_ratio_pct | float64 | 0 |
| contribution_margin | float64 | 0 |
| contribution_margin_ratio_pct | float64 | 0 |
| modeled_operating_income | float64 | 0 |
| break_even_revenue | float64 | 0 |
| margin_of_safety | float64 | 0 |
| margin_of_safety_pct | float64 | 0 |
| maximum_additional_revenue_decline_pct | float64 | 0 |
| required_revenue_increase_pct | float64 | 0 |
| degree_of_operating_leverage | float64 | 0 |
| break_even_operating_income | float64 | 0 |
| operating_status | str | 0 |
| calculation_status | str | 0 |
| variable_cost_of_revenue_share_pct | float64 | 0 |
| variable_operating_expense_share_pct | float64 | 0 |
| cost_behavior_assumption | str | 0 |

### data/stress_testing/stress_category_health_scores.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| scoring_model_version | str | 0 |
| category | str | 0 |
| configured_weight | float64 | 0 |
| available_weight | float64 | 0 |
| coverage_pct | float64 | 0 |
| configured_kpis | int64 | 0 |
| available_kpis | int64 | 0 |
| category_score | float64 | 0 |
| weighted_points | float64 | 0 |
| category_status | str | 0 |

### data/stress_testing/stress_category_score_impact.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| scoring_model_version | str | 0 |
| category | str | 0 |
| configured_weight | float64 | 0 |
| available_weight | float64 | 0 |
| coverage_pct | float64 | 0 |
| configured_kpis | int64 | 0 |
| available_kpis | int64 | 0 |
| category_score | float64 | 0 |
| weighted_points | float64 | 0 |
| category_status | str | 0 |
| baseline_category_score | float64 | 0 |
| stressed_category_score | float64 | 0 |
| category_change_points | float64 | 0 |
| weighted_impact_points | float64 | 0 |
| impact_classification | str | 0 |
| comparison_status | str | 0 |

### data/stress_testing/stress_company_break_even_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| baseline_revenue | float64 | 0 |
| baseline_break_even_revenue | float64 | 0 |
| baseline_margin_of_safety_pct | float64 | 0 |
| stress_scenarios | int64 | 0 |
| comparable_scenarios | int64 | 0 |
| minimum_margin_of_safety_pct | float64 | 0 |
| maximum_break_even_revenue | float64 | 0 |
| worst_scenario_id | str | 0 |
| above_break_even_scenarios | int64 | 0 |
| at_break_even_scenarios | int64 | 0 |
| below_break_even_scenarios | int64 | 0 |
| unavailable_break_even_scenarios | int64 | 0 |
| reduced_safety_scenarios | int64 | 0 |
| financial_data_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| break_even_model_version | str | 0 |

### data/stress_testing/stress_company_management_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| stress_scenarios | int64 | 0 |
| scenarios_requiring_immediate_review | int64 | 0 |
| scenarios_with_priority_actions | int64 | 0 |
| total_stress_action_observations | int64 | 0 |
| maximum_actions_in_one_scenario | int64 | 0 |
| severe_stress_action_count | int64 | 0 |
| severe_stress_immediate_actions | int64 | 0 |
| severe_stress_review_status | str | 0 |
| financial_data_status | str | 0 |
| source_warning_count | int64 | 0 |
| recommendation_model_version | str | 0 |

### data/stress_testing/stress_company_resilience_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| baseline_resilience_score | float64 | 0 |
| baseline_peer_rank | int64 | 0 |
| stress_scenarios | int64 | 0 |
| complete_stress_scores | int64 | 0 |
| minimum_resilience_score | float64 | 0 |
| maximum_resilience_score | float64 | 0 |
| average_resilience_score | float64 | 0 |
| worst_scenario_id | str | 0 |
| maximum_resilience_deterioration | float64 | 0 |
| first_rank_scenarios | int64 | 0 |
| second_rank_scenarios | int64 | 0 |
| third_rank_scenarios | int64 | 0 |
| deteriorating_scenarios | int64 | 0 |
| stable_scenarios | int64 | 0 |
| improving_scenarios | int64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| resilience_model_version | str | 0 |

### data/stress_testing/stress_company_score_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| baseline_health_score | float64 | 0 |
| baseline_classification | str | 0 |
| stress_scenarios | int64 | 0 |
| comparable_scenarios | int64 | 0 |
| minimum_stressed_score | float64 | 0 |
| maximum_stressed_score | float64 | 0 |
| average_stressed_score | float64 | 0 |
| maximum_score_deterioration | float64 | 0 |
| worst_scenario_id | str | 0 |
| deteriorating_scenarios | int64 | 0 |
| improving_scenarios | int64 | 0 |
| stable_scenarios | int64 | 0 |
| classification_changes | int64 | 0 |
| financial_data_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| scoring_model_version | str | 0 |

### data/stress_testing/stress_company_warning_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| baseline_risk_level | str | 0 |
| baseline_warning_count | int64 | 0 |
| stress_scenarios | int64 | 0 |
| comparable_scenarios | int64 | 0 |
| maximum_warning_count | int64 | 0 |
| maximum_new_warnings | int64 | 0 |
| worst_risk_level | str | 0 |
| worst_scenario_id | str | 0 |
| deteriorating_scenarios | int64 | 0 |
| stable_scenarios | int64 | 0 |
| improving_scenarios | int64 | 0 |
| not_comparable_scenarios | int64 | 0 |
| financial_data_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| warning_model_version | str | 0 |

### data/stress_testing/stress_consolidated_management_actions.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| action_id | str | 0 |
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| management_area | str | 0 |
| priority_score | int64 | 0 |
| action_priority | str | 0 |
| suggested_review_window | str | 0 |
| related_rule_ids | str | 0 |
| related_recommendation_count | int64 | 0 |
| suggested_owner | str | 0 |
| management_recommendation | str | 0 |
| follow_up_metrics | str | 0 |
| action_impact_status | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| action_status | str | 0 |
| stress_model_version | str | 0 |
| recommendation_model_version | str | 0 |

### data/stress_testing/stress_cost_structure_sensitivity.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| break_even_model_version | str | 0 |
| cost_assumption_id | str | 0 |
| cost_assumption_name | str | 0 |
| variable_cor_share_pct | float64 | 0 |
| variable_opex_share_pct | float64 | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| estimated_variable_costs | float64 | 0 |
| estimated_fixed_costs | float64 | 0 |
| variable_cost_ratio_pct | float64 | 0 |
| contribution_margin | float64 | 0 |
| contribution_margin_ratio_pct | float64 | 0 |
| modeled_operating_income | float64 | 0 |
| break_even_revenue | float64 | 0 |
| margin_of_safety | float64 | 0 |
| margin_of_safety_pct | float64 | 0 |
| maximum_additional_revenue_decline_pct | float64 | 0 |
| required_revenue_increase_pct | float64 | 0 |
| degree_of_operating_leverage | float64 | 0 |
| break_even_operating_income | float64 | 0 |
| operating_status | str | 0 |
| calculation_status | str | 0 |

### data/stress_testing/stress_financial_resilience_scores.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| revenue_decline_pct | float64 | 0 |
| operating_expense_increase_pct | float64 | 0 |
| gross_margin_compression_pp | float64 | 0 |
| operating_cash_flow_reduction_pct | float64 | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| net_income | float64 | 0 |
| operating_cash_flow | float64 | 0 |
| free_cash_flow | float64 | 0 |
| total_assets | float64 | 0 |
| total_liabilities | float64 | 0 |
| shareholders_equity | float64 | 0 |
| current_assets | float64 | 0 |
| current_liabilities | float64 | 0 |
| cash_and_equivalents | float64 | 0 |
| short_term_debt | float64 | 0 |
| long_term_debt | float64 | 0 |
| retained_earnings | float64 | 0 |
| investing_cash_flow | float64 | 0 |
| financing_cash_flow | float64 | 0 |
| capital_expenditure | float64 | 0 |
| gross_margin_pct | float64 | 0 |
| operating_margin_pct | float64 | 0 |
| net_margin_pct | float64 | 0 |
| free_cash_flow_margin_pct | float64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| balance_sheet_assumption | str | 0 |
| cash_flow_assumption | str | 0 |
| stress_model_version | str | 0 |
| baseline_health_score | float64 | 0 |
| stressed_health_score | float64 | 0 |
| score_change_points | float64 | 0 |
| score_deterioration_points | float64 | 0 |
| baseline_classification | str | 0 |
| stressed_classification | str | 0 |
| score_status | str | 0 |
| coverage_pct | float64 | 0 |
| baseline_risk_level | str | 0 |
| stressed_risk_level | str | 0 |
| baseline_warning_count | int64 | 0 |
| stressed_warning_count | int64 | 0 |
| newly_triggered_warnings | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| coverage_status | str | 0 |
| risk_impact_status | str | 0 |
| break_even_revenue | float64 | 0 |
| margin_of_safety | float64 | 0 |
| margin_of_safety_pct | float64 | 0 |
| baseline_margin_of_safety_pct | float64 | 0 |
| margin_of_safety_change_points | float64 | 0 |
| degree_of_operating_leverage | float64 | 0 |
| operating_status | str | 0 |
| calculation_status | str | 0 |
| baseline_revenue | float64 | 0 |
| baseline_operating_income | float64 | 0 |
| baseline_net_income | float64 | 0 |
| baseline_free_cash_flow | float64 | 0 |
| financial_strength_score | float64 | 0 |
| health_retention_score | float64 | 0 |
| risk_resistance_score | float64 | 0 |
| operating_resilience_score | float64 | 0 |
| cash_flow_resilience_score | float64 | 0 |
| health_score_retention_pct | float64 | 0 |
| free_cash_flow_retention_pct | float64 | 0 |
| financial_resilience_score | float64 | 0 |
| resilience_classification | str | 0 |
| available_dimensions | int64 | 0 |
| resilience_coverage_pct | float64 | 0 |
| resilience_score_status | str | 0 |
| resilience_model_version | str | 0 |
| financial_strength_score_weighted_points | float64 | 0 |
| health_retention_score_weighted_points | float64 | 0 |
| risk_resistance_score_weighted_points | float64 | 0 |
| operating_resilience_score_weighted_points | float64 | 0 |
| cash_flow_resilience_score_weighted_points | float64 | 0 |

### data/stress_testing/stress_health_score_impact.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| scoring_model_version | str | 0 |
| baseline_health_score | float64 | 0 |
| stressed_health_score | float64 | 0 |
| score_change_points | float64 | 0 |
| score_deterioration_points | float64 | 0 |
| baseline_classification | str | 0 |
| stressed_classification | str | 0 |
| classification_changed | bool | 0 |
| impact_classification | str | 0 |
| coverage_pct | float64 | 0 |
| score_status | str | 0 |
| comparison_status | str | 0 |
| baseline_growth_score | float64 | 0 |
| stressed_growth_score | float64 | 0 |
| growth_score_change_points | float64 | 0 |
| baseline_profitability_score | float64 | 0 |
| stressed_profitability_score | float64 | 0 |
| profitability_score_change_points | float64 | 0 |
| baseline_liquidity_score | float64 | 0 |
| stressed_liquidity_score | float64 | 0 |
| liquidity_score_change_points | float64 | 0 |
| baseline_solvency_score | float64 | 0 |
| stressed_solvency_score | float64 | 0 |
| solvency_score_change_points | float64 | 0 |
| baseline_efficiency_score | float64 | 0 |
| stressed_efficiency_score | float64 | 0 |
| efficiency_score_change_points | float64 | 0 |
| baseline_cash_flow_score | float64 | 0 |
| stressed_cash_flow_score | float64 | 0 |
| cash_flow_score_change_points | float64 | 0 |

### data/stress_testing/stress_kpi_calculation_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| kpi_key | str | 0 |
| kpi_name | str | 0 |
| category | str | 0 |
| unit | str | 0 |
| total_positions | int64 | 0 |
| calculated_values | int64 | 0 |
| missing_values | int64 | 0 |
| availability_pct | float64 | 0 |
| selected_for_impact_analysis | bool | 0 |
| debt_sensitive | bool | 0 |
| calculation_status | str | 0 |
| stress_model_version | str | 0 |

### data/stress_testing/stress_kpi_data_quality.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| kpi_key | str | 0 |
| issue_type | str | 0 |
| status | str | 0 |
| details | str | 0 |
| stress_model_version | str | 0 |

### data/stress_testing/stress_kpi_impact.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| kpi_key | str | 0 |
| kpi_name | str | 0 |
| category | str | 0 |
| unit | str | 0 |
| baseline_value | float64 | 0 |
| stressed_value | float64 | 0 |
| absolute_change | float64 | 0 |
| change_unit | str | 0 |
| relative_change_pct | float64 | 48 |
| change_direction | str | 0 |
| preferred_direction | str | 0 |
| impact_status | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |

### data/stress_testing/stress_kpi_impact_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| total_impact_kpis | int64 | 0 |
| favorable_kpis | int64 | 0 |
| adverse_kpis | int64 | 0 |
| unchanged_kpis | int64 | 0 |
| context_dependent_kpis | int64 | 0 |
| unavailable_kpis | int64 | 0 |
| financial_data_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |

### data/stress_testing/stress_kpi_score_contributions.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| scoring_model_version | str | 0 |
| category | str | 0 |
| kpi_key | str | 0 |
| original_value | float64 | 0 |
| configured_weight | float64 | 0 |
| normalized_score | float64 | 0 |
| normalization_status | str | 0 |
| effective_weight | float64 | 0 |
| health_score_contribution | float64 | 0 |
| contribution_status | str | 0 |

### data/stress_testing/stress_management_recommendations.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| financial_resilience_score | float64 | 0 |
| stressed_health_score | float64 | 0 |
| stressed_risk_level | str | 0 |
| stressed_warning_count | int64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| recommendation_model_version | str | 0 |
| recommendation_rule_id | str | 0 |
| management_area | str | 0 |
| metric | str | 0 |
| metric_value | float64 | 0 |
| operator | str | 0 |
| matched_threshold | float64 | 0 |
| unit | str | 0 |
| evaluation_status | str | 0 |
| priority_score | float64 | 0 |
| action_priority | str | 0 |
| suggested_review_window | str | 0 |
| suggested_owner | str | 0 |
| management_recommendation | str | 0 |
| follow_up_metrics | str | 0 |
| action_impact_status | str | 0 |
| recommendation_id | str | 0 |
| action_status | str | 0 |
| recommendation_scope | str | 0 |

### data/stress_testing/stress_newly_triggered_warnings.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| metric | str | 0 |
| comparison_type | str | 0 |
| operator | str | 0 |
| threshold | float64 | 0 |
| unit | str | 0 |
| current_value | float64 | 0 |
| previous_value | float64 | 0 |
| evaluated_value | float64 | 0 |
| configured_severity | str | 0 |
| evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | int64 | 0 |
| triggered | bool | 0 |
| description | str | 0 |
| evidence | str | 0 |
| recommendation | str | 0 |
| baseline_triggered | bool | 0 |
| baseline_risk_severity | str | 0 |
| baseline_evaluated_value | float64 | 0 |
| stressed_evaluated_value | float64 | 0 |
| evaluated_value_change | float64 | 0 |
| warning_impact_status | str | 0 |

### data/stress_testing/stress_normalized_kpi_scores.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| scoring_model_version | str | 0 |
| category | str | 0 |
| kpi_key | str | 0 |
| original_value | float64 | 0 |
| configured_weight | float64 | 0 |
| normalized_score | float64 | 0 |
| normalization_status | str | 0 |

### data/stress_testing/stress_recommendation_internal_validation.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| scenario_id | str | 0 |
| check_name | str | 0 |
| status | str | 0 |
| recommendation_model_version | str | 0 |

### data/stress_testing/stress_recommendation_rule_dictionary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| recommendation_rule_id | str | 0 |
| management_area | str | 0 |
| metric | str | 0 |
| operator | str | 0 |
| threshold | float64 | 0 |
| unit | str | 0 |
| priority_score | int64 | 0 |
| action_priority | str | 0 |
| suggested_review_window | str | 0 |
| suggested_owner | str | 0 |
| recommendation_model_version | str | 0 |

### data/stress_testing/stress_recommendation_rule_evaluations.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| financial_resilience_score | float64 | 0 |
| stressed_health_score | float64 | 0 |
| stressed_risk_level | str | 0 |
| stressed_warning_count | int64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| recommendation_model_version | str | 0 |
| recommendation_rule_id | str | 0 |
| management_area | str | 0 |
| metric | str | 0 |
| metric_value | float64 | 0 |
| operator | str | 0 |
| matched_threshold | float64 | 219 |
| unit | str | 0 |
| evaluation_status | str | 0 |
| priority_score | float64 | 219 |
| action_priority | str | 219 |
| suggested_review_window | str | 219 |
| suggested_owner | str | 0 |
| management_recommendation | str | 0 |
| follow_up_metrics | str | 0 |

### data/stress_testing/stress_resilience_dimension_contributions.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| dimension | str | 0 |
| configured_weight | float64 | 0 |
| dimension_score | float64 | 0 |
| weighted_points | float64 | 0 |
| resilience_score_status | str | 0 |
| resilience_model_version | str | 0 |

### data/stress_testing/stress_resilience_impact.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| revenue_decline_pct | float64 | 0 |
| operating_expense_increase_pct | float64 | 0 |
| gross_margin_compression_pp | float64 | 0 |
| operating_cash_flow_reduction_pct | float64 | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| net_income | float64 | 0 |
| operating_cash_flow | float64 | 0 |
| free_cash_flow | float64 | 0 |
| total_assets | float64 | 0 |
| total_liabilities | float64 | 0 |
| shareholders_equity | float64 | 0 |
| current_assets | float64 | 0 |
| current_liabilities | float64 | 0 |
| cash_and_equivalents | float64 | 0 |
| short_term_debt | float64 | 0 |
| long_term_debt | float64 | 0 |
| retained_earnings | float64 | 0 |
| investing_cash_flow | float64 | 0 |
| financing_cash_flow | float64 | 0 |
| capital_expenditure | float64 | 0 |
| gross_margin_pct | float64 | 0 |
| operating_margin_pct | float64 | 0 |
| net_margin_pct | float64 | 0 |
| free_cash_flow_margin_pct | float64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| balance_sheet_assumption | str | 0 |
| cash_flow_assumption | str | 0 |
| stress_model_version | str | 0 |
| baseline_health_score | float64 | 0 |
| stressed_health_score | float64 | 0 |
| score_change_points | float64 | 0 |
| score_deterioration_points | float64 | 0 |
| baseline_classification | str | 0 |
| stressed_classification | str | 0 |
| score_status | str | 0 |
| coverage_pct | float64 | 0 |
| baseline_risk_level | str | 0 |
| stressed_risk_level | str | 0 |
| baseline_warning_count | int64 | 0 |
| stressed_warning_count | int64 | 0 |
| newly_triggered_warnings | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| coverage_status | str | 0 |
| risk_impact_status | str | 0 |
| break_even_revenue | float64 | 0 |
| margin_of_safety | float64 | 0 |
| margin_of_safety_pct | float64 | 0 |
| baseline_margin_of_safety_pct | float64 | 0 |
| margin_of_safety_change_points | float64 | 0 |
| degree_of_operating_leverage | float64 | 0 |
| operating_status | str | 0 |
| calculation_status | str | 0 |
| baseline_revenue | float64 | 0 |
| baseline_operating_income | float64 | 0 |
| baseline_net_income | float64 | 0 |
| baseline_free_cash_flow | float64 | 0 |
| financial_strength_score | float64 | 0 |
| health_retention_score | float64 | 0 |
| risk_resistance_score | float64 | 0 |
| operating_resilience_score | float64 | 0 |
| cash_flow_resilience_score | float64 | 0 |
| health_score_retention_pct | float64 | 0 |
| free_cash_flow_retention_pct | float64 | 0 |
| financial_resilience_score | float64 | 0 |
| resilience_classification | str | 0 |
| available_dimensions | int64 | 0 |
| resilience_coverage_pct | float64 | 0 |
| resilience_score_status | str | 0 |
| resilience_model_version | str | 0 |
| financial_strength_score_weighted_points | float64 | 0 |
| health_retention_score_weighted_points | float64 | 0 |
| risk_resistance_score_weighted_points | float64 | 0 |
| operating_resilience_score_weighted_points | float64 | 0 |
| cash_flow_resilience_score_weighted_points | float64 | 0 |
| baseline_resilience_score | float64 | 0 |
| resilience_score_change_points | float64 | 0 |
| baseline_resilience_classification | str | 0 |
| resilience_impact_status | str | 0 |

### data/stress_testing/stress_resilience_internal_validation.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| scenario_id | str | 0 |
| check_name | str | 0 |
| status | str | 0 |
| resilience_model_version | str | 0 |

### data/stress_testing/stress_resilience_methodology.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| dimension | str | 0 |
| weight_pct | float64 | 0 |
| calculation_method | str | 0 |
| model_status | str | 0 |
| resilience_model_version | str | 0 |

### data/stress_testing/stress_resilience_peer_rankings.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| revenue_decline_pct | float64 | 0 |
| operating_expense_increase_pct | float64 | 0 |
| gross_margin_compression_pp | float64 | 0 |
| operating_cash_flow_reduction_pct | float64 | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| net_income | float64 | 0 |
| operating_cash_flow | float64 | 0 |
| free_cash_flow | float64 | 0 |
| total_assets | float64 | 0 |
| total_liabilities | float64 | 0 |
| shareholders_equity | float64 | 0 |
| current_assets | float64 | 0 |
| current_liabilities | float64 | 0 |
| cash_and_equivalents | float64 | 0 |
| short_term_debt | float64 | 0 |
| long_term_debt | float64 | 0 |
| retained_earnings | float64 | 0 |
| investing_cash_flow | float64 | 0 |
| financing_cash_flow | float64 | 0 |
| capital_expenditure | float64 | 0 |
| gross_margin_pct | float64 | 0 |
| operating_margin_pct | float64 | 0 |
| net_margin_pct | float64 | 0 |
| free_cash_flow_margin_pct | float64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| balance_sheet_assumption | str | 0 |
| cash_flow_assumption | str | 0 |
| stress_model_version | str | 0 |
| baseline_health_score | float64 | 0 |
| stressed_health_score | float64 | 0 |
| score_change_points | float64 | 0 |
| score_deterioration_points | float64 | 0 |
| baseline_classification | str | 0 |
| stressed_classification | str | 0 |
| score_status | str | 0 |
| coverage_pct | float64 | 0 |
| baseline_risk_level | str | 0 |
| stressed_risk_level | str | 0 |
| baseline_warning_count | int64 | 0 |
| stressed_warning_count | int64 | 0 |
| newly_triggered_warnings | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| coverage_status | str | 0 |
| risk_impact_status | str | 0 |
| break_even_revenue | float64 | 0 |
| margin_of_safety | float64 | 0 |
| margin_of_safety_pct | float64 | 0 |
| baseline_margin_of_safety_pct | float64 | 0 |
| margin_of_safety_change_points | float64 | 0 |
| degree_of_operating_leverage | float64 | 0 |
| operating_status | str | 0 |
| calculation_status | str | 0 |
| baseline_revenue | float64 | 0 |
| baseline_operating_income | float64 | 0 |
| baseline_net_income | float64 | 0 |
| baseline_free_cash_flow | float64 | 0 |
| financial_strength_score | float64 | 0 |
| health_retention_score | float64 | 0 |
| risk_resistance_score | float64 | 0 |
| operating_resilience_score | float64 | 0 |
| cash_flow_resilience_score | float64 | 0 |
| health_score_retention_pct | float64 | 0 |
| free_cash_flow_retention_pct | float64 | 0 |
| financial_resilience_score | float64 | 0 |
| resilience_classification | str | 0 |
| available_dimensions | int64 | 0 |
| resilience_coverage_pct | float64 | 0 |
| resilience_score_status | str | 0 |
| resilience_model_version | str | 0 |
| financial_strength_score_weighted_points | float64 | 0 |
| health_retention_score_weighted_points | float64 | 0 |
| risk_resistance_score_weighted_points | float64 | 0 |
| operating_resilience_score_weighted_points | float64 | 0 |
| cash_flow_resilience_score_weighted_points | float64 | 0 |
| baseline_resilience_score | float64 | 0 |
| resilience_score_change_points | float64 | 0 |
| baseline_resilience_classification | str | 0 |
| resilience_impact_status | str | 0 |
| resilience_peer_rank | int64 | 0 |
| ranking_status | str | 0 |
| baseline_peer_rank | int64 | 0 |
| peer_rank_change | int64 | 0 |

### data/stress_testing/stress_risk_impact.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| triggered_warnings | int64 | 0 |
| normal_evaluations | int64 | 0 |
| unavailable_evaluations | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| evaluation_coverage_pct | float64 | 0 |
| warning_trigger_rate_pct | float64 | 0 |
| risk_level | str | 0 |
| risk_severity_score | int64 | 0 |
| coverage_status | str | 0 |
| highest_priority_rules | str | 8 |
| baseline_risk_level | str | 0 |
| stressed_risk_level | str | 0 |
| baseline_warning_count | int64 | 0 |
| stressed_warning_count | int64 | 0 |
| warning_count_change | int64 | 0 |
| newly_triggered_warnings | int64 | 0 |
| retained_warnings | int64 | 0 |
| warnings_no_longer_triggered | int64 | 0 |
| remaining_normal_rules | int64 | 0 |
| not_comparable_rules | int64 | 0 |
| risk_impact_status | str | 0 |

### data/stress_testing/stress_scenario_dictionary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| revenue_decline_pct | float64 | 0 |
| operating_expense_increase_pct | float64 | 0 |
| gross_margin_compression_pp | float64 | 0 |
| operating_cash_flow_reduction_pct | float64 | 0 |
| description | str | 0 |
| stress_model_version | str | 0 |

### data/stress_testing/stress_scenario_management_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| financial_resilience_score | float64 | 0 |
| stressed_health_score | float64 | 0 |
| stressed_risk_level | str | 0 |
| stressed_warning_count | int64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| recommendation_model_version | str | 0 |
| management_action_count | int64 | 0 |
| immediate_review_actions | int64 | 0 |
| priority_review_actions | int64 | 0 |
| monitoring_actions | int64 | 0 |
| highest_priority_score | int64 | 0 |
| management_review_status | str | 0 |
| unavailable_rule_evaluations | int64 | 0 |
| additional_data_review_required | bool | 0 |
| management_areas | str | 4 |

### data/stress_testing/stress_scenario_risk_profiles.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| triggered_warnings | int64 | 0 |
| normal_evaluations | int64 | 0 |
| unavailable_evaluations | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| evaluation_coverage_pct | float64 | 0 |
| warning_trigger_rate_pct | float64 | 0 |
| risk_level | str | 0 |
| risk_severity_score | int64 | 0 |
| coverage_status | str | 0 |
| highest_priority_rules | str | 8 |

### data/stress_testing/stress_scenario_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| baseline_revenue | float64 | 0 |
| stressed_revenue | float64 | 0 |
| revenue_change | float64 | 0 |
| revenue_change_pct | float64 | 0 |
| baseline_gross_profit | float64 | 0 |
| stressed_gross_profit | float64 | 0 |
| gross_profit_change | float64 | 0 |
| gross_profit_change_pct | float64 | 0 |
| baseline_operating_income | float64 | 0 |
| stressed_operating_income | float64 | 0 |
| operating_income_change | float64 | 0 |
| operating_income_change_pct | float64 | 0 |
| baseline_net_income | float64 | 0 |
| stressed_net_income | float64 | 0 |
| net_income_change | float64 | 0 |
| net_income_change_pct | float64 | 0 |
| baseline_operating_cash_flow | float64 | 0 |
| stressed_operating_cash_flow | float64 | 0 |
| operating_cash_flow_change | float64 | 0 |
| operating_cash_flow_change_pct | float64 | 0 |
| baseline_free_cash_flow | float64 | 0 |
| stressed_free_cash_flow | float64 | 0 |
| free_cash_flow_change | float64 | 0 |
| free_cash_flow_change_pct | float64 | 0 |
| baseline_gross_margin_pct | float64 | 0 |
| stressed_gross_margin_pct | float64 | 0 |
| gross_margin_pct_change_pp | float64 | 0 |
| baseline_operating_margin_pct | float64 | 0 |
| stressed_operating_margin_pct | float64 | 0 |
| operating_margin_pct_change_pp | float64 | 0 |
| baseline_net_margin_pct | float64 | 0 |
| stressed_net_margin_pct | float64 | 0 |
| net_margin_pct_change_pp | float64 | 0 |
| baseline_free_cash_flow_margin_pct | float64 | 0 |
| stressed_free_cash_flow_margin_pct | float64 | 0 |
| free_cash_flow_margin_pct_change_pp | float64 | 0 |
| operating_loss | bool | 0 |
| net_loss | bool | 0 |
| negative_free_cash_flow | bool | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |

### data/stress_testing/stress_severe_break_even_comparison.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| break_even_model_version | str | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| estimated_variable_costs | float64 | 0 |
| estimated_fixed_costs | float64 | 0 |
| variable_cost_ratio_pct | float64 | 0 |
| contribution_margin | float64 | 0 |
| contribution_margin_ratio_pct | float64 | 0 |
| modeled_operating_income | float64 | 0 |
| break_even_revenue | float64 | 0 |
| margin_of_safety | float64 | 0 |
| margin_of_safety_pct | float64 | 0 |
| maximum_additional_revenue_decline_pct | float64 | 0 |
| required_revenue_increase_pct | float64 | 0 |
| degree_of_operating_leverage | float64 | 0 |
| break_even_operating_income | float64 | 0 |
| operating_status | str | 0 |
| calculation_status | str | 0 |
| variable_cost_of_revenue_share_pct | float64 | 0 |
| variable_operating_expense_share_pct | float64 | 0 |
| cost_behavior_assumption | str | 0 |
| baseline_break_even_revenue | float64 | 0 |
| break_even_revenue_change | float64 | 0 |
| baseline_margin_of_safety_pct | float64 | 0 |
| margin_of_safety_change_points | float64 | 0 |
| baseline_operating_income | float64 | 0 |
| operating_income_change | float64 | 0 |
| break_even_impact_status | str | 0 |
| comparison_status | str | 0 |

### data/stress_testing/stress_severe_management_action_plan.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| action_id | str | 0 |
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| management_area | str | 0 |
| priority_score | int64 | 0 |
| action_priority | str | 0 |
| suggested_review_window | str | 0 |
| related_rule_ids | str | 0 |
| related_recommendation_count | int64 | 0 |
| suggested_owner | str | 0 |
| management_recommendation | str | 0 |
| follow_up_metrics | str | 0 |
| action_impact_status | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| action_status | str | 0 |
| stress_model_version | str | 0 |
| recommendation_model_version | str | 0 |

### data/stress_testing/stress_severe_management_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| financial_resilience_score | float64 | 0 |
| stressed_health_score | float64 | 0 |
| stressed_risk_level | str | 0 |
| stressed_warning_count | int64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| recommendation_model_version | str | 0 |
| management_action_count | int64 | 0 |
| immediate_review_actions | int64 | 0 |
| priority_review_actions | int64 | 0 |
| monitoring_actions | int64 | 0 |
| highest_priority_score | int64 | 0 |
| management_review_status | str | 0 |
| unavailable_rule_evaluations | int64 | 0 |
| additional_data_review_required | bool | 0 |
| management_areas | str | 0 |

### data/stress_testing/stress_severe_resilience_comparison.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| revenue_decline_pct | float64 | 0 |
| operating_expense_increase_pct | float64 | 0 |
| gross_margin_compression_pp | float64 | 0 |
| operating_cash_flow_reduction_pct | float64 | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| net_income | float64 | 0 |
| operating_cash_flow | float64 | 0 |
| free_cash_flow | float64 | 0 |
| total_assets | float64 | 0 |
| total_liabilities | float64 | 0 |
| shareholders_equity | float64 | 0 |
| current_assets | float64 | 0 |
| current_liabilities | float64 | 0 |
| cash_and_equivalents | float64 | 0 |
| short_term_debt | float64 | 0 |
| long_term_debt | float64 | 0 |
| retained_earnings | float64 | 0 |
| investing_cash_flow | float64 | 0 |
| financing_cash_flow | float64 | 0 |
| capital_expenditure | float64 | 0 |
| gross_margin_pct | float64 | 0 |
| operating_margin_pct | float64 | 0 |
| net_margin_pct | float64 | 0 |
| free_cash_flow_margin_pct | float64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| balance_sheet_assumption | str | 0 |
| cash_flow_assumption | str | 0 |
| stress_model_version | str | 0 |
| baseline_health_score | float64 | 0 |
| stressed_health_score | float64 | 0 |
| score_change_points | float64 | 0 |
| score_deterioration_points | float64 | 0 |
| baseline_classification | str | 0 |
| stressed_classification | str | 0 |
| score_status | str | 0 |
| coverage_pct | float64 | 0 |
| baseline_risk_level | str | 0 |
| stressed_risk_level | str | 0 |
| baseline_warning_count | int64 | 0 |
| stressed_warning_count | int64 | 0 |
| newly_triggered_warnings | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| coverage_status | str | 0 |
| risk_impact_status | str | 0 |
| break_even_revenue | float64 | 0 |
| margin_of_safety | float64 | 0 |
| margin_of_safety_pct | float64 | 0 |
| baseline_margin_of_safety_pct | float64 | 0 |
| margin_of_safety_change_points | float64 | 0 |
| degree_of_operating_leverage | float64 | 0 |
| operating_status | str | 0 |
| calculation_status | str | 0 |
| baseline_revenue | float64 | 0 |
| baseline_operating_income | float64 | 0 |
| baseline_net_income | float64 | 0 |
| baseline_free_cash_flow | float64 | 0 |
| financial_strength_score | float64 | 0 |
| health_retention_score | float64 | 0 |
| risk_resistance_score | float64 | 0 |
| operating_resilience_score | float64 | 0 |
| cash_flow_resilience_score | float64 | 0 |
| health_score_retention_pct | float64 | 0 |
| free_cash_flow_retention_pct | float64 | 0 |
| financial_resilience_score | float64 | 0 |
| resilience_classification | str | 0 |
| available_dimensions | int64 | 0 |
| resilience_coverage_pct | float64 | 0 |
| resilience_score_status | str | 0 |
| resilience_model_version | str | 0 |
| financial_strength_score_weighted_points | float64 | 0 |
| health_retention_score_weighted_points | float64 | 0 |
| risk_resistance_score_weighted_points | float64 | 0 |
| operating_resilience_score_weighted_points | float64 | 0 |
| cash_flow_resilience_score_weighted_points | float64 | 0 |
| baseline_resilience_score | float64 | 0 |
| resilience_score_change_points | float64 | 0 |
| baseline_resilience_classification | str | 0 |
| resilience_impact_status | str | 0 |
| resilience_peer_rank | int64 | 0 |
| ranking_status | str | 0 |
| baseline_peer_rank | int64 | 0 |
| peer_rank_change | int64 | 0 |

### data/stress_testing/stress_severe_risk_comparison.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| triggered_warnings | int64 | 0 |
| normal_evaluations | int64 | 0 |
| unavailable_evaluations | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| evaluation_coverage_pct | float64 | 0 |
| warning_trigger_rate_pct | float64 | 0 |
| risk_level | str | 0 |
| risk_severity_score | int64 | 0 |
| coverage_status | str | 0 |
| highest_priority_rules | str | 0 |
| baseline_risk_level | str | 0 |
| stressed_risk_level | str | 0 |
| baseline_warning_count | int64 | 0 |
| stressed_warning_count | int64 | 0 |
| warning_count_change | int64 | 0 |
| newly_triggered_warnings | int64 | 0 |
| retained_warnings | int64 | 0 |
| warnings_no_longer_triggered | int64 | 0 |
| remaining_normal_rules | int64 | 0 |
| not_comparable_rules | int64 | 0 |
| risk_impact_status | str | 0 |

### data/stress_testing/stress_simulation_policies.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| policy | str | 0 |
| description | str | 0 |
| stress_model_version | str | 0 |

### data/stress_testing/stress_source_validation.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| source_report | str | 0 |
| total_checks | int64 | 0 |
| passed_checks | int64 | 0 |
| warning_checks | int64 | 0 |
| failed_checks | int64 | 0 |
| validation_status | str | 0 |

### data/stress_testing/stress_testing_validation_failures.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| validation_category | object | 0 |
| ticker | object | 0 |
| scenario_id | object | 0 |
| check_name | object | 0 |
| status | object | 0 |
| details | object | 0 |
| stress_model_version | object | 0 |

### data/stress_testing/stress_testing_validation_report.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| validation_category | str | 0 |
| ticker | str | 0 |
| scenario_id | str | 0 |
| check_name | str | 0 |
| status | str | 0 |
| details | str | 1338 |
| stress_model_version | str | 0 |

### data/stress_testing/stress_testing_validation_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| validation_category | str | 0 |
| PASS | int64 | 0 |
| FAIL | int64 | 0 |
| WARNING | int64 | 0 |
| total_checks | int64 | 0 |

### data/stress_testing/stress_triggered_warnings.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| metric | str | 0 |
| comparison_type | str | 0 |
| operator | str | 0 |
| threshold | float64 | 0 |
| unit | str | 0 |
| current_value | float64 | 0 |
| previous_value | float64 | 0 |
| evaluated_value | float64 | 0 |
| configured_severity | str | 0 |
| evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | int64 | 0 |
| triggered | bool | 0 |
| description | str | 0 |
| evidence | str | 0 |
| recommendation | str | 0 |

### data/stress_testing/stress_warning_evaluations.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| metric | str | 0 |
| comparison_type | str | 0 |
| operator | str | 0 |
| threshold | float64 | 0 |
| unit | str | 0 |
| current_value | float64 | 0 |
| previous_value | float64 | 0 |
| evaluated_value | float64 | 0 |
| configured_severity | str | 0 |
| evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | int64 | 0 |
| triggered | bool | 0 |
| description | str | 0 |
| evidence | str | 0 |
| recommendation | str | 621 |

### data/stress_testing/stress_warning_impact.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| metric | str | 0 |
| comparison_type | str | 0 |
| operator | str | 0 |
| threshold | float64 | 0 |
| unit | str | 0 |
| current_value | float64 | 0 |
| previous_value | float64 | 0 |
| evaluated_value | float64 | 0 |
| configured_severity | str | 0 |
| evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | int64 | 0 |
| triggered | bool | 0 |
| description | str | 0 |
| evidence | str | 0 |
| recommendation | str | 621 |
| baseline_triggered | bool | 0 |
| baseline_risk_severity | str | 0 |
| baseline_evaluated_value | float64 | 0 |
| stressed_evaluated_value | float64 | 0 |
| evaluated_value_change | float64 | 0 |
| warning_impact_status | str | 0 |

### data/stress_testing/stress_warnings_no_longer_triggered.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | object | 0 |
| company_name | object | 0 |
| fiscal_year | object | 0 |
| fiscal_year_end | object | 0 |
| scenario_id | object | 0 |
| scenario_name | object | 0 |
| scenario_group | object | 0 |
| stress_severity | object | 0 |
| scenario_type | object | 0 |
| financial_data_status | object | 0 |
| debt_data_quality_status | object | 0 |
| source_warning_count | object | 0 |
| stress_model_version | object | 0 |
| warning_model_version | object | 0 |
| scoring_model_version | object | 0 |
| rule_id | object | 0 |
| rule_name | object | 0 |
| risk_category | object | 0 |
| metric | object | 0 |
| comparison_type | object | 0 |
| operator | object | 0 |
| threshold | object | 0 |
| unit | object | 0 |
| current_value | object | 0 |
| previous_value | object | 0 |
| evaluated_value | object | 0 |
| configured_severity | object | 0 |
| evaluation_status | object | 0 |
| risk_severity | object | 0 |
| severity_score | object | 0 |
| triggered | object | 0 |
| description | object | 0 |
| evidence | object | 0 |
| recommendation | object | 0 |
| baseline_triggered | object | 0 |
| baseline_risk_severity | object | 0 |
| baseline_evaluated_value | object | 0 |
| stressed_evaluated_value | object | 0 |
| evaluated_value_change | object | 0 |
| warning_impact_status | object | 0 |

### data/stress_testing/stressed_financial_health_scores.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| stress_model_version | str | 0 |
| scoring_model_version | str | 0 |
| financial_health_score | float64 | 0 |
| health_classification | str | 0 |
| available_kpis | int64 | 0 |
| configured_kpis | int64 | 0 |
| available_weight | float64 | 0 |
| coverage_pct | float64 | 0 |
| score_status | str | 0 |
| growth_score | float64 | 0 |
| profitability_score | float64 | 0 |
| liquidity_score | float64 | 0 |
| solvency_score | float64 | 0 |
| efficiency_score | float64 | 0 |
| cash_flow_score | float64 | 0 |

### data/stress_testing/stressed_financial_kpis.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| revenue_growth_yoy | float64 | 0 |
| net_income_growth_yoy | float64 | 0 |
| operating_income_growth_yoy | float64 | 0 |
| revenue_cagr | float64 | 0 |
| total_assets_growth_yoy | float64 | 0 |
| gross_profit_margin | float64 | 0 |
| operating_profit_margin | float64 | 0 |
| net_profit_margin | float64 | 0 |
| return_on_assets | float64 | 0 |
| return_on_equity | float64 | 0 |
| current_ratio | float64 | 0 |
| cash_ratio | float64 | 0 |
| working_capital | float64 | 0 |
| working_capital_to_revenue | float64 | 0 |
| operating_cash_flow_ratio | float64 | 0 |
| total_debt | float64 | 0 |
| debt_to_equity_ratio | float64 | 0 |
| debt_to_assets_ratio | float64 | 0 |
| liabilities_to_assets_ratio | float64 | 0 |
| equity_to_assets_ratio | float64 | 0 |
| asset_turnover_ratio | float64 | 0 |
| equity_multiplier | float64 | 0 |
| operating_expense_ratio | float64 | 0 |
| cost_of_revenue_ratio | float64 | 0 |
| free_cash_flow | float64 | 0 |
| free_cash_flow_margin | float64 | 0 |
| operating_cash_flow_margin | float64 | 0 |
| free_cash_flow_growth | float64 | 0 |
| capital_expenditure_to_revenue | float64 | 0 |
| cash_conversion_ratio | float64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| balance_sheet_assumption | str | 0 |
| historical_comparison_year | int64 | 0 |
| stress_model_version | str | 0 |

### data/stress_testing/stressed_financial_statements.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| currency | str | 0 |
| scenario_id | str | 0 |
| scenario_name | str | 0 |
| scenario_group | str | 0 |
| stress_severity | str | 0 |
| scenario_type | str | 0 |
| revenue_decline_pct | float64 | 0 |
| operating_expense_increase_pct | float64 | 0 |
| gross_margin_compression_pp | float64 | 0 |
| operating_cash_flow_reduction_pct | float64 | 0 |
| revenue | float64 | 0 |
| cost_of_revenue | float64 | 0 |
| gross_profit | float64 | 0 |
| operating_expenses | float64 | 0 |
| operating_income | float64 | 0 |
| net_income | float64 | 0 |
| operating_cash_flow | float64 | 0 |
| free_cash_flow | float64 | 0 |
| total_assets | float64 | 0 |
| total_liabilities | float64 | 0 |
| shareholders_equity | float64 | 0 |
| current_assets | float64 | 0 |
| current_liabilities | float64 | 0 |
| cash_and_equivalents | float64 | 0 |
| short_term_debt | float64 | 0 |
| long_term_debt | float64 | 0 |
| retained_earnings | float64 | 0 |
| investing_cash_flow | float64 | 0 |
| financing_cash_flow | float64 | 0 |
| capital_expenditure | float64 | 0 |
| gross_margin_pct | float64 | 0 |
| operating_margin_pct | float64 | 0 |
| net_margin_pct | float64 | 0 |
| free_cash_flow_margin_pct | float64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| balance_sheet_assumption | str | 0 |
| cash_flow_assumption | str | 0 |
| stress_model_version | str | 0 |

### data/warnings/annual_risk_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| fiscal_year | int64 | 0 |
| companies | int64 | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| triggered_warnings | int64 | 0 |
| normal_evaluations | int64 | 0 |
| unavailable_evaluations | int64 | 0 |
| evaluation_coverage_pct | float64 | 0 |
| warning_trigger_rate_pct | float64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| critical_companies | int64 | 0 |
| high_companies | int64 | 0 |
| medium_companies | int64 | 0 |
| low_companies | int64 | 0 |
| normal_companies | int64 | 0 |
| insufficient_data_companies | int64 | 0 |
| warning_model_version | str | 0 |

### data/warnings/category_risk_profiles.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |
| risk_category | str | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| triggered_warnings | int64 | 0 |
| normal_evaluations | int64 | 0 |
| unavailable_evaluations | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| evaluation_coverage_pct | float64 | 0 |
| warning_trigger_rate_pct | float64 | 9 |
| risk_level | str | 0 |
| risk_severity_score | float64 | 25 |
| coverage_status | str | 0 |
| highest_priority_rules | str | 87 |

### data/warnings/company_management_review_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| risk_level | str | 0 |
| triggered_warnings | int64 | 0 |
| management_actions | int64 | 0 |
| p1_actions | int64 | 0 |
| p2_actions | int64 | 0 |
| p3_actions | int64 | 0 |
| p4_actions | int64 | 0 |
| highest_action_priority | float64 | 5 |
| management_review_status | str | 0 |
| suggested_review_window | str | 0 |
| evaluation_coverage_pct | float64 | 0 |
| coverage_status | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |

### data/warnings/company_risk_profiles.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| triggered_warnings | int64 | 0 |
| normal_evaluations | int64 | 0 |
| unavailable_evaluations | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| evaluation_coverage_pct | float64 | 0 |
| warning_trigger_rate_pct | float64 | 0 |
| risk_level | str | 0 |
| risk_severity_score | float64 | 1 |
| coverage_status | str | 0 |
| highest_priority_rules | str | 5 |

### data/warnings/company_risk_trends.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| risk_level | str | 0 |
| previous_risk_level | str | 3 |
| risk_severity_score | float64 | 1 |
| previous_risk_severity_score | float64 | 4 |
| severity_change | float64 | 9 |
| triggered_warnings | int64 | 0 |
| previous_triggered_warnings | float64 | 3 |
| warning_count_change | float64 | 9 |
| evaluation_coverage_pct | float64 | 0 |
| coverage_status | str | 0 |
| risk_trend | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |

### data/warnings/consolidated_management_actions.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| action_id | str | 0 |
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| risk_category | str | 0 |
| action_group | str | 0 |
| related_rule_ids | str | 0 |
| related_warning_count | int64 | 0 |
| persistent_warning_count | int64 | 0 |
| maximum_consecutive_years | int64 | 0 |
| priority_score | int64 | 0 |
| action_priority | str | 0 |
| suggested_review_window | str | 0 |
| suggested_owner | str | 0 |
| review_objective | str | 0 |
| management_recommendation | str | 0 |
| follow_up_metrics | str | 0 |
| supporting_evidence | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| action_status | str | 0 |
| warning_model_version | str | 0 |

### data/warnings/financial_warning_evaluations.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| metric | str | 0 |
| comparison_type | str | 0 |
| operator | str | 0 |
| threshold | float64 | 0 |
| unit | str | 0 |
| current_value | float64 | 21 |
| previous_value | float64 | 72 |
| evaluated_value | float64 | 39 |
| configured_severity | str | 0 |
| evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | float64 | 39 |
| triggered | object | 39 |
| description | str | 0 |
| evidence | str | 0 |
| recommendation | str | 228 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |

### data/warnings/latest_company_risk_comparison.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |
| total_rules | int64 | 0 |
| evaluated_rules | int64 | 0 |
| triggered_warnings | int64 | 0 |
| normal_evaluations | int64 | 0 |
| unavailable_evaluations | int64 | 0 |
| critical_warnings | int64 | 0 |
| high_warnings | int64 | 0 |
| medium_warnings | int64 | 0 |
| low_warnings | int64 | 0 |
| evaluation_coverage_pct | float64 | 0 |
| warning_trigger_rate_pct | float64 | 0 |
| risk_level | str | 0 |
| risk_severity_score | float64 | 0 |
| coverage_status | str | 0 |
| highest_priority_rules | str | 2 |

### data/warnings/latest_management_action_plan.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| action_id | str | 0 |
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| risk_category | str | 0 |
| action_group | str | 0 |
| related_rule_ids | str | 0 |
| related_warning_count | int64 | 0 |
| persistent_warning_count | int64 | 0 |
| maximum_consecutive_years | int64 | 0 |
| priority_score | int64 | 0 |
| action_priority | str | 0 |
| suggested_review_window | str | 0 |
| suggested_owner | str | 0 |
| review_objective | str | 0 |
| management_recommendation | str | 0 |
| follow_up_metrics | str | 0 |
| supporting_evidence | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| action_status | str | 0 |
| warning_model_version | str | 0 |

### data/warnings/latest_persistent_risks.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| evaluation_status | str | 0 |
| previous_evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | float64 | 0 |
| risk_lifecycle | str | 0 |
| consecutive_trigger_years | float64 | 0 |
| cumulative_trigger_count | int64 | 0 |
| longest_observed_streak | int64 | 0 |
| first_observed_trigger_year | float64 | 0 |
| last_observed_trigger_year | float64 | 0 |
| persistent_risk | bool | 0 |
| current_value | float64 | 0 |
| evaluated_value | float64 | 0 |
| threshold | float64 | 0 |
| operator | str | 0 |
| unit | str | 0 |
| evidence | str | 0 |
| recommendation | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |

### data/warnings/persistent_financial_risks.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| evaluation_status | str | 0 |
| previous_evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | float64 | 0 |
| risk_lifecycle | str | 0 |
| consecutive_trigger_years | float64 | 0 |
| cumulative_trigger_count | int64 | 0 |
| longest_observed_streak | int64 | 0 |
| first_observed_trigger_year | float64 | 0 |
| last_observed_trigger_year | float64 | 0 |
| persistent_risk | bool | 0 |
| current_value | float64 | 0 |
| evaluated_value | float64 | 0 |
| threshold | float64 | 0 |
| operator | str | 0 |
| unit | str | 0 |
| evidence | str | 0 |
| recommendation | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |

### data/warnings/resolved_financial_warnings.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| evaluation_status | str | 0 |
| previous_evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | float64 | 0 |
| risk_lifecycle | str | 0 |
| consecutive_trigger_years | float64 | 0 |
| cumulative_trigger_count | int64 | 0 |
| longest_observed_streak | int64 | 0 |
| first_observed_trigger_year | float64 | 0 |
| last_observed_trigger_year | float64 | 0 |
| persistent_risk | bool | 0 |
| current_value | float64 | 0 |
| evaluated_value | float64 | 0 |
| threshold | float64 | 0 |
| operator | str | 0 |
| unit | str | 0 |
| evidence | str | 0 |
| recommendation | float64 | 13 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |

### data/warnings/risk_management_recommendations.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| recommendation_id | str | 0 |
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| risk_severity | str | 0 |
| risk_lifecycle | str | 0 |
| consecutive_trigger_years | int64 | 0 |
| persistent_risk | bool | 0 |
| priority_score | int64 | 0 |
| action_priority | str | 0 |
| suggested_review_window | str | 0 |
| action_group | str | 0 |
| suggested_owner | str | 0 |
| review_objective | str | 0 |
| management_recommendation | str | 0 |
| follow_up_metrics | str | 0 |
| current_value | float64 | 0 |
| evaluated_value | float64 | 0 |
| threshold | float64 | 0 |
| operator | str | 0 |
| unit | str | 0 |
| supporting_evidence | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| action_status | str | 0 |
| warning_model_version | str | 0 |

### data/warnings/triggered_financial_warnings.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| metric | str | 0 |
| comparison_type | str | 0 |
| operator | str | 0 |
| threshold | float64 | 0 |
| unit | str | 0 |
| current_value | float64 | 0 |
| previous_value | float64 | 3 |
| evaluated_value | float64 | 0 |
| configured_severity | str | 0 |
| evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | float64 | 0 |
| triggered | bool | 0 |
| description | str | 0 |
| evidence | str | 0 |
| recommendation | str | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |

### data/warnings/unavailable_warning_evaluations.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| metric | str | 0 |
| comparison_type | str | 0 |
| operator | str | 0 |
| threshold | float64 | 0 |
| unit | str | 0 |
| current_value | float64 | 21 |
| previous_value | float64 | 39 |
| evaluated_value | float64 | 39 |
| configured_severity | str | 0 |
| evaluation_status | str | 0 |
| risk_severity | str | 0 |
| severity_score | float64 | 39 |
| triggered | float64 | 39 |
| description | str | 0 |
| evidence | str | 0 |
| recommendation | float64 | 39 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |
| scoring_model_version | str | 0 |

### data/warnings/warning_lifecycle_history.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| fiscal_year_end | str | 0 |
| rule_id | str | 0 |
| rule_name | str | 0 |
| risk_category | str | 0 |
| evaluation_status | str | 0 |
| previous_evaluation_status | str | 51 |
| risk_severity | str | 0 |
| severity_score | float64 | 39 |
| risk_lifecycle | str | 0 |
| consecutive_trigger_years | float64 | 39 |
| cumulative_trigger_count | int64 | 0 |
| longest_observed_streak | int64 | 0 |
| first_observed_trigger_year | float64 | 204 |
| last_observed_trigger_year | float64 | 204 |
| persistent_risk | object | 39 |
| current_value | float64 | 21 |
| evaluated_value | float64 | 39 |
| threshold | float64 | 0 |
| operator | str | 0 |
| unit | str | 0 |
| evidence | str | 0 |
| recommendation | str | 228 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |

### data/warnings/warning_lifecycle_summary.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| ticker | str | 0 |
| company_name | str | 0 |
| fiscal_year | int64 | 0 |
| total_rules | int64 | 0 |
| new_count | int64 | 0 |
| persistent_count | int64 | 0 |
| recurring_count | int64 | 0 |
| resolved_count | int64 | 0 |
| normal_count | int64 | 0 |
| not_evaluated_count | int64 | 0 |
| continuity_unknown_count | int64 | 0 |
| active_warnings | int64 | 0 |
| persistent_warnings | int64 | 0 |
| financial_data_status | str | 0 |
| debt_data_quality_status | str | 0 |
| source_warning_count | int64 | 0 |
| warning_model_version | str | 0 |

### data/warnings/warning_system_validation_report.csv

| Column | Inferred Type | Missing Values |
|---|---|---:|
| category | str | 0 |
| ticker | str | 0 |
| fiscal_year | str | 0 |
| check_name | str | 0 |
| status | str | 0 |
| details | str | 327 |

## 4. SQLite Database Schema

### balance_sheets

Records: 15

| Column | SQLite Type | Not Null | PK Position |
|---|---|---|---:|
| ticker | TEXT | True | 1 |
| fiscal_year | INTEGER | True | 2 |
| fiscal_year_end | TEXT | True | 0 |
| total_assets | INTEGER | True | 0 |
| total_liabilities | INTEGER | True | 0 |
| shareholders_equity | INTEGER | True | 0 |
| current_assets | INTEGER | True | 0 |
| current_liabilities | INTEGER | True | 0 |
| cash_and_equivalents | INTEGER | True | 0 |
| short_term_debt | INTEGER | True | 0 |
| long_term_debt | INTEGER | True | 0 |
| retained_earnings | INTEGER | True | 0 |

### cash_flow_statements

Records: 15

| Column | SQLite Type | Not Null | PK Position |
|---|---|---|---:|
| ticker | TEXT | True | 1 |
| fiscal_year | INTEGER | True | 2 |
| fiscal_year_end | TEXT | True | 0 |
| operating_cash_flow | INTEGER | True | 0 |
| investing_cash_flow | INTEGER | True | 0 |
| financing_cash_flow | INTEGER | True | 0 |
| capital_expenditure | INTEGER | True | 0 |
| free_cash_flow | INTEGER | True | 0 |

### companies

Records: 3

| Column | SQLite Type | Not Null | PK Position |
|---|---|---|---:|
| ticker | TEXT | True | 1 |
| company_name | TEXT | True | 0 |
| currency | TEXT | True | 0 |

### data_quality_notes

Records: 6

| Column | SQLite Type | Not Null | PK Position |
|---|---|---|---:|
| note_id | INTEGER | False | 1 |
| ticker | TEXT | False | 0 |
| fiscal_year | INTEGER | False | 0 |
| metric | TEXT | True | 0 |
| status | TEXT | True | 0 |
| note | TEXT | True | 0 |
| source | TEXT | False | 0 |

### income_statements

Records: 15

| Column | SQLite Type | Not Null | PK Position |
|---|---|---|---:|
| ticker | TEXT | True | 1 |
| fiscal_year | INTEGER | True | 2 |
| fiscal_year_end | TEXT | True | 0 |
| revenue | INTEGER | True | 0 |
| cost_of_revenue | INTEGER | True | 0 |
| gross_profit | INTEGER | True | 0 |
| operating_expenses | INTEGER | True | 0 |
| operating_income | INTEGER | True | 0 |
| net_income | INTEGER | True | 0 |

### validation_results

Records: 209

| Column | SQLite Type | Not Null | PK Position |
|---|---|---|---:|
| validation_id | INTEGER | False | 1 |
| ticker | TEXT | False | 0 |
| fiscal_year | INTEGER | False | 0 |
| check_name | TEXT | True | 0 |
| status | TEXT | True | 0 |
| details | TEXT | False | 0 |

## 5. Business Definitions and Methodology

- [Financial Methodology](financial_methodology.md)
- [KPI Data Dictionary](../data/kpi/kpi_data_dictionary.csv)
- [System Architecture](system_architecture.md)
- [SQL Schema](../sql/schema.sql)
- [Stress Scenario Dictionary](../data/stress_testing/stress_scenario_dictionary.csv)
- [Power BI Dataset Manifest](../data/powerbi/powerbi_dataset_manifest.csv)
- [Power BI Relationships](../data/powerbi/powerbi_relationships.csv)
- [Financial Data Quality Notes](../data/processed/financial_data_quality_notes.csv)
- [Dashboard Gallery](dashboard_gallery.md)

## 6. Limitations

- CSV types are inferred from current dataset values.
- Empty datasets may not provide reliable type inference.
- Business definitions are maintained in the linked methodology and configuration resources.
- Missing-value counts do not independently establish data quality.

## 7. Generation Issues

No generation errors.
