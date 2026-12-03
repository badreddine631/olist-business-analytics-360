# Informe técnico de Advanced Statistical Analysis

[Plan estadístico previo](../../docs/phase07/STATISTICAL_PLAN.md). Sus reglas, poblaciones y herramientas siguen las preguntas aprobadas de la Fase 02.

## M11-Q01 · Brecha en valoración observada

De 95.461 entregas de CO-01, 95.453 cumplen la regla de cronología y promesa (L). Hay 6.509 entregas tardías elegibles, de las que puntúan 6.357 (97,66 %), y 88.944 no tardías, de las que puntúan 88.462 (99,46 %). La cobertura difiere en 1,79 puntos porcentuales. La fecha civil del compromiso se conserva como definición principal. El pedido usa su reseña válida más reciente según la regla histórica.

| Ámbito | n tardío | n no tardío | Δ en puntos | IC95 % individual |
|---|---:|---:|---:|---:|
| Global | 6.357 | 88.462 | −2,019710 | [−2,060213; −1,980538] |
| Centro-oeste | 359 | 5.180 | −2,081793 | [−2,239955; −1,922364] |
| Norte | 148 | 1.609 | −2,064447 | [−2,317265; −1,794966] |
| Nordeste | 1.117 | 7.764 | −2,038401 | [−2,128981; −1,946017] |
| Sur | 795 | 12.765 | −1,929901 | [−2,040570; −1,809031] |
| Sudeste | 3.938 | 61.144 | −2,013250 | [−2,065583; −1,961324] |

Las medias globales son 2,271669 y 4,291379. El bootstrap de comprador preserva los pedidos que comparten comprador (91.817 grupos). Todas las pruebas confirmatorias sobreviven a Holm con α = 0,05, incluido el coeficiente primario de Q02. Los intervalos publicados son individuales. El efecto global excede 0,25 puntos en magnitud incluso en el extremo menos negativo del intervalo. Hedges g es −1,710026 y la diferencia entre medias recortadas al 10 % es −2,472237. Estas dos métricas acompañan la diferencia de medias original. Norte tiene un intervalo más ancho, acorde con su menor tamaño. Los estratos por sí solos no contrastan diferencias de efecto entre regiones.

## M11-Q02 · Ajuste explicativo y diagnósticos

El modelo utiliza 51.678 pedidos monovendedor de enero a agosto de 2018 con covariables válidas, 3.989 tardíos y 47.689 no tardíos. En esa misma muestra, la brecha sin ajuste es −2,080112. OLS compara pedidos controlando por log1p de la cesta completa, mes de compra, UF del comprador y grupo de historial previo del vendedor.

| Especificación para el score | Δ ajustado en puntos | IC95 % |
|---|---:|---:|
| CR1 comprador (50.579 grupos) | −2,001058 | [−2,051482; −1,950635] |
| CR1 vendedor (2.307 grupos) | −2,001058 | [−2,064631; −1,937485] |
| Comprador y vendedor | −2,001058 | [−2,064656; −1,937460] |
| HC3 | −2,001058 | [−2,051360; −1,950757] |
| Cesta winsorizada al p99, CR1 comprador | −2,001104 | [−2,051528; −1,950680] |

Rango 38 de 38. Número de condición estandarizado 3,171, VIF máximo 1,763, R² 0,195 y RMSE 1,156 puntos. Los errores varían por decil, consistentes con el LM descriptivo de 869,82 (37 grados de libertad). La covarianza primaria robusta se eligió en el plan por la estructura de dependencia. La máxima distancia de Cook es 0,009281. Hay 2.454 observaciones por encima de 4/n, un umbral de revisión sensible al tamaño muestral. Se conservaron. La sensibilidad al p99 de cesta (1.028,6542 BRL) apenas mueve el coeficiente. Ningún ajuste de score sale de [1,5] en la muestra. El RMSE y la dispersión de residuos limitan la precisión a escala pedido. El conjunto de ajuste y el momento de disponibilidad de las covariables impiden usarlo para predecir la compra.

El modelo lineal de probabilidad para score ≤ 2 estima +52,80 puntos porcentuales [51,26; 54,35] por comprador. Supera el umbral exploratorio de 5 pp; una predicción cae fuera de [0,1]. Este modelo sirve como sensibilidad de escala. El coeficiente descriptivo de UF de Paraná frente a la UF de referencia es −0,006761 puntos, con intervalo [−0,053900; 0,040377]. Es un ejemplo de contraste auxiliar inconcluyente, sin ajuste familiar para esa covariable. La varianza robusta permite una inferencia de asociación dentro del diseño, y quedan fuera información del producto, gravedad del incidente, comunicaciones y selección de quién valora.

## M11-Q03 · Selección, definiciones y no respuesta

| Sensibilidad | Δ en puntos | Lectura |
|---|---:|---|
| Primera reseña válida | −2,017454 | Cambio pequeño frente a la última. |
| Media de las reseñas válidas | −2,018573 | Similar al contraste principal. |
| Retraso por timestamp | −1,727945 | Magnitud 0,292 puntos menor. Se reclasifican pedidos del mismo día. |
| Cronología logística completa y cesta completa | −2,020861 | Estable en una muestra más seleccionada. |
| Todas las líneas de reseña agrupadas en comprador | −2,018691 | Similar pese al cambio de ponderación por pedido. |
| Monovendedor agrupado por vendedor | −2,039139 | IC95 % [−2,087097; −1,991503]. |

Las cinco comparaciones exploratorias con ajuste BH conservan dirección negativa. En la cohorte L completa, asignar extremos lógicos 1 o 5 a quienes carecen de puntuación acota la brecha en [−2,053247; −1,938161]. Es un rango algebraico y difiere de un intervalo de confianza. Resume la falta de respuesta dentro de L; su interpretación no se traslada a cancelados, no entregados, cohortes abiertas, pedidos fuera de CO-01, ni mercados actuales. La fecha de entrega ya realizada evita definir una clasificación de puntualidad para pedidos pendientes y limita el dominio de inferencia. La evidencia de cobertura distingue macroregión, brazo y mediana de la cesta. Entre los tardíos, la mediana es 113,44 BRL para quienes puntuaron y 140,99 BRL para quienes carecen de puntuación. El contraste advierte que la respuesta puede depender de la composición del pedido. El informe de soporte del ajuste distingue también los meses de enero a agosto.

La regla de reloj cambia la magnitud más que el umbral de interés de 0,25 puntos. Una decisión de servicio debe fijar antes qué significa puntualidad. Las sensibilidades apoyan investigar el retraso y medir el resultado de intervenciones con diseño prospectivo. La evidencia disponible no identifica cuánto mejoraría la puntuación si se aplicara una acción.

## Reproducción independiente

El contraste directo de los CSV calcula medias y n sin importar la capa semántica. Usa Poisson por comprador con 2.400 réplicas para un control con pesos diferentes y obtiene [−2,060164; −1,981296]. El método Frisch–Waugh–Lovell con QR pivotado calcula de forma independiente el coeficiente ajustado y la CR1 de comprador. Coincide con −2,001058 y error estándar 0,025726 al redondear a la precisión de publicación.

[Resultados confirmatorios](tables/stat_confirmatory.csv), [sensibilidades](tables/stat_exploration.csv), [cobertura](tables/response_coverage.csv), [cotas](tables/nonresponse_bounds.csv), [coeficientes](tables/model_coefficients.csv), [diagnóstico](tables/model_diagnostics.csv), [soporte](tables/model_support.csv) y [contraste CSV](crosscheck.json).
