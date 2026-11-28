# Matriz de preguntas empresariales

[CSV verificable](contracts/questions.csv) · [Catálogo KPI](../../KPI_CATALOG.md) · [Poblaciones](POPULATIONS.md)

Las preguntas centrales sostienen los módulos del maestro. Las exploratorias dependen de cobertura, tamaños y revisión, sin generar afirmaciones sobre Olist en Fase 02. El plan de contraste de M11 es previo a resultados. Comparaciones adicionales se etiquetarán como exploratorias y se preservarán versión, filtros, tamaño de muestra y fuentes.


## M01-Q01 · Central · Fase 04

**¿Cómo cambian pedidos, GMV y flete en meses comparables?**

| Campo | Contrato |
|---|---|
| Decisión | Contextualizar variaciones de volumen y ventanas de seguimiento |
| Población, grano y filtros | Pedidos O/D e ítems D por compra, estado y UF, misma población en ambos periodos |
| Indicadores | KPI-10,KPI-11,KPI-01,KPI-02,KPI-12,KPI-14 |
| Fuentes | mart.order_fact mart.item mart.coverage_month |
| Método e hipótesis cuando aplica | SQL agregación mensual y unión a calendario, YoY/MoM solo CO-01. Mostrar anomalía como desviación robusta de mediana móvil de 3 meses cuando exista historia suficiente, sin inferir estacionalidad. |
| Visual | Líneas mensuales, barras de estados y franja de cobertura |
| Evidencia esperada | Mes base y actual, denominadores y meses N/D |
| Límite | Comparables limitados, selección de muestra |
| Criterio de éxito | Verificar cada par de meses aptos y etiquetas de estado |

## M01-Q02 · Central · Fase 04

**¿Qué parte del cambio de valor se asocia con volumen, precio y mezcla?**

| Campo | Contrato |
|---|---|
| Decisión | Distinguir si estudiar demanda, composición o precio |
| Población, grano y filtros | Ítems D con price conocido, categorías del mismo universo. Periodos CO-01 |
| Indicadores | KPI-01,KPI-04,KPI-12,KPI-15,KPI-48 |
| Fuentes | mart.item mart.order_fact |
| Método e hipótesis cuando aplica | SQL por categoría. Para universo común descomponer ΔΣ q_i p_i=(Q1−Q0)Σs0p0 + Q1Σ(s1−s0)p0 + Q1Σs1(p1−p0). Mostrar nuevas/desaparecidas aparte y reconciliar residual exacto con selección declarada. No causal. |
| Visual | Waterfall con cálculo y ticket separado |
| Evidencia esperada | Tabla de q,s,p, grupos entrantes/salientes y cierre aritmético |
| Límite | Promedio mezcla calidad; base 0 en grupo requiere apartado |
| Criterio de éxito | Componentes suman Δ en población declarada |

## M01-Q03 · Exploratoria · Fase 04

**¿Dónde se concentra mercancía entre vendedor, categoría y territorio?**

| Campo | Contrato |
|---|---|
| Decisión | Priorizar mercados o segmentos para revisión |
| Población, grano y filtros | Ítem D, agrupar por vendedor/categoría/UF comprador de pedido, misma ventana y mínimos |
| Indicadores | KPI-01,KPI-02,KPI-15,KPI-16 |
| Fuentes | mart.item mart.order_fact |
| Método e hipótesis cuando aplica | GROUP BY, TOP k predefinido y participación sobre universo; ranking descriptivo. Caso de desconocidos documentado. |
| Visual | Pareto y barras por UF |
| Evidencia esperada | Concentración, n y cobertura por dimensión |
| Límite | UF de pedido, no cuotas externas |
| Criterio de éxito | Totales comparables a KPI-01 al recomponer grupos disjuntos |

## M02-Q01 · Central · Fase 04

**¿Cuántos compradores repiten y qué gasto observado aportan?**

| Campo | Contrato |
|---|---|
| Decisión | Distinguir nuevos observados y repetidores de ventana |
| Población, grano y filtros | Buyer_id persistente de pedidos entregados; filtro de fecha, UF de pedido en descriptivos |
| Indicadores | KPI-06,KPI-16,KPI-19 |
| Fuentes | mart.order_fact mart.buyer_day |
| Método e hipótesis cuando aplica | COUNT DISTINCT con ventana o corte fijo; distribución de gasto con cobertura de pedidos completos y etiqueta históricamente observado. |
| Visual | Distribución de frecuencia y gasto, tabla por ventana |
| Evidencia esperada | Denominadores de comprador y cobertura monetaria |
| Límite | Primera aparición no prueba adquisición. Sin abandono definitivo |
| Criterio de éxito | Cuadrar compradores y demostrar caso varios customer_id |

## M02-Q02 · Central · Fase 04

**¿Qué segmentos RFM comparables surgen en el corte?**

| Campo | Contrato |
|---|---|
| Decisión | Definir segmentos exploratorios de CRM |
| Población, grano y filtros | Pedidos D en [2018-03-01,2018-09-01), referencia 2018-09-01, uf sin filtro para puntuación principal |
| Indicadores | KPI-16,KPI-17,KPI-19 |
| Fuentes | mart.buyer_day |
| Método e hipótesis cuando aplica | SQL R,F,M; Python rango percentil medio por empate, R de menor a mejor invertido, F y M mayor mejor. Score=ceil(5*p con p en (0,1]); si todos iguales usar 3. Sin M completo definir segmento incompleto; registrar denominador, referencia y sensibilidad a 3/6 meses. |
| Visual | Matriz de segmentos y perfiles |
| Evidencia esperada | Código segmento R-F-M, n, reglas y mapa reproducible |
| Límite | Sesgo por ventana y por importe completo, sin CLV |
| Criterio de éxito | Mismos valores reciben mismo score y un mismo corte reproduce partición |

## M02-Q03 · Central · Fase 04

**¿Cómo cambia la compra observada después de la primera aparición?**

| Campo | Contrato |
|---|---|
| Decisión | Diseñar seguimiento de cohortes y exposición |
| Población, grano y filtros | Comprador D; mes inicial y mes relativo aptos, cortar a fin CO-01; mismo horizonte |
| Indicadores | KPI-16,KPI-18,KPI-44 |
| Fuentes | mart.buyer_day mart.coverage_month |
| Método e hipótesis cuando aplica | MIN fecha comprador, month-index, tabla de cohortes con LEFT al calendario. Censura derecha N/D; sensibilidad a primer trimestre de ventana y lavado de 60 días para inicio. |
| Visual | Heatmap con recuentos, N/D y n al cursor |
| Evidencia esperada | Matriz numerador/denominador más meses aptos |
| Límite | Historia anterior no observada, sin prueba de abandono |
| Criterio de éxito | Una cohorte sin k completo queda N/D, denominador no se reduce por inactividad |

## M03-Q01 · Central · Fase 04

**¿Qué productos y categorías concentran demanda y valor?**

| Campo | Contrato |
|---|---|
| Decisión | Orientar revisión de surtido y precios registrados |
| Población, grano y filtros | Ítem D; producto, categoría original, periodo apto y vendedor opcional |
| Indicadores | KPI-01,KPI-12,KPI-20,KPI-48 |
| Fuentes | mart.item mart.product_day core.category |
| Método e hipótesis cuando aplica | SUM y rango con empates, ABC con universo fijo. Contrastar peso/volumen válidos caso opcional y traducir rótulo solo cuando conste. |
| Visual | Pareto ABC, dispersión volumen/valor y tabla de atributos |
| Evidencia esperada | Tabla de clases, cobertura traducción/medidas, sensibilidad a umbrales |
| Límite | Sin stock, disponibilidad ni margen |
| Criterio de éxito | Clases exhaustivas para GMV positivo y empates consistentes |

## M03-Q02 · Central · Fase 04

**¿Qué productos aparecen juntos en pedidos?**

| Campo | Contrato |
|---|---|
| Decisión | Proponer pares para investigar ofertas conjuntas |
| Población, grano y filtros | Cesta D de producto distinto, ≥1 ítem. Sin truncar por vendedor/categoría. Cestas unitarias en denominador |
| Indicadores | KPI-21,KPI-22,KPI-23 |
| Fuentes | mart.item |
| Método e hipótesis cuando aplica | SQL pares con product_id A<B tras DISTINCT y conteo soporte. Mínimo 30 cestas por producto y 20 coocurrencias; sensibilidad 20/30/50 del par y reportar resolución del universo. Limitar combinaciones mostradas, no población de cálculo. |
| Visual | Tabla de soporte/confianza/lift y matriz de pares con N/D |
| Evidencia esperada | N, D de pares y frecuencia de elementos |
| Límite | Dependencia de popularidad y selección, sin probabilidad causal |
| Criterio de éxito | Controlar repetidos y direcciones, A,A,B cuenta 1 |

## M03-Q03 · Exploratoria · Fase 04

**¿Cómo evoluciona la composición y el precio por categoría?**

| Campo | Contrato |
|---|---|
| Decisión | Priorizar categorías para indagar cambios de producto |
| Población, grano y filtros | Ítem D, categoría incluso ausente rotulada, comparación ventanas aptas |
| Indicadores | KPI-12,KPI-14,KPI-48 |
| Fuentes | mart.item core.category mart.coverage_month |
| Método e hipótesis cuando aplica | Comparar percentiles y distribución por ítem; comparar universo común y ampliado por separado. |
| Visual | Small multiples de precio/volumen |
| Evidencia esperada | Recuentos, cambios de mix y cobertura de categoría |
| Límite | Cambios de catálogo no equivalen a inflación |
| Criterio de éxito | Mismos filtros y denominadores claros |

## M04-Q01 · Central · Fase 05

**¿En qué tramos se concentra el tiempo observado?**

| Campo | Contrato |
|---|---|
| Decisión | Priorizar investigación de preparación y tránsito |
| Población, grano y filtros | Pedido y tramo elegible TR-09, estratos por UF/estado y mono/multi |
| Indicadores | KPI-24,KPI-11 |
| Fuentes | mart.order_fact |
| Método e hipótesis cuando aplica | SQL duración por par, p50/p90 y faltantes; no sumar p50 de tramos. Descriptivo y flags de cronología. |
| Visual | Distribuciones y funnel de cobertura por tramo |
| Evidencia esperada | N válido por tramo y estado; secuencia |
| Límite | Preparación mide tiempo hasta transportista |
| Criterio de éxito | Evento invertido excluye solo tramo dependiente |

## M04-Q02 · Central · Fase 05

**¿Cómo varía el retraso por promesa y por precisión temporal?**

| Campo | Contrato |
|---|---|
| Decisión | Elegir regla SLA y territorios para revisar |
| Población, grano y filtros | Pedidos L con ambos flags válidos; con filtro de categoría, asociación etiquetada |
| Indicadores | KPI-05,KPI-25,KPI-47 |
| Fuentes | mart.order_fact mart.seller_day |
| Método e hipótesis cuando aplica | SUM flags y comparación misma población por día/hora. Comparar estado, UF comprador y monovendedor como estratos definidos. |
| Visual | Barras de retraso y sensibilidad, tabla de cobertura |
| Evidencia esperada | N, D, diferencia pp, faltantes acumulados por regla |
| Límite | Promesa de fecha y zona desconocida |
| Criterio de éxito | Caso misma fecha y hora posterior cambia solo timestamp |

## M04-Q03 · Exploratoria · Fase 05

**¿Cómo se relacionan distancia, flete y tramos logísticos?**

| Campo | Contrato |
|---|---|
| Decisión | Revisar si rutas o contratos ameritan datos adicionales |
| Población, grano y filtros | Ítem entregado con CEP usable, pedidos monovendedor o análisis de ítem, franjas por lado geográfico |
| Indicadores | KPI-02,KPI-24,KPI-31,KPI-32 |
| Fuentes | mart.item mart.order_fact mart.geo_coverage |
| Método e hipótesis cuando aplica | Haversine de referencias, intervalos por distancia y estratos. Para tiempos por pedido, consolidar al primero si monovendedor; análisis multivendedor queda a nivel de ítem descriptivo. |
| Visual | Dispersión agregada y distribución por distancia |
| Evidencia esperada | Denominadores de cobertura y franjas |
| Límite | Distancia aproximada y selección por calidad |
| Criterio de éxito | N/D y preservación de filas para CEP sin vínculo |

## M05-Q01 · Central · Fase 05

**¿Cómo varían cobertura y puntuación por pedido o reseña?**

| Campo | Contrato |
|---|---|
| Decisión | Definir lectura de experiencia y sesgo de respuesta |
| Población, grano y filtros | Pedido D o reseña del mismo conjunto, aplicar TR-11, periodos y UF comprador |
| Indicadores | KPI-08,KPI-26,KPI-27,KPI-49 |
| Fuentes | mart.order_fact mart.review |
| Método e hipótesis cuando aplica | Comparar distribución por unidad. Sensibilidad de última/primera/media, comparar cobertura por estado, retraso/UF versus elegibles. |
| Visual | Barras de distribución, cobertura y tabla de sensibilidad |
| Evidencia esperada | Población total y respuestas por estrato |
| Límite | Respuesta selectiva, ninguna reseña no equivale felicidad |
| Criterio de éxito | Grano compuesta y cobertura reconciliada con pedidos |

## M05-Q02 · Central · Fase 05

**¿Cómo se asocian retraso y experiencia entre quienes respondieron?**

| Campo | Contrato |
|---|---|
| Decisión | Priorizar revisión logística sin inferir efecto |
| Población, grano y filtros | Pedidos L con puntuación válida; informar cohortes sin respuesta |
| Indicadores | KPI-05,KPI-08,KPI-26,KPI-36 |
| Fuentes | mart.order_fact |
| Método e hipótesis cuando aplica | Descriptivo de diferencias y estratos con plan M11-Q01 para inferencia posterior. Comparar proporción de respuesta por grupo. |
| Visual | Distribución de score estratificada |
| Evidencia esperada | Brecha, n por grupo y sesgo visible |
| Límite | Confusión y selección |
| Criterio de éxito | Mismo filtro para numeradores y cobertura auxiliar |

## M05-Q03 · Exploratoria · Fase 05

**¿Qué temas aparecen en comentarios portugueses de forma reproducible?**

| Campo | Contrato |
|---|---|
| Decisión | Dirigir revisión de incidencias de experiencia |
| Población, grano y filtros | Texto restringido no vacío, muestreo local estratificado por retraso, score y mes; defecto sin exportar |
| Indicadores | KPI-08,KPI-27,KPI-49 |
| Fuentes | stg.reviews mart.review |
| Método e hipótesis cuando aplica | Tokenización portugués local, stopwords versionadas, TF-IDF/bigramas y codificación manual. Dos revisores sobre subconjunto, acuerdo Kappa y revisión de términos sesgados. Semilla fija y reporte de errores y exclusiones. |
| Visual | Frecuencias de temas agregadas con soporte, sin citas textuales |
| Evidencia esperada | Protocolo, cobertura y resultados agregados sujeto a revisión |
| Límite | Anonimización declarada, contenido sensible, etiqueta no causal |
| Criterio de éxito | Aprobar privacidad antes de exponer agregados y documentar validez en portugués |

## M06-Q01 · Central · Fase 05

**¿Qué volumen y valor de ítems se asocia a cada vendedor observado?**

| Campo | Contrato |
|---|---|
| Decisión | Distinguir escala y composición de actividad |
| Población, grano y filtros | Ítems D y pares pedido-vendedor; periodo, categoría y vendedor, métricas de ítem únicamente bajo filtros de ítem |
| Indicadores | KPI-01,KPI-12,KPI-15,KPI-28 |
| Fuentes | mart.item mart.seller_day core.order_seller |
| Método e hipótesis cuando aplica | Agregados de ítems y ventas observadas; ORDER BY y DISTINCT para pedidos asociados. Segmentar por escala sin conclusión causal. |
| Visual | Escala y concentración con tabla de cobertura |
| Evidencia esperada | Totales atribuibles y pedidos asociados no aditivos |
| Límite | Datos de venta observados, sin pedido atribuido íntegro |
| Criterio de éxito | Suma de ítems conserva total y pedidos únicos recomputados |

## M06-Q02 · Central · Fase 05

**¿Qué vendedores ameritan revisión por combinación de calidad y volumen?**

| Campo | Contrato |
|---|---|
| Decisión | Diseñar scorecard interpretable de seguimiento |
| Población, grano y filtros | Monovendedor D, mínimo 30 puntuaciones y 30 promesas elegibles. Usar volumen como contexto |
| Indicadores | KPI-28,KPI-35,KPI-47 |
| Fuentes | mart.seller_day mart.order_fact |
| Método e hipótesis cuando aplica | S=100*(0,5*(1−late_rate)+0,5*(mean_score−1)/4). Igual peso inicial para dos aspectos de experiencia, volumen fuera para evitar sesgo de escala. Probar pesos 30/70 y 70/30 y n 20/30/50, reportar rangos y cobertura. |
| Visual | Tabla de componentes, n y sensibilidad |
| Evidencia esperada | Componentes, agrupación de calidad, incertidumbre, sin ranking en fase 02 |
| Límite | Asociación no sanción; selección y periodo |
| Criterio de éxito | Sin alguno de los mínimos score N/D y pesos se explican |

## M06-Q03 · Exploratoria · Fase 05

**¿Cómo cambia el análisis al incluir pedidos con varios vendedores?**

| Campo | Contrato |
|---|---|
| Decisión | Definir alcance razonable de resultados de vendedor |
| Población, grano y filtros | D, mono vs multi por recuento de pares. Solo gasto por ítem en ambos |
| Indicadores | KPI-05,KPI-26,KPI-28,KPI-35,KPI-47 |
| Fuentes | mart.item mart.order_fact core.order_seller |
| Método e hipótesis cuando aplica | Comparar grupos de pedido y medir cobertura; alternativa contextual de asociados con etiqueta N:M sin atribuir score ni pago. |
| Visual | Tabla estratificada por grano |
| Evidencia esperada | Cobertura mono/multi y diferencias sin imputación |
| Límite | No permite atribución individual al vendedor |
| Criterio de éxito | Un pedido multi conserva importes de ítem sin duplicar score |

## M07-Q01 · Central · Fase 06

**¿Qué cohortes y canales aportan leads y acuerdos observados?**

| Campo | Contrato |
|---|---|
| Decisión | Elegir dónde profundizar sobre captación y cobertura |
| Población, grano y filtros | Leads de contacto ACQ y H por origen/página, h fijo, incluir desconocido |
| Indicadores | KPI-46,KPI-07,KPI-38,KPI-40 |
| Fuentes | mart.lead |
| Método e hipótesis cuando aplica | Agrupar por cohorte y origen. Comparar 30/60/90 solo entre mismos h. Mostrar leads sin acuerdo observado, inválidos y censurados; campaña no atribuible. |
| Visual | Embudo observado y cohortes, cobertura h |
| Evidencia esperada | N/denominadores por canal y sensibilidad a cortes |
| Límite | MQL muestreados, sin inversión ni causalidad |
| Criterio de éxito | No etiquetar sin acuerdo como perdido, conteo consistente |

## M07-Q02 · Exploratoria · Fase 06

**¿Cómo varía la interpretación al cambiar horizonte o ventana?**

| Campo | Contrato |
|---|---|
| Decisión | Revisar estabilidad del funnel sin confundir seguimiento |
| Población, grano y filtros | Leads ACQ; ventana cerrada de won y periodo de contacto; origen desconocido visible |
| Indicadores | KPI-07,KPI-29,KPI-46 |
| Fuentes | mart.lead mart.coverage_month |
| Método e hipótesis cuando aplica | Comparar h 30/60/90 manteniendo población madura para los tres en sensibilidad, aparte poblaciones dinámicas; recuento del mes frontera y calidad. |
| Visual | Curvas de cobertura por ventana |
| Evidencia esperada | Tabla de cambios de N/D y base fija |
| Límite | Días observados no prueban completitud CRM |
| Criterio de éxito | Si el corte excluye un plazo, marcar censura |

## M08-Q01 · Central · Fase 06

**¿Qué fases de contacto y acuerdo son observables por segmento o rol?**

| Campo | Contrato |
|---|---|
| Decisión | Priorizar calidad de registro y revisión del ciclo |
| Población, grano y filtros | Acuerdos enlazados a lead y fechas válidas; por rol/segmento con n suficiente sin scoring de productividad |
| Indicadores | KPI-07,KPI-29,KPI-46 |
| Fuentes | mart.lead core.deal |
| Método e hipótesis cuando aplica | Medianas/p90, cobertura por campo y cero/NULL de ingresos separados. Mostrar perfil por rol como descripción sin denominador de exposición. |
| Visual | Distribución de ciclo y mapa de ausencias |
| Evidencia esperada | Casos excluidos, comparabilidad y conteos por atributo |
| Límite | Autodeclarados y exposición desconocidos |
| Criterio de éxito | Día anterior excluido de ciclo; mismo día 0 |

## M08-Q02 · Central · Fase 06

**¿Qué seguimiento postacuerdo es comparable por cohorte?**

| Campo | Contrato |
|---|---|
| Decisión | Priorizar solicitud de seguimiento para enlaces y fechas faltantes |
| Población, grano y filtros | Acuerdo × h y vínculo seller_id. Ventanas completas F. Estratificar no coincidente y censurado |
| Indicadores | KPI-09,KPI-30,KPI-28 |
| Fuentes | mart.deal_followup mart.item |
| Método e hipótesis cuando aplica | LEFT a actividad con condiciones [won,won+h); h=30/60/90; corte mayor técnico como sensibilidad y conjunto base común opcional. Mantener registros sin vendedor. |
| Visual | Curvas por cohorte y panel de elegibilidad |
| Evidencia esperada | Horizonte, n, orden primero, cobertura de actividad |
| Límite | Muestra no prueba inactividad; compra no atribuible al canal |
| Criterio de éxito | Sin vendedor N/D; enlazado elegible sin actividad registrada cuenta 0 |

## M09-Q01 · Central · Fase 06

**¿Dónde se observa actividad y qué cobertura geográfica la sustenta?**

| Campo | Contrato |
|---|---|
| Decisión | Elegir ámbitos territoriales que admiten comparación |
| Población, grano y filtros | Por UF de comprador/vendedor separadas, compra D, distinguir registros y compradores únicos |
| Indicadores | KPI-16,KPI-28,KPI-31,KPI-43 |
| Fuentes | mart.geo_coverage mart.item mart.order_fact |
| Método e hipótesis cuando aplica | Mapas por UF, cobertura bruta y usable, hechos con UF desconocida fuera del mapa y en tabla. No comparar los dos lados como una sola población. |
| Visual | Coropleta UF y barras de cobertura con texto alternativo |
| Evidencia esperada | DF de grupos agregados n≥umbral y cobertura |
| Límite | Sin dirección ni cuota de mercado |
| Criterio de éxito | No exportar puntos, verificar n y leyendas |

## M09-Q02 · Exploratoria · Fase 06

**¿Cambian distancias y cobertura según el representante de CEP?**

| Campo | Contrato |
|---|---|
| Decisión | Validar decisiones de medición antes de analizar oportunidades |
| Población, grano y filtros | Prefijos y distancias de ítems D, por UF o región con umbral, sin coordenadas expuestas |
| Indicadores | KPI-31,KPI-32,KPI-02,KPI-24 |
| Fuentes | core.geo_prefix mart.item mart.order_fact |
| Método e hipótesis cuando aplica | Comparar mediana/punto observado versus medoide de universo candidato; sensibilidad p90 de dispersión 10/25/50 km y concordancia ciudad/UF. |
| Visual | Curvas de sensibilidad y tabla por grupo |
| Evidencia esperada | Cobertura por variante y cambios absolutos |
| Límite | Heurística territorial no frontera real |
| Criterio de éxito | Mismo prefijo se une como máximo a una fila |

## M10-Q01 · Central · Fase 07

**¿Cuánto divergen ítems, flete y pagos al alinear poblaciones?**

| Campo | Contrato |
|---|---|
| Decisión | Diseñar revisiones financieras con trazabilidad |
| Población, grano y filtros | Pedido O agrupado por estado y compra, común exacta para cada suma |
| Indicadores | KPI-01,KPI-02,KPI-03,KPI-13,KPI-34,KPI-42,KPI-45 |
| Fuentes | mart.order_fact mart.sales_day mart.item mart.payment |
| Método e hipótesis cuando aplica | Preagregar fuentes por separado, sumar para cada una solo la misma intersección, mostrar estados de diferencia. No inferir causa. |
| Visual | Tabla de conciliación por mes/estado y distribución delta |
| Evidencia esperada | Monto por fuente, diferencia, cobertura y tolerancia |
| Límite | Pagos fecha proxy, sin devoluciones ni ledger |
| Criterio de éxito | Tests exactos por periodo y global, sumas sin fan-out |

## M10-Q02 · Central · Fase 07

**¿Qué medios de pago y cuotas concentran líneas e importes?**

| Campo | Contrato |
|---|---|
| Decisión | Guiar investigación del proceso de cobro |
| Población, grano y filtros | Línea P; método, estado compra, cuotas positivas válidas |
| Indicadores | KPI-03,KPI-33,KPI-41 |
| Fuentes | mart.payment |
| Método e hipótesis cuando aplica | GROUP BY método/cuotas y distribución; contraste de importes y conteos con distintos denominadores. Separar cero de desconocido. |
| Visual | Barras apiladas y matriz método/cuotas |
| Evidencia esperada | N,D, cobertura y rótulo de fechas |
| Límite | Sin coste financiero, comisiones ni momento de cobro |
| Criterio de éxito | Dos pagos de un pedido preservados y cero no se imputa |

## M10-Q03 · Exploratoria · Fase 07

**¿Qué efecto aritmético tendría un cambio supuesto en flete o cobros?**

| Campo | Contrato |
|---|---|
| Decisión | Traducir supuestos en petición de costes reales |
| Población, grano y filtros | Cestas U de ventana y método descriptivo aparte; escenario versionado sin atribución al vendedor |
| Indicadores | KPI-02,KPI-13,KPI-39,KPI-41 |
| Fuentes | mart.order_fact mart.item |
| Método e hipótesis cuando aplica | Aplicar sensibilidad de multiplicadores bajo/central/alto elegidos por propietario y reportados como supuestos. Separar de evidencia histórica, no estimar impacto real. |
| Visual | Tabla de escenarios parametrizada |
| Evidencia esperada | Supuesto, fórmula, rango y condiciones de verificación |
| Límite | Sin ahorro ni ROI reales |
| Criterio de éxito | Escenario base con delta 0 reproduce punto de partida cuando exista |

## M11-Q01 · Central · Fase 07

**¿Se asocia retraso con diferencia en puntuación observada?**

| Campo | Contrato |
|---|---|
| Decisión | Estimar magnitud y robustez para decidir si buscar más datos |
| Población, grano y filtros | Pedido con L y score válido. Unidad pedido, dependencia comprador; análisis mono con dependencia vendedor |
| Indicadores | KPI-05,KPI-08,KPI-26,KPI-36 |
| Fuentes | mart.order_fact core.order_seller |
| Método e hipótesis cuando aplica | H0 Δ media=0; H1 Δ≠0. Diferencia de medias e IC95% por bootstrap de grupos comprador con semilla y ≥2000 réplicas, sensitivity mono con clusters vendedor o covarianza doble si tamaños lo permiten. Welch solo si independencia defendible. Reportar tamaños, selección y brazos. Holm en familia predefinida de estratos; reportar p ajustados más efecto. |
| Visual | Forest plot con IC/efecto y cobertura |
| Evidencia esperada | Efecto en puntos, IC, n y sensibilidad |
| Límite | No causal, sesgo de respuesta y confusión |
| Criterio de éxito | No estimar si falta brazo, pocos clusters o n<30 por brazo para análisis principal |

## M11-Q02 · Central · Fase 07

**¿Persisten asociaciones al ajustar por covariables observables?**

| Campo | Contrato |
|---|---|
| Decisión | Distinguir composición de pedido de asociación bruta |
| Población, grano y filtros | Pedido mono con score y covariables válidas, estratos y grupos predeclarados |
| Indicadores | KPI-05,KPI-26,KPI-36,KPI-47 |
| Fuentes | mart.order_fact mart.item core.order_seller |
| Método e hipótesis cuando aplica | Modelo lineal explicativo score~late+log1p(item_total)+mes+UF+seller group con errores cluster comprador y sensibilidad vendedor. Revisar residuos, varianza, colinealidad, soporte y separación. Alternativa logit ordinal con odds proporcionales si se sostiene, análisis robusto/mediano. No usar variables posteriores como covariables sin justificar. |
| Visual | Coeficientes con IC y diagnóstico |
| Evidencia esperada | Contraste H0 beta_late=0 frente a ≠0, supuestos, completitud |
| Límite | Ajuste observacional, confusión residual |
| Criterio de éxito | Especificación versionada, control de replicación y diagnóstico del estimador |

## M11-Q03 · Exploratoria · Fase 07

**¿Cómo cambian conclusiones por selección, valores faltantes y comparaciones múltiples?**

| Campo | Contrato |
|---|---|
| Decisión | Priorizar confirmaciones y evitar exagerar evidencia |
| Población, grano y filtros | Granos por pregunta, agrupamiento comprador, vendedor o pedido para reseñas |
| Indicadores | KPI-08,KPI-24,KPI-27,KPI-36 |
| Fuentes | mart.order_fact mart.review |
| Método e hipótesis cuando aplica | Comparar elegibles y no respondentes por covariables. Sensibilidad a última/primera/media, tramos válidos y muestras, pruebas jerárquicas. Holm para familia confirmatoria; FDR Benjamini-Hochberg separado en exploratoria y cautela por dependencia. Informar diferencias en puntos y rangos de IC. |
| Visual | Tabla de robustez y diferencias de cobertura |
| Evidencia esperada | Especificación, familias, comparabilidad e incertidumbre |
| Límite | Respuesta no aleatoria; no imputar puntuaciones sin supuestos |
| Criterio de éxito | Afirmación dependiente de regla o muestra se etiqueta no robusta |

## M12-Q01 · Central · Fase 08

**¿Qué acciones de revisión se justifican con evidencia y coste de ejecución?**

| Campo | Contrato |
|---|---|
| Decisión | Priorizar recomendaciones y peticiones de información a 30/90/180 días |
| Población, grano y filtros | Hallazgos versionados de M01–11, base elegible y registro de acciones |
| Indicadores | KPI-05,KPI-07,KPI-08,KPI-34,KPI-37 |
| Fuentes | No se agrega una vista de datos. Consumo de hallazgos versionados y registro de acción. |
| Método e hipótesis cuando aplica | Plantilla acción: ID, hallazgo, evidencia, población, mecanismo hipotético, responsable, horizonte, impacto y esfuerzo 1–3 rubricados, KPI base y seguimiento, dependencia, criterio de descarte. Impacto potencial por cantidad de procesos y evidencia; esfuerzo por dependencias y volumen manual. |
| Visual | Matriz impacto-esfuerzo con tabla de acciones |
| Evidencia esperada | Evidencia, plazos, responsable hipotético y regla de validación |
| Límite | No compromiso de Olist ni impacto comprobado |
| Criterio de éxito | Cada recomendación enlaza hallazgo reproducible y KPI |

## M12-Q02 · Exploratoria · Fase 08

**¿Qué pasaría bajo supuestos explícitos de mejora o deterioro?**

| Campo | Contrato |
|---|---|
| Decisión | Elegir qué medir antes de invertir recursos |
| Población, grano y filtros | Escenario alterando parámetro único o rangos bajos/altos sobre cohorte fija |
| Indicadores | KPI-02,KPI-05,KPI-07,KPI-30,KPI-37,KPI-39 |
| Fuentes | Resultados aprobados de fases 04–07, sin datos de origen adicionales en v0.2. |
| Método e hipótesis cuando aplica | Hoja de supuestos, multiplicadores y sensibilidad, scenario_id, propietario y criterios de verificación antes de ejecutar. Separar contexto y observación. |
| Visual | Tabla de escenarios con bandas |
| Evidencia esperada | Rangos de entrada, ecuación y condición de validez |
| Límite | No afirmar beneficios ni extrapolación causal |
| Criterio de éxito | Sin línea base fiable, N/D; supuestos marcados hipotéticos |
