# Catálogo funcional de indicadores · v0.2

El contrato mantiene los identificadores KPI-01 a KPI-09 y concreta su semántica. Los indicadores se diseñaron para la futura implementación y se enlazan a reglas, preguntas y pruebas. El CSV [kpis.csv](docs/phase02/contracts/kpis.csv) es la representación verificable. El [borrador v0.1](docs/phase02/KPI_PHASE01_DRAFT.md) conserva el punto de partida.

## Reglas comunes

- **Resultado y denominadores.** Cada resultado lleva `metric_id`, `metric_version`, `release_key`, ventana y fecha de atribución, filtros aplicados, unidad, valor, n, numerador/denominador cuando la métrica sea un ratio, exclusiones, estado de cobertura, advertencias y fuente. Si no hay denominador válido, no hay cobertura, el filtro es incompatible o el dato no está disponible, se muestra **N/D** con el motivo. El cero solo se muestra si existe una población observable y el cálculo da cero. Si un agregado monetario carece de observaciones válidas es N/D. Un conteo cero con alcance de observación elegible sí es cero observado. `D=1` en suma/conteo señala que no hay división y debe reportarse n de registros subyacentes. Fórmulas en escala proporción; formatear porcentajes al presentar.
- **Población y cortes.** Las claves O, D, U, P, L, B, RFM, RET, CMP, BASK, ACQ, H, F, GEO, STAT, STR y EXT se definen en [COBERTURA](docs/phase02/POPULATIONS.md), incluidas fecha, estado, horizonte y límites. KPI-14 compara meses aptos con filtros iguales. En el resto, la comparación temporal se aplica solo entre ventanas elegibles de la misma longitud/grano. Comparar cohortes de horizonte fijo y RFM con versión/corte etiquetados.
- **Filtros.** **C** = periodo de compra y estado solo si la población lo admite, y UF del comprador mediante pedido. Si la vista de línea no tiene UF, resolver con una clave de pedido única. **S** = vendedor/categoría/producto en grano ítem, y UF de vendedor si aplica. **A** = asociación EXISTS etiquetada cuando el visual la permite; monocriterio vendedor para KPI-35/47. **PAY** = método en línea de pago. **G** = atributos de comprador observados en sus pedidos, sin dirección fija. **COH** = cohortes/periodo consistente, sin truncar composición. **MKT** = origen, página y periodo de contacto, grano lead. **FUP** = cohorte de acuerdo, horizonte único, vínculo y filtros ya especificados. **GEO** = UF y lado de origen. **STR** = estado de acción e horizonte. Un selector incompatible no modifica silenciosamente ningún indicador. RFM se calcula sobre población fija y filtros de visualización posteriores, según M02-Q02.
- **Confidencialidad y mínimos.** Para consumo compartible o exportación, cada celda necesita al menos 10 contribuyentes distintos al grano sensible (comprador cuando pueda observarse, pedido/lead/seller según conjunto, documentar). Si faltan suficientes identidades válidas, aplicar supresión y revisar subtotales y filtros que permitan inferir recuentos por diferencia. N/D por supresión es distinto de cero; evitar mostrar n exacto de celdas suprimidas. También se cumplen mínimos específicos de robustez, como n ≥30 en scorecard por métrica y mínimos de cesta. Ver [privacidad](THIRD_PARTY_NOTICES.md).
- **Cálculo.** La unidad publicable y los estados de elegibilidad están en cada contrato. Céntimos exactos en invariantes; para cuantiles continuos usar interpolación lineal o `percentile_cont` con la misma definición entre SQL/Python. Aplicar PK de cada grano, `DISTINCT` solo cuando se declara semánticamente y sin deduplicar hechos legítimos. Los estados de fase y pruebas se consultan en el [plan](docs/phase02/TEST_PLAN.md).

## Indicadores

| ID | Indicador | Población y filtros | Unidad y grano | Disponibilidad |
|---|---|---|---|---|
| KPI-01 | GMV de mercancía observada | D · C,S | BRL · ítem → grupo temporal y comercial | CALCULABLE |
| KPI-02 | Flete observado | D · C,S | BRL · ítem → grupo de ítems | CALCULABLE |
| KPI-03 | Pagos registrados | P · C,PAY | BRL · línea de pago → método/periodo | CALCULABLE |
| KPI-04 | Ticket medio de pedido | U · C | BRL/pedido · pedido → periodo/UF | CALCULABLE |
| KPI-05 | Entrega después de promesa por día | L · C,A | proporción · pedido → periodo/UF | CALCULABLE |
| KPI-06 | Recompra observada | B · C,G | proporción · comprador × ventana → cohortes/grupo | CALCULABLE |
| KPI-07 | Conversión comercial observada | H · MKT | proporción · lead × horizonte → contacto/canal | CALCULABLE |
| KPI-08 | Cobertura de valoración | D · C,A | proporción · pedido → periodo/UF | CALCULABLE |
| KPI-09 | Tiempo hasta primera actividad tras acuerdo | F · FUP | días · acuerdo × horizonte → cohorte de acuerdo | CALCULABLE |
| KPI-10 | Pedidos por estado observado | O · C,A | pedidos · pedido → estado y periodo | CALCULABLE |
| KPI-11 | Pedidos entregados | D · C,A | pedidos · pedido → fecha compra/UF | CALCULABLE |
| KPI-12 | Unidades observadas | D · C,S | unidades observadas · ítem → producto/vendedor/periodo | PROXY |
| KPI-13 | Precio más flete por pedido | U · C | BRL · pedido → periodo/UF | CALCULABLE |
| KPI-14 | Variación mensual e interanual | CMP · C,S si KPI padre permite | proporción · mes → par de meses | CALCULABLE |
| KPI-15 | Concentración de mercancía | D · C,S | proporción · ítem → grupos y ventana | CALCULABLE |
| KPI-16 | Compradores distintos observados | B · C,G | compradores · pedido → comprador/grupo | CALCULABLE |
| KPI-17 | RFM observado | RFM · G sin filtro regional/local de composición | días, pedidos, BRL · comprador × referencia → segmento | CALCULABLE |
| KPI-18 | Retención observada por cohorte | RET · COH | proporción · comprador/cohorte × mes relativo → cohorte | CALCULABLE |
| KPI-19 | Gasto histórico | B y U · C,G | BRL, BRL/comprador · pedido → comprador/grupo | CALCULABLE |
| KPI-20 | Clase ABC de producto | D · C,S sobre mart.item si corta vendedor/categoría | clase A/B/C y proporción · producto → periodo y universo fijo | CALCULABLE |
| KPI-21 | Soporte de cesta | BASK · COH | proporción · pedido-basket → par de producto | CALCULABLE |
| KPI-22 | Confianza de cesta | BASK · COH | proporción · pedido-basket → par dirigido | CALCULABLE |
| KPI-23 | Lift de cesta | BASK · COH | razón · pedido-basket → par de productos | CALCULABLE |
| KPI-24 | Duración logística válida | L · C,A | horas · pedido × tramo → periodo/UF | CALCULABLE |
| KPI-25 | Sensibilidad de retraso a hora | L · C,A | proporción y puntos porcentuales · pedido → periodo/UF | CALCULABLE |
| KPI-26 | Puntuación por pedido | D · C,A | puntos y proporción · pedido → periodo/UF | CALCULABLE |
| KPI-27 | Puntuación por reseña | D · C sin filtro vendedor/categoría | puntos y proporción · reseña → periodo compra/estado | CALCULABLE |
| KPI-28 | Actividad y valor atribuible a vendedor | D · C,S | unidades, pedidos, BRL · ítem/par vendedor-pedido → vendedor | CALCULABLE |
| KPI-29 | Ciclo de acuerdos observados | ACQ · MKT,rol disponible | días civiles · acuerdo/lead → cohorte/canal o rol | CALCULABLE |
| KPI-30 | Actividad postacuerdo en horizonte h | F · FUP | proporción · acuerdo × h → cohorte de acuerdo | CALCULABLE |
| KPI-31 | Cobertura de referencia geográfica | GEO · GEO UF/lado, sin ventana de ventas | proporción · cliente de pedido o vendedor → UF/lado | CALCULABLE |
| KPI-32 | Distancia geodésica aproximada | D · C,S | km · ítem → UF vendedor/comprador | PROXY |
| KPI-33 | Cuotas y medios de pago | P · C,PAY | líneas y proporción · línea → método/cuota/periodo | CALCULABLE |
| KPI-34 | Cobertura y diferencias de reconciliación | O · C | proporción y pedidos · pedido → periodo/estado | CALCULABLE |
| KPI-35 | Puntuación asociada a vendedor único | D · C,A solo vendedor | puntos · pedido monovendedor → vendedor | PROXY |
| KPI-36 | Brecha de valoración por retraso | STAT · C y estratos predefinidos | puntos e IC · pedido → dos grupos en ventana | CALCULABLE |
| KPI-37 | Avance de iniciativas | STR · STR horizonte/estado | proporción · acción × fecha → cartera | REQUIERE_DATOS_EXTERNOS |
| KPI-38 | CAC | EXT · ninguno | BRL/vendedor · cohorte y canal → ventana | NO_ESTIMABLE |
| KPI-39 | ROI comercial | EXT · ninguno | proporción · programa → ventana | NO_ESTIMABLE |
| KPI-40 | ROAS | EXT · ninguno | razón · campaña → ventana | NO_ESTIMABLE |
| KPI-41 | Beneficio y margen | EXT · ninguno | BRL y proporción · entidad → periodo contable | NO_ESTIMABLE |
| KPI-42 | Comisiones de Olist | EXT · ninguno | BRL · liquidación → periodo | NO_ESTIMABLE |
| KPI-43 | Cuota de mercado | EXT · ninguno | proporción · mercado × territorio → periodo | NO_ESTIMABLE |
| KPI-44 | Abandono definitivo | EXT · ninguno | proporción · comprador → cohorte/periodo | NO_ESTIMABLE |
| KPI-45 | Devoluciones registradas | EXT · ninguno | proporción · pedido → periodo de población | NO_ESTIMABLE |
| KPI-46 | Leads de contacto observados | ACQ · MKT | leads · lead → cohorte/canal | CALCULABLE |
| KPI-47 | Cumplimiento asociado a vendedor único | L · C,A solo vendedor | proporción · pedido monovendedor → vendedor | PROXY |
| KPI-48 | Precio medio por unidad observada | D · C,S | BRL/unidad · ítem → producto/categoría/vendedor/periodo | PROXY |
| KPI-49 | Presencia de comentario | D · C sin vendedor/categoría | proporción · reseña → periodo de compra | CALCULABLE |

### KPI-01 · GMV de mercancía observada

¿Cuál es el valor de mercancía en ítems entregados?

- **Cálculo.** SUM(price) sobre líneas con price >= 0; N=SUM(price), D=1 si hay líneas válidas
- **Unidad y grano.** BRL. ítem → grupo temporal y comercial.
- **Población, corte y filtros.** D. C,S.
- **Exclusiones, nulos, ceros y clave.** Price nulo/negativo fuera del numerador; cero válido; PK ítem.
- **Fuente y consulta.** mart.item:price,status,purchase_on,seller_id,category_code,buyer_state. `metrics.kpi_01 (función futura sobre los campos declarados)`.
- **Prueba.** TK-01. Un ítem válido de valor 0 da 0; sin válido N/D.
- **Límite y responsable lógico.** No es ingreso de Olist. Ventas.
- **Preguntas.** M01-Q01,M01-Q02,M01-Q03,M03-Q01,M06-Q01,M10-Q01.

### KPI-02 · Flete observado

¿Qué flete consta para los ítems?

- **Cálculo.** SUM(freight_value) con freight_value >= 0; N=suma, D=1 con líneas válidas
- **Unidad y grano.** BRL. ítem → grupo de ítems.
- **Población, corte y filtros.** D. C,S.
- **Exclusiones, nulos, ceros y clave.** Sin flete conocido N/D; cero se conserva; PK ítem.
- **Fuente y consulta.** mart.item:freight_value,status,purchase_on,seller_id,category_code. `metrics.kpi_02 (función futura sobre los campos declarados)`.
- **Prueba.** TK-02. Flete cero permanece en suma y cobertura.
- **Límite y responsable lógico.** No estima costes logísticos. Finanzas.
- **Preguntas.** M01-Q01,M01-Q03,M04-Q03,M09-Q02,M10-Q01,M10-Q03,M12-Q02.

### KPI-03 · Pagos registrados

¿Cuánto está registrado por método en pagos elegibles?

- **Cálculo.** SUM(payment_value) por método si >= 0; N=suma, D=1 con líneas válidas
- **Unidad y grano.** BRL. línea de pago → método/periodo.
- **Población, corte y filtros.** P. C,PAY.
- **Exclusiones, nulos, ceros y clave.** Nulos/negativos fuera del total comercial, positivos y cero presentes; clave compuesta.
- **Fuente y consulta.** mart.payment:payment_value,payment_type,status,purchase_on. `metrics.kpi_03 (función futura sobre los campos declarados)`.
- **Prueba.** TK-03. Dos pagos del mismo pedido se suman una vez tras filtrar método.
- **Límite y responsable lógico.** Compra es fecha proxy; no ingreso ni reembolso. Finanzas.
- **Preguntas.** M10-Q01,M10-Q02.

### KPI-04 · Ticket medio de pedido

¿Cuál es el importe medio de pedidos con ítems y flete completos?

- **Cálculo.** SUM(item_total_brl) / COUNT(order_id) de U; N=total, D=pedidos U
- **Unidad y grano.** BRL/pedido. pedido → periodo/UF.
- **Población, corte y filtros.** U. C.
- **Exclusiones, nulos, ceros y clave.** Requerir >=1 ítem y cada price/freight presente no negativo; no añadir pedido sin ítems al denominador.
- **Fuente y consulta.** mart.order_fact:item_total_brl,order_id,status,purchase_on;mart.item:price,freight_value. `metrics.kpi_04 (función futura sobre los campos declarados)`.
- **Prueba.** TK-04. Un pedido completo y otro sin ítems: D=1.
- **Límite y responsable lógico.** Representa cesta completa entregada. Ventas.
- **Preguntas.** M01-Q02.

### KPI-05 · Entrega después de promesa por día

¿Qué proporción de entregas válidas supera el día prometido?

- **Cálculo.** COUNT(late_by_day IS TRUE)/COUNT(late_by_day IS NOT NULL)
- **Unidad y grano.** proporción. pedido → periodo/UF.
- **Población, corte y filtros.** L. C,A.
- **Exclusiones, nulos, ceros y clave.** Nulos fuera de N y D; misma compra y cronología de TR-09.
- **Fuente y consulta.** mart.order_fact:late_by_day,status,purchase_on,buyer_state. `metrics.kpi_05 (función futura sobre los campos declarados)`.
- **Prueba.** TK-05. Entrega el día estimado a las 15h no entra en N.
- **Límite y responsable lógico.** Promesa histórica de precisión de día, zona no confirmada. Logística.
- **Preguntas.** M04-Q02,M05-Q02,M06-Q03,M11-Q01,M11-Q02,M12-Q01,M12-Q02.

### KPI-06 · Recompra observada

¿Qué proporción de compradores observados repitió?

- **Cálculo.** COUNT(buyer_id con COUNT pedidos D >=2)/COUNT(buyer_id con >=1)
- **Unidad y grano.** proporción. comprador × ventana → cohortes/grupo.
- **Población, corte y filtros.** B. C,G.
- **Exclusiones, nulos, ceros y clave.** Excluir buyer_id desconocido; contar pedidos distintos; mismo horizonte.
- **Fuente y consulta.** mart.order_fact:buyer_id,order_id,purchase_on,status. `metrics.kpi_06 (función futura sobre los campos declarados)`.
- **Prueba.** TK-06. Dos customer_id con misma identidad cuentan un comprador.
- **Límite y responsable lógico.** Repetición dentro de ventana, no abandono. Clientes.
- **Preguntas.** M02-Q01.

### KPI-07 · Conversión comercial observada

¿Qué proporción de leads elegibles tiene acuerdo válido en h días?

- **Cálculo.** N=COUNT leads con contact <= DATE(won_at) < contact+h; D=COUNT leads elegibles en H, incluidos sin acuerdo
- **Unidad y grano.** proporción. lead × horizonte → contacto/canal.
- **Población, corte y filtros.** H. MKT.
- **Exclusiones, nulos, ceros y clave.** Excluir acuerdo invertido o sin fecha del denominador como registro conocido inválido y mostrarlo aparte; sin acuerdo en muestra sigue en D.
- **Fuente y consulta.** mart.lead:mql_id,first_contact_on,won_at,deal_timing_state,origin,landing_page_id. `metrics.kpi_07 (función futura sobre los campos declarados)`.
- **Prueba.** TK-07. Acuerdo exactamente en día h excluido de N; lead sin acuerdo válido permanece D.
- **Límite y responsable lógico.** Conversión observada, sin causalidad ni resultado final. Marketing.
- **Preguntas.** M07-Q01,M07-Q02,M08-Q01,M12-Q01,M12-Q02.

### KPI-08 · Cobertura de valoración

¿Cuántos pedidos elegibles tienen al menos una reseña registrada?

- **Cálculo.** N=COUNT pedidos con review_rows>0; D=COUNT pedidos D
- **Unidad y grano.** proporción. pedido → periodo/UF.
- **Población, corte y filtros.** D. C,A.
- **Exclusiones, nulos, ceros y clave.** NULL review_rows indica ausencia de respuesta registrada; D incluye todos los pedidos D.
- **Fuente y consulta.** mart.order_fact:review_rows,order_id,status,purchase_on,buyer_state. `metrics.kpi_08 (función futura sobre los campos declarados)`.
- **Prueba.** TK-08. Dos reseñas para un pedido incrementan N una vez.
- **Límite y responsable lógico.** Respuesta sesgada y posible validez de score distinta. Experiencia.
- **Preguntas.** M05-Q01,M05-Q02,M05-Q03,M11-Q01,M11-Q03,M12-Q01.

### KPI-09 · Tiempo hasta primera actividad tras acuerdo

¿Cuánto tarda la primera actividad observada desde el acuerdo?

- **Cálculo.** p50(first_activity_offset_days) donde >=0; N=distribución, D=acuerdos con evento en el horizonte
- **Unidad y grano.** días. acuerdo × horizonte → cohorte de acuerdo.
- **Población, corte y filtros.** F. FUP.
- **Exclusiones, nulos, ceros y clave.** Acuerdo enlazado con cero eventos queda fuera de distribución y se reporta con KPI-30.
- **Fuente y consulta.** mart.deal_followup:first_activity_offset_days,eligible_window,link_state,won_at,horizon_days. `metrics.kpi_09 (función futura sobre los campos declarados)`.
- **Prueba.** TK-09. Actividad exactamente al cierre no entra; contrato compara h fijo.
- **Límite y responsable lógico.** Condicionado a tener actividad y a la muestra. Inteligencia comercial.
- **Preguntas.** M08-Q02.

### KPI-10 · Pedidos por estado observado

¿Cuántas cabeceras tiene cada estado?

- **Cálculo.** N=COUNT(order_id) por status; D=1 para conteo
- **Unidad y grano.** pedidos. pedido → estado y periodo.
- **Población, corte y filtros.** O. C,A.
- **Exclusiones, nulos, ceros y clave.** PK pedido; con filtro A, EXISTS ítem y etiqueta asociados; mes sin cobertura N/D en comparación.
- **Fuente y consulta.** mart.order_fact:order_id,status,purchase_on,buyer_state. `metrics.kpi_10 (función futura sobre los campos declarados)`.
- **Prueba.** TK-10. Dos ítems elegibles en un pedido cuentan un pedido.
- **Límite y responsable lógico.** Estado final observado, no transición histórica. Ventas.
- **Preguntas.** M01-Q01.

### KPI-11 · Pedidos entregados

¿Cuántos pedidos se registraron como entregados?

- **Cálculo.** N=COUNT(order_id) WHERE status='delivered'; D=1
- **Unidad y grano.** pedidos. pedido → fecha compra/UF.
- **Población, corte y filtros.** D. C,A.
- **Exclusiones, nulos, ceros y clave.** No impone fecha real de entrega; filtros A dan pedidos asociados.
- **Fuente y consulta.** mart.order_fact:order_id,status,purchase_on. `metrics.kpi_11 (función futura sobre los campos declarados)`.
- **Prueba.** TK-11. Delivered sin fecha real cuenta para estado.
- **Límite y responsable lógico.** Completar por compra, no entregas en fecha real. Ventas.
- **Preguntas.** M01-Q01,M04-Q01.

### KPI-12 · Unidades observadas

¿Cuántos ítems entregados se registraron?

- **Cálculo.** N=COUNT(*) de ítems únicos; D=1
- **Unidad y grano.** unidades observadas. ítem → producto/vendedor/periodo.
- **Población, corte y filtros.** D. C,S.
- **Exclusiones, nulos, ceros y clave.** Cada línea representa una unidad operativa; sin corregir precio faltante ni duplicar por pago.
- **Fuente y consulta.** mart.item:order_id,order_item_id,status,purchase_on,product_id,seller_id. `metrics.kpi_12 (función futura sobre los campos declarados)`.
- **Prueba.** TK-12. Dos líneas de mismo producto suman 2; id repetido se detecta.
- **Límite y responsable lógico.** No hay cantidad explícita en fuente. Producto.
- **Preguntas.** M01-Q01,M01-Q02,M03-Q01,M03-Q03,M06-Q01.

### KPI-13 · Precio más flete por pedido

¿Cuál es el importe observado de la cesta entregada?

- **Cálculo.** N=SUM(item_total_brl) sobre U; D=1
- **Unidad y grano.** BRL. pedido → periodo/UF.
- **Población, corte y filtros.** U. C.
- **Exclusiones, nulos, ceros y clave.** Cesta completa no negativa; un pedido sin valores completos no contribuye; cobertura visible.
- **Fuente y consulta.** mart.order_fact:item_total_brl,order_id,status,purchase_on;mart.item:price,freight_value. `metrics.kpi_13 (función futura sobre los campos declarados)`.
- **Prueba.** TK-13. Precio 100 y flete 0 produce 100; flete NULL excluye pedido.
- **Límite y responsable lógico.** Definición de cesta, no de pago. Finanzas.
- **Preguntas.** M10-Q01,M10-Q03.

### KPI-14 · Variación mensual e interanual

¿Cómo cambia una métrica compatible entre meses?

- **Cálculo.** N=m_t - m_ref; D=m_ref; MoM ref=t-1 mes; YoY ref=t-12 meses
- **Unidad y grano.** proporción. mes → par de meses.
- **Población, corte y filtros.** CMP. C,S si KPI padre permite.
- **Exclusiones, nulos, ceros y clave.** Ambos meses aptos y filtros idénticos. D<=0 o valor no disponible → N/D; no anualizar.
- **Fuente y consulta.** mart.coverage_month:month_start,comparison_ready;mart.item:price;mart.order_fact:order_id. `metrics.kpi_14 (función futura sobre los campos declarados)`.
- **Prueba.** TK-14. Un mes limítrofe con dato no apto no produce variación.
- **Límite y responsable lógico.** Estacionalidad limitada por ventana. Ventas.
- **Preguntas.** M01-Q01,M03-Q03.

### KPI-15 · Concentración de mercancía

¿Qué parte del GMV se concentra en los k primeros grupos?

- **Cálculo.** SUM GMV de k grupos ordenados por SUM(price) DESC, clave ASC / GMV elegible en universo de grupos
- **Unidad y grano.** proporción. ítem → grupos y ventana.
- **Población, corte y filtros.** D. C,S.
- **Exclusiones, nulos, ceros y clave.** Mismo universo de grupos, sin redondear para orden. Grupo desconocido visible si permitido; si no, indicar cobertura.
- **Fuente y consulta.** mart.item:price,seller_id,category_code,buyer_state,purchase_on,status. `metrics.kpi_15 (función futura sobre los campos declarados)`.
- **Prueba.** TK-15. Dos GMV empatados se ordenan por clave tras agrupar.
- **Límite y responsable lógico.** Composición muestral, no cuota de mercado. Ventas.
- **Preguntas.** M01-Q02,M01-Q03,M06-Q01.

### KPI-16 · Compradores distintos observados

¿Cuántos compradores aparecen en la ventana?

- **Cálculo.** N=COUNT(DISTINCT buyer_id); D=1
- **Unidad y grano.** compradores. pedido → comprador/grupo.
- **Población, corte y filtros.** B. C,G.
- **Exclusiones, nulos, ceros y clave.** Excluir identidad NULL. Un comprador puede aparecer en varias UF de compra y periodos.
- **Fuente y consulta.** mart.order_fact:buyer_id,order_id,purchase_on,status,buyer_state. `metrics.kpi_16 (función futura sobre los campos declarados)`.
- **Prueba.** TK-16. Mismo comprador dos meses, total de ambos = 1 con DISTINCT.
- **Límite y responsable lógico.** No sumar distintivos entre grupos. Clientes.
- **Preguntas.** M01-Q03,M02-Q01,M02-Q02,M02-Q03,M09-Q01.

### KPI-17 · RFM observado

¿Cómo segmentar compradores por recencia, frecuencia y gasto registrado?

- **Cálculo.** R=ref_day-MAX(purchase_on), F=COUNT DISTINCT pedidos de B, M=SUM(item_total_brl) de U por comprador; N=R/F/M; D=pedidos o grupos según componente
- **Unidad y grano.** días, pedidos, BRL. comprador × referencia → segmento.
- **Población, corte y filtros.** RFM. G sin filtro regional/local de composición.
- **Exclusiones, nulos, ceros y clave.** M sin compra completa N/D; scoring igual a empates y no resegmentar en filtro; reglas RFM en preguntas.
- **Fuente y consulta.** mart.buyer_day:buyer_id,purchase_on,orders,priced_orders,historical_spend_brl. `metrics.kpi_17 (función futura sobre los campos declarados)`.
- **Prueba.** TK-17. Dos compradores con F igual reciben mismo score F.
- **Límite y responsable lógico.** Segmentación histórica, no predicción. Clientes.
- **Preguntas.** M02-Q02.

### KPI-18 · Retención observada por cohorte

¿Qué parte de una cohorte vuelve a comprar en el mes k?

- **Cálculo.** N=compradores de cohorte con >=1 compra D en mes k; D=compradores de cohorte con mes k completamente observable
- **Unidad y grano.** proporción. comprador/cohorte × mes relativo → cohorte.
- **Población, corte y filtros.** RET. COH.
- **Exclusiones, nulos, ceros y clave.** Cohorte desde primera compra observada en calendario CO-01; censurado N/D; k=0 muestra base, no retención posterior.
- **Fuente y consulta.** mart.buyer_day:buyer_id,purchase_on,orders;mart.coverage_month:month_start,comparison_ready. `metrics.kpi_18 (función futura sobre los campos declarados)`.
- **Prueba.** TK-18. Cohorte sin mes k completo no recibe 0%.
- **Límite y responsable lógico.** Primera compra observada puede tener historial anterior. Clientes.
- **Preguntas.** M02-Q03.

### KPI-19 · Gasto histórico

¿Qué importe de cesta completa consta por comprador?

- **Cálculo.** N=SUM(item_total_brl) sobre U con buyer_id; D=1 para suma o cantidad de compradores U si se presenta media
- **Unidad y grano.** BRL, BRL/comprador. pedido → comprador/grupo.
- **Población, corte y filtros.** B y U. C,G.
- **Exclusiones, nulos, ceros y clave.** Sin órdenes valoradas, gasto N/D. Mostrar proporción de órdenes completas.
- **Fuente y consulta.** mart.order_fact:buyer_id,item_total_brl,purchase_on,status;mart.item:price,freight_value. `metrics.kpi_19 (función futura sobre los campos declarados)`.
- **Prueba.** TK-19. Un comprador con dos pedidos completos suma ambos.
- **Límite y responsable lógico.** Gasto histórico observado, no CLV futuro. Clientes.
- **Preguntas.** M02-Q01,M02-Q02.

### KPI-20 · Clase ABC de producto

¿Qué referencias explican la mayor parte del GMV?

- **Cálculo.** Orden por GMV descendente; acumulado anterior/GMV total <=0,8 A; >0,8 y <=0,95 B; >0,95 C; N=GMV previo, D=GMV total
- **Unidad y grano.** clase A/B/C y proporción. producto → periodo y universo fijo.
- **Población, corte y filtros.** D. C,S sobre mart.item si corta vendedor/categoría.
- **Exclusiones, nulos, ceros y clave.** Usar clave ascendente para visual; empate de GMV comparte clase usando acumulado anterior del bloque; total<=0 N/D.
- **Fuente y consulta.** mart.product_day:product_id,purchase_on,gmv_brl. `metrics.kpi_20 (función futura sobre los campos declarados)`.
- **Prueba.** TK-20. Producto que cruza primer límite permanece en bloque previo; empate no se divide.
- **Límite y responsable lógico.** Umbrales de segmentación, no margen. Producto.
- **Preguntas.** M03-Q01.

### KPI-21 · Soporte de cesta

¿Con qué frecuencia aparece el par A,B?

- **Cálculo.** N=count pedidos distintos con ambos productos; D=count pedidos elegibles con al menos un ítem válido; soporte=N/D
- **Unidad y grano.** proporción. pedido-basket → par de producto.
- **Población, corte y filtros.** BASK. COH.
- **Exclusiones, nulos, ceros y clave.** Producto repetido en pedido se convierte en presencia; cestas unitarias están en D; mínimos en M03-Q02.
- **Fuente y consulta.** mart.item:order_id,product_id,status,purchase_on. `metrics.kpi_21 (función futura sobre los campos declarados)`.
- **Prueba.** TK-21. A,A,B genera una coocurrencia A,B.
- **Límite y responsable lógico.** No comparar filtros que truncan la cesta. Producto.
- **Preguntas.** M03-Q02.

### KPI-22 · Confianza de cesta

¿Qué proporción de cestas con A incluye B?

- **Cálculo.** N=count pedidos con A y B; D=count con A
- **Unidad y grano.** proporción. pedido-basket → par dirigido.
- **Población, corte y filtros.** BASK. COH.
- **Exclusiones, nulos, ceros y clave.** Misma población de KPI-21; sin A N/D; mínimos de exposición.
- **Fuente y consulta.** mart.item:order_id,product_id,status,purchase_on. `metrics.kpi_22 (función futura sobre los campos declarados)`.
- **Prueba.** TK-22. A→B y B→A pueden diferir.
- **Límite y responsable lógico.** Uso descriptivo y direccional. Producto.
- **Preguntas.** M03-Q02.

### KPI-23 · Lift de cesta

¿Cuánto supera la coocurrencia al supuesto de independencia?

- **Cálculo.** N=confianza A→B; D=count pedidos con B/count pedidos cesta; lift=N/D
- **Unidad y grano.** razón. pedido-basket → par de productos.
- **Población, corte y filtros.** BASK. COH.
- **Exclusiones, nulos, ceros y clave.** Prevalencia de B positiva y mínimos de M03-Q02; cada par una vez en cálculo.
- **Fuente y consulta.** mart.item:order_id,product_id,status,purchase_on. `metrics.kpi_23 (función futura sobre los campos declarados)`.
- **Prueba.** TK-23. Independencia exacta da lift=1.
- **Límite y responsable lógico.** Frecuencias pequeñas pueden inflar lift. Producto.
- **Preguntas.** M03-Q02.

### KPI-24 · Duración logística válida

¿Cuánto dura cada tramo por separado?

- **Cálculo.** p50 y p90 de segundos de cada tramo elegible / 3600; N=distribución, D=pares válidos de ese tramo
- **Unidad y grano.** horas. pedido × tramo → periodo/UF.
- **Población, corte y filtros.** L. C,A.
- **Exclusiones, nulos, ceros y clave.** Usar TR-09 por tramo; cero válido con timestamps iguales; nulo jamás 0.
- **Fuente y consulta.** mart.order_fact:approval_seconds,preparation_seconds,transit_seconds,delivery_seconds,order_quality_flags. `metrics.kpi_24 (función futura sobre los campos declarados)`.
- **Prueba.** TK-24. Transportista anterior a aprobación invalida preparación, entrega total puede seguir elegible.
- **Límite y responsable lógico.** Preparación es proxy hasta transportista. Logística.
- **Preguntas.** M04-Q01,M04-Q03,M09-Q02,M11-Q03.

### KPI-25 · Sensibilidad de retraso a hora

¿Qué cambia si se utiliza timestamp de promesa?

- **Cálculo.** N1=COUNT(late_by_timestamp=true), N2=COUNT(late_by_day=true), D=count pares conjuntos; publicar N1/D y (N1-N2)/D
- **Unidad y grano.** proporción y puntos porcentuales. pedido → periodo/UF.
- **Población, corte y filtros.** L. C,A.
- **Exclusiones, nulos, ceros y clave.** Mismo denominador y exclusiones de KPI-05; si falta un indicador no comparar.
- **Fuente y consulta.** mart.order_fact:late_by_timestamp,late_by_day,purchase_on,status. `metrics.kpi_25 (función futura sobre los campos declarados)`.
- **Prueba.** TK-25. Medianoche a entrega 08h mismo día cuenta diferencia.
- **Límite y responsable lógico.** Variante, no reemplaza indicador principal. Logística.
- **Preguntas.** M04-Q02.

### KPI-26 · Puntuación por pedido

¿Cómo se distribuye la puntuación de una reseña representativa por pedido?

- **Cálculo.** N=SUM(order_review_score) o frecuencia de score s; D=count scores de pedido válidos
- **Unidad y grano.** puntos y proporción. pedido → periodo/UF.
- **Población, corte y filtros.** D. C,A.
- **Exclusiones, nulos, ceros y clave.** TR-11 elige una última reseña válida; media sensibilidad en misma cohorte cuando posible.
- **Fuente y consulta.** mart.order_fact:order_review_score,review_alt_first,review_alt_mean,order_id. `metrics.kpi_26 (función futura sobre los campos declarados)`.
- **Prueba.** TK-26. Dos reseñas con timestamp empatado resuelven por ID en orden de bytes.
- **Límite y responsable lógico.** Experiencia del pedido; sesgo de respuesta. Experiencia.
- **Preguntas.** M05-Q01,M05-Q02,M06-Q03,M11-Q01,M11-Q02.

### KPI-27 · Puntuación por reseña

¿Cómo se distribuyen todas las puntuaciones válidas?

- **Cálculo.** N=SUM(review_score) o frecuencia por s; D=COUNT(score_valid=true)
- **Unidad y grano.** puntos y proporción. reseña → periodo compra/estado.
- **Población, corte y filtros.** D. C sin filtro vendedor/categoría.
- **Exclusiones, nulos, ceros y clave.** PK compuesta; mismo review_id en pedidos distintos se conserva; sin score válido N/D.
- **Fuente y consulta.** mart.review:review_score,score_valid,review_id,order_id,purchase_on,status. `metrics.kpi_27 (función futura sobre los campos declarados)`.
- **Prueba.** TK-27. Dos reseñas válidas por pedido aportan dos observaciones.
- **Límite y responsable lógico.** La dependencia por pedido debe tratarse en inferencia. Experiencia.
- **Preguntas.** M05-Q01,M05-Q03,M11-Q03.

### KPI-28 · Actividad y valor atribuible a vendedor

¿Qué volumen de ítems y pedidos asociados registra un vendedor?

- **Cálculo.** N1=COUNT ítems D; N2=COUNT DISTINCT order_id asociado; N3=SUM(price>=0); D=1 por métrica
- **Unidad y grano.** unidades, pedidos, BRL. ítem/par vendedor-pedido → vendedor.
- **Población, corte y filtros.** D. C,S.
- **Exclusiones, nulos, ceros y clave.** Recalcular asociados si filtro de ítem. Totales entre vendedores por DISTINCT y no suma.
- **Fuente y consulta.** mart.item:seller_id,order_id,order_item_id,price,status,purchase_on;mart.seller_day:associated_orders,item_rows,gmv_brl. `metrics.kpi_28 (función futura sobre los campos declarados)`.
- **Prueba.** TK-28. Dos vendedores del mismo pedido: uno asociado a cada uno, total 1.
- **Límite y responsable lógico.** Ninguna asignación de pago o de resultado de pedido a ítem. Vendedores.
- **Preguntas.** M06-Q01,M06-Q02,M06-Q03,M08-Q02,M09-Q01.

### KPI-29 · Ciclo de acuerdos observados

¿Cuántos días pasan entre contacto y acuerdo registrado?

- **Cálculo.** p50 y p90 de cycle_days válidos; N=distribución de días, D=acuerdos válidos
- **Unidad y grano.** días civiles. acuerdo/lead → cohorte/canal o rol.
- **Población, corte y filtros.** ACQ. MKT,rol disponible.
- **Exclusiones, nulos, ceros y clave.** Excluir fechas invertidas y nulos, mismo día =0; usar corte de acuerdos definido.
- **Fuente y consulta.** mart.lead:cycle_days,first_contact_on,won_at,mql_id;core.deal:sdr_id,sr_id. `metrics.kpi_29 (función futura sobre los campos declarados)`.
- **Prueba.** TK-29. Contacto mismo día que acuerdo cuenta cero días.
- **Límite y responsable lógico.** No compara productividad ni ciclo de todos los leads. Inteligencia comercial.
- **Preguntas.** M07-Q02,M08-Q01.

### KPI-30 · Actividad postacuerdo en horizonte h

¿Qué proporción de acuerdos enlazados elegibles tiene compras observadas?

- **Cálculo.** N=COUNT(post_order_count>0); D=COUNT(link_state='linked' AND eligible_window) para h
- **Unidad y grano.** proporción. acuerdo × h → cohorte de acuerdo.
- **Población, corte y filtros.** F. FUP.
- **Exclusiones, nulos, ceros y clave.** No enlazado/incompleto N/D en tasa principal y visibles en cobertura; h=30/60/90 independientes.
- **Fuente y consulta.** mart.deal_followup:post_order_count,eligible_window,link_state,won_at,horizon_days. `metrics.kpi_30 (función futura sobre los campos declarados)`.
- **Prueba.** TK-30. Enlazado elegible con conteo cero queda en D, no N.
- **Límite y responsable lógico.** Actividad observada, no estado real del vendedor. Inteligencia comercial.
- **Preguntas.** M08-Q02,M12-Q02.

### KPI-31 · Cobertura de referencia geográfica

¿Qué parte de cada población puede georreferenciarse?

- **Cálculo.** N1=SUM(prefix_matched), N2=SUM(usable_matched), D=SUM(population) por lado/UF
- **Unidad y grano.** proporción. cliente de pedido o vendedor → UF/lado.
- **Población, corte y filtros.** GEO. GEO UF/lado, sin ventana de ventas.
- **Exclusiones, nulos, ceros y clave.** Desconocido permanece visible; nunca sumar lados como una sola población.
- **Fuente y consulta.** mart.geo_coverage:source_side,state_display,prefix_matched,usable_matched,population. `metrics.kpi_31 (función futura sobre los campos declarados)`.
- **Prueba.** TK-31. CEP cubierto sin calidad aporta a N1, no N2.
- **Límite y responsable lógico.** Registro de cliente no es comprador único. Geo.
- **Preguntas.** M04-Q03,M09-Q01,M09-Q02.

### KPI-32 · Distancia geodésica aproximada

¿Qué distancia separa referencias usables de vendedor y comprador?

- **Cálculo.** p50 y p90 de cep_distance_km por ítem elegible, junto con cobertura; N=distribución, D=ítems con pares usables
- **Unidad y grano.** km. ítem → UF vendedor/comprador.
- **Población, corte y filtros.** D. C,S.
- **Exclusiones, nulos, ceros y clave.** Excluir UF sin comprobar por defecto, nulos y débil calidad; no imputar CEP; mostrar ponderación por ítem.
- **Fuente y consulta.** mart.item:cep_distance_km,distance_state,order_item_id,status,purchase_on. `metrics.kpi_32 (función futura sobre los campos declarados)`.
- **Prueba.** TK-32. CEP sin referencia mantiene ítem e importe, sin distancia.
- **Límite y responsable lógico.** Distancia de centros aproximados, no recorrido ni domicilio. Geo.
- **Preguntas.** M04-Q03,M09-Q02.

### KPI-33 · Cuotas y medios de pago

¿Cómo se distribuyen medios y cuotas registradas?

- **Cálculo.** N1=COUNT línea por método, D1=líneas de pago P incluidas; N2=COUNT cuotas k>0 por método, D2=líneas con cuotas positivas de ese método
- **Unidad y grano.** líneas y proporción. línea → método/cuota/periodo.
- **Población, corte y filtros.** P. C,PAY.
- **Exclusiones, nulos, ceros y clave.** Cuota cero/nula fuera de D2, contar por separado. Método NULL en rótulo desconocido; selector método redefine universo y etiqueta.
- **Fuente y consulta.** mart.payment:payment_type,payment_installments,payment_value,status,purchase_on. `metrics.kpi_33 (función futura sobre los campos declarados)`.
- **Prueba.** TK-33. Dos líneas en un pedido cuentan dos líneas.
- **Límite y responsable lógico.** Cuotas declaradas, sin coste financiero. Finanzas.
- **Preguntas.** M10-Q02.

### KPI-34 · Cobertura y diferencias de reconciliación

¿Cuántos pedidos concilian y cuántos difieren?

- **Cálculo.** N1=COUNT(reconciliation_state='outside_one_cent'), D1=COUNT estados comparable; N2=COUNT por estado, D2=COUNT cabeceras O
- **Unidad y grano.** proporción y pedidos. pedido → periodo/estado.
- **Población, corte y filtros.** O. C.
- **Exclusiones, nulos, ceros y clave.** Usar TR-12. Cero es importe válido; una fuente ausente conserva estado sin delta.
- **Fuente y consulta.** mart.order_fact:reconciliation_state,payment_delta_brl,item_total_brl,payment_total_brl,status,purchase_on. `metrics.kpi_34 (función futura sobre los campos declarados)`.
- **Prueba.** TK-34. Delta exactamente ±0,01 está en one_cent, no N1.
- **Límite y responsable lógico.** Sin inferir descuentos, reembolsos o causa. Finanzas.
- **Preguntas.** M10-Q01,M12-Q01.

### KPI-35 · Puntuación asociada a vendedor único

¿Qué puntuación se observa en pedidos monovendedor?

- **Cálculo.** N=SUM(order_review_score) y D=count scores válidos de pedidos D con seller_count=1 del vendedor
- **Unidad y grano.** puntos. pedido monovendedor → vendedor.
- **Población, corte y filtros.** D. C,A solo vendedor.
- **Exclusiones, nulos, ceros y clave.** D<30 N/D analítico. Todos los pedidos multi se explican aparte.
- **Fuente y consulta.** mart.order_fact:order_review_score,seller_count,order_id;mart.seller_day:mono_review_score_sum,mono_review_count. `metrics.kpi_35 (función futura sobre los campos declarados)`.
- **Prueba.** TK-35. Un pedido de dos vendedores no se asigna a cada uno.
- **Límite y responsable lógico.** Asociación, afectada por selección y logística externa. Vendedores.
- **Preguntas.** M06-Q02,M06-Q03.

### KPI-36 · Brecha de valoración por retraso

¿Qué diferencia en puntuación se asocia a llegar después de promesa?

- **Cálculo.** N1=sum score en late_by_day=true, D1=count; N0 y D0 igual en false; efecto=N1/D1-N0/D0, IC definido en M11-Q01
- **Unidad y grano.** puntos e IC. pedido → dos grupos en ventana.
- **Población, corte y filtros.** STAT. C y estratos predefinidos.
- **Exclusiones, nulos, ceros y clave.** Exigir ambos indicadores; D por brazo>=30 provisional; agrupar dependencia según pregunta.
- **Fuente y consulta.** mart.order_fact:late_by_day,order_review_score,buyer_id,seller_count,purchase_on. `metrics.kpi_36 (función futura sobre los campos declarados)`.
- **Prueba.** TK-36. Sin brazo no retrasado no se estima.
- **Límite y responsable lógico.** Asociación descriptiva, sesgo de reseña. Estadística.
- **Preguntas.** M05-Q02,M11-Q01,M11-Q02,M11-Q03.

### KPI-37 · Avance de iniciativas

¿Qué proporción de acciones revisables tiene evidencia y seguimiento vigente?

- **Cálculo.** N=acciones revisables con línea base y evidencia verificadas a fecha de revisión; D=acciones aprobadas revisables al corte
- **Unidad y grano.** proporción. acción × fecha → cartera.
- **Población, corte y filtros.** STR. STR horizonte/estado.
- **Exclusiones, nulos, ceros y clave.** Sin cartera activa N/D; ID acción único; escenario no cuenta como revisión ejecutada.
- **Fuente y consulta.** Registro de estrategia fase 08 (sin vista de fuente histórica). `metrics.kpi_37 (función futura sobre los campos declarados)`.
- **Prueba.** TK-37. Dos borradores sin aprobación no forman D.
- **Límite y responsable lógico.** Métrica futura de ejecución, no impacto demostrado. Estrategia.
- **Preguntas.** M12-Q01,M12-Q02.

### KPI-38 · CAC

¿Cuánto cuesta adquirir un vendedor elegible?

- **Cálculo.** N=coste de captación atribuible; D=nuevos vendedores elegibles, definidos con trazas y cierre
- **Unidad y grano.** BRL/vendedor. cohorte y canal → ventana.
- **Población, corte y filtros.** EXT. ninguno.
- **Exclusiones, nulos, ceros y clave.** No imputar coste cero ni aceptar denominador sin atribución.
- **Fuente y consulta.** Ausente: inversión y definición/cierre de adquisiciones. `N/D sin fuente; contrato de no estimabilidad`.
- **Prueba.** TK-38. Sin inversión observable → N/D.
- **Límite y responsable lógico.** No basta con leads publicados. Marketing.
- **Preguntas.** M07-Q01.

### KPI-39 · ROI comercial

¿Qué retorno neto se asocia con la inversión?

- **Cálculo.** N=beneficio incremental atribuible menos inversión; D=inversión observable positiva
- **Unidad y grano.** proporción. programa → ventana.
- **Población, corte y filtros.** EXT. ninguno.
- **Exclusiones, nulos, ceros y clave.** N/D por falta de base y contrafactual/atribución.
- **Fuente y consulta.** Ausente: beneficio incremental e inversión. `N/D sin fuente; contrato de no estimabilidad`.
- **Prueba.** TK-39. Un pago registrado no entra como beneficio incremental.
- **Límite y responsable lógico.** Faltan inversión y resultado incremental. Finanzas.
- **Preguntas.** M10-Q03,M12-Q02.

### KPI-40 · ROAS

¿Qué ingresos atribuibles produce publicidad?

- **Cálculo.** N=ingresos atribuibles a publicidad; D=gasto publicitario
- **Unidad y grano.** razón. campaña → ventana.
- **Población, corte y filtros.** EXT. ninguno.
- **Exclusiones, nulos, ceros y clave.** Sin trazas no asignar venta al canal del lead.
- **Fuente y consulta.** Ausente: gasto, exposición y atribución de ingresos. `N/D sin fuente; contrato de no estimabilidad`.
- **Prueba.** TK-40. Coincidencia seller_id sola no habilita numerador.
- **Límite y responsable lógico.** Modelo de atribución pendiente. Marketing.
- **Preguntas.** M07-Q01.

### KPI-41 · Beneficio y margen

¿Qué resultado económico queda tras costes?

- **Cálculo.** N=ingresos netos de entidad menos costes atribuibles; margen=N/ingresos netos positivos
- **Unidad y grano.** BRL y proporción. entidad → periodo contable.
- **Población, corte y filtros.** EXT. ninguno.
- **Exclusiones, nulos, ceros y clave.** N/D; importes de ítems/pagos no sustituyen cuentas.
- **Fuente y consulta.** Ausente: liquidaciones, costes, impuestos y devoluciones. `N/D sin fuente; contrato de no estimabilidad`.
- **Prueba.** TK-41. Flete observado no equivale a coste.
- **Límite y responsable lógico.** Sin contabilidad aplicable. Finanzas.
- **Preguntas.** M10-Q02,M10-Q03.

### KPI-42 · Comisiones de Olist

¿Qué comisiones se devengaron?

- **Cálculo.** N=SUM(comisión neta del libro de liquidación); D=1
- **Unidad y grano.** BRL. liquidación → periodo.
- **Población, corte y filtros.** EXT. ninguno.
- **Exclusiones, nulos, ceros y clave.** Sin fuente de comisión no inferir desde deltas.
- **Fuente y consulta.** Ausente: contrato, liquidación y ajustes. `N/D sin fuente; contrato de no estimabilidad`.
- **Prueba.** TK-42. Pago menos precio y flete no estima comisión.
- **Límite y responsable lógico.** Desconocida la contabilidad contractual. Finanzas.
- **Preguntas.** M10-Q01.

### KPI-43 · Cuota de mercado

¿Qué participación representa la actividad observada?

- **Cálculo.** N=actividad Olist de universo comparable; D=actividad total del mercado con misma unidad/ventana
- **Unidad y grano.** proporción. mercado × territorio → periodo.
- **Población, corte y filtros.** EXT. ninguno.
- **Exclusiones, nulos, ceros y clave.** N/D frente a fuentes no comparables.
- **Fuente y consulta.** Ausente: universo de mercado e integridad de actividad Olist. `N/D sin fuente; contrato de no estimabilidad`.
- **Prueba.** TK-43. Datos nacionales con unidad distinta no sirven como D.
- **Límite y responsable lógico.** Muestra limitada. Geo.
- **Preguntas.** M09-Q01.

### KPI-44 · Abandono definitivo

¿Qué compradores han dejado de comprar de forma definitiva?

- **Cálculo.** N=clientes con evento definitivo y elegibles; D=clientes observados a riesgo en ventana completa
- **Unidad y grano.** proporción. comprador → cohorte/periodo.
- **Población, corte y filtros.** EXT. ninguno.
- **Exclusiones, nulos, ceros y clave.** La ausencia en el extracto se trata como censura o falta de compra observada.
- **Fuente y consulta.** Ausente: evento definitivo y observación posterior suficiente. `N/D sin fuente; contrato de no estimabilidad`.
- **Prueba.** TK-44. Cliente sin compra al corte no acredita abandono.
- **Límite y responsable lógico.** KPI-18 mide retención observada. Clientes.
- **Preguntas.** M02-Q03.

### KPI-45 · Devoluciones registradas

¿Qué parte de los pedidos se devolvió?

- **Cálculo.** N=pedidos de población con evento de devolución verificable; D=pedidos elegibles de esa misma población
- **Unidad y grano.** proporción. pedido → periodo de población.
- **Población, corte y filtros.** EXT. ninguno.
- **Exclusiones, nulos, ceros y clave.** Sin eventos retorno N/D. canceled se informa por KPI-10.
- **Fuente y consulta.** Ausente: eventos y liquidación de devoluciones. `N/D sin fuente; contrato de no estimabilidad`.
- **Prueba.** TK-45. Un estado canceled no prueba devolución.
- **Límite y responsable lógico.** Estado de pedido y devolución son eventos distintos. Finanzas.
- **Preguntas.** M10-Q01.

### KPI-46 · Leads de contacto observados

¿Cuántos leads se observan por canal y página?

- **Cálculo.** N=COUNT DISTINCT mql_id por origin/página, D=1
- **Unidad y grano.** leads. lead → cohorte/canal.
- **Población, corte y filtros.** ACQ. MKT.
- **Exclusiones, nulos, ceros y clave.** Conservar origen desconocido como grupo. Si periodo muestreado vacío, separar falta de observación de ausencia real.
- **Fuente y consulta.** mart.lead:mql_id,origin,first_contact_on,landing_page_id. `metrics.kpi_46 (función futura sobre los campos declarados)`.
- **Prueba.** TK-46. Lead sin acuerdo igualmente se cuenta.
- **Límite y responsable lógico.** Muestra de MQL, no todo el tráfico. Marketing.
- **Preguntas.** M07-Q01,M07-Q02,M08-Q01.

### KPI-47 · Cumplimiento asociado a vendedor único

¿Qué proporción de pedidos monovendedor supera promesa?

- **Cálculo.** N=COUNT(late_by_day=true), D=COUNT(late_by_day no NULL) sobre pedidos monovendedor
- **Unidad y grano.** proporción. pedido monovendedor → vendedor.
- **Población, corte y filtros.** L. C,A solo vendedor.
- **Exclusiones, nulos, ceros y clave.** Usar D>=30 para scorecard y mostrar cobertura; multi separado.
- **Fuente y consulta.** mart.order_fact:late_by_day,seller_count,order_id;mart.seller_day:mono_late_count,mono_late_eligible. `metrics.kpi_47 (función futura sobre los campos declarados)`.
- **Prueba.** TK-47. Sin fecha válida no entra a D aunque delivered.
- **Límite y responsable lógico.** No atribuye retraso exclusivamente al vendedor. Vendedores.
- **Preguntas.** M04-Q02,M06-Q02,M06-Q03,M11-Q02.

### KPI-48 · Precio medio por unidad observada

¿Qué precio de ítem describe la mezcla por producto o segmento?

- **Cálculo.** N=SUM(price elegible), D=COUNT ítems con price elegible; también p50/p90 por grupo desde ítem
- **Unidad y grano.** BRL/unidad. ítem → producto/categoría/vendedor/periodo.
- **Población, corte y filtros.** D. C,S.
- **Exclusiones, nulos, ceros y clave.** Mismo universo de precios; cero válido, nulo/negativo excluido; un ítem cuenta una unidad proxy.
- **Fuente y consulta.** mart.item:price,product_id,category_code,seller_id,purchase_on,status. `metrics.kpi_48 (función futura sobre los campos declarados)`.
- **Prueba.** TK-48. Una línea sin precio no baja la media artificialmente.
- **Límite y responsable lógico.** Precio registrado por ítem, sin ajuste monetario de calidad. Producto.
- **Preguntas.** M01-Q02,M03-Q01,M03-Q03.

### KPI-49 · Presencia de comentario

¿Qué proporción de reseñas incorpora título o mensaje?

- **Cálculo.** N=COUNT(title_present OR message_present), D=COUNT reseñas de pedidos D; mostrar ambas marcas por separado
- **Unidad y grano.** proporción. reseña → periodo de compra.
- **Población, corte y filtros.** D. C sin vendedor/categoría.
- **Exclusiones, nulos, ceros y clave.** Texto solo espacios da false tras trim. Reseña sin comentario permanece en D.
- **Fuente y consulta.** mart.review:title_present,message_present,review_id,order_id,status,purchase_on. `metrics.kpi_49 (función futura sobre los campos declarados)`.
- **Prueba.** TK-49. Título presente sin mensaje cuenta una reseña con texto.
- **Límite y responsable lógico.** Presencia de texto no implica satisfacción. Experiencia.
- **Preguntas.** M05-Q01,M05-Q03.

## Estado de implementación · v0.3

Preparadas y verificadas las vistas base de los contratos de fase 02. Las reconciliaciones, coberturas y casos límite son diagnósticos de integridad. El cálculo de los 49 KPIs, módulos y conclusiones permanece para las fases autorizadas posteriores. [Implementación](reports/phase03/technical_implementation.md)

## Implementación Fase 04

La versión semántica 04.1 implementa KPI-01, 02, 04, 06, 10, 11, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 44 y 48. El catálogo de 49 ID conserva los contratos. KPI-44 proporciona N/D motivado y KPI-12/48 conservan su carácter de proxy. KPI-03 queda como control de filtro incompatible en esta fase. [Detalle](docs/phase04/METRIC_IMPLEMENTATION.md) · [Resultados con metadatos](reports/phase04/metrics.json)

## Implementación de logística, experiencia y vendedores

Versión 05.1 añade KPI-05, 08, 24, 25, 26, 27, 28, 31, 32, 35, 36, 47, 49. Cinco KPI históricos se reutilizan. Se preserva la acepción de retraso en KPI-47 y el carácter proxy. [Contratos](docs/phase05/METRIC_IMPLEMENTATION.md)

## Versión semántica 06.1

Implementa KPI-07, 09, 29, 30 y 46 y aplica N/D contractual a KPI-38/40/43. Reutiliza KPI-02/16/24/28/31/32 sin cambiar su fórmula. Los ejes de compra, adquisición, acuerdo y GEO son independientes. [Contratos](docs/phase06/METRIC_IMPLEMENTATION.md)

## Phase 07 coverage

Added KPI-03 observed payments, KPI-13 sum of complete delivered baskets, KPI-33 payment methods and installments, and KPI-34 reconciliation coverage and differences. KPI-39 ROI, KPI-41 profit and margin, KPI-42 commissions, and KPI-45 returns retain their approved non-estimability definitions. M10 and M11 reuse KPI-01, 02, 05, 08, 24, 26, 27, 36 and 47. See [coverage and questions](docs/phase07/TRACEABILITY.md).

## Phase 08 coverage

KPI-37 is implemented and retains REQUIERE_DATOS_EXTERNOS. The published value is
N/D with an empty denominator because there is no approved reviewable business
portfolio in the sources. The M12 contract reuses KPI-02, 05, 07, 08, 30 and 34.
KPI-39 retains its N/D under missing attributable returns and investment.
[Traceability](docs/phase08/TRACEABILITY.md).
