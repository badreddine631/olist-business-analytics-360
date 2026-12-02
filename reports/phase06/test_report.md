# Fase 06 · Pruebas, regresión y rendimiento

Ejecución en Linux, PostgreSQL 17.12 y Python 3.12.14 en TCP privado. La puerta GO enlaza el SHA de la v0.5 congelada. Se ejecutó lectura repetible y se contrastaron release, regla, saldos y 37 huellas. El JSON antes/después coincide con el histórico. No hubo migraciones ni recarga en esta fase. [Puerta congelada](phase05_frozen_gate.json) · [Invariancia](release_invariance.json)

| Prueba | Resultado | Evidencia |
|---|---|---|
| TK-07/09/29/30/38/40/43/46 | PASS 8/8 | Fechas de frontera, cero/N/D, madurez, ciclo, contacto, tres métricas externas ausentes. |
| TK-02/16/24/28/31/32 | PASS 6/6 | Reutilizados en cobertura comercial, logística, territorio, geografía y flete. |
| Validaciones adicionales | PASS 8/8 | Permisos, filtros, corte, solapamiento de acuerdos, mayoría, enlaces, mapa y ausencia de claves privadas. |
| CSV independiente | PASS | 8.000 leads, 842 acuerdos, 1.620 combinaciones de corte/h/cohorte/origen, 10.104 ventanas de acuerdo, 50 grupos territoriales, 102.536 registros GEO. |
| Contraste geográfico | PASS | Cobertura GEO completa y 19.015 referencias verificadas. Muestra independiente de 512 líneas, 507 con distancia y 49 prefijos de objetivo medoide. El alcance muestral no certifica cada distancia variante. |
| Regresión 04 | PASS | 26 controles, contraste independiente y 43 salidas iguales en bytes. |
| Regresión 05 | PASS | 26 controles, contraste y 26 salidas iguales en bytes respecto de v0.5 congelada. M05-Q03 conserva estado. |
| Regresión 01–03 | PASS | 21 unitarias, diseño fase 02, 19 evidencias y contraste F01, 37 huellas y saldos. |
| Fase 06 repetida | PASS | 12 CSV, 8 figuras y dos JSON, **22/22 byte a byte**. Tiempos excluidos. |
| Restauración ZIP e índice Git | PASS | Se verifica la candidata en copia de v0.5 exacta, conflicto, reintento y preservación. |
| Reconciliación de tres vías | PASS en fixture | Preserva informe y código unilateral del propietario, exige resolución de continuidad, detecta conflicto de código. |
| Windows independiente de v0.5/v0.6, PowerShell, PostgreSQL nativo Windows | NOT_RUN | Se conservan procedimientos y la validación histórica de v0.4. |
| Nueva carga/backup/concurrencia de Fase 03 | NOT_RUN | Sin cambios de base. Historial del propietario íntegro. |
| Revisión temática de comentarios y difusión pública | BLOCKED | Excepción conservada de Fase 05, ajena al cálculo de v0.6. |

Tolerancia de cantidades y céntimos cero. Offset tolerancia absoluta 10⁻¹³ días y Haversine 10⁻⁷ km, con diferencia muestral máxima 9,09×10⁻¹³ km. Dispersión por referencia con tolerancia 10⁻⁸ km y diferencia máxima 1,82×10⁻¹² km en puntos iguales. Hubo una selección en empate numérico de criterio y se conservó el punto PostgreSQL. El cálculo verifica semántica, numeradores, importes, claves de grano, orden y elegibilidad. [Resultados por ID](contract_tests.json) · [Contraste](crosscheck.json) · [Repetición](reproducibility.json) · [Regresión SQL](analytical_regression.txt) · [Histórico](historical_regression.txt) · [Integración](integration_checks.txt)

En el primer ensayo de visualización, una barra no aceptó un valor faltante protegido. Se omitió esa barra y la protección no cambió. El control de texto de identificadores se ajustó para comprobar celdas completas y evitar confundir decimales largos con IDs. La prueba de repetición final verificó todo el inventario con las máscaras actualizadas. El informe y la capa de agregación identifican por separado grupos superpuestos o no aditivos.

La generación medida tardó 64,376 s con EXPLAIN y 61,038 s en la repetición. El contraste independiente tardó 20,178 s. Reconstrucción de CEP en 11,05 s; pico de RSS observado hasta ese punto 392.388 KiB en Linux (incluye intérprete/librerías y no memoria de PostgreSQL). EXPLAIN tras consultas del informe dio aproximadamente 12 ms para leads (8.000 filas), 163 ms para seguimiento (10.104), 1.225 ms para territorio (50) y 3.300 ms para ítems geográficos (108.967). Las lecturas con caché posterior siguen mostrando bloques de lectura. Las cifras dependen del entorno y no constituyen un SLA. [Planes](performance.json)
