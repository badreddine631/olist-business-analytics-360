# Estado del proyecto · v0.1

**Fase 01 ejecutada** el 28/11/2026. Estado de los entregables técnicos validado en el entorno de ejecución. La aprobación del propietario y su reproducción en Windows permanecen pendientes. Fases 02–12 pendientes de alcance y autorización.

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
