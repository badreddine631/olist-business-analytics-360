# Fase 04 · Resultados y decisiones defendibles

Se utilizó PostgreSQL 17.12 con la release `48e813c021ad5813914b82a8f482bb772f2998e699ebbbb9f00bc0db6df845b5`. Toda conclusión principal usa CO-01 `[2017-02-01, 2018-09-01)`, salvo las ventanas fijas RFM y las comparaciones especificadas. Los importes representan BRL transaccionales del extracto. La capa de informes redondea solo al presentar. [Metodología](../../docs/phase04/METHODOLOGY.md) · [Contraste independiente](crosscheck.json)

## M01 · Ventas

### M01-Q01 · ¿Dónde cambian pedidos, valor y tamaño de cesta?

En los 19 meses de CO-01 hay 98.292 cabeceras y 95.461 D (97,12% de las cabeceras). Se observaron 108.967 líneas D, 13.069.228,77 BRL de mercancía y 2.176.408,87 BRL de flete. La suma de U es 15.245.637,64 BRL y el ticket resulta de dividirla entre 95.461 pedidos completos. Las líneas y los importes se atribuyen al día de compra. El acumulado anterior al 01/02/2017 suma 1.129 cabeceras, 1.017 D y 152.269,34 BRL de mercancía. Después del 31/08/2018 aparecen 20 cabeceras y cero D, con GMV y ticket N/D. Los estados son la clasificación final observada. Los huecos entre meses, las observaciones en fechas parciales y la supresión se identifican en las tablas. [Serie](tables/sales_month.csv) · [Estados](tables/sales_status.csv) · [Total por ámbito](tables/sales_scopes.csv)

Los 19 meses principales cubren todos sus días de compra y proporcionan 18 MoM y 7 YoY. El criterio de sensibilidad ≥95% conserva exactamente las mismas parejas dentro de CO-01. Enero de 2017 solo cubre 27/31 días. Si se usase indebidamente como base, febrero parecería crecer 109,51% y enero de 2018 727,06%. Se muestran como alertas diagnósticas, fuera de la serie comparable. Noviembre de 2017 tuvo el máximo tanto de GMV (987.765,37 BRL) como de cabeceras (7.544). De octubre a noviembre, GMV +52,37% y pedidos +62,90%. En diciembre, GMV −26,50% y pedidos −24,80%. Junio de 2018 cayó 12,43% frente a mayo, aunque su YoY fue +102,90%. Agosto de 2018 combina más pedidos que julio con menos GMV y ticket menor (155,17 frente a 166,88 BRL). [Cobertura y variantes](tables/coverage_sensitivity.csv) · [GMV](figures/m01_gmv.png) · [Pedidos](figures/m01_orders.png)

El MAD alerta en mayo/agosto/noviembre de 2017 y junio/julio de 2018. Julio subió apenas 1,39% MoM pero sigue lejos de su mediana previa, mientras que junio/julio comparten una base de dispersión baja. Ninguna alerta identifica una causa. La historia contiene solo siete observaciones con homólogo anual completo, y noviembre carece de un segundo noviembre comparable. Operaciones comerciales puede cruzar estas fechas con campañas, cambios de canal y disponibilidad si recupera esos registros. El éxito de la revisión se mide por cambios trazables a factores comprobables y menos alertas sin explicación, usando un umbral revisado sobre más historia.

### M01-Q02 · ¿Cuánto explican volumen, mezcla y precio observado?

Se fija agosto de 2018 como último cierre íntegro, con julio de 2018 para MoM y agosto de 2017 para YoY. El puente conserva íntegramente el importe y muestra altas y bajas del universo de líneas con precio válido.

| Base → agosto 2018 | Categorías comunes | Volumen BRL | Mezcla BRL | Precio BRL | Nuevas BRL | Ausentes BRL | Δ GMV BRL |
|---|---:|---:|---:|---:|---:|---:|---:|
| Julio 2018 (867.953,46) | 64 | +22.575,88 | −13.753,64 | −38.182,34 | +199,87 | −216,59 | **−29.376,82** |
| Agosto 2017 (554.699,70) | 58 | +266.269,51 | −8.848,12 | +21.112,12 | +6.790,41 | −1.446,98 | **+283.876,94** |

El residual antes de redondeo fue **0 exacto** en ambos. En MoM, las unidades con precio de las categorías comunes pasaron de 6.957 a 7.138 y el volumen por sí solo habría elevado GMV. `relogios_presentes` cae 25.397,73 BRL y el resto agregado cae 17.940,32 BRL. `beleza_saude` compensa 15.866,79 BRL. En YoY el grueso corresponde al volumen común (4.781→7.082 líneas). `beleza_saude` aporta 70.360,78 BRL a la diferencia total, y el resto agregado 151.575,35 BRL. La mezcla total resta en ambas comparaciones. Las diferencias de precio son de promedios ponderados por unidades, con posible cambio de composición dentro de cada grupo. Comercial puede usar el puente como instrumento de diagnóstico y mantener un panel paralelo de referencias repetidas con cobertura publicada. [Reconciliación](tables/decomposition.csv) · [Aportes](tables/decomposition_categories.csv) · [MoM](figures/m01_decomposition_mom.png) · [YoY](figures/m01_decomposition_yoy.png)

### M01-Q03 · ¿Dónde se concentra el GMV?

| Dimensión | Grupos | Top 5 | Top 10 | Top 20 |
|---|---:|---:|---:|---:|
| Vendedor | 2.925 | 7,74% | 13,33% | 21,30% |
| Categoría | 74 | 39,94% | 62,45% | 84,06% |
| UF del comprador | 27 | 73,92% | 87,91% | 98,42% |

Cada dimensión reconcilia al céntimo con 13.069.228,77 BRL. Los cinco primeros vendedores suman 1.012.156,95 BRL y los 500 primeros 10.297.580,46 BRL (78,79%). Las cinco primeras categorías suman 5.219.481,57 BRL, incluidos grupos desconocidos en el denominador. Hay 169.057,10 BRL sin categoría explícita. SP aporta 5.015.972,39 BRL (38,38%), RJ 1.739.385,75 BRL y MG 1.532.453,03 BRL. Un vendedor recibe solo sus líneas. Un pedido puede asociarse a varios vendedores, así que los pedidos asociados quedarían solapados. Comercial puede priorizar contraste territorial y catálogo. Los datos de oferta activa y el alcance del canal son necesarios antes de evaluar dependencia económica o cuota externa. [Concentración](tables/concentration.csv) · [Categorías](tables/category_concentration.csv) · [UF](tables/territories.csv) · [Curva](figures/m01_concentration.png) · [Mapa tabular de UF](figures/m01_uf.png)

## M02 · Clientes

### M02-Q01 · ¿Cuántos vuelven y cuánto gastan en la ventana?

De 92.416 B persistentes en CO-01, 89.675 compraron una vez, 2.524 dos y 217 tres o más. Repetición de ventana 2.741/92.416 = 2,97%. Había 39 con alguna D anterior observable y 92.377 con primera compra observada en CO-01 respecto del extracto. La observación comienza tarde para parte de la clientela. En marzo–agosto de 2018 repitieron 631/38.487 (1,64%) y en junio–agosto 208/18.390 (1,13%). Una ventana corta reduce oportunidades de volver y las poblaciones cambian. Por UF se agrupan compras de esa UF, una misma persona puede integrar más de un denominador. Por ejemplo, en SP se observan 38.797 compradores y 1.196 con al menos dos entregas en SP según la tabla aplicable. [Ventanas](tables/customer_windows.csv) · [UF](tables/customer_uf.csv) · [Frecuencia](tables/frequency.csv)

El gasto histórico de 15.245.637,64 BRL equivale a 164,97 BRL por comprador observado con U, mediana 107,78. Unos 42.835 quedan bajo 100 BRL y 10.179 alcanzan 300 BRL. El decil superior de tamaño redondeado al alza (9.242 compradores) concentra 5.830.893,72 BRL, 38,25%. El gasto incluye flete y deja fuera margen, devoluciones y actividad posterior. Como todas las U de la ventana entregaron importes completos, el gasto total de B reconcilia con GMV + flete. CRM puede comparar intervalos equivalentes en un piloto de segunda compra con asignación aleatoria, prevalencia base, número de compras y bajas de comunicaciones. [Bandas](tables/spending.csv) · [Decil](tables/spend_concentration.csv) · [Distribución](figures/m02_spend.png)

### M02-Q02 · ¿Qué segmentos se sostienen al cambiar la ventana?

Con referencia 01/09/2018, el RFM de marzo–agosto distribuye 38.487 B en 295 recientes frecuentes, 15.020 recientes de una compra, 15.292 más distantes, 3.204 de mayor gasto observado y 4.676 intermedios. Los frecuentes tienen 38,80 días medios, 2,07 pedidos y 320,82 BRL de gasto medio. Los recientes de una compra tienen 39,75 días y 160,18 BRL. El grupo de gasto alto tiene 322,99 BRL medios aunque su frecuencia media es 1,04. Esto evita interpretar frecuencia, importe y recencia como un atributo único. No hay casos incompletos en estas ventanas. Al exigir solo compradores con todas las cestas completas, los tamaños y las asignaciones quedan idénticos. [Perfiles](tables/rfm_segments.csv) · [RFM](figures/m02_rfm.png)

De los 18.390 B del corte de tres meses, 7.391 conservan etiqueta (40,19%). De los 15.020 recientes de una compra del corte largo, 7.287 conservan la etiqueta en el corto y 4.196 pasan a más distantes. Los habituales del corte corto son 104. La distribución relativa y la oportunidad de acumular frecuencia cambian. Para un piloto de CRM, fijar corte y reglas antes de observar respuesta, priorizar una hipótesis verificable sobre recientes de una compra, y medir repetición a plazo fijo frente a un grupo de control con elegibilidad y consentimiento registrados. [Transiciones](tables/rfm_transitions.csv)

### M02-Q03 · ¿Qué muestran las cohortes con observación equivalente?

| Regla | Cohortes elegibles a k=6 | Denominador fijo | k=1 | k=6 |
|---|---:|---:|---:|---:|
| Primera observada CO-01 | 13 | 54.572 | 262 (0,480%) | 127 (0,233%) |
| Excluir febrero–abril 2017 | 10 | 48.179 | 234 (0,486%) | 111 (0,230%) |
| Lavado mínimo 60 días | 11 | 50.464 | 252 (0,499%) | 122 (0,242%) |

Mes 0 es el 100% por construcción. Un comprador puede no estar activo en k=1 y estarlo en k=2. Eso permite oscilaciones, como k=3 (144/54.572) a k=4 (156/54.572). La cohorte de agosto de 2018 (6.145 B) aporta k=0 y los meses siguientes están censurados. El patrón de tasa puntual baja se conserva con los recortes; los tamaños son distintos y no se estima supervivencia ni cancelación. KPI-44 devuelve N/D por falta de seguimiento con evento definitivo. Una medición futura necesita historial previo, seguimiento posterior e identificación persistente, además de consentimientos y exposición al programa. [Celdas](tables/cohorts.csv) · [Curvas](tables/cohort_curves.csv) · [Mapa de calor](figures/m02_cohorts.png) · [Sensibilidad](figures/m02_cohort_curves.png)

## M03 · Productos

### M03-Q01 · ¿Cuánto valor concentra el catálogo?

ABC principal considera 31.835 productos con GMV positivo en CO-01. Clase A agrupa 8.255 (25,93%) y alcanza 10.455.580,12 BRL (80,0015%), B 10.946 y 1.960.825,56 BRL, C 12.634 y 652.823,09 BRL. Los tramos reconcilian a 13.069.228,77 BRL. El corte previo del bloque explica el pequeño exceso de A sobre 80%. Los primeros 1.000 productos aportan 39,97% del GMV, los primeros 5.000 69,94%. Pasar de 70/90 a 85/97 amplía A de 5.016 a 10.702 referencias. De 31.835, 31.830 registran peso y tres dimensiones positivos. En una misma banda de 5–19 unidades, el GMV medio por referencia va de 72,41 BRL en C a 1.299,98 BRL en A. ABC y demanda en unidades describen criterios distintos. Categoría puede priorizar auditoría de fichas y vigilar estabilidad de ABC con margen, disponibilidad y ventanas equivalentes antes de decidir surtido. [ABC](tables/product_abc.csv) · [Pareto](figures/m03_pareto.png) · [Dispersión](figures/m03_volume_value.png) · [Cobertura de etiquetas](tables/category_coverage.csv)

### M03-Q02 · ¿Son frecuentes las combinaciones de referencias?

De 95.461 cestas BASK, 92.301 contienen una referencia distinta, 2.777 dos y 383 tres o más. Se generaron 4.366 combinaciones observadas y 3.952 pares únicos, de los que 91 tienen ≥30 cestas para cada producto. Dos pares alcanzan ≥20 coocurrencias (29–34), uno ≥30, ninguno ≥50. Soporte entre **0,0304% y 0,0356%** sobre el total BASK. Considerando ambas direcciones, confianza de **6,36% a 30,91%**, y lift **39,68 a 191,60**. Un lift alto parte de bases marginales pequeñas y convive con muy pocas cestas sobre el total. No sustenta un despliegue generalizado. Los rangos carecen de etiquetas de pares y se publican aquí porque cada par tiene al menos diez compradores distintos. Una prueba experimental de complementariedad requeriría datos recientes, exposición y margen, con revisión de compras conjuntas y efectos adversos. [Cesta](tables/basket_summary.csv) · [Rangos anónimos](tables/basket_anonymous_diagnostics.csv) · [Figura](figures/m03_baskets.png) · [Coste](performance.json)

### M03-Q03 · ¿Coinciden volumen, media y percentiles de precio?

Se compararon seis categorías de mayor GMV de CO-01 con umbral de 100 líneas válidas por celda interpretada. Todo ítem D de CO-01 tiene precio válido. Se observaron 1.523 líneas sin categoría (169.057,10 BRL) y 22 con código y traducción ausente (5.240,58 BRL). En belleza y salud, julio→agosto de 2018 pasa de 770 a 835 líneas, la media sube de 134,45 a 142,98 BRL y el p50 baja de 86,00 a 79,90 BRL, con p90 estable en 330 BRL. `relogios_presentes` cae de 521 a 411 líneas, media 182,66→169,75 BRL y p90 389,00→299,90 BRL. Sin embargo su p50 sube de 99,00 a 117,87 BRL al mirar agosto 2017→2018, a la vez que baja la media de 171,43 a 169,75 BRL. La falta de acuerdo entre media y cuantiles impide hablar de un cambio homogéneo. Precios y catálogo pueden reunir panel de SKU comparables, distinguir promoción y disponibilidad, e informar qué proporción de líneas e importe representa antes de discutir cambios de precio de la misma referencia. [Cortes](tables/price_comparisons.csv) · [Series](tables/price_trend.csv) · [Paneles](figures/m03_prices.png)

## Método, alcance y límites de comprobación

El paquete preserva el modelo original y la población aprobada. No incorpora datos externos. El contraste independiente reabre el ZIP por stdlib, agrupa por sus propias claves y usa centavos enteros. Las pruebas de permisos, filtros, empate, censura, reconciliación y estabilidad de salida constan en el [informe de pruebas](test_report.md). El rendimiento es de una ejecución local, dependiente de datos, planes y caché. Los archivos de continuidad registran alternativas, problemas y limitaciones pendientes.
