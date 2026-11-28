# Guía de aprendizaje · Diseño funcional y técnico

La IA preparó especificaciones, documentación, verificadores y comprobaciones. El propietario debe reproducir pruebas, explicar denominadores y revisar decisiones de manera independiente antes de aprobar.

## Recorrido por el repositorio

1. Abre [Fase 01](../phase01/technical_audit.md) y [tratamiento de incidencias](../../docs/phase02/ISSUE_TREATMENT.md). Elige I01, I05 e I07. Identifica qué aspecto del origen está observado y qué propone el diseño.
2. Dibuja a mano los granos de [core y mart](../../docs/phase02/DATA_MODEL.md). Sigue una medida desde cabecera, ítems y pagos. Justifica por qué cada JOIN permite el número de filas que esperas.
3. Revisa [fuente y campos derivados](../../docs/phase02/TRANSFORMATION_SPEC.md). Ubica ordinal, hash, parseo, NULL, flag y cuarentena. Distingue campo de origen, alias tipado y supuesto semántico.
4. Sigue [KPI-05 y KPI-07](../../KPI_CATALOG.md) hasta [poblaciones](../../docs/phase02/POPULATIONS.md), [preguntas](../../docs/phase02/BUSINESS_QUESTIONS.md) y [plan de pruebas](../../docs/phase02/TEST_PLAN.md). Comprueba que la misma fórmula conserva ventana y denominador.
5. Ejecuta los validadores del [README](../../README.md). Cambia en una copia de trabajo una referencia KPI o campo de destino y verifica que se rechaza. Restaura la copia antes de comparar el manifiesto.

## Ejercicios de defensa

| Ejercicio | Resultado que debe poder justificar |
|---|---|
| Escribir pseudocódigo de dos CTE monetarios por pedido | Cada lado preagrega una fila por pedido. El semijoin a población común es igual en ambos, y el delta de fuente no afecta la prueba de conservación. |
| Dos ítems, dos pagos y tres reseñas en un pedido de fixture | Un join completo devuelve 12 filas. Reescribir con preagregación y enseñar una fila con dos importes independientes. |
| Comparar un pedido entregado el mismo día de la promesa, por la tarde | KPI-05 aporta 0 retrasos, KPI-25 aporta 1 tardío por timestamp y ambos conservan denominador. |
| Elegibilidad de un acuerdo a 90 días si el horizonte supera en un día el corte | Censura. La actividad observada cero exige acuerdo enlazado y ventana completa. |
| Seleccionar un CEP con empate entre dos UF | Sin referencia usable para distancia. El registro y su UF original siguen disponibles para control y agregación autorizada. |
| Mostrar un conteo de 5 y otro de 25 con total 30 | Ocultar el 5 solo deja que se reconstruya. Suprimir complemento/total o revisar toda la tabulación. |
| Fijar dos cohortes de retención a tres meses | Mostrar n elegible, conservar denominadores de miembros originales y usar N/D si falta el mes observable. |
| Comparar puntuación con y sin retraso | Declarar unidad pedido, hipótesis, diferencia en puntos, agrupamiento comprador y sensibilidad vendedor. Distinguir selección y causalidad. |

## Preguntas de entrevista con respuesta razonada

- **¿Por qué PK de reseña compuesta?** La base tiene IDs de reseña repetidos y pedidos con varias reseñas. El par conserva observaciones. La selección de una reseña para una métrica de pedido es una transformación posterior declarada.
- **¿Por qué un pedido multivendedor puede contar para dos vendedores?** Se asocia a dos, pero sigue siendo un solo pedido total. Los ítems sí tienen vendedor atribuible. Un método de pago o la reseña cubren otro grano.
- **¿Qué cambia si un CSV tiene el mismo nombre y un hash distinto?** La línea base requiere revisión. Comparar hashes de miembros y distinguir cambios documentales de datos. CRC comprueba integridad del contenedor, no identidad editorial.
- **¿Qué valida la idempotencia?** Igual fuente, parámetros y reglas produce igual clave lógica. No se acumulan duplicados. Una interrupción deja disponible la versión anterior y la regeneración produce los mismos contenidos lógicos.
- **¿Por qué usar NUMERIC y un céntimo de tolerancia?** Céntimos exactos protegen sumas. Un céntimo clasifica diferencias entre fuentes y nunca autoriza alterar una igualdad esperada de la propia fuente.
- **¿Cómo separar observación de causalidad?** Indicar universo, temporalidad, covariables y selección. Un intervalo sobre una asociación no elimina confusión ni falta de exposición. Una recomendación puede solicitar datos antes de afirmar un impacto.
- **¿Qué determina si un indicador es N/D?** Disponibilidad de fuente, población, denominador, compatibilidad de filtro, censura y supresión. Cero describe un resultado calculable con alcance observable.
