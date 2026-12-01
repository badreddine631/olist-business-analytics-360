# Fase 05 · Pruebas y estado de salida

Ejecutado en Linux, PostgreSQL 17.12, Python 3.12.14 y TCP privado de loopback. La release es la aprobada por el propietario para las fases anteriores. El login analítico solo tiene las concesiones históricas a core/mart y vista limitada de release. Escritura falló en el fixture sin modificar filas. Se probó ausencia de acceso a ops, stg y tabla stg.reviews. Todas las mediciones de negocio están en una transacción de solo lectura repetible.

| Prueba | Resultado | Evidencia |
|---|---|---|
| TK-05/08/24/25/26/27/28/31/32/35/36/47/49 | PASS 13/13 | Fixture SQL, límites día/hora, empate, grano, enlace y N/D. |
| TK-01/02/11/12/15 | PASS 5/5 | API histórica y cifras reales en M04–M06. |
| Controles adicionales | PASS 8/8 | Permisos, filtro, fan-out, mínimos duales, supresión, privacidad, fixtures de portugués y límites. |
| Contraste CSV | PASS | 98.292 cabeceras, 117 grupos mes/estado, 98.082 reseñas de todos los estados, 108.967 líneas D, 2.925 vendedores y 9 escenarios. 256 líneas en geografía, 422 referencias encontradas. |
| Regresión Fase 04 | PASS | 26 controles, contraste independiente, 43 salidas byte a byte frente a historial Linux y JSON de pruebas iguales. |
| Regresión Fases 01–03 | PASS | 21 unitarias, validador 02, auditoría con 479 controles, contraste económico independiente, 19 salidas históricas iguales, 37 huellas y saldos invariables. |
| Repetición Fase 05 | PASS | 17 tablas, 7 figuras, 2 JSON, 26 de 26 salidas en bytes. El rendimiento queda fuera por variación del entorno. |
| Texto real y dos revisores | NOT_RUN / BLOCKED | No hubo tematización de reseñas reales, ni Kappa aplicado ni aprobación de difusión. Se probó el código puro con fixtures ficticios. |
| Operativa 03 de carga, concurrencia, publicación y backup | NOT_RUN en Fase 05 | Se conserva prueba histórica y ruta Windows del propietario. Esta fase solo lee la base. |
| Docker Windows de la candidata, PowerShell y PostgreSQL nativo Windows | NOT_RUN | Ruta Windows anterior preservada con instrucciones para Fase 05. |

Tolerancia de céntimos y conteos **0**. Media alternativa de varias reseñas ±10⁻¹² puntos y scorecard ±10⁻²² en comparación exacta racional/Decimal. En Haversine el máximo de la muestra fue 5,83×10⁻¹³ km frente a 10⁻⁷ km de tolerancia. La muestra no certifica todas las referencias individuales. [Resultados por ID](contract_tests.json) · [Contraste](crosscheck.json) · [Repetición](reproducibility.json) · [Regresión 04](phase04_regression.json) · [Histórico](historical_regression.txt) · [Release](release_invariance.json)

En la primera ejecución del control SQL, un alias de fixture colisionó al sustituir nombres; se corrigieron los alias explícitos y se repitió. No afectó tablas reales ni contratos. La generación final con EXPLAIN tardó 37,666 s, la segunda 33,952 s y el contraste 23,440 s. Los planes se midieron con caché posterior a las lecturas. El plan de pedidos reportó 6.445 ms (98.292 filas), ítems 1.124 ms (108.967), reseñas 1.066 ms (98.082). La proyección de pedido usa el mart que calcula reglas y cosecha reseñas por separado, con coste de lectura explícito. No hay SLA. [Planes](performance.json) · [Prueba de integración](integration_checks.txt)

P05-04 y P05-07 quedan **PARCIAL** por el único pendiente preautorizado de comentarios. El criterio de continuidad exige integridad, privacidad, contratos, contraste y regresión superados con texto real excluido. [Matriz de aceptación](acceptance.json) · [Protocolo de comentarios](../../docs/phase05/COMMENTS_PROTOCOL.md)
