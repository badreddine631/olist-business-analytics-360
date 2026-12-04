# Guía de aprendizaje y defensa · Fase 08

## 1. Recuperar cada hallazgo

Abra tables/findings.csv, filtre OBS-16 y recupere su selector en la tabla de conciliación de la Fase 07. Recalcule 291/97.564 y compare 728 pedidos con pago sin ítems. Explique por qué los 728 se mantienen visibles y por qué las diferencias monetarias no estiman comisiones. Busque después OBS-17. Su cifra de tarjetas procede de líneas de pago y su denominador no responde a la pregunta de conciliación.

En el código, siga SourceEvidence desde el manifiesto histórico hasta la comprobación SHA y la validación del selector. Pruebe el rechazo de una evidencia divergente en una copia de revisión, preservando los archivos auditados. En la entrevista, explique qué detectan las huellas SHA y qué aspectos del negocio requieren fuentes externas.

## 2. Defender el orden de prioridades

En la matriz, STR-01 mide diagnóstico, STR-02 combina investigación de SLA con un posible piloto y STR-03 trata atribución por clase de pedido. Defienda sus valores 3×1, 3×2 y 2×1 con evidencia, alcance y carga inicial. Luego baje impacto de STR-01 a 2 y suba esfuerzo a 2. La regla cambia de rápida a estratégica. Para STR-05 y STR-07, cambie puntuaciones dentro de la rejilla y compruebe que la puerta domina. Quite la puerta únicamente en el caso hipotético de datos verificados y compare las alternativas mostradas. No interprete tres resultados sobre cuatro de una rejilla como 75 % de probabilidad.

Use roadmap.csv y el gráfico para localizar STR-03@30 → STR-02@90. Explique por qué el hito de atribución debe preceder a una intervención que use rutas multivendedor. La primera llamada de STR-05 a 30 días prepara la elegibilidad; su hito de activación potencial se ubica en el día 90.

## 3. Rehacer un escenario

- Multiplique 6.509 retrasos por 0,90, redondee a 5.858 y divida por los mismos 95.453. Reporte el cambio en caída de **0,682011 puntos porcentuales** a la precisión de publicación.
- Sume 5.997 × 0,02 a los 677 acuerdos de referencia, redondee a 797 y conserve el denominador. Compare con multiplicar por 1,02. Los supuestos de puntos porcentuales y variación relativa responden a preguntas distintas.
- Verifique 288/345 antes de mover el conteo posacuerdo. Los 462 sin enlace pertenecen al diagnóstico de cobertura. Alterar esa cobertura cambiaría el significado de la tasa.
- Reconstruya con céntimos el flete a 0,95 y explique para qué se necesitarían facturas, precio efectivo, ruta y mezcla antes de plantear un resultado económico real.

Revise crosscheck.py. Su cálculo alternativo lee directamente las evidencias originales y redondea fracciones. Reproduzca la identidad de cada escenario y rechace tasas por debajo de cero o superiores a uno antes de redondear.

## 4. Demostrar KPI-37 sin inventar casos empresariales

Siga Action y Review. Una propuesta excluida, una acción aprobada todavía no revisable y una acción revisable con evidencia incompleta tienen tratamientos distintos. En un ejercicio de fixture, si hay dos acciones elegibles y solo una con línea base, evidencia y revisión válidas, la tasa es 1/2. En la cartera publicada el denominador es 0 y la tasa es N/D. Explique por qué completar un hito de documentación o aprobar un multiplicador metodológico no entra en el numerador.

Pruebe una retirada a la fecha de corte y una revisión con evidencia verificada al día siguiente. Use la fecha de revisión para validar la evidencia. Ensaye un duplicado y un filtro de horizonte. Los fixtures sirven para defender la lógica y no se publican como observaciones.

## 5. Preparar una defensa técnica

| Pregunta | Respuesta esperada |
|---|---|
| ¿Un 11,29 % de conversión y un 83,48 % de actividad pueden multiplicarse? | No hay un denominador común. Explique lead elegible, acuerdo enlazado y madurez. |
| ¿Por qué la relación estadística de M11 no predice el efecto del piloto? | Pantalla de elegibilidad, observación retrospectiva, posibles factores omitidos y mecanismos distintos. Diseñe un contraste prospectivo con intención de tratar, guardarraíles y pérdidas de seguimiento registradas. |
| ¿Cómo decidir si se escala una propuesta? | Exposición verificable, precisión y efecto práctico predeclarados, riesgos, coste, dependencias y cobertura; decisión si falla un guardarraíl. |
| ¿Qué significa SHA idéntico frente a RGBA equivalente? | SHA mide bytes exactos. D47 admite la igualdad del gráfico renderizado. D59 es una excepción histórica acotada y conserva el FAIL original. |
| ¿Qué aporta PostgreSQL a esta fase? | Los antecedentes se reconstruyen en PostgreSQL. La estrategia consume salidas versionadas y conserva invariancia sin nuevas consultas de negocio. |

La contribución de IA comprende síntesis, implementación, documentación y pruebas Linux. El propietario conserva revisión, auditoría independiente, publicación y defensa. Use la [guía local](../../docs/phase08/LOCAL_RUN.md), el [diagnóstico](diagnostic.md) y el [informe técnico](technical_analysis.md) para repetir las comprobaciones y verificar personalmente los límites.
