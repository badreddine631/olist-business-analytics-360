# Traspaso · v0.2 · Diseño funcional y técnico

El propietario aprobó la línea base v0.1 con las salvedades registradas y comunicó su tag privado. v0.2 se entrega para revisión. [Estado](PROJECT_STATUS.md) · [Cambios por archivo](docs/phase02/contracts/file_changes.csv) · [Integración privada](docs/phase02/INTEGRATION.md).

## Recuperación y verificación

Extraer `Olist_Business_Analytics_360_v0.2.zip` en carpeta independiente. `SNAPSHOT_MANIFEST.sha256` cubre el contenido salvo el propio manifiesto. El [manifiesto v0.1 archivado](docs/phase02/PHASE01_SNAPSHOT_MANIFEST.sha256) conserva las rutas relativas originales. SHA-256 del ZIP v0.1 `77e9702557657227f9c1cedfe5e534306f5affd24268758cd348e6ce2330bf7b`. Mantener `Proyecto1.zip` separado, SHA-256 `3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057`. Si el nombre incluye `(1)`, ajustar ruta. [README](README.md) contiene comandos PowerShell/Linux de comprobación y regresión. Para aplicar a un checkout existente, usar preflight y lista de cambios. Preservar .git y trabajos ajenos. Creación de commit/tag a cargo del propietario.

## Referencias de diseño

1. [Informe técnico](reports/phase02/technical_design.md), [arquitectura](docs/phase02/ARCHITECTURE.md) y [modelo](docs/phase02/DATA_MODEL.md).
2. [Reglas](docs/phase02/TRANSFORMATION_SPEC.md), [contratos tabulares](docs/phase02/contracts/) y [I01–I15](docs/phase02/ISSUE_TREATMENT.md).
3. [Poblaciones](docs/phase02/POPULATIONS.md), [KPI](KPI_CATALOG.md), [preguntas](docs/phase02/BUSINESS_QUESTIONS.md) y [consumo](docs/phase02/STREAMLIT_DESIGN.md).
4. [Pruebas ejecutadas](reports/phase02/test_report.md), [plan](docs/phase02/TEST_PLAN.md) y [guía de aprendizaje](reports/phase02/learning_guide.md).

## Dependencias y orden previsto al autorizar Fase 03

- Confirmar alcance, hashes y versiones exactas en entorno privado. Acordar cortes y controles de privacidad con parámetros versionados. Ver [criterios medibles](docs/phase02/PHASE03_ACCEPTANCE.md).
- Preparar instalación y migraciones de schemas de operaciones/stg/core. Implementar lector con hashes, ordinal, rutas seguras y reporte por tabla. Bloquear cambios no autorizados de fuente.
- Tipar staging, preparar dimensiones/calendario y referencia CEP. Construir cabecera, ítems, pagos y reseñas; después leads/acuerdos y puente. Mantener fechas, ceros, categorías ausentes y la FK opcional de vendedor.
- Implementar vistas por grano con conciliación independiente de ambas fuentes y cobertura. Probar idempotencia, rollback, interrupción, restauración, roles y Windows antes de aceptar. Guardar evidencias en fase 03.

Pendientes: aceptación de v0.2, prueba en Windows y revisión de cortes, zona, semántica de faltantes y discrepancias, sensibilidad geo, permisos y licencia del código. La identidad con bytes del editor requiere un digest autenticado. El maestro y los artefactos históricos de la auditoría permanecen byte a byte.


## Owner review and Windows corrections

The local v0.2 includes corrections D27-D28 and
incidents I19-I20. All 12 unit tests passed on Windows.
The 19 non-image evidence files were reproduced byte
for byte. The independent financial crosscheck passed.

Use the final approved Git checkout as the baseline
for Phase 03, not the original Work delivery alone.
Preserve the historical Phase 01 manifest and evidence.
The original Phase 02 file_changes.csv describes the
Work delivery before these local corrections.

PNG reproduction and operational tests remain pending.
