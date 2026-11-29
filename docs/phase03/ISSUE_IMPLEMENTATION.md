# Mitigaciones e incidencias · Fase 03

| ID | Código y prueba | Resultado al cargar copia validada | Riesgo abierto |
|---|---|---|---|
| I01 | 003_order_and_line_marts.sql, reconciliation.sql, T03-06 | Preagregación independiente. Cero céntimos y filas por fuente en 110 particiones. | Módulos posteriores deben respetar grano y población. |
| I02 | reconciliation.sql, checks.py, T03-07 | 303 deltas >1 céntimo y 273 de 1. Solo pago o ítem preservan ausencia. | Causas contables desconocidas. |
| I03 | 003_order_and_line_marts.sql, derived_issues.sql, T03-08 | 1.359 inversiones y ocho entregados sin evento real. Tramos elegibles por par. | Reloj y precisión. |
| I04 | 003_order_and_line_marts.sql, diagnostics.sql, T03-08 | 1.292 casos sensibles a hora en universo histórico. | Día civil provisional. |
| I05 | geo_reference.sql, geo_medoid_pilot.sql, T03-10 | Una fila por CEP, 17.781 con pares múltiples y prueba 10/25/50 km. | Umbral y medoide requieren sensibilidad adicional en fase geo. |
| I06 | 003_order_and_line_marts.sql, 004_aggregate_marts.sql, T03-09 | Clave compuesta, última/primera/media y regla monovendedor. | Sesgo de respuesta. |
| I07 | 004_aggregate_marts.sql, followup_sensitivity.sql, contact_sensitivity.sql, T03-11 | 462 no enlazados y 17 posteriores a compra máxima. Censura separada. | Cobertura real del CRM desconocida. |
| I08 | typing_rules.py, promote.sql, T03-11/12 | Un acuerdo anterior al contacto y 797 ceros declarados. | Semántica de declaración incompleta. |
| I09 | promote.sql, derived_issues.sql, T03-12 | 610 sin categoría, 13 sin traducción y cuatro pesos cero. | Elegibilidad dimensional por métrica. |
| I10 | geo_reference.sql, geo_coverage.csv, T03-10 | 261.831 repeticiones, 31 fuera del rectángulo y 278/7 sin coincidencia. | Coordenadas aproximadas. |
| I11 | mart.coverage_month, temporal_coverage.csv, T03-13 | 19 meses según regla, diagnóstico enero y 95%. | Cobertura real de compra desconocida. |
| I12 | source.py, baseline_verification.json, T03-01 | CRC y SHA exactos con 11 CSV y cuatro PDF. | Digest del editor ausente. |
| I13 | source.py, T03-01 y atribución | CSV alterado bloqueado. Cambios documentales se revisan. | Licencia y publicación separadas. |
| I14 | typing_rules.py, ops.row_issue, T03-12 | 9 pagos cero, 2 cuotas tarjeta cero y espacios de reseña separados. | Semántica de cero. |
| I15 | 005_access.sql, 006_statistics.sql, T03-15 | 11 denegaciones y 0 concesiones PUBLIC. Agregado mensual con supresión. | Publicación y combinaciones futuras. |
| I19/I20 | Correcciones del propietario, regresión inicial y final | 12 unitarias históricas y 19 evidencias no gráficas reproducidas. | Windows operativo pendiente. |

[Pruebas y resultados](../../reports/phase03/test_report.md) · [Migraciones](../../database/migrations/) · [Consultas](../../database/phase03/)
