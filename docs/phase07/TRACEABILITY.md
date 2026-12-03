# Trazabilidad de las preguntas y los KPIs

Los IDs y las definiciones proceden de [los contratos aprobados](../phase02/contracts/questions.csv). Los seis IDs responden al alcance definido. «N/D» cuenta como cobertura documental cuando la fuente imprescindible falta y el resultado se conserva como nulo con una razón.

| Pregunta | KPIs del contrato | Evidencias y validación |
|---|---|---|
| M10-Q01. ¿Cuánto divergen ítems, flete y pagos al alinear poblaciones? | 01, 02, 03, 13, 34, 42 y 45 | Conciliación global, mensual y por estado, bandas con signo, métricas versionadas, controles monetarios exactos y contraste CSV. |
| M10-Q02. ¿Qué medios de pago y cuotas concentran líneas e importes? | 03, 33 y 41 | Método, alcance de pedido y cuotas; concentración, pedidos con varios pagos y serie por compra. Contraste de cantidades, importes y cuotas. |
| M10-Q03. ¿Qué efecto aritmético tendría un cambio supuesto en flete o cobros? | 02, 13, 39 y 41 | Escenarios con la cesta U, aprobación versionada, identidad a 1,00 y sensibilidad +5 %. Se documenta N/D del margen y del coste real. |
| M11-Q01. ¿Se asocia retraso con diferencia en puntuación observada? | 05, 08, 26 y 36 | Brecha, medias, cobertura, tamaños de efecto, IC95 %, confirmatorios, sensibilidad mono y contrastes independientes. |
| M11-Q02. ¿Persisten asociaciones al ajustar por covariables observables? | 05, 26, 36 y 47 | Coeficientes, efectos ajustados, diagnóstico, soporte y residuos. Contraste FWL/QR independiente del estimador principal. |
| M11-Q03. ¿Cómo cambian conclusiones por selección, valores faltantes y comparaciones múltiples? | 08, 24, 27 y 36 | Cobertura por cohortes, especificaciones alternativas predeclaradas, cotas de no respuesta, ajuste Holm y exploratorio BH. |

| Clasificación | IDs | Tratamiento |
|---|---|---|
| Nuevos medidos (4) | KPI-03, 13, 33 y 34 | Pago observado, suma de cesta de U, distribución de medio/cuotas y tasa de discrepancia fuera de un céntimo. |
| Nuevos documentados N/D (4) | KPI-39, 41, 42 y 45 | ROI comercial sin inversión ni beneficio incremental atribuible; beneficio y margen sin ingresos netos y costes; comisiones de Olist sin libro de liquidaciones y contratos; devoluciones sin eventos verificables. |
| Reutilizados (9) | KPI-01, 02, 05, 08, 24, 26, 27, 36 y 47 | Se conservan reglas previas de mercancía, flete, retraso, puntuación, cronología, cobertura, reseñas por pedido, brecha y estrato monovendedor. La inferencia acompaña a KPI-36. |
| N/D históricos | CAC, ROAS y cuota de mercado | Sin coste de adquisición atribuible, gasto/retorno de campañas y universo total de mercado. Se mantienen los registros anteriores. |

La cobertura acumulada pasa a 11 de 12 módulos, 48 de 49 KPIs y 30 de 32 preguntas. El KPI-37 y las dos preguntas de M12 quedan fuera de este alcance. Véanse la [matriz de aceptación](../../reports/phase07/acceptance.json) y los [registros métricos](../../reports/phase07/metrics.json).
