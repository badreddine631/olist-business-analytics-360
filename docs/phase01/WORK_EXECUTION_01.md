# Work Execution 01 — Investigación empresarial y auditoría de datos
**Proyecto:** Olist Business Analytics 360° | **Versión de salida objetivo:** v0.1 | **Fecha del encargo:** 28/11/2026

## 1. Instrucción principal
Actúa como Senior Data Analyst, investigador de negocio y auditor de calidad de datos. Lee íntegramente `PROJECT_MASTER.md` y utiliza `Proyecto1.zip` como fuente de datos. El documento maestro aporta el contexto total, pero **solo estás autorizado a ejecutar la fase 01**. No te limites a proponer un plan: inspecciona, programa herramientas de auditoría, ejecútalas sobre los 11 CSV, verifica resultados y entrega los artefactos generados. No inicies fase 02 ni posteriores. No descargues de nuevo los datasets ni solicites credenciales; los adjuntos son la fuente de trabajo. No publiques, pagues ni compartas datos externamente.

Si el entorno no puede acceder a un adjunto o recurso, identifica el bloqueo concreto, ejecuta las partes viables y deja comandos reproducibles; no inventes evidencias. No generes datos de sustitución. Si una web no es accesible, registra URL, fecha y estado de acceso y separa lo documentado de lo pendiente.

## 2. Insumos y comprobación de integridad
Extrae el ZIP de manera segura a un área de trabajo, rechazando rutas que salgan del directorio de destino. Conserva los archivos originales byte a byte; no los sobreescribas. Registra hash SHA-256 del ZIP y de cada archivo, bytes, codificación, delimitador, tipos inferidos, filas sin cabecera, columnas, nombres exactos y errores de lectura. Compara los recuentos con la tabla del maestro (11 CSV, 1.559.764 filas en total). Registra diferencias en ISSUES_LOG. Comprueba CRC, presencia del PDF Deed y correspondencia documental con las dos fichas de Kaggle. No afirmes que hashes locales prueban identidad con originales del editor si no existe referencia verificable.

## 3. Investigación empresarial y fuentes
Investiga Olist y el funcionamiento histórico del marketplace, compradores, vendedores, captación B2B, cadena de pedidos y logística, contexto brasileño 2016–2018 y relevancia de los problemas analíticos. Usa las URL del maestro y fuentes primarias adicionales cuando aporten valor. Registra autor, título, URL, fecha de publicación si consta, consulta, afirmaciones respaldadas y limitaciones. Separa hechos históricos, contexto actual, hipótesis y preguntas pendientes. No atribuyas a Olist problemas internos no demostrados. No uses tutoriales ajenos como resultados propios.

Verifica las licencias en ambas fichas de Kaggle y el código legal de Creative Commons. El PDF adjunto es un resumen Deed, no el texto jurídico íntegro. Redacta nota de atribución y matriz preliminar de permisos/riesgos por tipo de artefacto (CSV, base derivada, código independiente, informe, captura, app pública). No declares automáticamente apta para uso comercial una publicación de portafolio. Mantén no publicación de datos por defecto; no decidas irrevocablemente la licencia del código. Documenta restricciones de privacidad y no reidentificación. No es asesoramiento jurídico.

## 4. Perfilado exhaustivo de cada tabla
Crear scripts Python reproducibles, configurables por ruta, con dependencias y comandos de ejecución. Generar salidas tabulares CSV/JSON y un informe interpretado. Para cada tabla y cada columna: tipo inferido y semántico propuesto, unidad si conocida, cardinalidad distinta, nulos absolutos y porcentaje (incluye cadenas vacías/espacios), duplicados, ejemplos seguros o enmascarados, min/max y cuantiles para magnitudes, frecuencias para categorías y cobertura temporal. Registrar valores no parseables, formatos inconsistentes, espacios, posibles ceros iniciales perdidos y rangos inválidos. Conservar columnas originales, incluidas erratas de nombres. No modificar datos; si normalizas temporalmente en memoria para diagnosticar, documentar regla y no persistir como dataset limpio.

Evaluar duplicados exactos y de clave candidata por separado, sin asumir que todos son errores. Criterios explícitos para cada alerta: regla, población, numerador, denominador y porcentaje, ejemplos seguros, severidad, impacto analítico y posible solución para fase posterior. Diferenciar ausencias esperables según estados de pedido de errores de calidad. Para números atípicos, usar análisis robustos y distinguir extremo estadístico de valor imposible; no eliminar ni winsorizar.

## 5. Relaciones, granularidad y pruebas de integración
Verificar con datos reales las claves candidatas y cardinalidades; no copiar un diagrama sin validarlo. Como mínimo:
- orders.order_id y customers.customer_id; evaluar customer_unique_id y repetición real.
- order_items: candidato (order_id, order_item_id); relaciones con orders, products y sellers.
- payments: candidato (order_id, payment_sequential); multiplicidad por pedido.
- reviews: review_id y order_id; investigar ambas multiplicidades sin imponer unicidad artificial.
- products con traducciones de categoría; medir faltantes y no traducidas.
- prefijos postales de compradores/vendedores frente a geolocation; no tratar el prefijo como PK única de geolocation; comprobar ambigüedad, ceros iniciales, coordenadas y cobertura.
- marketing_qualified_leads.mql_id con closed_deals.mql_id; closed_deals.seller_id con sellers.seller_id y actividad observada en order_items. Medir coincidencias, no coincidencias en ambos sentidos, duplicidad y multiplicidades. No asumir que toda ausencia de coincidencia es un error.

Para cada vínculo: lado izquierdo y derecho, claves, grano, cardinalidad observada, nulos de clave, claves distintas, huérfanos, coincidencias absolutas y porcentajes con denominador, distribución de multiplicidad, riesgo y recomendación. Genera diagrama conceptual del esquema observado (no diseñes todavía el modelo físico definitivo). Cuantifica riesgo de fan-out con conteos de filas y reconciliación diagnóstica de importes antes y después de joins ingenuos; no generar KPIs de negocio definitivos. Demuestra cómo las preagregaciones por pedido preservan los totales en un test diagnóstico, sin implementar ETL productivo.

## 6. Auditorías específicas de negocio
- Pedidos: estados, fechas mínimas/máximas, meses parciales, fechas faltantes por estado, aprobación/envío/entrega fuera de secuencia; distinguir fecha estimada de evento real y reglas sensibles a hora.
- Ítems y pagos: importes negativos/cero, cuotas, métodos, diferencias entre suma(price + freight_value) y suma(payment_value) por pedido donde ambas existan; reportar cobertura y distribución de discrepancias con tolerancia decimal justificada, sin modificar datos ni suponer causas.
- Reviews: rango, múltiples por pedido, cobertura, presencia de título/texto; no exportar comentarios sin revisión de privacidad.
- Productos: categorías, atributos y pesos/dimensiones; valores faltantes y extremos; traducciones ausentes.
- Vendedores y geolocalización: prefijos, coordenadas fuera de rango, inconsistencias ciudad/estado, multiplicidad de coordenadas, riesgo de joins; evitar inferir dirección exacta.
- Funnel: first_contact_date, won_date, duración no negativa cuando aplique, leads sin acuerdo observado, seller_id compartido, solapamiento temporal y seguimiento potencial tras acuerdo; diferenciar datos declarados de transacciones. No interpretar conversión final o desempeño comercial todavía.

## 7. Diccionario y limitaciones
Elaborar diccionario de las 11 tablas y todas sus columnas (70 columnas totales según recuento preliminar; recalcular y corregir si procede). Para cada columna: nombre original, descripción, tipo físico observado, tipo lógico propuesto, unidad, nulabilidad observada, grano, claves, ejemplos seguros, reglas de calidad, procedencia de la definición (editor / inferencia / desconocida) y uso potencial. No confundir inferencias semánticas con definiciones oficiales. Documentar límites de cobertura, sesgos de selección, ausencia de costes/márgenes/comisiones, marketing spend, atribución por pedido, censoring, anonimización y validez temporal. Priorizar riesgos en crítico/alto/medio/bajo con criterio explicado, separando riesgo previsto de incidencia comprobada. Proponer posibles soluciones, alternativas y comprobaciones para fase 02/03, sin implementarlas.

## 8. Entregables obligatorios v0.1
Crear un repositorio inicial en `olist-business-analytics-360/` con esta organización mínima:
```text
PROJECT_MASTER.md                  # copia sin cambios no autorizados
PROJECT_STATUS.md / CHANGELOG.md / DECISION_LOG.md / ISSUES_LOG.md
DATA_DICTIONARY.md / KPI_CATALOG.md / VALIDATION_LOG.md / LIMITATIONS.md
HANDOFF.md / FINDINGS.md / TODO.md / THIRD_PARTY_NOTICES.md
README.md / .gitignore / requirements-audit.txt
scripts/phase01/                   # auditoría reproducible
 tests/                            # pruebas del auditor, si procede
reports/phase01/                   # informe y evidencias
 docs/phase01/                     # fuentes, relaciones y documentación
```
Los espacios al inicio del ejemplo no implican anidamiento. En `reports/phase01/` incluir, como mínimo:
1. Informe de investigación empresarial (Markdown; PDF si viable, no bloqueante).
2. Informe técnico de auditoría de datos, con metodología, resultados reales, interpretación y problemas.
3. `source_manifest.csv` (hashes, bytes, procedencia, licencia), `table_profile.csv`, `column_profile.csv`, `quality_checks.csv`, `relationship_checks.csv`, `temporal_coverage.csv`, `payment_reconciliation.csv` (resultados agregados; detalles sensibles solo locales si necesarios), diccionario en formato tabular y visualizaciones diagnósticas cuando ayuden.
4. Diagrama observado y registro de fuentes; nota de licencia y atribución.
5. Engineering Decision Log e Issues Log con incidentes y decisiones reales; ejemplos de alternativas y validación.
6. Informe de pruebas: comandos, entorno, salidas, estados y errores, con distinción entre check ejecutado y problema de calidad detectado.
7. Guía breve de aprendizaje de la fase: explicar por qué importan grano, claves, nulos, sesgos, fan-out, pruebas y reconciliación; incluir ejemplos reales agregados y ejercicios para el propietario.

KPI_CATALOG y FINDINGS pueden quedar como borradores de definiciones/preguntas y hallazgos de calidad; no presentar KPIs finales de negocio. No crear las 12 páginas de Streamlit, modelo físico, pipeline de limpieza, DAX, análisis estadísticos de negocio ni módulos analíticos. Es válido crear código de inspección, tests y gráficos de calidad en esta fase.

## 9. Validación de aceptación de la fase
| ID | Evidencia exigida |
|---|---|
| P01-01 | CRC, SHA-256, 11 CSV leídos, recuentos verificados y errores registrados |
| P01-02 | Fuentes empresariales, dos fichas de Olist y licencia documentadas o acceso bloqueado declarado |
| P01-03 | Perfilado de 11 tablas y todas las columnas con reglas y denominadores |
| P01-04 | Claves, cardinalidades, huérfanos y multiplicidades para vínculos principales |
| P01-05 | Auditoría temporal, monetaria, de geolocalización y funnel con resultados reproducibles |
| P01-06 | Diccionario completo, riesgos priorizados, limitaciones y propuestas no implementadas |
| P01-07 | Scripts ejecutados, instrucciones locales y registro de pruebas reales |
| P01-08 | Documentación de continuidad y snapshot recuperable, sin modificar raw ni avanzar de fase |

Reproduce la auditoría al menos una vez si es viable y compara resultados deterministas; registra cualquier excepción. Comprueba que tablas e informe usan los mismos recuentos. No ocultes resultados fallidos ni conviertas una comprobación no ejecutada en aprobada. Usa estados VALIDADO, PARCIAL, BLOQUEADO o PENDIENTE y evidencia por criterio.

## 10. Cierre y entrega
Actualiza todos los registros del maestro. Crea `Olist_Business_Analytics_360_v0.1.zip` con repositorio completo y documentación de esta fase; no incluir copia de los 11 CSV ni material de terceros innecesario. Referencia `Proyecto1.zip` por SHA-256 y explica cómo colocarlo localmente. Incluye comandos Windows PowerShell, dependencias, rutas de entrada/salida y comprobaciones. Verifica que el ZIP de entrega se puede abrir, que contiene los archivos anunciados y que las rutas de los informes son correctas. Entrega enlaces de los artefactos reales disponibles y un resumen en español de lo ejecutado, resultados principales de calidad, problemas, decisiones, limitaciones y criterios de aceptación. Si el entorno no permite crear el ZIP, entrega archivos disponibles y explica cómo empaquetarlos; no inventes enlaces.

HANDOFF.md debe indicar cómo recuperar el entorno y snapshot, qué leer, qué no cambiar, bloqueos y preguntas a resolver en fase 02 (diseño funcional y técnico), sin ejecutar esa fase. **Detente al cerrar fase 01. La autorización para fase 02 llegará en un encargo separado tras revisión del propietario.**
