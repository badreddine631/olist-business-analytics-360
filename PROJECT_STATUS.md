# Estado del proyecto · v0.2

**Fase 01 ejecutada** el 28/11/2026. Estado de los entregables técnicos validado en el entorno de ejecución. El propietario comunicó aprobación independiente con salvedades y publicación de v0.1 en su GitHub privado. Verificación Windows y commit remoto pendientes de evidencia independiente en este entorno. Fase 02 completada a nivel de diseño. Fases 03–12 requieren su encargo.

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

Aprobación independiente v0.2 **PENDIENTE**. Los estados globales anteriores conservan el hito v0.1. La [trazabilidad](docs/phase02/TRACEABILITY.md) detalla el avance de diseño.


## Independent Windows review

Phase 02 design validation passed on Windows.
Security and reproducibility issues I19-I20 resolved.
12/12 unit tests and 19/19 evidence files validated.
Final Git integration pending. Phase 03 not authorized.
