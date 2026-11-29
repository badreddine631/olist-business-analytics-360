# Traspaso · v0.3 · Preparación de datos y PostgreSQL

La línea base autorizada fue v0.2_VALIDATED, commit privado comunicado bdcfa75e39a923302f89923bd2afe1c148bb3c0a, SHA-256 1c869e2bedc6858b7a12a719bd2dfe6d1aa2829aa5f458142dcb72e3aa6c6021. Aprobaron 12 pruebas de auditoría histórica y el cálculo económico en Windows, con 19 evidencias comparadas. El PNG se verificó en Work Linux. La ejecución de v0.3 queda como candidata a vuestra revisión.

## Recuperar e integrar

- [Instrucciones para el checkout privado](docs/phase03/INTEGRATION.md) con preflight, inventario y aplicación limitada. Comparar con v0.2_VALIDATED. Mantener .git y trabajo local. La copia anterior de Work no incorpora las correcciones del propietario.
- Usar [Proyecto1.zip de referencia](reports/phase01/source_manifest.csv), digest 3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057. Comprobar CRC y hashes con el nuevo verificador. .env.example remite a ficheros de secretos privados.
- Los 41 objetos se implementaron como 28 tablas contractuales y 13 vistas, además de dos tablas y dos vistas auxiliares. Seis migraciones incluyen roles, restricciones y rutinas. Leer [manual](docs/phase03/INSTALLATION.md), [implementación](reports/phase03/technical_implementation.md) y [pruebas](reports/phase03/test_report.md). El manifiesto activo cubre contenido de v0.3, el de v0.2 autorizado se archivó.
- Operación local: python -m scripts.phase03 migrate, load --dry-run, load y verify --fingerprint. Un restore usa una base separada y roles existentes, seguido de verify. Conservar la base previa hasta comprobar huellas y céntimos.

## Pendientes y entrada de la siguiente fase

P03-01 a P03-05 PASS y P03-06 parcial por la instalación operativa Windows/Docker sin ejecutar. Roles PASS en PostgreSQL nativo. Bajo revisión quedan también captación y zona histórica, definición de cobertura, privacidad y licencias de publicación. El propietario debe auditar, integrar, hacer commit y crear el tag v0.3 en su circuito. Tras aprobación y autorización expresa de Fase 04, iniciar M01–03 sobre estas vistas y contrastar filtros, ventanas y conservación. [Estado](PROJECT_STATUS.md) · [Guía formativa](reports/phase03/learning_guide.md)


## Owner validation - Phase 03

Use the final approved v0.3_VALIDATED snapshot as the
baseline for Phase 04.

Preserve all historical evidence and previous corrections.
The original file_changes.csv describes the Work delivery
before the owner's independent validation documentation.

Windows Docker validation: 21 unit tests, 15 operational
tests, 37 logical fingerprints and 19 historical evidence
files passed. No implementation changes were required.

Local PostgreSQL host port: 15432.
Internal container port: 5432.
Credentials and local configuration must remain outside Git.
