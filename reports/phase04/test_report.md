# Fase 04 · Informe de pruebas

Ejecución real en Linux x86_64, PostgreSQL 17.12 nativo, Python 3.12.14, runtime aislado y 9 CPU lógicas visibles. Login analítico dedicado, loopback 55439, snapshot REPEATABLE READ READ ONLY. Se reutilizó una carga real verificada de los 1.559.764 registros del ZIP original. La verificación completa con cuenta administrativa del entorno aislado produjo el mismo JSON antes, después y en la evidencia aprobada. [Release y 37 huellas](release_invariance.json)

| Control | Resultado | Cobertura |
|---|---|---|
| T04-01 | PASS | Filtros incompatibles para pagos/ticket, pedidos asociados, período parcial y fan-out. |
| TK-01, TK-02, TK-04 | PASS | Precio cero/NULL, flete cero y denominador completo del ticket. |
| TK-06, TK-10, TK-11, TK-12 | PASS | Identidad persistente, EXISTS, estado entregado sin fecha y grano de ordinal. |
| TK-14, TK-15, TK-16 | PASS | Límites de fecha, bases inválidas, empatados y comprador distinto. |
| TK-17, TK-18, TK-19, TK-20 | PASS | Rango medio, censura, gasto de dos U, acumulado previo y empate ABC. |
| TK-21, TK-22, TK-23 | PASS | A,A,B, dos direcciones y lift de independencia. |
| TK-44, TK-48 | PASS | N/D de abandono y exclusión de precio inválido de la media. |
| A04-METADATA, A04-PERMISSIONS, A04-SUPPRESSION, A04-PRIVACY-TOTALS, A04-EXACT, A04-PRIVATE-KEYS | PASS | Metadatos, rol y permisos efectivos, ocultación complementaria, conservación y ausencia de claves individuales. |
| Contraste CSV independiente | PASS | Cuatro ventanas, gastos y recurrencia por identidad, 988 celdas de cohorte, 1.198 celdas categoría/mes, 3.026 grupos de concentración, 31.835 productos en tres escenarios ABC, 3.952 pares y marginales. |
| Regresión histórica | PASS | 21 unitarias, diseño Fase 02, reconciliación decimal independiente, invariantes de 11 CSV/70 campos y 19 ficheros no gráficos de Fase 01 reproducidos byte a byte. |
| Repetición de Fase 04 | PASS | 27 CSV, dos JSON y 14 PNG reproducidos byte a byte en Linux. Los tiempos se excluyeron. |
| Ruta Windows/PowerShell de candidata v0.4 | NOT_RUN | Se documentan comandos. v0.3 se conserva con su validación independiente Windows Docker Desktop/WSL 2/Git Bash. |
| Carga, concurrencia de publicación, restauración DB en Fase 04 | NOT_RUN en esta fase | Operaciones sin cambios. Evidencia independiente Windows vigente para v0.3. La restauración del ZIP v0.4 es una prueba diferente. |
| Revisión de publicación pública y ACL del propietario | NOT_RUN | Decisiones del propietario. El repositorio de trabajo es privado. |

Detalle por ID con esperado aprobado, real, tolerancia, entorno, código de salida y ejecutor en [contract_tests.json](contract_tests.json). El contraste usa enteros exactos y céntimos sin tolerancia. El contraste final tardó 29,392 s. La única tolerancia absoluta numérica es 10⁻⁸ BRL para percentiles continuos de punto flotante. Se corrigió una expectativa inicial de fixture TK-17, rango medio 1,5/3 produce ceil(2,5)=3 y el contrato de Fase 02 no cambió. Se revisó en paralelo con todos los scores CSV de las dos ventanas.

## Rendimiento observado

La primera generación final tardó 28,176 s incluidas figuras y consultas con EXPLAIN, la segunda 22,974 s sin EXPLAIN adicional. `EXPLAIN (ANALYZE, BUFFERS)` sobre los datos ya consultados midió aproximadamente 1.062 ms para serie de pedidos (20 filas incluyendo total), 1.838 ms para concentración (3.026), 948 ms para compradores (92.416), 1.559 ms para pares (3.952). Los contadores de bloques leídos seguían por encima de cero. El JOIN combinado de cesta parte de 4.366 combinaciones observadas. El tiempo SQL, la latencia Python y la serialización miden etapas distintas. No hay SLA. [Planes y medidas](performance.json) · [Repetición y hashes](reproducibility.json) · [Salida histórica](historical_regression.txt)

La verificación ZIP, restauración del árbol y conflictos de integración se comprobaron con una copia desechable de la v0.3 validada. [Prueba de integración](integration_checks.txt)
