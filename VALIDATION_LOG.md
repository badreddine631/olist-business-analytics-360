# Registro de validación · v0.1

| Control | Estado | Evidencia |
|---|---|---|
| ZIP y fuente inmutables | VALIDADO | CRC, recuentos y SHA-256 en [source_manifest.csv](reports/phase01/source_manifest.csv). Maestro y encargo comparados con los adjuntos mediante `cmp`. |
| Lectura y normativa de formato | VALIDADO | Tests de extracción, rutas, CSV UTF-8, filas multilinea, claves incompletas y céntimos. |
| Conciliación, cobertura e invariantes | VALIDADO | El verificador comprobó 479 checks con denominadores válidos, cardinalidades, particiones y sumas preservadas. Una lectura independiente con `csv` y `Decimal` reprodujo totales y discrepancias. |
| Determinismo final | VALIDADO | Dos ejecuciones en rutas nuevas generaron 20 evidencias iguales byte a byte. |
| Validación en Windows | PENDIENTE | Scripts y comandos documentados. La ejecución de cierre se hizo en Linux. |
| Identidad frente a originales del editor | PARCIAL | Coherencia documental y licencia verificadas. No se encontró un SHA-256 autenticado del editor. |
| Snapshot | VALIDADO | CRC, manifiesto de archivos, rutas y commit de v0.1 comprobados al empacar y recuperar el ZIP. |

El [informe de pruebas](reports/phase01/test_report.md) conserva comandos, resultados y excepciones. Los casos detectados aparecen en [quality_checks.csv](reports/phase01/quality_checks.csv).

## Fase 02 · 28/11/2026

| Control | Estado | Evidencia |
|---|---|---|
| Integridad fuente y v0.1 | VALIDADO | [CRC, hashes y 15 miembros](reports/phase02/baseline_verification.json). |
| Regresión fase 01 | VALIDADO | Nueve unitarias, auditor, verificador, cálculo independiente y 20 evidencias reproducidas. |
| Contratos, diagramas y casos | VALIDADO | [Informe](reports/phase02/test_report.md) y [plan](docs/phase02/TEST_PLAN.md). |
| Snapshot y finales de línea | VALIDADO | Manifiesto y lista de cambios. Checkout por índice Linux con autocrlf true; Windows pendiente. |
| PostgreSQL/Streamlit y rendimiento | PENDIENTE | NOT_RUN según fase. [P03](docs/phase02/PHASE03_ACCEPTANCE.md). |
| Aceptación v0.2 por propietario | PENDIENTE | Entrega para revisión. v0.1 aprobada con salvedades según confirmación del propietario. |


## Independent Windows validation - 28/11/2026

| Control | Result |
|---|---|
| Python version | 3.12.10 |
| Original dataset SHA-256 | PASSED |
| Phase 02 design validator | PASSED |
| Unit tests | PASSED 12/12 |
| Audit invariants | PASSED 479 checks |
| Evidence reproduction | PASSED 19/19 |
| Independent financial crosscheck | PASSED |
| PNG byte-for-byte reproduction | NOT_RUN |
| PostgreSQL and Streamlit | NOT_RUN |

## Fase 03 · 28/11/2026

- Base v0.2_VALIDATED y fuente verificadas y preservadas. 19 outputs no gráficos iniciales y finales, crosscheck económico y PNG Linux reproducidos.
- PostgreSQL 17.12: T03-01–13 y T03-15 PASS, T03-14 NOT_RUN. 21 unitarias totales. P03-06 parcial por Windows/Docker; la ruta nativa Linux pasó.
- 110 particiones exactas, 37 huellas de restauración, 13 granos de mart y pruebas de rollback y privilegios. [Resultados](reports/phase03/test_report.md)


## Independent Windows validation - 29/11/2026

- Unit tests: PASS 21/21.
- Operational tests: PASS 15/15 on the primary Docker route.
- Logical fingerprints: PASS 37/37.
- Historical evidence reproduction: PASS 19/19.
- Audit invariants: PASS, covering 479 quality checks.
- Independent financial crosscheck: PASS.
- Backup, restore, rollback and concurrency: PASS.
- Native Windows and PowerShell alternatives: NOT_RUN.

Report: reports/phase03/windows_independent_validation.md

## Validación de candidata v0.4 en Linux

- PostgreSQL 17.12 y Python 3.12.14, ZIP v0.3_VALIDATED verificado y release idéntica antes/después, 37 huellas.
- 21 pruebas históricas y 20 contractuales de Fase 04, adicionales de permisos, privacidad y exactitud, contraste independiente con CSV originales y 43 salidas analíticas byte a byte.
- Snapshot restaurado y overlay comprobado en copia Git temporal, con conflicto, reintento y autocrlf=true.
- Validación local Windows de Fase 04 pendiente. La revisión Windows de Fase 03 se conserva íntegra. [Pruebas](reports/phase04/test_report.md)


## Independent Windows validation - 30/11/2026

- Analytical controls: PASS 26/26.
- Historical unit tests: PASS 21/21.
- Independent PostgreSQL/CSV comparison: PASS.
- Windows repeated execution: PASS 43/43 byte-identical.
- Windows/Linux: 29 byte-identical outputs and 14 pixel-identical figures.
- PostgreSQL logical fingerprints: PASS 37/37.
- Historical evidence reproduction: PASS 19/19.
- Phase 02 design validator: PASS.
- Historical financial crosscheck: PASS.

Report: reports/phase04/windows_independent_validation.md

## Fase 05

Verificación de 255 archivos v0.4_VALIDATED, release histórica en PostgreSQL 17.12, reejecución de Fase 04 y regresión 01–03. 26 controles en esta fase, contraste completo por cabecera/reseña/línea/vendedor y muestra geográfica, 26 salidas reproducibles. Temas, dos revisores y Kappa de comentarios continúan pendientes. [Pruebas](reports/phase05/test_report.md)


## Independent Windows validation - 01/12/2026

- Analytical controls: PASS 26/26.
- Historical unit tests: PASS 21/21.
- Independent PostgreSQL/CSV comparison: PASS.
- Windows repeated execution: PASS 26/26 byte-identical.
- Windows/Linux: 19 byte-identical outputs and 7 pixel-identical figures.
- Phase 04 regression: PASS 43/43.
- PostgreSQL logical fingerprints: PASS 37/37.
- Historical evidence reproduction: PASS 19/19.
- Phase 02 design validator: PASS.
- Historical financial crosscheck: PASS.
- M05-Q03 real thematic analysis: NOT_RUN.
- Human review, applied Kappa and publication approval: BLOCKED.

Report: reports/phase05/windows_independent_validation.md

## Fase 06

Puerta GO de Fase 05 con v0.5 exacta. 8 TK propios, 6 reutilizados y 8 adicionales. 12 CSV, 8 gráficos y 2 JSON byte a byte. Contraste CSV independiente y regresión Fase 04/05. Regresión de 21 históricas, diseño, 19 evidencias y release de 37 huellas. Ensayo de restauración sobre v0.5 y reconciliación de tres vías controlada. Queda auditoría Windows del propietario. [Pruebas](reports/phase06/test_report.md)


## Phase 06 - Independent Windows validation (2026-12-02)

| Check | Result |
|---|---|
| Three-way reconciliation | PASS |
| M07, M08 and M09 execution | PASS |
| Contractual checks | 14/14 PASS |
| Additional checks | 8/8 PASS |
| Independent CSV/PostgreSQL crosscheck | PASS |
| Windows/Windows reproduction | 22/22 byte-identical |
| Windows/Linux strict comparison | FAIL: 13 byte-identical, 8 pixel-identical, 1 different |
| Numerical equivalence I40/D59 | PASS WITH OWNER-APPROVED EXCEPTION |
| Phase 04 regression | 43/43 PASS |
| Phase 05 regression | 26/26 PASS |
| PostgreSQL logical fingerprints | 37/37 identical |
| Monetary reconciliation and release key | Unchanged |
| Historical unit tests | 21/21 PASS |
| Phase 02 design validation | PASS |
| Phase 01 audit | 479 checks evaluated |
| Historical evidence | 19/19 byte-identical |
| Independent historical CSV/Decimal validation | PASS |
| Python dependency consistency | PASS |

Overall independent validation:
PASS WITH APPROVED EXCEPTION.

The original cross-platform strict FAIL remains preserved.
See reports/phase06/windows_independent_validation.md.

## Phase 07 candidate

Linux execution verified the baseline and source, then reproduced the historical PostgreSQL release key, 37 fingerprints and exact monetary totals. The regression included 21 unit tests, 74 prior analytical checks, 91 byte-identical earlier analytical outputs in Linux and 19 byte-identical historical non-graphical outputs. The original owner D59 binary FAIL was preserved. The Phase 07 report records 24 analytical checks, independent raw CSV and alternative estimator verification, 27 repeated outputs and the isolated Git integration and archive test. The Phase 07 Windows execution is NOT_RUN. [Detailed evidence](reports/phase07/test_report.md).


## Phase 07 - Independent Windows validation (2026-12-03)

| Check | Result |
|---|---|
| Integration and security | 23/23 PASS |
| Financial and statistical execution | PASS |
| Phase 07 analytical controls | 24/24 PASS |
| Independent financial and statistical verification | PASS |
| Windows/Windows reproduction | 27/27 byte-identical |
| Windows/Linux reproduction | 21 byte-identical, 6 pixel-identical |
| Historical analytical controls | 74/74 PASS |
| Historical analytical outputs | 91/91 accepted including D59 |
| Historical D59 strict comparison | FAIL preserved |
| PostgreSQL logical fingerprints | 37/37 identical |
| Before/after PostgreSQL including run_id | PASS |
| Historical unit tests | 21/21 PASS |
| Phase 02 design validation | PASS |
| Phase 01 quality controls | 479 evaluated |
| Historical evidence | 19/19 byte-identical |
| Independent historical CSV/Decimal check | PASS |
| Python dependency consistency | PASS |

Independent Phase 07 technical validation: PASS.

No new numerical exception was required.

See reports/phase07/windows_independent_validation.md
and the six supporting owner JSON files.

## Phase 08 candidate

Linux: 27 M12 contract checks, 16 byte-identical M12 outputs, independent recovery of
103 source cells, arithmetic cross-check, and prior regression of 21 unit tests,
98 analytical controls, 118 prior analytical outputs and 19 non-graphical
historical outputs. The exact v0.7_VALIDATED snapshot and owner's original D59
strict FAIL were verified. PostgreSQL 17.12 release, 37 logical fingerprints and
financial reconciliation agreed before and after. The isolated Git export and
index checks passed on Linux. Independent Windows v0.8 execution is NOT_RUN.
[Details](reports/phase08/test_report.md).


## Phase 08 - Independent Windows validation (2026-12-04)

| Check | Result |
|---|---|
| Integration and security | 24/24 PASS |
| M12 execution | PASS |
| Phase 08 analytical controls | 27/27 PASS |
| Historical evidence cells | 103/103 verified |
| Priority sensitivity combinations | 48/48 verified |
| Scenario records | 22/22 verified |
| KPI-37 contract | PASS; business result N/D |
| Windows/Windows reproduction | 16/16 byte-identical |
| Windows/Linux reproduction | 13 byte-identical, 3 pixel-identical |
| strategy_payload.json | Byte-identical |
| Historical analytical controls | 98/98 PASS |
| Historical analytical outputs | 118/118 accepted including D59 |
| Independent historical crosschecks | 4/4 PASS |
| Historical D59 strict comparison | FAIL preserved |
| PostgreSQL logical fingerprints | 37/37 identical |
| PostgreSQL invariance after M12 | PASS |
| PostgreSQL invariance after regressions | PASS |
| Historical unit tests | 21/21 PASS |
| Phase 02 design validation | PASS |
| Phase 01 quality controls | 479 evaluated |
| Historical non-graphical evidence | 19/19 byte-identical |
| Independent historical CSV/Decimal check | PASS |
| Python dependency consistency | PASS |

Independent Phase 08 technical validation: PASS.

No new numerical exception or analytical code correction
was required.

See reports/phase08/windows_independent_validation.md
and the eleven supporting owner JSON files.
