# Informe de pruebas · Fase 03 · PostgreSQL 17.12

**Fecha 28/11/2026.** Debian 13 x86-64, 9 CPUs visibles, Python 3.12.14, psycopg 3.2.13, PostgreSQL y clientes 17.12, pandas 2.2.3, NumPy 2.3.5, Matplotlib 3.10.8. La base de prueba usó loopback TCP con SCRAM. Las pruebas de compatibilidad de v0.2 en Windows aportadas por el propietario quedan como evidencia histórica.

## Matriz operativa

| Prueba | Estado | Resultado real y umbral |
|---|---|---|
| T03-01 | PASS | Dry-run real 15 miembros, 11 CSV, 70 columnas y 1.559.764 registros. Fixtures de rutas, CRC, tamaño, hashes y cambio documental. 0 CSV alterados admitidos. |
| T03-02 | PASS | Tipos del motor comparados con objetos. CSV comillas, Unicode, ordinal multilinea, CEP y precisión. 9 pruebas de fuente y tipado superadas. |
| T03-03 | PASS | Saldos por tabla con 0 pérdidas y 0 cuarentenas en la fuente exacta. PK duplicada, FK huérfana y ordinal inválido rechazados en fixtures transaccionales. |
| T03-04 | PASS | Segunda carga unchanged. Escritor rival rechazado. Fallo después de DML, estado failed y 3 lecturas coherentes. Cero cambios en 37 fingerprints lógicos y montos. 84,174 s. |
| T03-05 | PASS | Dump privado de 84.797.046 bytes, restore separado, misma release y 37 huellas e importes idénticos. Nueva publicación real posterior en destino, lector antiguo estable y nueva sesión observa la nueva release. 200,680 s. |
| T03-06 | PASS | Conservación exacta en 110 particiones y 98.665 pedidos. Join diagnóstico 118.307 filas. Trece vistas con 0 claves lógicas nulas o duplicadas. |
| T03-07 | PASS | 98.089 exactos, 273 a un céntimo, 303 a más, 775 solo pagos y 1 solo ítems. Ausencia conservada como NULL. |
| T03-08 | PASS | 1.359 flags de transportista/aprobación, 8 delivered sin entrega y 1.292 sensibilidades de promesa en la población histórica. Sin duraciones negativas en campos elegibles. |
| T03-09 | PASS | 547 pedidos con reseñas múltiples y 789 IDs repetidos preservados. Fixture de empate de reseña y resumen monovendedor comprobados. |
| T03-10 | PASS | LEFT JOIN sin aumento de filas, 278/7 no enlazados y 17.781 CEP multicoordenada. Empate UF sintético sin referencia usable. |
| T03-11 | PASS | 8.000 leads, 842 acuerdos, 462 sin vínculo y censura/horizonte separados. Reproducción de series históricas 806/775/746 con ventana potencial. |
| T03-12 | PASS | 610/13 sin categoría y traducción, cuatro pesos cero, 9 pagos cero, 2 cuotas tarjeta cero, 383 fletes cero y revisión de espacios. |
| T03-13 | PASS | 19 meses candidatos. Enero de 2017 tuvo 27 días y noviembre 2016 cero, ambos fuera de comparación. |
| T03-14 | NOT_RUN | Este entorno carece de Windows y Docker. Ruta nativa Linux, espacios/Unicode, lectura de config inválida, YAML y digest OCI comprobados. |
| T03-15 | PASS | 11 denegaciones de acceso, 0 concesiones PUBLIC sobre objetos de proyecto y 5 meses suprimidos en el rol consumidor. Rol analista verifica 99.441 pedidos. |

**Resultado P03:** P03-01 a P03-05 PASS. P03-06 PARCIAL: roles PASS, instalación operativa Windows NOT_RUN. La aceptación independiente de v0.3 corresponde al propietario. No se inició Fase 04.

## Regresión, empaquetado y evidencias

- Se verificaron CRC y 97 hashes internos de v0.2_VALIDATED y su comentario de commit. Las correcciones del propietario se conservan. La primera y última regresión reprodujeron las 19 evidencias no gráficas y 99.441 registros en el cálculo económico/fecha independiente. Pruebas unitarias al cierre: 12 históricas + 9 nuevas. Estado PNG verificado solo en Linux, ver [platform_checks.json](platform_checks.json).
- Los planes, diagnósticos y conteos salen del motor. Ficheros compuestos de estadísticas no contienen ID de origen, texto ni coordenadas individuales. La huella lógica excluye IDs de intento y tablas de logging. Se ordenan claves de texto con COLLATE C. La sonda de unicidad de vistas midió 33.156 KiB de RSS pico de cliente Python y 30,361 s. No se atribuye al servidor.
- La carga migró seis archivos SQL. Repetir migración sólo aplica migraciones nuevas. El ZIP final se reabrió, validó y restauró sobre checkout de copia. El preflight rechazó un conflicto controlado. Se compararon árbol e índice Git local temporal sin publicar.
- Evidencias [resultado operativo](integration_results.json), [carga](load_execution.json), [huellas](release_verification.json), [110 conciliaciones](reconciliation_by_month_status.csv), [13 granos](view_grain.csv), [inicio](initial_regression.txt), [cierre](final_regression.txt) y [pruebas nuevas](unit_tests.txt).

## Comandos ejecutados, con rutas equivalentes

En la raíz del repositorio, clúster aislado ya inicializado y variables del [manual](../../docs/phase03/INSTALLATION.md). En Work sólo se usó PostgreSQL nativo por TCP.

```bash
python -m scripts.phase03 migrate
python -m scripts.phase03 load --dry-run
python -m scripts.phase03 load
python -m scripts.phase03 verify --fingerprint
python -m scripts.phase03.integration --confirm-isolated --loader-user olist_ingest --loader-password-file /private/loader.txt --recovery-db olist_phase03_restore01
python -m scripts.phase03.evidence --out reports/phase03
python -m scripts.phase03.evidence --grains-only --out reports/phase03
python -m unittest discover -s tests -v
python scripts/phase02/validate_design.py --render-check
python scripts/phase01/independent_crosscheck.py --zip ../Proyecto1.zip --evidence reports/phase01
python scripts/phase01/audit.py --zip ../Proyecto1.zip --out .audit/phase03-regression
python scripts/phase01/verify_evidence.py .audit/phase03-regression --compare reports/phase01
```

Pruebas exitosas principales con código 0. OLIST_PG_PORT inválido devolvió código 2. El funcionamiento del motor se recuperó del fallo de compilación y del intento de socket Unix mediante el binario nativo 17.12 y TCP loopback. No se usaron mocks para validar PostgreSQL.
