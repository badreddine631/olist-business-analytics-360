# Fase 05 · Lectura técnica y empresarial

Ventana CO-01 de compras `[2017-02-01,2018-09-01)`. GEO usa registros publicados de ambos lados sin ventana. Los resultados utilizan PostgreSQL 17.12 y regla 03.1; la capa analítica tiene versión 05.1. El contraste con CSV reproduce los hechos completos de la ventana por grano y una muestra determinista para coordenadas. Cero observado, N/D y suprimido son estados distintos. [Metodología](../../docs/phase05/METHODOLOGY.md) · [Contraste](crosscheck.json)

## M04 · Logística

### M04-Q01 · Pares cronológicos y colas

| Tramo | Candidatos por estado | Pares válidos | p50 horas | p90 horas | p95 horas |
|---|---:|---:|---:|---:|---:|
| Aprobación | 97.118 | 97.106 | 0,34 | 34,49 | 48,21 |
| Preparación hasta transportista | 96.542 | 95.169 | 44,28 | 143,95 | 192,84 |
| Tránsito | 95.461 | 95.434 | 170,50 | 454,30 | 582,14 |
| Entrega total | 95.461 | 95.453 | 244,98 | 554,06 | 701,47 |

Para preparación faltan o fallan 1.373 pares candidatos, frente a 27 para tránsito y 8 para entrega total. La cobertura de preparación es 98,58%, por lo que su mediana y la de tránsito no comparten denominador. La descomposición temporal conserva tramos válidos aunque otro tramo del pedido sea inválido. El fixture de transportista antes de aprobación conserva total cuando compra→entrega sí es cronológico. Los diagnósticos de cronología y entrega ausente se cotejaron a grano pedido con las 98.292 cabeceras a través del CSV. Algunos motivos escasos no se desglosan en el agregado compartible y siguen visibles como diferencia entre candidato/válido o en evidencia histórica. Tránsito tiene el p90 más largo, base para revisar corredores y handoffs, sin identificar el origen de la demora. Operaciones puede medir proporción de hitos con fecha, p90 de cada tramo y porcentaje de excepciones explicadas por operador cuando disponga de eventos nuevos. [Datos](tables/logistics.csv) · [Figura](figures/m04_tramos.png)

### M04-Q02 · Día prometido y sensibilidad horaria

En 95.453 promesas elegibles coinciden ambas coberturas. Fueron 87.654 entregas adelantadas, 1.290 en fecha y 6.509 posteriores. El retraso por día es **6,8191%** contra **8,1705%** por timestamp. Las 1.290 llegadas en fecha explican exactamente **+1,3515 puntos porcentuales** con el reloj de medianoche. En el extracto de CO-01 no hay hora de promesa distinta de medianoche. Entre tardíos, p50 de exceso de 7 días y p90 de 22 días. El máximo mensual de tasa fue marzo de 2018 (1.328/7.003, 18,96%) y el mínimo junio de 2018 (71/6.096, 1,16%). Contrastar las fechas de cierre y cambios de transporte o de promesa con datos nuevos. La concentración temporal no identifica causas. [Promesa y estratos](tables/promise.csv) · [Figura](figures/m04_promesa.png)

### M04-Q03 · Distancia y flete

Por registro, 99.163 de 99.441 fichas de cliente encuentran prefijo y 98.817 son usables por la regla GEO. Vendedor, 3.088 de 3.095 coinciden y 3.047 son usables. La población D contiene 108.967 líneas; 107.191 (98,37%) tienen par CEP usable con p50 **430,44 km** y p90 **1.446,99 km**. Las 1.776 líneas sin distancia se distribuyen en 536 sin referencia, 610 con referencia no usable y 630 con UF discordante. Conservan **37.626,97 BRL** de flete y el total sigue siendo **2.176.408,87 BRL**. Flete leído como importe transaccional por línea. Distancia cero ocurre por compartir referencia aproximada.

La mediana de flete sube de 9,06 BRL en distancia positiva <50 km a 28,86 BRL desde 2.000 km; p90 16,52 y 58,40 BRL. Para entrega total solo monovendedor, la mediana sube de 117,05 a 438,06 horas (11.456 y 5.452 pares). El tramo sin distancia tiene p50 286,30 h en 1.570 pedidos monovendedor, por lo que excluirlo sin estudiar la selección distorsionaría la lectura. Los intervalos alternativos dan un diagnóstico de sensibilidad; el cálculo no usa tarifas, rutas reales, peso para ajustar la inferencia ni costes del transportista. Analítica logística puede solicitar peso, ruta, tarifa y operador para validar la estabilidad dentro de corredores. [Distancia](tables/distance.csv) · [Tiempos mono](tables/distance_mono_delivery.csv) · [Cobertura GEO](tables/geo_coverage.csv) · [Figura](figures/m04_flete.png)

## M05 · Experiencia

### M05-Q01 · Cobertura y distribución

**94.827/95.461 D** tienen al menos una fila de reseña y score de pedido válido (99,34%). Hay **95.347 reseñas** D, 520 más que pedidos con reseña. El grano pedido pondera cada pedido una vez. Última elegible media 4,1560, primera 4,1566 y media intra pedido 4,1563. A nivel reseña la media es 4,1557. En 94.827 scores de pedido, 56.154 son 5 (59,22%) y 12.140 son 1 o 2 (12,80%). La estabilidad de la media demuestra poca diferencia entre métodos de selección en la ventana, pero no acredita representatividad de la respuesta en cada estrato. La distribución y faltantes merecen seguimiento en el mismo calendario. El denominador tampoco remunera ni representa NPS. [Pedidos](tables/review_orders.csv) · [Reseñas](tables/review_rows.csv) · [Otros estados](tables/review_states.csv) · [Figura](figures/m05_cobertura.png)

### M05-Q02 · Brecha descriptiva de score

Comparando pedidos L, hubo **6.357 scores/6.509 casos tardíos** (97,66% de cobertura) y **88.462/88.944 no tardíos** (99,46%). Las medias son **14.441/6.357 = 2,2717** y **379.624/88.462 = 4,2914**, una brecha de **−2,0197 puntos**. Entre quienes respondieron, 3.966/6.357 tardíos y 8.173/88.462 no tardíos puntuaron bajo (1–2). La cobertura difiere, y vendedor, UF, categoría y preparación pueden confundir la comparación. Los estratos comparten ventana y D por brazo, y categoría es por pedidos asociados. Un resultado agregado que no alcanza 30 por brazo es N/D y los resultados de ponderación de entrega permanecen descriptivos. Experiencia puede comparar perfiles de no respuesta en datos nuevos y probar comunicaciones con grupo de control. Cualquier intervalo/método inferencial que modele dependencias se reserva a M11. [Brecha y estratos](tables/review_gap.csv) · [Figura](figures/m05_score_retraso.png)

### M05-Q03 · Presencia observada y revisión temática pendiente

**40.264/95.347 reseñas D** contienen título o mensaje no vacío (42,23%). Hay 11.206 títulos y 38.553 mensajes; son marcas superpuestas. Las marcas no describen temas, idioma, calidad o satisfacción. Se preparó el protocolo determinista de muestra y stopwords portugués, TF-IDF y Kappa aplicados a fixtures ficticios. El trabajo temático real está **NOT_RUN**, dos revisores, Kappa aplicado y difusión **BLOCKED**. Los comentarios reales no se procesaron para extraer términos o temas. [Protocolo](../../docs/phase05/COMMENTS_PROTOCOL.md) · [Marcas](tables/review_rows.csv)

## M06 · Vendedores

### M06-Q01 · Actividad, escala y atribución

En D aparecen 2.925 vendedores, 108.967 líneas, **96.795 pares pedido-vendedor distintos** y **95.461 pedidos distintos**. La suma de GMV por línea conserva los **13.069.228,77 BRL**. Top 5 de vendedores 7,74%, top 20 21,30% y top 500 78,79%. El grupo ≥100 líneas tiene 233 vendedores, 68.073 líneas y 7.000.332,05 BRL; los 1.592 con menos de diez líneas tienen mediana de dos meses activos. Con umbral ≥200, el grupo grande baja a 98, y el importe a 5.050.238,37 BRL. Priorizar revisión de calidad en vendedores que sostienen volumen, sin omitir tamaños pequeños en evaluación ni equiparar GMV a ingresos de plataforma. Medir frecuencia de incidencia por volumen y estabilidad al variar umbral. [Escalas](tables/seller_scale.csv) · [Concentración](tables/seller_concentration.csv) · [Figura](figures/m06_concentracion.png)

### M06-Q02 · Scorecard y sensibilidad

Mínimo de 30 scores válidos y 30 promesas elegibles por vendedor deja **609/2.925 (20,82%)**. Score equilibrado p50 **87,29** y p90 **92,66**. Sobre los 609, n mediano de score 66, mediana de tasa de retraso 5,61% y mediana de score de pedido 4,23. El p50 compuesto cambia de 84,58 a 90,13 con pesos de retraso de 30 a 70%. Mantienen banda 540/609 (88,67%) y 576/609 (94,58%) frente al equilibrio. Subir el mínimo de 20 a 50 reduce elegibles de 782 a 406. Que una ponderación suba el score describe la escala de componentes, no una mejora operativa. Revisar sensitividad antes de usarlo como selección privada de casos, seguir cobertura y componentes y abstenerse de puntuar con muestras blandas. [Escenarios y componentes](tables/scorecard.csv) · [Estabilidad](tables/scorecard_bands.csv) · [Figura](figures/m06_scorecard.png)

### M06-Q03 · Mono, multi y ausencia de vendedor

94.193 D son mono y 1.268 multi. Hay 728 cabeceras sin vendedor en el diagnóstico O y 0 D en ese grupo. El grupo mono aporta **12.801.537,17 BRL** y el multi **267.691,60 BRL**. Los pares consideran más de un vendedor en cada pedido multi y no se suman como cabeceras. Mono registra 6.496/94.185 tardíos (6,90%) y 4,17 puntos de media sobre 93.573 scores. Multi registra 13/1.268 (1,03%) y 2,86 puntos sobre 1.254. Menos retraso con peor score es un contraejemplo a tratar todo el score como evaluación de puntualidad. El tamaño, composición y resultados de cesta impiden atribuir valoración o retraso a cada vendedor. Operaciones puede revisar evidencia de pedidos complejos y etapas por separado si recibe eventos de envío por participante. [Mono/multi/ninguno](tables/seller_type.csv) · [Diagnóstico O](tables/seller_header_diagnostic.csv)
