# Hallazgos de calidad · v0.1

| ID | Resultado de diagnóstico | Población y método | Interpretación y límite |
|---|---|---|---|
| QF01 | 1.559.764 registros, 70 columnas | 11 CSV, lector estricto y verificación de tamaños | Recuentos reproducidos. [Manifiesto](reports/phase01/source_manifest.csv) |
| QF02 | +28,84% en pagos con join directo y reseñas | 98.665 pedidos con ítems y pagos, suma en céntimos | Inflación atribuible al join. La preagregación conserva. [Fan-out](reports/phase01/fanout_checks.csv) |
| QF03 | 303 diferencias fuera de ±BRL 0,01 | 98.665 pedidos comparables, pagos menos ítems/flete | Revisar disponibilidad de evidencia para explicar las diferencias. [Reconciliación](reports/phase01/payment_reconciliation.csv) |
| QF04 | 17.781 prefijos con varios pares | 19.015 prefijos con coordenadas válidas de formato | Mapas y distancias dependen de una referencia geográfica aproximada. [Geografía](reports/phase01/geolocation_diagnostics.csv) |
| QF05 | 1.359 inversiones transportista/aprobación, 680 también a nivel día | 97.644 pares de timestamps válidos | La resolución importa al definir tiempos de preparación. [Secuencias](reports/phase01/date_sequence.csv) |
| QF06 | Solo 380 vendedores de acuerdos coinciden en ventas | 842 acuerdos, `seller_id` y fecha de compra presente | Mide cobertura de enlace, condicionada por ventana y muestra. [Funnel](reports/phase01/funnel_diagnostics.csv) |
| QF07 | 547 pedidos con varias reseñas | 98.673 pedidos con reseña, agrupación por order_id | Selección o ponderación condiciona el conjunto de análisis. [Claves](reports/phase01/key_checks.csv) |

## Hallazgos de diseño · v0.2

| ID | Observación de fase | Implicación |
|---|---|---|
| DF01 | Los 15 archivos de origen coinciden con el manifiesto auditado. Se reprodujeron 20 archivos de evidencia. | Usar los diagnósticos históricos como regresión. |
| DF02 | CO-01 identifica 19 meses candidatos con observación diaria. | Reservar comparaciones para meses elegibles y conservar los demás para diagnóstico. |
| DF03 | El grano, los vendedores no enlazados y las dos sumas de fuente requieren caminos separados. | Preagregación, FK derivada y filtros de atribución verificables. |
| DF04 | Once comprobaciones controladas y validación de referencias. | Acreditan consistencia de contratos seleccionados. ETL, app y métricas quedan planificados. |
