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

## Traspaso de la candidata v0.4

El propietario confirmó la publicación de v0.3 y autorizó Fase 04. Se parte solo de v0.3_VALIDATED con hash, manifiesto y evidencia independiente preservados. M01–M03 se ejecutaron sobre la misma release. El informe de pruebas distingue los controles propios en Linux de la validación anterior Windows. La auditoría local del propietario, commit y etiqueta quedan pendientes. Conservar la copia original del ZIP fuente fuera del repositorio. La Fase 05 requiere autorización expresa. [Integración](docs/phase04/INTEGRATION.md) · [Ejecución](docs/phase04/LOCAL_RUN.md) · [Pruebas](reports/phase04/test_report.md) · [Aprendizaje](reports/phase04/learning_guide.md)


## Owner validation - Phase 04

Use the final approved v0.4_VALIDATED snapshot as the
exclusive baseline for Phase 05.

Preserve all historical evidence and previous corrections.
The original file_changes.csv describes the Work delivery
before the owner's independent validation documentation.

Windows validation: 26 analytical controls, 21 historical
unit tests, 43 analytical outputs, 37 database fingerprints
and 19 historical evidence files passed.

No implementation changes were required.

PostgreSQL host port: 15432.
Analytical login: olist_phase04.
Credentials and local configuration remain outside Git.

## Traspaso de Fase 05

Entrada v0.4_VALIDATED commit `2283e38d0920616a421803bcf3c305ec29780031`. Estado del propietario de v0.4 confirmado y conservado. M04–M06 completos en cálculo numérico y contraste; M05-Q03 queda con protocolo, marcas y revisión humana pendiente. La puerta intermedia está descrita en el [protocolo común](docs/phase05/WORK_EXECUTION_05_06.md). Tras congelar bytes y SHA de v0.5, Fase 06 puede continuar bajo la excepción específica. [Integración](docs/phase05/INTEGRATION.md) · [Windows](docs/phase05/LOCAL_RUN.md) · [Informe](reports/phase05/test_report.md)


## Owner validation - Phase 05

Preserve the exact frozen Work v0.5 candidate ZIP.
Use the owner's v0.5_VALIDATED as the accepted local baseline.

Phase 06 must be integrated using the three-way procedure:
frozen v0.5, owner v0.5_VALIDATED and candidate v0.6.

Preserve all independent audit documentation and evidence.
Do not overwrite owner contributions.

Windows validation: 26 analytical controls, 21 historical
unit tests, 69 analytical outputs across Phases 04 and 05,
37 database fingerprints and 19 historical evidence files.

No implementation changes were required.
M05-Q03 remains pending under the approved exception.

PostgreSQL host port: 15432.
Analytical login: olist_phase04.
Credentials and local configuration remain outside Git.

## Traspaso conjunto y Fase 06

La v0.5 congelada tiene SHA externo `cf7027c62b1f46a69434bcc8951fbc82b645bc9357397b6808886431254e27ec`. Se aplicó puerta GO con excepción M05-Q03, con preservación del ZIP exacto. La v0.6 parte de esa base y conserva los resultados de v0.5. Su integración sobre la futura v0.5_VALIDATED se revisa a tres vías y exige resolución explícita de continuidad. Propietario audita/etiqueta de forma independiente. [Puerta](reports/phase06/phase05_frozen_gate.json) · [Integración](docs/phase06/INTEGRATION.md) · [Windows](docs/phase06/LOCAL_RUN.md) · [Guía](reports/phase06/learning_guide.md)


## Owner reconciliation - Phase 06

The approved owner baseline is v0.5_VALIDATED,
commit 575b78889679b670c9b28118a13b54b52e23fd74.

Preserve the independent Phase 05 validation report
and all historical analytical evidence.

Phase 06 requires independent Windows validation
before publication and tagging.


## Owner handoff - Phase 06 validation

Phase 06 independent Windows validation has completed
with the explicitly approved exception I40/D59.

Read:
- reports/phase06/windows_independent_validation.md
- reports/phase06/windows_cross_platform_reproducibility.json
- reports/phase06/windows_numerical_equivalence.json
- reports/phase06/windows_owner_exception_approval.json

Preserve the strict FAIL and the exact scope of D59.
Do not replace original Linux analytical outputs.

Preserve all historical evidence, the Phase 05 owner report,
the 37 PostgreSQL fingerprints and monetary reconciliation.

Phase 06 publication and validated export remain pending.
The published owner-validated v0.6 snapshot must become
the baseline for Phase 07 after its release.

Do not begin Phase 07 without explicit owner authorization.

## Phase 07 handoff

The candidate builds on the official v0.6_VALIDATED archive, commit 294b8e3b65a3243efd4d5efc3418e05541666358. The baseline manifest and each of the owner's four Phase 06 independent Windows artifacts are included by original bytes. Use [the Phase 07 integration guide](docs/phase07/INTEGRATION.md) for a detached audit worktree, exact preflight, explicit application, staged hash verification and Git ZIP export. Use [the operating guide](docs/phase07/LOCAL_RUN.md) to reproduce the PostgreSQL analysis and compare both runs. The owner performs the independent audit and release. The Phase 07 evidence is indexed in the [acceptance matrix](reports/phase07/acceptance.json).


## Owner handoff - Phase 07

Independent Windows validation has completed successfully
using Git Bash, Docker Desktop and WSL 2.

Read reports/phase07/windows_independent_validation.md
and the six supporting windows_*.json files.

Preserve the statistical plan, approved freight assumptions,
original analytical outputs and all historical owner evidence.

The Phase 07 audit requires no new numerical exception.

Retain the historical strict FAIL and the exact scope of D59.

After publication, the verified v0.7_VALIDATED snapshot
must become the sole baseline for Phase 08.

Phase 08 covers M12 Business Strategy.

Do not start Phase 08 without explicit owner authorization.

## Phase 08 handoff

v0.8 uses the exact official v0.7_VALIDATED at 5b36a42b3974b41b3bb1cb419a00e1406096c76b.
Preserve the audited Phase 07 owner files and D59 scope. M12 uses versioned outputs,
not new database objects. The [integration guide](docs/phase08/INTEGRATION.md)
checks preflight, explicit apply, index hashes and Git export. The [audit guide](docs/phase08/LOCAL_RUN.md)
runs M12 twice and the historical regressions. Use the
[strategy payload](reports/phase08/strategy_payload.json) for future presentation after authorization.
The owner performs the independent audit, commit, tag and validated export.


## Owner handoff - Phase 08

Independent Windows validation has completed successfully
using Git Bash, Docker Desktop and WSL 2.

Read reports/phase08/windows_independent_validation.md
and the eleven supporting windows_*.json files.

All twelve analytical modules have been executed and
validated under the documented acceptance rules.

Preserve the historical outputs, metric contracts,
strategy assumptions, lineage and original evidence.

The versioned strategy_payload.json is available as
a reusable input for the future Business Strategy page.

Keep the distinction between observed metrics, statistical
associations, hypothetical scenarios, recommendations
and actual business implementation.

After publication, v0.8_VALIDATED must become the sole
authorized baseline for Phase 09.

Phase 09 covers Streamlit. Do not start it without
explicit owner authorization.
