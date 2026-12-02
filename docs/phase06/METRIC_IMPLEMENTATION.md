# Contratos de Fase 06

Se conserva el catálogo aprobado y la capa 04.1/05.1. Nuevos resultados versión 06.1 declaran numerador, denominador, ventana, cobertura, atribución, filtro, fuente, estado y motivo de N/D.

| KPI | Regla y servicios |
|---|---|
| 02/16/24/28/31/32 | Delegación a servicios aprobados. Flete y actividad D, compradores B, logística L y GEO por separado. |
| 07 | Razón de conversión observable en H por pareja plazo/corte, N de acuerdo válido en intervalo. |
| 09 | p50 de días hasta primera compra asociada a vendedor, condicionado a actividad en F. |
| 29 | Ciclo ACQ p50 y p90 de acuerdo válido y observado, incluye mismo día y fuera de H. |
| 30 | Acuerdos enlazados maduros con al menos una actividad D / acuerdos enlazados maduros. |
| 38 | CAC N/D por falta de inversión atribuible y adquisición definida. |
| 40 | ROAS N/D por falta de publicidad, gasto y trazas de atribución. |
| 43 | Cuota N/D por falta de universo de mercado comparable. |
| 46 | Contactos DISTINCT mql_id. Diferencia ventana no observada y cero elegible medido. |

Filtros de adquisición por origen o página se aceptan en KPI-07/29/46. Horas de acuerdo y compra se manejan como ejes distintos; el recorte de acuerdo se pide explícito. KPI-31 recibe solo GEO. Los filtros incompatibles producen N/D con motivo; no modifican implícitamente el denominador. El estado N/D se indica cuando falta denominador elegible. Los valores base se hallan en [metrics.json](../../reports/phase06/metrics.json).
