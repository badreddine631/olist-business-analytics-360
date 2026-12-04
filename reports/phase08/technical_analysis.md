# Informe técnico · M12 Business Strategy

## Contratos, capas y límites

M12-Q01 transforma hallazgos trazables de M01–M11 en propuestas a 30/90/180 días. M12-Q02 cambia una variable cada vez sobre una cohorte histórica fija y expresa el resultado en su unidad original. Ambos conservan la distinción entre medición, asociación, hipótesis, escenario, recomendación, propuesta pendiente, implantación demostrada y métrica N/D. No existe un resultado real de implantación en esta entrega.

SourceEvidence verifica el manifiesto histórico archivado y el SHA-256 de cada evidencia consumida. Comprueba el identificador de release y la fuente de las fases 04–07. El motor localiza cada fila por un selector unívoco, conserva las celdas como texto original y enlaza su hallazgo previo. Se reutilizan 20 interpretaciones de contexto con 103 celdas numéricas y de alcance recuperadas. La síntesis se entrega como registros CSV y un JSON consolidado. Se incluye el campo de clase de la hipótesis junto con la recomendación y su estado pendiente. M12 no requiere consultas, vistas ni procesos de carga adicionales. PostgreSQL se usa para la regresión histórica y para comprobar la invariancia de release, huellas y saldos. [Trazabilidad](../../docs/phase08/TRACEABILITY.md)

Separación de componentes:

| Capa | Artefacto | Función |
|---|---|---|
| Fuentes y decisiones | config/phase08_findings.json, config/phase08_initiatives.json, config/phase08_scenarios.json | Selectores, cartera cualitativa y parámetros explícitos. |
| Reglas | src/analytics/strategy.py | Linaje, integridad, priorización y dependencias. |
| Cálculo | src/analytics/strategy_scenarios.py | KPI-37, tasas sobre cohortes fijas y importación validada de D61. |
| Presentación | scripts/phase08/__main__.py y strategy_charts.py | CSV en UTF-8 BOM con LF y JSON ordenado. Figuras de los mismos registros. |
| Contraste | scripts/phase08/crosscheck.py | Lectura directa de CSV, cálculo alternativo racional y rejilla explícita independiente. |

La capa futura de presentación puede consumir strategy_payload.json y scripts.phase08.__main__.build(). El servidor de datos y la arquitectura previa permanecen como entrada de M01–M11. CSV y JSON tienen rutas técnicas en inglés y contenido de consultoría en español. Los decimales se serializan como cadenas para mantener precisión y diferenciar números de nulos.

## M12-Q01 · Priorización y resultados

La escala 1–3 separa impacto potencial y esfuerzo. Se descartó un score económico ponderado porque se desconoce dedicación, coste y capacidad real. También se descartó una ordenación solo por magnitud estadística. Una dependencia bloqueante prevalece sobre la puntuación y el análisis de sensibilidad muestra las combinaciones conservadas. La rúbrica se fijó antes de puntuar y tiene SHA-256 registrado; el resultado es un juicio metodológico, sin aprobación empresarial.

| Iniciativa y entregable principal | Impacto / esfuerzo | Clase base | Sensibilidad en ±1 |
|---|---:|---|---|
| STR-01 · Estratos de conciliación | 3 / 1 | Rápida | Rápida 3/4; estratégica 1/4. |
| STR-02 · SLA e instrumentación | 3 / 2 | Rápida | Rápida 3/6; estratégica 2/6; menor 1/6. |
| STR-03 · Scorecard y atribución | 2 / 1 | Rápida | Rápida 3/6; estratégica 1/6; menor 2/6. |
| STR-04 · Datos de embudo y posacuerdo | 3 / 3 | Estratégica | Estratégica 2/4; rápida 1/4; menor 1/4. |
| STR-05 · Prueba de segunda compra | 2 / 3 | Condicionada | 6/6 mientras rija la condición. Sin ella, la clase base es menor. |
| STR-06 · Panel de surtido | 2 / 2 | Estratégica | Estratégica 2/9; rápida 3/9; menor 4/9. |
| STR-07 · Cobertura y datos de flete | 2 / 2 | Condicionada | 9/9 mientras rija la condición. Sin ella, la clase base es estratégica. |
| STR-08 · Réplica previa a bundles | 1 / 1 | Menor | Menor 2/4; rápida 1/4; estratégica 1/4. |

Dos clases son robustas solo mientras permanezca la puerta de datos. Las otras seis cambian en al menos una combinación. STR-01 conserva actuación rápida en más combinaciones que las otras dos actuaciones rápidas. La mejora cuantitativa en una celda de la rúbrica no elimina un requisito de datos. Se conservan 24 hitos. Las dependencias apuntan a hitos anteriores y evitan suponer una operación antes de su instrumentación. El día 90 programático no convierte automáticamente en madura una cohorte h90 incorporada durante el programa. [Rúbrica](../../docs/phase08/PRIORITIZATION_RUBRIC.md) · [Matriz](tables/priority_matrix.csv) · [Sensibilidad](tables/priority_sensitivity.csv) · [Roadmap](tables/roadmap.csv)

### Pilotos propuestos y reglas de decisión

- **Seguimiento de logística.** Acordar horizonte, unidad de aleatorización, trazas de contacto y umbral práctico antes de empezar. Si la intervención opera por transportista o corredor, evaluar contaminación y, si procede, asignar al nivel donde opera. Mantener análisis por intención de tratar, denominadores L elegibles y cobertura de reseña por brazo. Validar abandonos del seguimiento, variación por multivendedor y pagos solo como contexto. [STR-02](tables/initiatives.csv)
- **Segunda compra.** Estimar tamaños con una línea base actual separada del histórico, asignar por comprador elegible y consentido y medir 60 días desde elegibilidad con exposición y seguimiento comparables. Decidir con impacto práctico, incertidumbre, bajas y coste incremental observado. Guardar la definición de KPI-18 para su cohorte mensual y documentar el resultado específico del piloto a 60 días como indicador aparte. [STR-05](tables/tracking_cards.csv)
- **Conciliación y enlazabilidad.** En una revisión operativa, muestrear ambos estratos y definir cobertura y verificación antes de interpretar causa. En CRM, conservar pérdida de enlace y madurez; comprobar que no se transforma falta de observación en falso cero. La conciliación es una auditoría de registros y no exige asignación aleatoria de pedidos. [STR-01 y STR-04](tables/data_needs.csv)

## M12-Q02 · Sensibilidad sobre cohortes fijas

Para cambios relativos se multiplica el numerador observado por 1 + x. Para cambios absolutos en puntos porcentuales se suma D × x/100 al numerador observado. Se verifica el intervalo [0,D] antes de redondear HALF_UP al entero, se conserva D y se calcula la proporción. Se publican tasas con precisión de seis decimales de la proporción y cambios con seis decimales de punto porcentual, calculados desde recuentos exactos. El signo se interpreta según la variable. Una mejora implica menos retrasos y más conversiones o actividad en los ejercicios ilustrativos. No hay extrapolación, combinación de cohortes ni relación causal con puntuación, pagos o ingresos.

| KPI | Referencia fija | Ejercicio de mejora | Ejercicio de deterioro |
|---|---|---|---|
| KPI-02 · Flete de U para escenario | 2.176.408,87 BRL en 95.461 cestas completas. | D61, 0,98 / 0,95 / 0,90. Variación nominal −43.528,18 / −108.820,44 / −217.640,89 BRL. | 1,05, +108.820,44 BRL, ilustrativo. |
| KPI-05 · Retraso civil | 6.509/95.453, 6,8191 %. | −5 y −10 % relativos ⇒ 6.184 y 5.858 tardíos; 6,4786 y 6,1371 %. | +5 y +10 % relativos ⇒ 6.834 y 7.160 tardíos; 7,1595 y 7,5011 %. |
| KPI-07 · Conversión h90 | 677/5.997, 11,2890 %. | +1 y +2 pp ⇒ 737 y 797 acuerdos; 12,2895 y 13,2900 %. | −1 y −2 pp ⇒ 617 y 557; 10,2885 y 9,2880 %. |
| KPI-30 · Actividad h90 | 288/345, 83,4783 %. | +3 y +5 pp ⇒ 298 y 305 con actividad; 86,3768 y 88,4058 %. | −3 y −5 pp ⇒ 278 y 271; 80,5797 y 78,5507 %. |
| KPI-37 · Seguimiento | N/D, sin cartera aprobada revisable. | N/D. | N/D. |
| KPI-39 · ROI | N/D, sin inversión y beneficio incremental atribuible. | N/D. | N/D. |

KPI-02 mantiene su contrato histórico de ítems. Para el escenario concreto, D61 ancla la cifra a U entregada completa y conserva la misma población validada en M10. Se importan así las cinco filas históricas de flete. El contraste alternativo multiplica el flete nominal vía fracciones y verifica los céntimos exactos. El 0/1,00 sirve de identidad aritmética. Los 12 cambios de tasas y la sensibilidad de flete +5 % son ilustrativos sin firma del propietario. D61 autoriza únicamente sus tres multiplicadores de flete, sin validar factibilidad ni efecto comercial. [Supuestos](tables/assumptions.csv) · [Escenarios](tables/scenarios.csv)

## KPI-37 · Registro real y trayectoria del corte

El denominador STR requiere una acción única, responsable, versión, constancia de aprobación empresarial, fecha de vencimiento de revisión y vigencia al corte. El numerador exige una revisión real fechada y referencias diferenciadas de línea base y evidencia verificadas a más tardar en esa revisión. Una revisión hipotética o evidencia fechada posteriormente queda fuera del numerador. Una acción con evidencia incompleta permanece en el denominador si es revisable. El estado se evalúa al corte y respeta las fechas de retirada y finalización. Los filtros aceptados son horizonte y estado. Se valida duplicidad antes de filtrar.

En la publicación el denominador es 0 entre registros aprobados revisables, la tasa es nula y el estado N/D. El corte editorial es 3 de diciembre de 2026 y no modifica las ventanas originales. Los fixtures prueban la diferencia entre ausencia de cartera y cero revisiones verificadas con denominador positivo. El nombre del aprobador es una categoría de autoridad empírica futura; los metadatos externos deben venir de una fuente autorizada. El motor no autentica por sí mismo un documento externo. [Métrica](metrics.json) · [Pruebas](contract_tests.json)
