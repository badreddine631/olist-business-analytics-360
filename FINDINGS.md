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

## Hallazgos técnicos de implementación · v0.3

- F03-01: los 110 estratos de mes/estado conservaron los importes de línea exactos de ambas fuentes.
- F03-02: la restauración separada reprodujo la misma release y 37 fingerprints. El lector antiguo mantuvo datos coherentes ante rollback y ante una publicación posterior.
- F03-03: 13 granos de mart verificados. 278 clientes y 7 vendedores sin correspondencia CEP preservados.
- F03-04: ninguna concesión PUBLIC sobre datos del proyecto. Dos vistas de consumo limitadas y prueba de 11 denegaciones.

[Evidencia](reports/phase03/test_report.md)

## Hallazgos Fase 04

Nueve preguntas respondidas para M01–M03. En agosto de 2018 los pedidos crecieron frente a julio mientras GMV bajó. En CO-01, repetición observada 2.741/92.416 y dos pares de producto superan mínimos con soporte inferior a 0,036%. El análisis conserva denominadores, sensibilidades y límites de inferencia. [Registro de hallazgos](reports/phase04/findings.csv) · [Informe ejecutivo](reports/phase04/executive_report.md)

## Fase 05

Tránsito p90 454,30 h; retraso civil 6,82% y hora 8,17% en el mismo D. Brecha de reseñas −2,02 puntos entre respondentes. 609 vendedores alcanzan ambos mínimos del scorecard base. Temas N/D por privacidad/revisión humana. [Hallazgos](reports/phase05/findings.csv)

## Fase 06

677/5.997 leads maduros con acuerdo válido observado antes de 90 días. 288/345 acuerdos enlazados maduros con una compra entregada en h90. Conversión y seguimiento usan ejes diferentes. Distancia usable en 107.191/108.967 líneas bajo regla primaria y 105.392 al exigir ciudad. [Hallazgos](reports/phase06/findings.csv)

## Phase 07

Across 97,564 comparable orders in CO-01, 291 are more than one cent apart and the signed difference is BRL +2,731.04. Credit card lines account for 78.35% of the recorded amount on the broader P grain. The observed late score gap is −2.019710 points and the adjusted single-seller association is −2.001058. See the [Phase 07 findings](reports/phase07/findings.csv) for populations, evidence and interpretation limits.

## Phase 08

Eight proposals link to 20 versioned observations across M01–M11. Early priorities
are reconciliation investigation, the civil SLA and attribution review. Rebuy and
freight-by-corridor initiatives depend on verified additional data. The conditional
class is stable while those gates apply; the six other classes move in the rubric
grid. Strategy scenarios hold historical populations fixed. Actual KPI-37 and ROI
remain N/D. [Diagnosis](reports/phase08/diagnostic.md).
