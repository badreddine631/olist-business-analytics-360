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
