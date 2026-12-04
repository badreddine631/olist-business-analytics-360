# Changelog

## v0.1 · 28/11/2026

- Incorporación del maestro original y encargo de ejecución conservados byte a byte.
- Investigación histórica y contemporánea, registro de fuentes, verificación de licencias y aviso de atribución.
- Auditoría reproducible de 11 CSV, pruebas de integridad, perfilado de 70 columnas, enlaces, cronología, reconciliación y cobertura.
- Evidencias CSV/JSON, gráfico, diccionario, esquema observado, informe de pruebas y guía de aprendizaje.
- Creación de registros de continuidad y snapshot del código y documentación de Fase 01.

## v0.2 · 28/11/2026

- Continuidad desde v0.1 aprobada con salvedades. CRC, hashes y regresión completa.
- Arquitectura local, 41 contratos de objetos, seis diagramas, 70 columnas originales y trazabilidad I01–I15.
- 49 KPIs, 32 preguntas de los 12 módulos, 16 páginas y plan de 73 pruebas.
- Validadores, manifiesto, inventario de cambios, informe técnico y guía.
- Manifiesto v0.1 archivado. Se preservan maestro, informes, pruebas y scripts de fase 01.


## v0.2 - Windows compatibility corrections

- Fixed unsafe ZIP path validation on Windows.
- Fixed cross-platform ZIP test fixtures.
- Enforced LF line endings in audit JSON output.
- Added three ZIP security regression tests.
- Validated 12 unit tests and 19 evidence files on Windows.

## v0.3 · 28/11/2026

- Construcción desde el snapshot v0.2_VALIDATED del propietario, incluida su revisión Windows y las tres regresiones de rutas ZIP.
- Seis migraciones y 41 contratos implementados en PostgreSQL 17.12. Agregados, flags, roles y cálculos exactos sobre datos reales.
- CLI de carga/validación, Compose fijado por digest, ruta nativa, preflight, rollback transaccional y restauración probados.
- Evidencias, diagnóstico de sensibilidad, manual, guía formativa, snapshot, manifiesto y delta. Windows y Docker operativo quedan pendientes.


## v0.3 - Independent Windows validation

- Validated PostgreSQL 17.12 through Docker and WSL 2.
- Passed 21 unit tests and 15 operational tests on the primary route.
- Reproduced 37 logical fingerprints and 19 historical evidence files.
- Validated backup, restore, rollback, concurrency and persistence.
- No implementation changes required.

## v0.4 candidata · 29/11/2026

- Incorporación de M01 Sales Analytics, M02 Customer Analytics y M03 Product Analytics sobre la v0.3_VALIDATED del propietario.
- Capa semántica de 19 indicadores con SQL parametrizado, login de solo lectura, CLI, 27 tablas y 14 figuras.
- Equivalencia antes/después de la release aprobada, contraste independiente del CSV original y reproducción exacta de evidencias analíticas.
- Informes ejecutivo, técnico y de pruebas, guía de aprendizaje y validadores de instantánea e integración v0.4.
- Se conserva la validación independiente Windows Docker/WSL 2 de v0.3. [Traspaso](HANDOFF.md)


## v0.4 - Independent Windows validation

- Validated M01, M02 and M03 on Windows Docker.
- Passed 26 analytical controls and 21 historical unit tests.
- Independent PostgreSQL/CSV comparison passed.
- Reproduced 43 analytical outputs across repeated executions.
- Verified 37 database fingerprints and 19 historical evidence files.
- No implementation changes required.

## v0.5 candidata · 30/11/2026

- M04–M06 sobre la v0.4_VALIDATED y su validación independiente íntegra. 13 extensiones de KPI y cinco KPI reutilizados.
- Capa SQL/Python para tiempos, promesa, distancia/flete, cobertura de reseñas y scorecard monovendedor. 17 tablas y 7 figuras.
- Helpers privados sin IO y protocolo de revisión humana. Tematización real no ejecutada.
- Contraste CSV, pruebas, documentación separada y snapshot reproducible. [Informe](reports/phase05/technical_analysis.md)


## v0.5 - Independent Windows validation

- Validated M04, M05 quantitative analysis and M06.
- Passed 26 analytical controls and 21 historical unit tests.
- Independent PostgreSQL/CSV comparison passed.
- Reproduced 26 Phase 05 and 43 Phase 04 analytical outputs.
- Verified 37 database fingerprints and 19 historical evidence files.
- No implementation changes required.
- M05-Q03 remains pending under the approved exception.

## v0.6 candidata · 30/11/2026

- M07–M09 sobre v0.5 congelada. Conversión observada por horizonte y perfil de contacto, seguimiento postacuerdo, censura y actividad territorial por lado.
- Capa de 14 KPI asociados, ocho nuevos y seis reutilizados; tres N/D de fuente externa. Reconstrucción de referencias CEP en memoria, sensibilidad de ciudad/UF, umbral, mediana y piloto de medoide.
- 12 tablas, ocho figuras con tres mapas administrativos, contraste CSV, tres vías para futuras correcciones del propietario y documentación independiente. [Informe](reports/phase06/technical_analysis.md)


## Phase 06 - Independent owner validation (2026-12-02)

- Completed three-way reconciliation against v0.5_VALIDATED.
- Preserved the independent Phase 05 validation report.
- Executed M07, M08 and M09 successfully on Windows.
- Passed 22 Phase 06 analytical checks and 21 historical unit tests.
- Passed the independent CSV/PostgreSQL crosscheck.
- Reproduced all 22 outputs byte for byte on Windows.
- Preserved all 37 PostgreSQL logical fingerprints.
- Preserved all 19 historical non-graphical evidence files.
- Registered I40 and D59 for residual cross-platform precision.
- Owner approved the limited numerical exception.
- Added the independent validation report and three supporting
  evidence files under reports/phase06/.
- No source code corrections were required.
- Final Git publication and validated export remain pending.

## v0.7 candidate

- Added M10 financial reconciliation, payment participation, installments and concentration, with versioned freight sensitivities.
- Added M11 cluster-based uncertainty, prespecified tests, explanatory adjustment and sensitivity analysis for missingness and outcome rules.
- Added independent CSV and estimator verification, reproduction evidence and exact snapshot/index integration.
- Preserved the v0.6_VALIDATED manifest, owner evidence for D59, and historical SQL migrations and results.


## Phase 07 - Independent Windows validation (2026-12-03)

- Integrated the exact v0.6_VALIDATED baseline.
- Passed 23 integration and security checks.
- Executed M10 and M11 on Windows.
- Passed 24 analytical controls and independent verification.
- Reproduced 27 outputs byte for byte on Windows.
- Cross-platform comparison: 21 byte-identical and
  6 pixel-identical outputs.
- Repeated all 74 historical analytical controls.
- Preserved the approved historical D59 exception.
- Verified 37 PostgreSQL fingerprints and run_id invariance.
- Added the owner report and six supporting JSON files.
- No analytical code corrections or new exceptions required.
- Final Git publication and validated export remain pending.

## v0.8 candidate

- Added M12, spanning evidence-backed portfolio, ordinal impact–effort sensitivity,
  milestone dependencies and fixed-cohort scenario tables and charts.
- Implemented KPI-37 and TK-37 with lifecycle and as-of behavior and honest N/D.
- Added lineage, a separate Fraction cross-check, owner-audit reproduction,
  bounded archive verification and exact Git index integration.
- Preserved the official v0.7_VALIDATED manifest and all seven independent audit files.


## Phase 08 - Independent Windows validation (2026-12-04)

- Integrated the exact v0.7_VALIDATED baseline.
- Passed 24 integration and security checks.
- Executed M12 Business Strategy successfully on Windows.
- Passed 27 analytical controls.
- Independently verified 103 historical cells, 48 priority
  combinations and 22 scenario records.
- Reproduced 16 outputs byte for byte within Windows.
- Cross-platform comparison: 13 byte-identical and
  3 pixel-identical outputs.
- Repeated 98 historical analytical controls and
  reproduced 118 prior outputs under the approved rules.
- Repeated four independent historical crosschecks.
- Verified PostgreSQL invariance after M12 and regressions.
- Added the owner report and eleven supporting JSON files.
- No analytical code corrections or new exceptions required.
- Final Git publication and validated export remain pending.
