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
