# WORK_EXECUTION_05 — Logística, experiencia y vendedores

Proyecto: **Olist Business Analytics 360°** · Perfil central: Data Analyst

Entrada: v0.4_VALIDATED del propietario. Salida: v0.5 candidata, no aprobada por el propietario. Este documento se ejecuta bajo WORK_EXECUTION_05_06.md, que fija las condiciones comunes y el punto de control obligatorio.

## 1. Alcance y fuentes vinculantes

Implementar exclusivamente M04 Logistics Analytics, M05 Customer Experience y M06 Seller Performance. Consultar PROJECT_MASTER.md, KPI_CATALOG.md, DATA_DICTIONARY.md, docs/phase02/{BUSINESS_QUESTIONS,POPULATIONS,TRANSFORMATION_SPEC,ISSUE_TREATMENT,TRACEABILITY}.md y los CSV de contratos de Fase 02; revisar las migraciones, reglas y diagnósticos de Fase 03 y la API semántica src/analytics de Fase 04. No redefinir contratos por comodidad. Si hay contradicción, documentar evidencia y resolver explícitamente o bloquear la métrica afectada. Mantener el maestro intacto. Los IDs de abajo se han extraído de questions.csv y tests.csv de la candidata v0.4, que deberán contrastarse con el snapshot autorizado real.

Nueve preguntas, 18 KPIs asociados (13 nuevos respecto de los 19 de Fase 04, 5 reutilizados) según el diseño. Implementar los KPIs nuevos y probar los reutilizados en su contexto; no duplicar definiciones. No desarrollar M07–M12 en esta fase, salvo interfaces neutras que no adelanten análisis futuros.

| Pregunta | KPIs asociados | Resultado exigido |
|---|---|---|
| M04-Q01 | 24, 11 | Tiempo y cobertura por tramo |
| M04-Q02 | 05, 25, 47 | Retraso y sensibilidad día/hora |
| M04-Q03 | 02, 24, 31, 32 | Distancia, flete y logística |
| M05-Q01 | 08, 26, 27, 49 | Cobertura y distribución de reviews por grano |
| M05-Q02 | 05, 08, 26, 36 | Brecha descriptiva de score por retraso |
| M05-Q03 | 08, 27, 49 | Temas de comentarios en portugués |
| M06-Q01 | 01, 12, 15, 28 | Actividad y concentración de vendedores |
| M06-Q02 | 28, 35, 47 | Scorecard explicable y sensibilidad |
| M06-Q03 | 05, 26, 28, 35, 47 | Efecto descriptivo del grano mono/multivendedor |

## 2. Poblaciones, capa semántica y filtros

Usar CO-01: compra civil en [2017-02-01,2018-09-01), 19 meses comparables, y modo diagnóstico explícito para bordes o estados alternativos. No afirmar completitud de mercado. O/D/L/GEO/STAT según POPULATIONS.md; delivered es estado registrado, no prueba de fecha disponible. Las ventanas son semiabiertas. Usar el reloj de datos aprobado sin inventar zona horaria. Mantener BRL, céntimos exactos y los flags de calidad de Fase 03. Distinguir N/D, cero, cobertura insuficiente y supresión de privacidad. Etiquetar toda variante de población.

Extender la capa SQL/Python y el servicio semántico de v0.4 sin romper su API, configuración, comportamiento de filtros, tipos de resultados ni pruebas. Usar parámetros SQL, contratos por ID, consultas con granos controlados y transacciones REPEATABLE READ READ ONLY para análisis. Reutilizar core/mart conforme a su grano y reglas; justificar cualquier nueva consulta sobre core en lugar de mart. No unir crudos de ítems, pagos y reseñas en una misma suma. Mantener métricas de línea separadas de las métricas por pedido asociado (semijoin o DISTINCT). Con filtros de vendedor/categoría mostrar si el resultado se refiere a líneas o pedidos asociados y no reasignar todo el GMV, flete, score o pago al vendedor filtrado. Bloquear combinaciones incompatibles y probarlas. Mantener como mínimo el umbral de privacidad de v0.4 (10 contribuyentes, o el superior que exija el contrato); evaluar reconstrucción por complementos y filtros, no considerar k suficiente por sí solo.

## 3. M04 — Logistics Analytics

### M04-Q01 · Tiempos y cuellos de botella

Aplicar TR-09 por pareja de eventos, no invalidar toda la cadena por una fecha defectuosa. Aprobación (compra→aprobación) en estados approved/invoiced/processing/shipped/delivered; preparación proxy (aprobación→transportista) en shipped/delivered; tránsito y entrega total en delivered, con los pares válidos definidos por contrato. Exigir orden cronológico por tramo. No usar shipping_limit_date como evento real. Separar ausencia esperable, incoherencia, fechas nulas y duraciones cero. Mostrar población, N válido, exclusiones por motivo y cobertura de cada tramo; cuantiles p50/p90 en horas, además de p25/p75/p95 si aportan valor, distribución y estratos mes/UF/estado/mono-multi con N suficiente. No sumar medianas de tramos para deducir duración total. Identificar dónde investigar, no atribuir automáticamente causas. Reconciliar delivered sin fecha y las anomalías históricas de cronología.

### M04-Q02 · Cumplimiento de promesa

Principal: late_by_day (fecha de entrega posterior al día prometido), en L con compra≤entrega y promesa calendario≥compra. Comparar late_by_timestamp sobre la misma población con ambos flags válidos: N día, N hora, D conjunto, diferencia en puntos porcentuales y tabla de discrepancias; informar precisión de promesas y zona desconocida. Mostrar entregas tempranas/en fecha/tardías, magnitud de retraso condicionada a elegibles, cobertura y exclusiones; segmentar por mes, UF comprador y mono/multivendedor. KPI-47 es tasa de retraso asociada a monovendedor pese al nombre contractual; presentar cumplimiento complementario solo con la misma D. No reinterpretar como SLA contractual real ni extrapolar a pedidos no entregados. Probar entrega el mismo día a las 08:00/15:00, nulos, fechas invertidas y límite de ventana.

### M04-Q03 · Distancia y flete

Usar referencias CEP de Fase 03, ceros a la izquierda, enlace como máximo 1:1, calidad de ambas puntas y Haversine aprobado. Separar cobertura de coincidencia y cobertura usable por lado/UF, y cobertura a nivel de ítem. No eliminar líneas con distancia N/D ni sus importes. Definir franjas versionadas con límites inequívocos, incluir cero, extremo y desconocido; presentar N, flete observado, cuantiles y distancia p50/p90. Para duraciones a grano pedido, usar monovendedor y consolidación según contrato; multi solo descriptivo a nivel ítem, sin duplicar métricas por pedido. Contrastar cobertura por región/periodo, selección de casos usables y sensibilidad de franjas. Flete cobrado no es coste real, Haversine no es recorrido ni distancia de carretera. La sensibilidad exhaustiva de representantes CEP corresponde a M09 en Fase 06.

## 4. M05 — Customer Experience

### M05-Q01 · Cobertura y puntuación

Aplicar TR-11: identidad compuesta (review_id,order_id), score válido 1–5 independiente de fechas, selección principal por pedido de última respuesta elegible (answered_at DESC, created_at DESC, review_id ASC en orden de bytes), con fechas válidas y respuesta≥creación. Sensibilidades primera respuesta y media de todas las elegibles. No descartar el score individual válido por fecha inválida cuando el KPI está a grano reseña. Reconciliar pedidos D, pedidos con review_rows>0, pedidos con score elegible, reseñas, puntuaciones y marcas título/mensaje/alguno tras trim. Reportar distribución 1–5 por pedido y reseña, medias con denominadores, fracciones de puntuaciones bajas como descriptivo derivado (definir umbral), cobertura por mes/UF/retraso/estado en poblaciones claramente diferenciadas. No imputar satisfacción a no respondedores, ni equiparar ausencia de comentario a satisfacción. NPS no observable.

### M05-Q02 · Retraso y valoración

Comparar grupos tardío/no tardío en STAT con score por pedido válido y mismo filtro; brecha descriptiva tardío menos no tardío (KPI-36), N1/D1 y N0/D0, distribución y cobertura de respuesta sobre todos los L elegibles de cada brazo. Mostrar estratos mes/UF/mono-multi y, cuando proceda, categoría asociada, mínimos y grupos no estimables; separar falta de review y score inválido. Si falta un brazo, N/D. No presentar correlación como efecto causal; señalar selección, confusión y dependencia de compradores/vendedores. Los intervalos inferenciales de M11-Q01 y el análisis estadístico avanzado corresponden a Fase 07; dejar especificado su enlace sin declararlos realizados.

### M05-Q03 · Comentarios en portugués: protocolo y puerta de privacidad

Antes de acceder al texto, revisar permisos y política TR-17. El login normal de analista no debe recibir acceso general a stg.reviews. Si procede y está autorizado el procesamiento local restringido, aislarlo en una rutina offline sobre los CSV originales o un contexto separado de lectura mínima, sin enviar textos a servicios externos, APIs o modelos remotos. No registrar texto bruto, IDs, coordenadas ni muestras individuales en logs, evidencias, repositorio o ZIP. No ampliar privilegios de olist_analyst ni PUBLIC para evitar un bloqueo.

Diseñar y, si permitido, ejecutar muestreo local determinista estratificado por retraso, score y mes, con semilla y cobertura. Tokenización portugués, normalización, stopwords versionadas, unigramas/bigramas y TF-IDF; explicar unidad, negación (p. ej. não), ortografía, texto vacío, exclusión de datos identificables, vocabulario y errores. Definir temas con protocolo de codificación, soporte mínimo de documentos y revisión de términos sensibles; no publicar términos raros ni citas. Contrastar estabilidad a semillas/muestra/stopwords/umbrales. Mostrar solo agregados revisados y autorizados; no asumir que frecuencia de término equivale a frecuencia real de incidencia o sentimiento. El contrato exige dos revisores y Kappa: preparar código, rúbrica, instrucciones y hoja local vacía para revisión humana independiente. No fingir revisores ni acuerdo; si no existen revisores reales o aprobación de privacidad, marcar esa parte NOT_RUN/BLOCKED, y no exportar agregados textuales no aprobados. Entregar evidencia no sensible del estado y cobertura de marcas de presencia; no sustituir el análisis por datos inventados. Aplicar puerta de continuidad del protocolo conjunto.

## 5. M06 — Seller Performance

### M06-Q01 · Actividad, valor y concentración

Medir ítems/unidades, GMV de mercancía atribuible por línea, pedidos asociados distintos, actividad mensual/meses activos y concentración con universo explícito y orden determinista. Reutilizar KPI-01/12/15 con su significado aprobado. Suma de GMV por vendedor (incluido desconocido si procede) debe conservar el total de líneas elegibles; suma de pedidos asociados por vendedor no es total de pedidos únicos. No atribuir el valor completo de una cesta o sus pagos a todos los participantes. Segmentación por escala y actividad descriptivas; documentar umbrales y sensibilidad. No llamar ingresos, beneficio o cuota de mercado a GMV. Comparar mes/UF/categoría con cobertura.

### M06-Q02 · Scorecard

Solo pedidos monovendedor D, KPI-35 score válido y KPI-47 retraso con sus denominadores propios. Score S=100×[0,5×(1−late_rate)+0,5×(mean_score−1)/4]. Exigir mínimo 30 scores válidos y 30 promesas elegibles; si falta uno, N/D con motivo. Volumen como contexto, no componente del score. Probar pesos 30/70, 50/50 y 70/30 y mínimos 20/30/50 (ambos componentes); mostrar cobertura, componentes, variación/rangos y estabilidad de grupos. Mantener escala [0,100], resolver empates de forma determinista. Mostrar incertidumbre descriptiva y tamaños de muestra; no inventar un ranking público de vendedores, sanciones automáticas o causalidad. Si se ofrecen bandas de calidad, versionar cortes, justificar y evaluar sensibilidad; no convertir el score en probabilidad. Métricas individuales solo en entorno privado autorizado; ZIP con distribuciones y agregados revisados, sin IDs.

### M06-Q03 · Mono/multivendedor

Definir recuento por pares distintos pedido-vendedor y conservar pedidos sin vendedor como grupo aparte. Reconciliar grupos, mostrar GMV/flete a grano ítem y tasas de retraso/score a grano pedido. Sensibilidad de pedidos asociados N:M con etiquetas y total DISTINCT. No repartir review, retraso ni pago entre vendedores en grupos multi; el resultado individual principal solo mono. Probar dos vendedores con varias líneas, ausencia de ítems y filtro por categoría.

## 6. Pruebas y evidencia independiente

Ejecutar TK-05, TK-08, TK-24, TK-25, TK-26, TK-27, TK-28, TK-31, TK-32, TK-35, TK-36, TK-47, TK-49 (13 controles del plan de Fase 05) por ID y sus casos exactos de tests.csv; revalidar TK-01/02/11/12/15 reutilizados. Añadir controles de elegibilidad por tramo, exactitud de céntimos, universo y reconciliación mono/multi, empate de reviews, scorecard y mínimos, privacidad de texto y permisos, filtros inválidos, determinismo, ausencia de fan-out, cobertura y N/D. Fixtures aislados, no alterar la base real. Pruebas sobre PostgreSQL real y cálculos independientes sobre CSV sin reutilizar funciones/SQL productivos: por mes y estado, tiempos por par, retrasos día/hora, cobertura y elección de reviews, pares vendedor-pedido, importes, scorecard y distancias/CEP en grupos representativos, indicando universo y alcance. Verificar todas las particiones centrales, no solo el total. Enteros/céntimos exactos, tolerancias absolutas justificadas para flotantes y percentiles; nunca aprobar por redondeo de porcentajes. Contrastar selección y conteos de texto en privado si autorizado, sin exportar material individual.

## 7. Entregables y aceptación

Añadir docs/phase05/{WORK_EXECUTION_05,METHODOLOGY,METRIC_IMPLEMENTATION,TRACEABILITY,LOCAL_RUN,INTEGRATION}.md, configuración versionada, SQL, funciones, CLI, dependencias fijadas, pruebas, manifiesto histórico de v0.4_VALIDATED; reports/phase05/{executive_report,technical_analysis,test_report,learning_guide}.md y resultados reproducibles con índice y hallazgos por pregunta. Incluir protocolo de texto y estado de revisión. Documentar decisiones/alternativas, cobertura, riesgos, tiempos y tamaño de resultados; guía didáctica con SQL, ejercicios, interpretación y entrevista. Aplicar requisitos comunes del protocolo 05_06.

| ID | Criterio |
|---|---|
| P05-01 | Línea base exacta, PostgreSQL, integridad, regresión y release verificable. |
| P05-02 | 18 KPIs asociados, capa reusable, contratos, filtros y granularidad. |
| P05-03 | M04: tramos, retrasos, flete/distancia y cobertura. |
| P05-04 | M05: reviews y brecha descriptiva; texto con privacidad y validación cualitativa explícitas. |
| P05-05 | M06: escala, scorecard, mínimos/sensibilidad y atribución mono/multi. |
| P05-06 | 13 TK propios, regresiones de compartidos, pruebas adicionales, CSV independiente, permisos y determinismo. |
| P05-07 | Nueve preguntas con evidencia, limitaciones y recomendaciones verificables. |
| P05-08 | Informes, aprendizaje, integración y snapshot completo reproducible. |

Cerrar v0.5 con estado real de cada criterio; congelar ZIP y SHA antes de iniciar Fase 06. No declarar PASS global si queda una parte pendiente. No hacer push ni tag remoto. Continuar solo con la puerta especificada en WORK_EXECUTION_05_06.md.
