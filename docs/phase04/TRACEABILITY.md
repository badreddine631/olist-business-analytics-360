# Trazabilidad e índice de evidencias

Rutas de código relativas a la raíz, evidencias de negocio en reports/phase04.

| Pregunta | KPI | SQL y transformación | Tablas y figuras |
|---|---|---|---|
| M01-Q01 | 01,02,04,10,11,12,14 | order_series, order_states, item_series, service.month_payload | sales_month, sales_status, sales_scopes, coverage_sensitivity, m01_orders, m01_gmv |
| M01-Q02 | 01,04,12,14,48 | category_month, calculations.decompose | decomposition, decomposition_categories, m01_decomposition_mom, m01_decomposition_yoy |
| M01-Q03 | 01,15 | concentration, ranked_groups | territories, concentration, category_concentration, m01_concentration, m01_uf |
| M02-Q01 | 06,16,19 | buyers, buyers_uf, buyer_summary | customer_windows, customer_uf, frequency, spending, spend_concentration, m02_spend |
| M02-Q02 | 17,19 | buyers, score_values, rfm | rfm_segments, rfm_transitions, m02_rfm |
| M02-Q03 | 18,44 | cohorts, cohort_rows | cohorts, cohort_curves, m02_cohorts, m02_cohort_curves |
| M03-Q01 | 01,12,20,48 | products, product_disclosure, abc_products | product_abc, product_pareto, product_dispersion, m03_pareto, m03_volume_value |
| M03-Q02 | 21,22,23 | pairs, basket_sizes, association | basket_summary, basket_distribution, basket_anonymous_diagnostics, m03_baskets |
| M03-Q03 | 01,12,48 | category_month, report_data.price_outputs | price_trend, price_comparisons, category_coverage, decomposition_categories, m03_prices |

Las tablas están en [tables](../../reports/phase04/tables), las imágenes en [figures](../../reports/phase04/figures). La CLI construye el mismo diccionario en memoria para CSV y PNG. Los 19 KPI quedan inventariados en [metrics.json](../../reports/phase04/metrics.json), con configuración, release y cobertura en [run_context.json](../../reports/phase04/run_context.json). Los [hallazgos](../../reports/phase04/findings.csv) asocian cada resultado a una acción y a su criterio de revisión futura.

| Aceptación | Evidencia |
|---|---|
| P04-01 | Manifiesto v0.3 archivado, [base antes/después](../../reports/phase04/release_invariance.json) y [regresión](../../reports/phase04/historical_regression.txt) |
| P04-02 | [Mapa de indicadores](METRIC_IMPLEMENTATION.md), contrato y [pruebas](../../reports/phase04/contract_tests.json) |
| P04-03 | Sección M01 del [informe técnico](../../reports/phase04/technical_analysis.md) |
| P04-04 | Sección M02 del informe técnico |
| P04-05 | Sección M03 del informe técnico |
| P04-06 | [Contraste independiente](../../reports/phase04/crosscheck.json), [repetición](../../reports/phase04/reproducibility.json) y [planes](../../reports/phase04/performance.json) |
| P04-07 | [Resumen ejecutivo](../../reports/phase04/executive_report.md), nueve hallazgos, tablas y figuras |
| P04-08 | [Integración](INTEGRATION.md), [ejecución local](LOCAL_RUN.md) y [guía de aprendizaje](../../reports/phase04/learning_guide.md) |
