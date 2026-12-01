# Trazabilidad y evidencia

| Pregunta | KPI | Consultas y funciones | Tablas de evidencia y figuras |
|---|---|---|---|
| M04-Q01 | 24,11 | orders.sql, latency | logistics, m04_tramos |
| M04-Q02 | 05,25,47 | orders.sql, promise, seller_quality | promise, seller_type, m04_promesa |
| M04-Q03 | 02,24,31,32 | items.sql, geo.sql, distance_stats | distance, distance_mono_delivery, geo_coverage, m04_flete |
| M05-Q01 | 08,26,27,49 | orders.sql, reviews.sql, reviews_orders, reviews_individual | review_orders, review_rows, review_states, m05_cobertura |
| M05-Q02 | 05,08,26,36 | orders.sql, gap, report quality_tables | review_gap, m05_score_retraso |
| M05-Q03 | 08,27,49 | marcas de reviews, helpers puros sin IO | review_rows, COMMENTS_PROTOCOL, no hay resultado temático |
| M06-Q01 | 01,12,15,28 | items.sql, seller_profiles, amounts | seller_summary, seller_concentration, seller_scale, seller_segments, m06_concentracion |
| M06-Q02 | 28,35,47 | orders.sql, items.sql, seller_profiles, scorecard | scorecard, scorecard_bands, m06_scorecard |
| M06-Q03 | 05,26,28,35,47 | orders.sql, items.sql, order_class | seller_type, seller_header_diagnostic |

Rutas relativas [SQL](../../sql/phase05), [tablas](../../reports/phase05/tables), [figuras](../../reports/phase05/figures), [hallazgos](../../reports/phase05/findings.csv). [Pruebas contractuales](../../reports/phase05/contract_tests.json) · [Contraste independiente](../../reports/phase05/crosscheck.json) · [Aceptación](../../reports/phase05/acceptance.json)
