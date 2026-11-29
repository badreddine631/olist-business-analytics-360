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
