# WORK_EXECUTION_06 — Marketing, inteligencia comercial y geografía

Proyecto: **Olist Business Analytics 360°** · Perfil central: Data Analyst

Entrada: snapshot v0.5 candidata congelada tras la puerta de control del protocolo 05_06. Salida: v0.6 candidata. La autorización del desarrollo conjunto no equivale a aprobación independiente de v0.5 ni v0.6. Ejecutar este documento solo después de cumplir la puerta intermedia.

## 1. Alcance y fuentes vinculantes

Implementar exclusivamente M07 Marketing Analytics, M08 Sales Intelligence y M09 Geospatial Analytics. Leer PROJECT_MASTER.md, KPI_CATALOG.md, DATA_DICTIONARY.md, POPULATIONS.md, TRANSFORMATION_SPEC.md, ISSUE_TREATMENT.md y contratos questions/kpis/tests/objects de Fase 02; revisar reglas de Fase 03, evidencia de contacto/seguimiento/geografía y capa semántica de Fases 04–05. Mantener el maestro y contratos aprobados; resolver contradicciones explícitamente, no cambiar reglas para obtener resultados más atractivos. Los IDs se han extraído del diseño incluido en candidata v0.4; contrastar contra la base real. La fase incluye 6 preguntas y 14 KPIs asociados, 8 nuevos en el plan y 6 reutilizados. Los 3 KPIs externos nuevos (38,40,43) se implementan como N/D contractual, no como valores medidos.

| Pregunta | KPIs asociados | Resultado exigido |
|---|---|---|
| M07-Q01 | 46,07,38,40 | Captación por cohorte, canal y página, conversión observable |
| M07-Q02 | 07,29,46 | Sensibilidad de horizonte/corte y cobertura |
| M08-Q01 | 07,29,46 | Ciclo observado, perfil, rol y calidad de registros |
| M08-Q02 | 09,30,28 | Actividad postacuerdo en horizontes completos |
| M09-Q01 | 16,28,31,43 | Actividad territorial y cobertura por lado |
| M09-Q02 | 31,32,02,24 | Sensibilidad de representante CEP y distancia/flete |

## 2. Poblaciones, capa semántica y filtros

Conservar API y contratos de Fases 04–05, SQL parametrizado, transacciones REPEATABLE READ READ ONLY, acceso mínimo y resultados versionados. Usar CO-02 y CO-03, ACQ/H/F, GEO y CO-01 según POPULATIONS.md. Separar ejes de fecha: compra civil del pedido, día de contacto, fecha/hora de acuerdo y horizonte desde acuerdo. No usar filtro comercial de compra como si fuera fecha de captación. No mezclar UF del comprador y vendedor, ni su denominador con el de leads. Filtros de canal/origin/landing_page se aplican al lead; filtros de actividad y categoría solo donde el contrato los permita, con bloqueos explícitos. Semijoin/DISTINCT cuando proceda; no multiplicar actividad por acuerdos repetidos del mismo vendedor. Declarar qué métricas son por acuerdo y no aditivas por vendedor. Usar BRL exactos; mantener cero, negativo, NULL, N/D y suprimido por privacidad separados. Etiquetar cobertura y filtros de cada salida. El umbral mínimo de 10 contribuyentes de v0.4 se conserva o endurece por contrato; comprobar filtración por complementos.

## 3. M07 — Marketing Analytics

### M07-Q01 · Captación y conversión observada

Partir de 8.000 MQL y 842 acuerdos de la fuente auditada como totales históricos a reconciliar, no como numerador/denominador automáticamente comparable. Validar grano mql_id, relación lead→acuerdo, registros sin acuerdo y fechas inválidas, incluyendo desconocidos de canal/página. El universo descriptivo de contactos CO-02 es [2017-07-01,2018-06-01); junio 2017 solo diagnóstico de borde. Principal comparable: contactos [2018-01-01,2018-06-01), acuerdos observables antes de 2018-11-01 y horizonte 90 días con contact+h≤2018-11-01. H excluye acuerdos publicados conocidos inválidos de la población comparable; sin acuerdo registrado permanece en D cuando cumple elegibilidad. Un acuerdo válido cuenta cuando contact≤DATE(won_at)<contact+h. La misma fecha cuenta; en el cierre exacto no. Las reglas operan sobre mql_id distinto. Preservar el panel de exclusiones y la conciliación de todo lead. No dividir 842/8000 y presentarlo como conversión comparable.

Construir embudo observado por canal/origen, landing page, cohorte mensual y horizonte; conteos, N/D, tasa, madurez, inválidos, censura y ausencia de acuerdo observado. Exponer desconocidos y denominadores, con supresión de grupos pequeños y riesgo de reconstrucción; identificadores de páginas solo de forma agregada y anonimizada si no se ha aprobado su publicación. No llamar lead perdido a la ausencia de acuerdo; no asumir que estos registros representan todo el CRM, campañas o exposición. Medir volumen y tasas por grupo sin causalidad ni afirmar eficiencia publicitaria. CAC (KPI-38) y ROAS (KPI-40) quedan N/D con requisitos de inversión/costes, atribución y ventana; ROI publicitario real tampoco se estima. No inventar costes ni usar ingresos autodeclarados como retorno.

### M07-Q02 · Sensibilidad temporal

Comparar horizontes 30/60/90 con poblaciones dinámicas elegibles y, separadamente, población fija madura para los tres. Mostrar variación de D y N, curva acumulada de acuerdos observados para base común, exclusiones y ventanas de contacto. Analizar contactos 2017 como sensibilidad rotulada por truncamiento inicial y diciembre de 2017 por escasez de acuerdos. No convertir presencia de días en garantía de completitud CRM. Reproducir diagnósticos CO-02 de Fase 03, reportar bordes y sensibilidad a fecha de corte. Probar fecha de acuerdo anterior, mismo día, exactamente h, plazo no maduro, sin acuerdo y origen nulo. Comparaciones entre canales con igual horizonte y población explícita.

## 4. M08 — Sales Intelligence

### M08-Q01 · Ciclo y perfil observado

Ciclo en días civiles entre contacto y acuerdo válido y antes del corte de acuerdos (ACQ, no restringir implícitamente al horizonte de conversión H). Fecha anterior excluida, misma fecha=0. Mostrar p50/p90, distribución, N válido y cobertura por mes, perfil empresarial, segmento, lead_type y roles sdr_id/sr_id disponibles, con categorías reales del diccionario y faltantes explícitos. Conservar declared_revenue_state y distinguir cero, positivo, negativo y ausencia; ingresos declarados no equivalen a ventas observadas. No comparar productividad de comerciales sin exposición/asignación/cartera conocidas, no elaborar un ranking personal público ni suponer que un rol causa el tiempo de ciclo. Describir perfiles y calidad de datos en agregado, agrupar o seudonimizar códigos solo si aprobado; nunca identificar empresas o personas.

### M08-Q02 · Seguimiento tras acuerdo

Reconciliar los 842 acuerdos históricos y su vínculo seller_id: 380 con enlace a actividad de vendedor observada en la auditoría previa y 462 sin enlace, comprobar definición exacta contra core/mart. No confundir vínculo con venta posterior. Usar CO-03: won_at≥2017-02-01, won_at+h días≤2018-09-01 00:00:00, evento válido y vendedor enlazado; compras D en [won_at,won_at+h), grano par pedido-vendedor y actividad atribuida por línea. h=30/60/90; primer evento observado, actividad sí/no y volumen/GMV asociado a vendedor en ventana, sin atribución causal al acuerdo ni al canal. Separar link_state, censura, inválido y sin actividad registrada: enlazado y elegible sin actividad cuenta 0 en numerador y 1 en denominador; no enlazado o censurado queda N/D para tasa/actividad comparable. KPI-09 p50 de offset de primera actividad condicionado a evento observado; no rellenar offsets sin evento. Mostrar cobertura por cohorte, horizonte y atributos, y distribución condicionada. Repetir con corte prudente 2018-08-01 y último timestamp de compra observado como sensibilidad; base común madura para 30/60/90 y todos los estados como diagnóstico separado. Verificar límites exactos del intervalo y exclusión de actividad previa. No sumar GMV de múltiples acuerdos del mismo vendedor y llamarlo GMV global, ni duplicar ítems en joins. Informar multiplicidad y reglas para totales distintos. Priorizar solicitudes de datos faltantes; no etiquetar vendedores sin vínculo como inactivos.

## 5. M09 — Geospatial Analytics

### M09-Q01 · Distribución territorial y calidad de cobertura

Separar poblaciones GEO (registros de cliente/vendedor publicados, no cohortes temporales) y hechos comerciales D/B CO-01. UF de comprador y vendedor son dimensiones distintas; contar compradores persistentes por UF y total DISTINCT global, no sumar distintos entre UF. Mostrar actividad de vendedor y comprador, pedidos, unidades y GMV de líneas atribuibles, demanda observada y cobertura de CEP por lado/UF: coincidencia bruta, usable, sin referencia, referencia no usable, discordancias y UF desconocida. Conservar desconocidos en tablas, fuera de coropletas. No imputar población/demanda a partir del número de coordenadas. Reconciliar importes y cobertura de toda la población. No calcular cuota de mercado KPI-43 sin denominador de mercado compatible en unidad, tiempo y geografía; expresar N/D. No confundir concentración interna con cuota externa o potencial probado.

Producir coropletas agregadas por UF con texto alternativo/tablas, leyenda, N, unidad, paleta accesible y valores faltantes distinguidos de cero y supresión. Si se incorporan límites administrativos, registrar fuente/versión/licencia, coherencia geográfica, CRS y hash; preferir un recurso permitido reproducible localmente sin claves ni red en ejecución. No redistribuir un recurso sin derecho verificado; si no está disponible, marcar mapa BLOCKED/PARCIAL y entregar barras/tablas y procedimiento documentado sin inventar polígonos. No exportar coordenadas, mapas de puntos, direcciones ni celdas que permitan identificar registros; prohibir descarga de detalle en esta fase. Mantener umbrales de grupo y revisar diferencias por filtros. Los mapas no acreditan el recorrido real del envío.

### M09-Q02 · Referencia CEP, distancia y sensibilidad

Reutilizar la política de Fase 03 en database/phase03/geo_reference.sql: un voto por tupla distinta usable, mayoría estricta de UF y ciudad cuando exista, coordenadas válidas y representantes candidatos según la regla; punto observado más cercano a mediana, desempate determinista y p90 de dispersión. Verificar parámetros efectivos de config/phase03.json, radio, rectángulo heurístico y umbral. Mantener prefijo de cinco caracteres preservando ceros, un único representante por CEP, concordancia por lado y fila sin enlace; no confundir rectángulo heurístico con frontera oficial. No cambiar core.geo_prefix ni la release histórica para sensibilidad.

Comparar mediana de coordenadas, punto observado elegido y medoide real en universo candidato definido, con misma calidad de entrada. Si el coste cuadrático impide cobertura total, usar subconjunto reproducible estratificado por tamaño/dispersión/UF y etiquetar con precisión muestra, cobertura, complejidad, errores y extrapolación no válida; ampliar piloto histórico cuando viable. No llamar medoide a la mediana o a una aproximación. Evaluar umbrales p90 10/25/50 km y concordancia de ciudad/UF, indicar población antes/después, cambios de cobertura y distancias p50/p90. Usar pares de ítem con ambas puntas usables, sin aumentar filas ni importes. Mostrar impacto por UF/región y franjas en distancia, flete y tiempos logísticos con grano de Fase 05; separar cambio por muestra de cambio en casos comunes. Distancia aproximada, no ruta ni coste; discutir selección. Contraste independiente con CSV (normalización, votos, representantes y distancia en muestra determinista y agregados, tolerancia flotante justificada). Para datos geográficos crudos usar procesamiento local aislado y permisos mínimos, no ampliar rol analista a staging ni exportar coordenadas, resultados individuales o prefijos identificables. Si la variante requiere datos no autorizados, registrar bloqueo y no falsificar cobertura. Medir rendimiento y memoria de las variantes.

## 6. Validación y pruebas

Ejecutar TK-07, TK-09, TK-29, TK-30, TK-38, TK-40, TK-43 y TK-46 según tests.csv (8 controles propios); repetir los TK-02/16/24/28/31/32 compartidos en su nuevo contexto. N/D esperado de CAC/ROAS/cuota pasa el control de contrato, no representa cálculo medido. Añadir fixtures de acuerdo inválido, fecha exacta de corte, desconocido, sin acuerdo, doble vínculo de vendedor, fecha anterior, censura, enlazado sin actividad, suma de ítems, CEP sin referencia, empate de coordenadas/votos, unión no expansiva, consistencia de mapas, privacidad, filtro incompatible, permisos y determinismo. Probar PostgreSQL real; no insertar fixtures en base original. Contrastar independientemente CSV, sin reutilizar funciones productivas: recuento leads/acuerdos, N/D por cohorte/canal/h, ciclo y percentiles, cobertura de estados de vínculo, actividad postacuerdo por horizonte y fechas, GMV de líneas, cobertura territorial y métricas de distancia/representante. Reportar alcance total o muestral con N y diferencias. Enteros/céntimos exactos y tolerancias justificadas para flotantes; evitar comparar porcentajes ya redondeados. Repetir Fase 05 y Fase 04 sobre release aprobada y comprobar que las salidas anteriores no cambian. Aplicar regresión completa del protocolo conjunto.

## 7. Entregables y aceptación

Añadir docs/phase06/{WORK_EXECUTION_06,METHODOLOGY,METRIC_IMPLEMENTATION,TRACEABILITY,LOCAL_RUN,INTEGRATION}.md, configuración versionada, SQL, funciones, CLI, dependencias fijadas, pruebas, manifiesto histórico de la candidata v0.5; reports/phase06/{executive_report,technical_analysis,test_report,learning_guide}.md y resultados reproducibles con índice y hallazgos por pregunta. Incluir tablas de elegibilidad, sensibilidad y evidencia cartográfica con licencias o alternativa explícita; guía didáctica con SQL, ejercicios, entrevista y errores de interpretación. Registrar decisiones, alternativas, tiempos, tamaños y riesgos. Cumplir protocolo conjunto.

| ID | Criterio |
|---|---|
| P06-01 | Línea base v0.5 exacta, continuidad, integridad, PostgreSQL y regresión. |
| P06-02 | 14 KPIs asociados con contratos/filtros; N/D externos explícitos. |
| P06-03 | M07: funnel observado, horizontes, cohortes, cobertura y límites. |
| P06-04 | M08: ciclo, perfil, vínculo y seguimiento censurado. |
| P06-05 | M09: actividad, cobertura, mapas y sensibilidad CEP; privacidad. |
| P06-06 | 8 TK nuevos, reutilizados, pruebas adicionales, contraste independiente y determinismo. |
| P06-07 | Seis preguntas, evidencia, interpretación y recomendaciones prudentes. |
| P06-08 | Informes, aprendizaje, integración y snapshot recuperable. |

Cerrar v0.6 con matriz de criterios y bloqueos reales. No iniciar Fase 07 ni realizar Finanzas/Estadística avanzada, estrategia M12, Streamlit definitivo o Power BI. No publicar ni modificar el repositorio remoto. El propietario aprobará v0.5 y v0.6 independientemente.
