# Contratos M04–M06

Se conservan los 49 IDs de Fase 02 y los 19 de la implementación v0.4. Las extensiones llevan versión 05.1. Los resultados incluyen población, unidad, corte, release, numerador/denominador si aplica, exclusiones, cobertura, fuente, consulta, filtro y estado. Versionado de salidas en [metrics.json](../../reports/phase05/metrics.json).

| KPI | Población y resultado |
|---|---|
| 01, 02, 11, 12, 15 | Delegados al servicio v0.4: importe, flete, entregados, ordinales proxy, concentración. |
| 05 | L, tardíos por día / promesas elegibles. N/D sin D. |
| 08 | D con al menos una fila reseña / D. |
| 24 | L elegible por etapa, p50 y p90 en horas sobre pares válidos; cobertura y exclusiones explícitas. |
| 25 | L, comparación de hora/día sobre intersección, indicador hora y diferencia en puntos. |
| 26 | D, score de última respuesta elegible por pedido, suma / scores de pedido. |
| 27 | D, score válido por reseña; diagnósticos de otros estados se etiquetan aparte. |
| 28 | Líneas D y pares pedidos-vendedor, importe atribuible; total de pedidos como DISTINCT. |
| 31 | GEO por lado y UF, coincidencia y usable / registros. Filtro comercial y periodo rechazados. |
| 32 | Líneas D con CEP concordantes usables, distancia geodésica p50/p90, cobertura sin perder importes. |
| 35 | Solo monovendedor D, suma score / scores de pedido y mínimo 30. |
| 36 | STAT, media tardíos − media no tardíos, D mínimo 30 en ambos. |
| 47 | L monovendedor, tardíos / elegibles; complemento con mismo D. |
| 49 | Reseñas D, título o mensaje no vacío tras trim / total. Diagnóstico de estado rotulado. |

Vendedor/categoría/producto acotan líneas en KPI-28/32 o pedidos asociados para KPI-05/08/24/25/26. KPI-35/47 solo admiten vendedor entre los filtros de ítem. KPI-27/49 trabajan por reseña y bloquean filtros de línea. KPI-36 usa filtros compatibles y estratos explícitos, sin expansión de filas. Pagos/método incompatible en métricas de la fase. Resultados detallados por vendedor no se exportan. [Metodología](METHODOLOGY.md)
