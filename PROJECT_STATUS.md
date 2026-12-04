# Estado del proyecto · candidata v0.4

Las fases 01 y 02 fueron revisadas por el propietario. v0.2_VALIDATED incorpora 12 unitarias Windows, 19 artefactos no gráficos reproducidos y el cálculo económico independiente, y corresponde al commit privado comunicado. La Fase 03 se implementó y probó en PostgreSQL 17.12 nativo sobre Linux. La revisión independiente cerró la ruta principal Windows Docker de la v0.3 y confirmó su publicación privada. La Fase 04 ejecutó M01–M03 sobre esa base. La candidata v0.4 queda pendiente de revisión independiente.

| ID | Estado | Evidencia |
|---|---|---|
| P01-01 | VALIDADO | CRC, 11 CSV, 1.559.764 registros, 70 columnas, 16 entradas en el manifiesto contando ZIP y PDFs. Sin errores de lectura. [Manifiesto](reports/phase01/source_manifest.csv) |
| P01-02 | VALIDADO | Investigación primaria y licencias verificadas en fichas indexadas, PDFs de Kaggle y Creative Commons. Acceso directo al HTML dinámico limitado, versión y digest del editor no disponibles. [Fuentes](docs/phase01/SOURCES.md) |
| P01-03 | VALIDADO | Perfil de todas las tablas y las columnas. 479 checks de integridad, dominios, cobertura y observaciones con denominadores. [Perfil](reports/phase01/column_profile.csv) · [Checks](reports/phase01/quality_checks.csv) |
| P01-04 | VALIDADO | 13 vínculos, incluidos prefijos, identidad persistente y funnel. [Relaciones](reports/phase01/relationship_checks.csv) · [Claves](reports/phase01/key_checks.csv) |
| P01-05 | VALIDADO | Auditorías temporal, monetaria, territorial y de captación con evidencia real y repetible. [Informe](reports/phase01/technical_audit.md) |
| P01-06 | VALIDADO | Diccionario, limitaciones, riesgos e hipótesis de mitigación. [Diccionario](DATA_DICTIONARY.md) · [Incidencias](ISSUES_LOG.md) |
| P01-07 | VALIDADO | Nueve pruebas unitarias, dos ejecuciones de la misma revisión, invariantes y 20 archivos de evidencia reproducidos. PowerShell documentado. [Pruebas](reports/phase01/test_report.md) |
| P01-08 | VALIDADO | Documentación de continuidad, snapshot recuperable con manifiesto y original preservado. [Traspaso](HANDOFF.md) |

## Criterios globales del maestro

| ID | Estado | Evidencia o dependencia |
|---|---|---|
| A01 | PARCIAL | Procedencia, hash local y documentación verificados para v0.1. La versión y el digest del editor no se confirmaron. |
| A02 | PARCIAL | Atribución, restricciones y privacidad documentadas. Cualquier uso público pasa por revisión posterior. |
| A03 | PARCIAL | Preguntas empresariales vinculadas a los riesgos. Desarrollo de los 12 módulos pendiente. |
| A04 | PARCIAL | Granos y cardinalidades observados, catálogo inicial. Diseño y contratos pendientes. |
| A05 | PARCIAL | Auditor reproducible. Implementación de otros componentes pendiente. |
| A06 | PARCIAL | Hallazgos de calidad respaldados. Análisis de negocio pendiente. |
| A07 | PENDIENTE | Aplicación Streamlit en fase 09. |
| A08 | PENDIENTE | Power BI o alternativa en fase 10. |
| A09 | PARCIAL | Auditoría y pruebas de Fase 01 validadas. Regresión integral en fase 11. |
| A10 | PARCIAL | Informes y aprendizaje de Fase 01. Documentos finales en fase 12. |
| A11 | PARCIAL | Snapshot y comandos locales validados en Linux. Reproducción del propietario en Windows pendiente. |
| A12 | PENDIENTE | Revisión de licencias y autoría antes de una eventual publicación. |

## Fase 02 · aceptación del diseño

| ID | Estado | Evidencia |
|---|---|---|
| P02-01 | VALIDADO | [Línea base y 20 evidencias reproducidas](reports/phase02/test_report.md). |
| P02-02 | VALIDADO | [Arquitectura](docs/phase02/ARCHITECTURE.md) y [modelo](docs/phase02/DATA_MODEL.md), 41 objetos y seis diagramas. |
| P02-03 | VALIDADO | [I01–I15](docs/phase02/ISSUE_TREATMENT.md), [70 columnas](docs/phase02/TRANSFORMATION_SPEC.md) y decisiones D11–D26. |
| P02-04 | VALIDADO | [49 KPIs](KPI_CATALOG.md) con filtros, linaje, disponibilidad y pruebas. |
| P02-05 | VALIDADO | [32 preguntas](docs/phase02/BUSINESS_QUESTIONS.md) para 12 módulos, hipótesis y métodos. |
| P02-06 | VALIDADO | [16 páginas y consumo BI](docs/phase02/STREAMLIT_DESIGN.md). |
| P02-07 | VALIDADO | [73 pruebas](docs/phase02/TEST_PLAN.md), casos controlados y [criterios de fase 03](docs/phase02/PHASE03_ACCEPTANCE.md). Pruebas operativas NOT_RUN. |
| P02-08 | VALIDADO | [Informe](reports/phase02/technical_design.md), [guía](reports/phase02/learning_guide.md), [traspaso](HANDOFF.md) y snapshot verificado. |

Aprobación independiente v0.2 **CONFIRMADA por el propietario**. Los estados globales anteriores conservan el hito v0.1. La [trazabilidad](docs/phase02/TRACEABILITY.md) detalla el avance de diseño.


## Independent Windows review

Phase 02 design validation passed on Windows.
Security and reproducibility issues I19-I20 resolved.
12/12 unit tests and 19/19 evidence files validated.
Final Git integration pending. Phase 03 not authorized.

## Fase 03 · candidata v0.3

| ID | Estado | Evidencia |
|---|---|---|
| P03-01 | PASS | 11 CSV, 70 campos y 1.559.764 filas stg. Rutas, hashes, CRC y forma comprobaron la entrada. |
| P03-02 | PASS | 41 objetos, claves y balances del catálogo real. 842 acuerdos, incluidos 462 sin vendedor enlazado. |
| P03-03 | PASS | 13 granos lógicos de mart, joins de CEP sin aumento y conciliación exacta en 110 particiones. |
| P03-04 | PASS | Flags por par/estado, faltantes, ceros, calendario, censura y sensibilidades agregadas. |
| P03-05 | PASS | Carga repetida unchanged, rollback, lectura concurrente, escritor rival rechazado y recuperación con 37 huellas idénticas. |
| P03-06 | PARCIAL | T03-15 PASS en Linux. T03-14 NOT_RUN para instalación Windows y Docker Compose. |

[Informe de pruebas](reports/phase03/test_report.md). La aceptación de v0.3 y la autorización de las fases siguientes corresponden al propietario.


## Independent Phase 03 validation

P03-01 through P03-05: PASS.
P03-06: PASS for the primary Windows Docker route.
Native installation and PowerShell remain untested.
Local secret ACL and Docker security-profile review remain open.
Technical validation completed. Git publication pending.
Phase 04 requires explicit authorization.

This section supersedes earlier pending Windows validation states.

## Fase 04 · ejecución histórica de la candidata v0.4

La validación independiente de v0.3 y su publicación privada sustituyen los estados pendientes anteriores. Se autorizaron M01–M03. La Fase 05 requiere nueva autorización.

| ID | Estado local | Evidencia |
|---|---|---|
| P04-01 | PASS | Base v0.3_VALIDATED exacta, regresión, PostgreSQL 17.12 y 37 huellas antes/después. |
| P04-02 | PASS | 19 KPI, versión 04.1 y filtros de grano comprobados. |
| P04-03 | PASS | Ventas. CO-01, estados, ticket, concentración, dos puentes con residual cero. |
| P04-04 | PASS | Clientes. Comprador persistente, RFM 3/6 y cohortes censuradas. |
| P04-05 | PASS | Productos. ABC sensible a cortes, precios y mínimos de soporte de cesta. |
| P04-06 | PASS | 20 pruebas contractuales y controles adicionales, CSV independiente, privacidad y determinismo. |
| P04-07 | PASS | Nueve preguntas respondidas, 27 tablas, 14 figuras con evidencia y recomendaciones. |
| P04-08 | PASS | Informes, guía, integración probada y snapshot completo. Validación Windows de la candidata pendiente. |

Avance global actualizado respecto de la tabla histórica. A03 conserva el estado parcial con M01–M03 implementados de doce. A04 cuenta con contratos aprobados y 19 indicadores ejecutados de 49. A05 suma PostgreSQL validado por el propietario y CLI analítica reproducida en Linux. A06 añade hallazgos de M01–M03 con evidencia. A09 añade 20 controles y contraste independiente. A10 suma los informes y guía de Fase 04. A11 cuenta con Windows Docker validado de v0.3 e integración local v0.4, con auditoría independiente de ésta pendiente. A01, A02, A07, A08 y A12 conservan su alcance y dependencias. [Trazabilidad](docs/phase04/TRACEABILITY.md) · [Validación](reports/phase04/test_report.md)


## Independent Phase 04 validation

P04-01 through P04-08: PASS on the primary Windows Docker route.
M01, M02 and M03 independently reproduced.
19 KPIs and 9 business questions validated.
No detected changes to verified database content.
No implementation corrections required.
Technical validation completed. Git publication pending.
Phase 05 requires explicit authorization.

This section supersedes earlier pending Windows validation states.

## Fase 05 · candidata v0.5

El propietario publicó v0.4 tras su validación de Windows Docker/WSL 2. La Fase 05 utiliza solo esa base y certifica localmente M04, M05 no textual y M06. P05-01/02/03/05/06/08 PASS, P05-04 y P05-07 PARCIAL por M05-Q03. La autorización conjunta está condicionada a la puerta intermedia y a una v0.5 congelada. El propietario conserva aprobación, commit y etiqueta de cada versión. [Aceptación](reports/phase05/acceptance.json)


## Independent Phase 05 validation

P05-01/02/03/05/06/08: PASS.
P05-04 and P05-07: PARCIAL due to M05-Q03.
M04, M05 quantitative analysis and M06 reproduced.
No detected changes to verified database content.
No implementation corrections required.
Windows Docker technical validation completed.
Git publication and validated snapshot export pending.
Phase 06 may proceed under the approved joint protocol
after independent v0.5 publication and reconciliation.

## Fase 06 · candidata v0.6

Puerta entre fases GO, con excepción protocolizada para M05-Q03. Entrada exclusiva desde v0.5 congelada; la validación de v0.4 y los artefactos de v0.5 se preservan. M07–M09 ejecutados localmente. P06-01 a P06-08 PASS local, con fuentes ausentes N/D y limitaciones muestrales documentadas. Quedan auditorías independientes de ambas candidatas y publicación privada por separado. A03 llega a nueve módulos de doce y A04 agrega ocho ID nuevos a los 32 implementados anteriormente; tres son N/D de fuente externa. A05, A06, A09, A10 y A11 avanzan con ejecución SQL, mapas, regresiones y dos guías. Continúan pendientes Finanzas, métodos inferenciales, estrategia, Streamlit, Power BI y revisión pública. [Matriz](reports/phase06/acceptance.json) · [Traspaso](HANDOFF.md)


## Current owner status - Phase 06 reconciliation

Phase 05 independent Windows validation, Git publication
and validated snapshot export are complete.

P05-04 and P05-07 remain partial under the approved
M05-Q03 exception.

Phase 06 is a candidate pending independent Windows
validation, Git publication and final snapshot export.

This section supersedes earlier pending Phase 05 states.


## Current owner status - Phase 06 (2026-12-02)

This section supersedes earlier pending Windows validation states.

Phase 05:
- Independently validated and published as v0.5.
- P05-04 and P05-07 remain partial under M05-Q03.

Phase 06:
- Independent technical validation completed.
- Numerical exception I40/D59 explicitly approved.
- Source code and original analytical evidence preserved.
- Final manifest, Git publication and validated export pending.

Accumulated analytical coverage:
- 9 of 12 modules.
- 40 of 49 KPIs, including documented unavailable metrics.
- 24 of 32 business questions.
- 74 of 74 analytical checks passed.
- 91 analytical outputs equivalent under the documented
  acceptance rules: 61 byte-identical, 29 pixel-identical
  and 1 numerically equivalent under D59.

Stable published version remains v0.5 until v0.6 publication.

Phase 07 has not been started.

## Phase 07 candidate

The official v0.6_VALIDATED baseline was matched by external SHA-256, Git export comment, inventory and manifest before starting. M10 and M11 extend coverage to 11/12 modules, 48/49 KPIs including documented N/D, and 30/32 business questions. PostgreSQL 17.12 retains release rules 03.1, the release key and 37 logical fingerprints. Phase 07 implementation and Linux audit are complete. The version is a candidate for the owner's Windows audit and release. Earlier status entries describe their respective points in time.


## Current owner status - Phase 07 (2026-12-03)

This section supersedes earlier pending audit states.

- Phases 01-06: published in the private Git repository.
- Phase 05: M05-Q03 exception remains open.
- Phase 06: D59 approved and documented.
- Phase 07: independent Windows technical validation PASS.
- Final Phase 07 Git publication and validated export pending.

Accumulated coverage:

- Modules: 11/12.
- KPIs covered, including documented N/D: 48/49.
- Business questions: 30/32.
- Analytical controls: 98/98.
- Analytical outputs: 118 accepted.
- Byte-identical: 82.
- Pixel-identical: 35.
- Historical numerical exception D59: 1.

Stable published version remains v0.6 until v0.7 publication.

Phase 08 and M12 have not been authorized or started.

## Phase 08 candidate

M12 is implemented against the official v0.7_VALIDATED archive, commit
5b36a42b3974b41b3bb1cb419a00e1406096c76b. Accumulated coverage is 12/12 modules,
49/49 KPIs (including documented N/D), and 32/32 questions (including partial M05-Q03).
KPI-37 remains unavailable in the actual portfolio, and proposals await operational
approval. Linux testing and historical regression are complete. Native Windows
audit of v0.8 is pending. [Acceptance](reports/phase08/acceptance.json).


## Current owner status - Phase 08 (2026-12-04)

This section supersedes earlier pending audit states.

- Phases 01-07: published in the private Git repository.
- Phase 05: M05-Q03 exception remains open.
- Phase 06: D59 approved and documented.
- Phase 07: independently validated and published.
- Phase 08: independent Windows technical validation PASS.
- Final Phase 08 publication and validated export pending.

Accumulated analytical coverage:

- Modules: 12/12.
- KPI contracts covered, including N/D: 49/49.
- Business questions covered: 32/32.
- Analytical controls: 125/125.
- Analytical outputs accepted: 134/134.
- Byte-identical outputs: 95.
- Pixel-identical figures: 38.
- Historical numerical exception D59: 1.
- Logical PostgreSQL fingerprints: 37/37.

Full contract coverage includes partial questions
and metrics requiring unavailable external data.

Stable published version remains v0.7 until publication
of v0.8.

Phase 09 Streamlit has not been authorized or started.
