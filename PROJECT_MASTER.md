# Olist Business Analytics 360°
## Project Master Specification — v1.0
**Fecha:** 28/11/2026 | **Proyecto 01 del portafolio** | **Perfil central:** Data Analyst
**Estado:** especificación inicial, no implementación ni resultados analíticos.

## 1. Misión y alcance
Desarrollar una solución de análisis empresarial avanzada, reproducible y ejecutable localmente, que integre comercio electrónico y captación B2B de Olist. Simular una consultoría independiente para la dirección de la empresa; no afirmar que existe contratación, colaboración o validación por Olist. El objetivo principal es demostrar competencias de Data Analyst: formulación de preguntas, SQL, análisis exploratorio y estadístico, visualización, comunicación y recomendaciones accionables. Data Engineering, BI y software son habilitadores, no el núcleo del proyecto. No convertirlo en un proyecto de predicción o IA por añadir complejidad.

Los datos deben ser reales; queda prohibido inventar registros, resultados, citas, capturas o pruebas. Se permiten fixtures mínimos ficticios exclusivamente para tests unitarios identificados como tales, nunca como evidencia empresarial. Las simulaciones de escenarios serán explícitamente hipotéticas y se mantendrán separadas de resultados observados. El propietario revisará, ejecutará, estudiará y defenderá personalmente los entregables; registrar la contribución de IA con transparencia.

## 2. Gobierno del encargo por fases
Este documento establece el alcance global, no autoriza la ejecución de todas las fases. El prompt de ejecución vigente determina el alcance autorizado. No avanzar sin aprobación explícita. Si hay conflicto, respetar el alcance más restrictivo y registrar la discrepancia. Trabajar de forma autónoma dentro de cada fase, sin gastos, publicación externa, uso de credenciales, despliegues públicos ni cambios destructivos sin autorización. Ante un bloqueo, intentar alternativas razonables que no alteren requisitos; documentar y entregar progreso verificable. No prometer resultados futuros ni afirmar que se ejecutó algo no ejecutado.

Mantener una única base de código y documentación, no proyectos separados incompatibles. Al comenzar cada fase, leer esta especificación, el prompt vigente, la última versión y HANDOFF.md; comprobar integridad y compatibilidad. Al finalizar, entregar snapshot recuperable completo del código y documentación acumulados (sin necesidad de duplicar los CSV originales), manifiesto de insumos y cambios, resultados, logs, pruebas y próximos pasos. No sobreescribir insumos ni versiones previas. Versionar mediante Git local cuando sea viable, sin publicar en remoto; conservar identificador de commit y etiqueta o equivalente verificable.

## 3. Insumos originales y procedencia
El propietario entrega `Proyecto1.zip`; no solicitar autenticación en Kaggle ni volver a descargar los CSV salvo autorización. La inspección preliminar del ZIP del 28/11/2026 comprobó CRC y lectura de todos los CSV. No equivale a auditoría de calidad ni autenticación criptográfica frente al editor original. Usar los archivos adjuntos como fuente principal; comparar metadatos con las publicaciones de Olist.

| Archivo (dentro de Proyecto1/datasets/) | Filas sin cabecera | Columnas |
|---|---:|---:|
| brazilian_ecommerce/olist_customers_dataset.csv | 99441 | 5 |
| brazilian_ecommerce/olist_geolocation_dataset.csv | 1000163 | 5 |
| brazilian_ecommerce/olist_orders_dataset.csv | 99441 | 8 |
| brazilian_ecommerce/olist_order_items_dataset.csv | 112650 | 7 |
| brazilian_ecommerce/olist_order_payments_dataset.csv | 103886 | 5 |
| brazilian_ecommerce/olist_order_reviews_dataset.csv | 99224 | 7 |
| brazilian_ecommerce/olist_products_dataset.csv | 32951 | 9 |
| brazilian_ecommerce/olist_sellers_dataset.csv | 3095 | 4 |
| brazilian_ecommerce/product_category_name_translation.csv | 71 | 2 |
| marketing_funnel/olist_closed_deals_dataset.csv | 842 | 14 |
| marketing_funnel/olist_marketing_qualified_leads_dataset.csv | 8000 | 4 |

Total: 1.559.764 filas heterogéneas; no son 1.559.764 pedidos ni clientes. Los recuentos se deben reproducir en fase 01. El ZIP también contiene `Proyecto1/documentacion/CC_BY_NC_SA_4.0_License.pdf`, resumen oficial Deed en inglés. No contiene copias de las fichas de Kaggle ni el código legal completo; consultar las fuentes y registrar acceso y fecha.

Fuentes primarias:
- https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce — datos comerciales anonimizados; pedidos 2016–2018 según editor.
- https://www.kaggle.com/datasets/olistbr/marketing-funnel-olist — muestra de leads comerciales; enlace con e-commerce mediante seller_id. Verificar cobertura y fechas reales.
- https://creativecommons.org/licenses/by-nc-sa/4.0/ — resumen.
- https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.es — texto legal.
- https://www.olist.com/ — contexto empresarial, distinguir información contemporánea de hechos del periodo histórico.

Crear manifiesto de fuente con URL, autor, fecha de consulta, versión si verificable, bytes, SHA-256 completo, filas, columnas, codificación, notas y licencia. No inventar una versión si no consta. La información externa, si se incorpora en fases posteriores, requerirá compatibilidad temporal, geográfica, jurídica y justificación analítica; no será imprescindible para ejecutar la base del proyecto.

## 4. Licencias, privacidad y publicación
Las dos fichas de Olist indican CC BY-NC-SA 4.0. Documentar atribución, fuente, licencia, modificaciones y obligaciones de compartir igual cuando procedan. Distinguir código original independiente, datos originales, bases adaptadas y otros resultados; no aplicar una licencia permisiva indiscriminadamente al material de terceros. La publicación de un portafolio orientado al empleo no se presupone automáticamente no comercial: analizar finalidad y restricciones antes de publicar, solicitar autorización si hay dudas relevantes. Política conservadora: no incluir CSV originales ni bases derivadas en GitHub; proporcionar rutas e instrucciones de descarga. Revisar también informes, capturas, extractos y agregados antes de compartir. No intentar identificar clientes, vendedores o empresas anonimizadas ni unir fuentes con ese fin. Tratar comentarios y coordenadas con prudencia, evitando exposición de información personal. No incluir secretos. Generar THIRD_PARTY_NOTICES.md y propuesta de licencias separadas; publicar solo tras revisión del propietario.

## 5. Arquitectura y entorno objetivo
Aplicación principal Streamlit con Plotly, Python modular, SQL avanzado y PostgreSQL. Pandas/NumPy, SciPy/Statsmodels, Jupyter y GeoPandas cuando se justifique. Docker Compose para Windows con Docker Desktop; opción Python local cuando viable, documentando cómo obtener PostgreSQL. Versiones compatibles fijadas, configuración .env.example sin secretos, logs, manejo de errores, scripts idempotentes, instrucciones PowerShell y pruebas. Evitar tecnologías innecesarias. Power BI es adicional: PBIX solo si el entorno permite crearlo y probarlo; alternativa con modelo estrella, relaciones, tablas de exportación autorizadas localmente, medidas DAX verificables y guía de construcción. No afirmar que existe un PBIX si no se ha creado. No depender de servicios de pago.

Capas propuestas (confirmar fase 02): raw inmutable → staging tipado → modelo relacional validado → vistas/marts por granularidad → funciones analíticas → Streamlit e informes. Diseñar claves, índices, restricciones y decisiones de materialización según evidencia. Definir moneda BRL, zonas horarias desconocidas como tales, fechas de corte y población de cada KPI. Las tablas de pagos, ítems y reviews no deben combinarse directamente para sumar importes; preagregar por grano adecuado y reconciliar fuentes. No imputar una valoración de pedido a un ítem individual como si fuera observada; etiquetar métricas de vendedor asociadas a pedidos multivendedor.

## 6. Módulos analíticos y preguntas
Cada módulo tendrá preguntas empresariales, métricas, SQL/Python reproducibles, visualizaciones, resultados, interpretación, incertidumbre, limitaciones y acciones. Si faltan datos, marcar no estimable y proponer la información que sería necesaria.

### M01 — Sales Analytics
Analizar evolución mensual, variación interanual con meses comparables completos, estacionalidad limitada por ventana, ticket medio, pedidos, unidades, volumen de mercancía, flete y concentración por vendedor/categoría/región. Separar pedidos creados, entregados y cancelados; explicar contribución del volumen, precio y mezcla sin asumir causalidad. Detectar cambios y anomalías y contrastarlos con cobertura temporal.

### M02 — Customer Analytics
Usar customer_unique_id para identificar compradores recurrentes; distinguir customer_id de cliente único. RFM con fecha de referencia explícita y tratamiento de empates; cohortes, retención con ventanas completas y censura, frecuencia, gasto observado y segmentación. No presentar gasto histórico como CLV futuro ni ausencia de recompra como abandono definitivo.

### M03 — Product Analytics
Pareto/ABC, unidades, categorías, precios, evolución, concentración y compras conjuntas por pedido. Market basket con soporte, confianza y lift, mínimos de frecuencia y tratamiento de compras unitarias; no inferir inventario, disponibilidad o margen. Categorías sin traducción: conservar original y marcar ausencia.

### M04 — Logistics Analytics
Tiempos de aprobación, preparación/proxy hasta transportista, transporte y entrega, cumplimiento de promesa, retrasos, flete observado, distancia geodésica aproximada y variación territorial. Examinar secuencias inválidas, estados no entregados, fechas faltantes, heterogeneidad de muestras y pedidos multivendedor. No confundir flete cobrado con coste interno real ni distancia geodésica con ruta de transporte.

### M05 — Customer Experience
Distribución de reviews, cobertura de respuesta, duplicidad de reseñas por pedido, asociación con retrasos y otras características. Analizar comentarios en portugués con técnicas reproducibles y validación cualitativa; distinguir ausencia de comentario de satisfacción. No traducir o clasificar automáticamente sin documentar errores y muestras de revisión. Proteger información identificable.

### M06 — Seller Performance
Volumen, pedidos, unidades, actividad, concentración, entrega y satisfacción asociadas a vendedores. Scorecard explicable con tamaños mínimos de muestra, normalización, pesos justificados y sensibilidad; distinguir atribución a vendedor de resultado a nivel de pedido. Identificar grupos para revisión, no emitir juicios causales ni sanciones automáticas.

### M07 — Marketing Analytics
Origen, landing pages, leads y acuerdos observados; conversión por cohorte y canal, cobertura temporal y sesgo de seguimiento. Integrar mediante mql_id y seller_id según cardinalidades verificadas. No considerar automáticamente a los leads sin acuerdo como pérdidas definitivas, ni calcular CAC/ROI real sin inversión y costes.

### M08 — Sales Intelligence
Duración observada del ciclo entre contacto y acuerdo, diferencias por sdr_id/sr_id, perfil de negocio y rendimiento posterior del vendedor. Analizar únicamente ventanas comparables post-acuerdo, distinguir vendedores sin coincidencia en ventas y censura. Los ingresos declarados por leads no son ventas observadas. No comparar productividad de comerciales sin exposición/asignación conocidas.

### M09 — Geospatial Analytics
Mapas de compradores, vendedores, demanda y logística por estados/zonas. Normalizar prefijos postales preservando ceros, consolidar coordenadas múltiples con criterio robusto y validar valores extremos; publicar agregados prudentes. Evaluar oportunidades territoriales condicionadas a cobertura; no inferir cuota de mercado sin denominador externo.

### M10 — Financial Analytics
Distinguir suma de precios de ítems, fletes y pagos observados; reconciliar discrepancias, pagos múltiples y estados. Distribución de métodos, cuotas y concentración de volumen. No llamar ingresos de Olist a GMV, ni inferir margen, beneficio, comisiones o coste financiero. Simulaciones con supuestos explícitos, no ahorro real demostrado.

### M11 — Advanced Statistical Analysis
Hipótesis predefinidas, IC, tamaños de efecto, comparación de grupos, regresiones explicativas justificadas, supuestos, análisis de sensibilidad, dependencia de observaciones y corrección por comparaciones múltiples. Evaluar sesgos de selección y datos faltantes; interpretar significación práctica además de estadística. No afirmar causalidad a partir de datos observacionales.

### M12 — Business Strategy
Integrar hallazgos, riesgos, oportunidades y acciones a 30/90/180 días. Matriz impacto-esfuerzo con evidencia y supuestos; propietario de acción hipotético, KPI de seguimiento y línea base; escenarios de mejora con rangos y sensibilidad. Distinguir propuestas de efectos comprobados y reconocer qué datos adicionales permitirían validarlos.

## 7. Contrato de KPIs y trazabilidad
Cada indicador tendrá ID estable, nombre, pregunta, definición, fórmula, unidad, numerador/denominador, granularidad, población y exclusiones, fecha usada, ventana, tratamiento de nulos/duplicados, fuentes, consulta/función, prueba, limitación y responsable lógico. Ejemplos iniciales (definición final fase 02): GMV de mercancía = suma price de ítems en población explícita; flete = suma freight_value; pagos = suma payment_value a grano de pago; ticket = importe definido dividido por pedidos distintos correspondientes; retraso = entrega real posterior a fecha prometida con criterio de fecha/hora explícito; conversión observada = leads con acuerdo enlazado / leads elegibles de ventana definida; recompra = compradores con más de un pedido elegible / compradores elegibles. No mezclar denominadores o monedas; no dividir por cero. Validar reconciliación por estados y periodos.

Cada hallazgo tendrá ID, módulo, pregunta, fuente, corte/filtro, método, código, tabla/gráfico de evidencia, valor/unidad, incertidumbre, interpretación, limitación y recomendación. Informes y aplicación deben referenciar resultados versionados de las mismas funciones/consultas. Los valores no disponibles se mostrarán como N/D con explicación, nunca como cero por defecto.

## 8. Aplicación Streamlit y experiencia de usuario
Home, Executive Overview, Sales, Customer, Product, Logistics, Customer Experience, Seller Performance, Marketing, Sales Intelligence, Geospatial, Financial, Statistical Insights, Business Strategy, Data Quality y Metodología/Limitaciones. Navegación coherente, filtros contextualizados, intervalos válidos, etiquetas y unidades BRL, leyendas y fuentes, tamaños de muestra y estados vacíos. Comparaciones solo cuando aplicables; filtros no deben modificar silenciosamente la definición de KPIs. Gráficos interactivos, tablas y exportaciones locales controladas; caché con invalidación documentada, manejo de errores, sin credenciales ni datos crudos expuestos por defecto. Capturas reales obtenidas de la aplicación cuando pueda ejecutarse. Interfaz profesional accesible; no usar cifras de relleno.

## 9. Plan de fases y criterios de salida
| Fase / versión | Alcance autorizado cuando se solicite | Criterio de salida mínimo |
|---|---|---|
| 01 / v0.1 | Investigación empresarial y auditoría de datos | Inventario, fuentes/licencias, diccionario, perfilado, cardinalidades, riesgos, pruebas y handoff; sin limpieza productiva |
| 02 / v0.2 | Diseño funcional y técnico | ERD, arquitectura, contratos de KPIs, preguntas y plan de pruebas aprobados |
| 03 / v0.3 | Ingestión, limpieza, integración y PostgreSQL | Pipeline idempotente, tablas y vistas, reconciliaciones y pruebas, guía local |
| 04 / v0.4 | M01–M03 | Análisis de ventas, clientes y productos reproducibles y revisados |
| 05 / v0.5 | M04–M06 | Logística, experiencia y vendedores con límites de atribución |
| 06 / v0.6 | M07–M09 | Marketing, inteligencia comercial y geografía; enlaces y censura validados |
| 07 / v0.7 | M10–M11 | Finanzas y estadística con reconciliación e inferencia prudente |
| 08 / v0.8 | M12 | Estrategia trazable a evidencia y escenarios explícitos |
| 09 / v0.9 | Streamlit | Páginas funcionales, filtros, consistencia de KPIs y pruebas de interfaz |
| 10 / v0.10 | Power BI adicional | PBIX probado si viable o kit reproducible; limitaciones registradas |
| 11 / v0.11 | Auditoría integral | Tests, regresiones, instalación, rendimiento y coherencia documental |
| 12 / v1.0 | Documentación, paquete final y preparación de portafolio | Entregables completos, matriz de aceptación y revisión del propietario pendiente o realizada según evidencia |

Las fases podrán subdividirse con etiquetas v0.x.y. No avanzar si una dependencia esencial está bloqueada, salvo aprobación expresa para una vía alternativa. Power BI no bloquea la versión principal si se entrega la alternativa y se documenta. Elaborar un informe por fase y acumular evidencia desde el inicio; no reconstruir al final incidencias ficticias.

## 10. Organización propuesta del repositorio
```text
olist-business-analytics-360/
  README.md                 # inglés, finalidad y reproducibilidad
  PROJECT_MASTER.md
  PROJECT_STATUS.md
  CHANGELOG.md
  DECISION_LOG.md
  ISSUES_LOG.md
  DATA_DICTIONARY.md
  KPI_CATALOG.md
  VALIDATION_LOG.md
  LIMITATIONS.md
  HANDOFF.md
  FINDINGS.md
  TODO.md
  THIRD_PARTY_NOTICES.md
  LICENSE                   # solo cuando se decida ámbito y licencia del código
  .gitignore
  .env.example
  requirements.txt / pyproject.toml
  Dockerfile / docker-compose.yml / Makefile
  data/{raw,processed,external}/  # excluidos del repositorio público por defecto
  config/  database/  sql/  src/  notebooks/  app/  tests/  scripts/
  dashboards/  reports/  docs/  assets/
```
Crear cada componente cuando corresponda a su fase; no añadir implementaciones vacías para aparentar avance. Los registros de continuidad existirán desde fase 01; si un registro aún no aplica, indicar su estado sin inventar contenido. Registrar rutas relativas, versiones y dependencias; conservar original inmutable fuera de Git. Código, nombres y README en inglés; informes técnicos, ejecutivos y didácticos en español. Los informes pueden mantenerse en Markdown durante desarrollo y exportarse a PDF/editable en entrega final.

## 11. Calidad, pruebas y seguridad
Pruebas de parsing, esquema, claves, nulos, rangos, coherencia temporal, relaciones, cardinalidades, conservación de filas/importes, granularidad, casos límite, fórmulas KPI y regresión. Pruebas unitarias e integración, ejecución desde entorno limpio, scripts idempotentes, smoke tests de aplicación, revisión de rendimiento y control de secretos. Comparar SQL con cálculos Python independientes donde resulte útil. No usar eliminación indiscriminada de outliers/nulos. Documentar cada decisión, filas afectadas, antes/después, impacto, rollback y limitación residual. Guardar comandos, entorno, fecha, salidas y estados PASSED/FAILED/NOT_RUN/BLOCKED. Un fallo de calidad observado en datos no equivale a fallo de ejecución del auditor. No declarar pruebas superadas sin ejecutarlas. Evitar almacenar texto de reviews o identificadores individuales en logs públicos.

## 12. Entregables de documentación y aprendizaje
- Informe ejecutivo PDF: contexto histórico, KPIs, hallazgos, oportunidades, recomendaciones, incertidumbre y limitaciones, lenguaje de dirección.
- Informe técnico PDF y editable: objetivos, fuentes, arquitectura, ERD, diccionario, preparación, SQL, metodología estadística, módulos, validación, problemas, alternativas descartadas, referencias, rutas de código y mejoras. Sin límite artificial de páginas; evitar redundancia.
- Engineering Decision Log: ID, situación, detección, impacto cuantificado si viable, alternativas, decisión, razones, archivos, comprobación, efectos secundarios y pendientes. Separar incidencia real de riesgo anticipado.
- Guía de aprendizaje y defensa: recorrido por código, SQL avanzado, tecnologías, granularidad, métodos estadísticos y sus supuestos, interpretación, ejercicios, preguntas de entrevista con respuestas razonadas, instrucciones para modificar y verificar. Identificar qué realizó IA y qué debe demostrar personalmente el propietario.
- Informe de auditoría: matriz de requisitos y evidencias, tests ejecutados, fallos y bloqueos, limitaciones, reproducibilidad y verificación local pendiente/realizada.
- Manual de instalación Windows (Docker y alternativa viable) y de usuario; catálogo de KPIs; diccionario; arquitectura y ERD; capturas reales; presentación ejecutiva PPTX; README internacional; textos LinkedIn/CV veraces; registro de licencias; entrega ZIP con código, documentación y mecanismo reproducible de construcción de BD sin redistribución indiscriminada de datos.

## 13. Protocolo de cierre de cada fase
Actualizar PROJECT_STATUS (alcance y estado requisito por requisito), CHANGELOG, DECISION_LOG, ISSUES_LOG, DATA_DICTIONARY, KPI_CATALOG, VALIDATION_LOG, LIMITATIONS, FINDINGS, TODO y HANDOFF según corresponda. En HANDOFF: versión, alcance completado, dependencias, comandos, archivos, resultados, incidencias, pruebas, decisiones que no deben cambiarse, preguntas pendientes y requisitos de entrada de la siguiente fase. Entregar un snapshot completo recuperable, manifiesto/hash del ZIP y resumen de cambios; declarar qué se creó, ejecutó, validó y qué no. No duplicar datos crudos en cada snapshot: referenciar el ZIP original y su hash. No eliminar funcionalidades anteriores sin aprobación. Esperar revisión antes de comenzar otra fase.

## 14. Criterios globales de aceptación
A01: fuentes reales y trazabilidad completa; A02: licencias y privacidad respetadas; A03: preguntas empresariales pertinentes y 12 módulos cubiertos o imposibilidades justificadas; A04: modelo y KPIs con granularidad válida; A05: código ejecutable y reproducible; A06: resultados y conclusiones respaldados por evidencia; A07: Streamlit funcional sin datos ficticios; A08: Power BI o alternativa documentada; A09: pruebas y auditoría coherentes; A10: documentos y guía de aprendizaje completos; A11: instalación local y recuperación de versiones; A12: publicación únicamente tras revisión de licencias y autoría. Cada criterio tendrá estado pendiente/en curso/validado/bloqueado/no aplica justificado y enlace a evidencia. El propietario aprueba cada fase; una entrega generada por Work no sustituye la comprobación independiente local.
