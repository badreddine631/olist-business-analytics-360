# Auditoría técnica de datos · Fase 01

**Versión v0.1 · 28/11/2026 · Olist Business Analytics 360°**

El ZIP del propietario pasó la validación CRC. Se leyeron **11 CSV, 1.559.764 registros y 70 columnas**, con coincidencia exacta de recuentos por tabla frente al maestro. La cifra total suma granos heterogéneos. El SHA-256 del ZIP es `3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057`.

El mayor riesgo cuantificado fue combinar hechos del pedido mediante un join directo. En una población fija de **98.665 pedidos**, añadir ítems, pagos y reseñas al mismo join produjo **118.307 filas**. La suma de pagos aumentó un **28,84%** y la de precio más flete un **5,05%**. La preagregación por pedido mantuvo ambos totales exactos de la población. Estos importes se usan como prueba de integración.

## 1. Integridad, método y perfilado

| Tabla | Filas | Columnas | Filas exactas adicionales |
|---|---:|---:|---:|
| Customers | 99.441 | 5 | 0 |
| Geolocation | 1.000.163 | 5 | 261.831 |
| Orders | 99.441 | 8 | 0 |
| Order items | 112.650 | 7 | 0 |
| Payments | 103.886 | 5 | 0 |
| Reviews | 99.224 | 7 | 0 |
| Products | 32.951 | 9 | 0 |
| Sellers | 3.095 | 4 | 0 |
| Category translation | 71 | 2 | 0 |
| Closed deals | 842 | 14 | 0 |
| Leads | 8.000 | 4 | 0 |

Se verificaron CRC y bytes antes de interpretar. El auditor validó los nombres del ZIP, rechazó rutas inseguras y extrajo en un directorio temporal con archivos nuevos. Los 11 CSV se leyeron como UTF-8 delimitado por coma mediante un lector estricto que respeta comillas y saltos internos. La primera fila se tomó como cabecera. Se separaron los tokens vacíos, los compuestos solo por espacios y los no vacíos con espacios de borde. Se conservaron nombres de columnas y tipos físicos inferidos a partir de los tokens. Los tokens no vacíos cumplieron los formatos diagnósticos aplicados a identificadores, fechas, prefijos, indicadores y magnitudes. Las pruebas de formato y los tipos lógicos usan la versión recortada en memoria y las claves con ausencia quedan fuera de los grupos de clave. En `reviews`, 2 títulos y 27 mensajes contenían únicamente espacios. Los textos y los identificadores individuales no figuran en las evidencias.

Duplicado exacto significa igualdad de todos los valores brutos parseados de un registro, con distinción de espacios. Los recuentos «adicionales» descuentan la primera fila de cada grupo. Los duplicados de clave se cuentan por separado sobre los componentes presentes tras trim. Para cada columna, el perfil ofrece cardinalidad, nulos, ejemplos seguros, tipo semántico, formatos incompatibles, agregados y frecuencias cuando aplican. Las categorías incluyen frecuencias completas y las ciudades, una distribución sin rótulos. Los cuantiles usan interpolación lineal. Para variables numéricas con IQR positivo se calcularon cercas de Tukey de 1,5 × IQR, y para IQR cero se conservaron cuantiles y controles de dominio. El valor extremo estadístico queda registrado como observación. Los checks de dominio se evalúan sobre tokens válidos y los de cobertura de joins distinguen clave faltante de clave presente sin vínculo.

El [manifiesto](source_manifest.csv) registra SHA-256, bytes, recuento, formato y procedencia. Se encontraron cuatro PDF, frente al inventario previo que solo mencionaba el Deed. La verificación de fichas y licencia se explica en [SOURCES.md](../../docs/phase01/SOURCES.md). En esta entrega el hash identifica una copia local concreta y la comparación con el editor fue documental.

## 2. Claves, repetición y cardinalidades

| Vínculo o clave | Diagnóstico | Implicación |
|---|---|---|
| Orders → Customers, R01 | 99.441 coincidencias en cada lado, 1:1, sin claves faltantes | `customer_id` identifica el registro de cliente asociado al pedido en este extracto. |
| Identidad persistente, R13 | 96.096 `customer_unique_id` distintos y 2.997 con más de un registro. Máximo 17 registros | El grupo por identidad persistente se usa para estudiar repetición observada. |
| Items → Orders, Products y Sellers, R02–R04 | Los 112.650 ítems enlazan en cada vínculo. Hay 775 pedidos sin ítems. La clave `(order_id, order_item_id)` es única | Conservar grano de ítem y declarar población al subir a pedido. |
| Payments → Orders, R05 | Los 103.886 pagos enlazan. Hay 1 pedido sin registro de pago. La clave `(order_id, payment_sequential)` es única | Las líneas de pago requieren agregación para comparar con importes de pedido. |
| Reviews → Orders, R06 | Las 99.224 reseñas enlazan con 98.673 pedidos, 768 pedidos sin reseña. Hay 547 `order_id` y 789 `review_id` repetidos. El par `(review_id, order_id)` es único en el extracto | Conservar las dos multiplicidades y definir una regla explícita para reseñas múltiples. |
| Products → Category Translation, R07 | 32.328 enlazan, 610 sin categoría, 13 con categoría sin traducción (2 categorías) | Conservar el rótulo original y la ausencia en campos distintos. |
| Customers/Sellers → Geolocation, R08–R09 | N:N en ambos enlaces. El left join por prefijo llevaría compradores a 15.083.733 filas y vendedores a 435.094 filas | Resolver el prefijo como referencia aproximada antes de atributos o distancias. |
| Leads → Closed deals, R10 | 842 claves coincidentes, 1:1. 7.158 leads sin acuerdo observado; todos los acuerdos enlazan | Documentar censura, elegibilidad y ventana. |
| Closed deals → Sellers/Items, R11–R12 | 380 coincidencias de vendedor de 842, 462 sin vínculo. En el otro sentido, 2.715 vendedores y 107.606 filas de ítems no enlazan con acuerdos | Las dos publicaciones tienen poblaciones y ventanas distintas. |

El [detalle de relaciones](relationship_checks.csv) expone ambos lados, nulos, claves y filas sin coincidencia, porcentajes sobre todos los registros y sobre no nulos, distribuciones de multiplicidad y tamaño de join. El tamaño esperado de un inner join es la suma del producto de multiplicidades por clave compartida. El left join añade las filas izquierdas sin coincidencia. [key_checks.csv](key_checks.csv) desglosa las claves candidatas y el [diagrama conceptual](../../docs/phase01/OBSERVED_SCHEMA.md) resume el esquema observado.

## 3. Tiempo de pedido, estados y secuencia

Las compras se observaron del **4/09/2016 al 17/10/2018**. Septiembre de 2016 y octubre de 2018 son meses frontera truncados. Noviembre de 2016 tiene 0 registros, diciembre de 2016 tiene 1 y septiembre de 2018 tiene 16 en 11 días. El gráfico indica densidad de registros y días con observaciones. La presencia de todos los días tampoco demuestra cobertura comercial completa.

![Cobertura mensual observada de pedidos](order_purchase_coverage.png)

Los 99.441 pedidos se reparten en ocho estados. Hay 96.478 `delivered`, 1.107 `shipped`, 625 `canceled`, 609 `unavailable`, 314 `invoiced`, 301 `processing`, 5 `created` y 2 `approved`. En `delivered` faltan 14 aprobaciones, 2 entregas al transportista y 8 entregas al comprador. En otros estados, la ausencia de una fecha posterior puede ser esperable, como una entrega real pendiente en `shipped`. [order_status_dates.csv](order_status_dates.csv) documenta poblaciones y ausencias por campo.

| Regla en todos los estados | Pares válidos | Invertidos por hora | Invertidos por día |
|---|---:|---:|---:|
| Aprobación antes de compra | 99.281 | 0 | 0 |
| Transportista antes de compra | 97.658 | 166 | 2 |
| Transportista antes de aprobación | 97.644 | 1.359 | 680 |
| Entrega al comprador antes de compra | 96.476 | 0 | 0 |
| Entrega al comprador antes de aprobación | 96.462 | 61 | 38 |
| Entrega al comprador antes de transportista | 96.475 | 23 | 20 |
| Estimación antes de compra | 99.441 | 0 | 0 |

La hora de la estimación se registra a medianoche en el extracto. Entre 96.476 pares válidos, **1.292** entregas ocurrieron después de la hora estimada pero durante el mismo día. La resolución elegida altera la definición de retraso. En 6 de 2.963 pedidos con estado distinto de `delivered` consta una fecha real de entrega. El límite de envío de ítems llega a abril de 2020. Aparece antes de la aprobación en 127 de 112.635 pares válidos y a más de 90 días de la compra en 8 de 112.650. El límite es un plazo registrado. Las zonas horarias y precisiones de captura de origen siguen indeterminadas. [date_sequence.csv](date_sequence.csv) · [temporal_coverage.csv](temporal_coverage.csv)

## 4. Importes, métodos y reconciliación

Los importes observados se pasaron de tokens decimales a céntimos enteros sin redondeo binario. Para comparar se sumaron `price + freight_value` e importes `payment_value` por pedido. Se exigió presencia de ambos lados y parseo válido de todas las líneas de ese pedido. El signo corresponde a pagos menos ítems con flete. Se conservó igualdad exacta y se informó por separado el margen diagnóstico de **±BRL 0,01**, equivalente a una unidad de granularidad declarada en el auditor. El margen no cambia importes ni atribuye una causa.

| Resultado agregado | Pedidos |
|---|---:|
| Unión de cabecera, ítems y pagos | 99.441 |
| Comparables con ambos lados, 99,22% de la unión | 98.665 |
| Solo pagos | 775 |
| Solo ítems | 1 |
| Igualdad exacta | 98.089 |
| Diferencia absoluta de un céntimo | 273 |
| Diferencia absoluta superior a un céntimo, 0,307% de comparables | 303 |

El delta va de **−BRL 51,62** a **+BRL 182,81** con mediana cero. Hay 98 diferencias absolutas por encima de BRL 10,00 y 299 discrepancias fuera de tolerancia en el estado `delivered` sobre 96.477 comparables de ese estado. La reconciliación no permite determinar la causa. Los importes son BRL operativa según la especificación del proyecto y la procedencia brasileña.

No hubo importes negativos entre las tres columnas monetarias de pedidos. Hubo 383 registros de flete cero y 9 pagos de valor cero. De estos pagos, 6 son `voucher` y 3 `not_defined`. Se registraron 2 líneas `credit_card` con cero cuotas. Conservar estos casos para revisar el significado de su registro. [payment_methods.csv](payment_methods.csv) · [payment_reconciliation.csv](payment_reconciliation.csv)

### Prueba de conservación en la misma población

| Escenario | Filas de salida | Ítems + flete, BRL | Pagos, BRL |
|---|---:|---:|---:|
| Sumas independientes, 112.647 ítems y 103.056 pagos | Dos conjuntos | 15.843.409,78 | 15.846.280,17 |
| Join directo ítems × pagos | 117.601 | 16.566.543,85 | 20.308.134,71 |
| Join anterior más left join de reseñas | 118.307 | 16.643.587,84 | 20.416.842,54 |
| Preagregación por pedido previa al join | 98.665 | 15.843.409,78 | 15.846.280,17 |

En la tercera fila se repitieron 12.918 pedidos de la población común. La prueba verifica conservación por cada fuente. Una diferencia real entre fuentes, documentada en la reconciliación, puede mantenerse después de corregir la multiplicación. [fanout_checks.csv](fanout_checks.csv)

## 5. Reseñas, productos y geografía

**Reseñas.** La cobertura es 98.673 de 99.441 pedidos. Todas las notas están entre 1 y 5. Se encontraron 11.566 títulos y 40.950 mensajes no vacíos tras excluir tokens de espacio. Las puntuaciones y la cobertura de texto se evalúan en el grano de reseña. Se omitió el texto original de salidas, muestras y logs. [review_text_coverage.csv](review_text_coverage.csv) · [category_frequencies.csv](category_frequencies.csv)

**Productos.** Hay 610 ausencias en categoría, longitud de nombre, longitud de descripción y número de fotos, comprobadas campo por campo. Hay 2 ausencias en cada atributo de peso o dimensiones. Entre pesos válidos hay 4 ceros y un máximo de 40.425 g. Las dimensiones máximas observadas son 105 cm de largo, 105 cm de alto y 118 cm de ancho, calculadas por separado. Las dos categorías sin traducción y los productos sin categoría requieren tratamientos distintos. [translation_coverage.csv](translation_coverage.csv) · [column_profile.csv](column_profile.csv)

**Geografía.** Los **19.015 prefijos** de geolocation incluyen **17.972** con más de una fila y **17.781** con más de un par de coordenadas. El máximo es 1.146 filas y 746 pares por prefijo. Hay 8 prefijos con más de una UF registrada. Se observaron ceros iniciales en 23.995 filas de clientes, 1.027 de vendedores y 245.733 de geolocalización. No se observaron prefijos de menos de cinco dígitos. Quedaron 278 registros de clientes y 7 de vendedores sin prefijo coincidente en geolocation, con coberturas del 99,72% y 99,77%.

Entre prefijos cubiertos, faltó una UF coincidente en 35 de 3.088 vendedores y en 0 de 99.163 registros de clientes. Al exigir prefijo, estado y ciudad, quedaron 130 vendedores y 40 clientes sin coincidencia exacta. Tras recortar, pasar a minúsculas, retirar diacríticos y reducir separadores en memoria, quedaron 121 y 24. Se detectaron 31 pares fuera de un rectángulo heurístico para Brasil (latitud −34 a 6, longitud −74 a −25), y 0 infracciones del rango mundial. Para inferencia espacial posterior haría falta una referencia de límites y una regla explícita de consolidación de prefijos. [geolocation_diagnostics.csv](geolocation_diagnostics.csv)

## 6. Captación B2B, enlaces y censura

El primer contacto observado va del **14/06/2017 al 31/05/2018**. Los acuerdos publicados van del **5/12/2017 al 14/11/2018**. La intersección de rangos es 5/12/2017 02:00 a 31/05/2018 00:00, con 6.168 fechas de contacto en ese intervalo de marcas. Se usó medianoche para representar un contacto con precisión de día. Un acuerdo queda antes de su día de contacto. La mediana diagnóstica del tiempo entre esas dos marcas es 14,65 días y el máximo, 427,55. Los 842 acuerdos tienen `seller_id` distintos. Entre sus atributos, 779 `has_company`, 778 `has_gtin`, 776 `average_stock` y 773 tamaños de catálogo están ausentes. En ingresos mensuales declarados hay 797 ceros de 842 observaciones y se desconoce su significado.

De los 380 acuerdos con vendedor enlazado y compra fechada, todos tienen alguna actividad observada a partir del momento de acuerdo. Ninguno de esos acuerdos tiene actividad observada antes en esta unión. **17 acuerdos** aparecen después de la última compra del archivo. Los recuentos con al menos 30, 60 y 90 días potenciales hasta ese corte son 806, 775 y 746. Dentro de esas poblaciones se observó actividad en los primeros 30, 60 y 90 días en 130, 247 y 316 acuerdos, respectivamente. El uso de la compra máxima permite comparar elegibilidad matemática. La escasez de observaciones en septiembre y octubre de 2018 reduce su valor como cierre operacional. Esta prueba mide enlace y posibilidad de seguimiento. El resultado final de leads, actividad real fuera de la muestra y desempeño comercial permanecen indeterminados. [funnel_diagnostics.csv](funnel_diagnostics.csv)

## 7. Prioridades para revisión

- **Crítico.** Evitar agregaciones infladas por fan-out monetario y fijar una población común en pruebas de conservación.
- **Alto.** Definir elegibilidad y precisión de fechas, cubrir discrepancias de pagos, preservar grano de reseña y evaluar censura de captación y resolución geográfica.
- **Medio.** Documentar categorías sin traducción, pesos cero, datos declarados incompletos, variantes textuales y diferencias de referencia.
- **Bajo.** Investigar extremos estadísticos descriptivos y variantes sin efecto probado en una regla de negocio.

Las propuestas y sus efectos pendientes se describen en [ISSUES_LOG.md](../../ISSUES_LOG.md), [DECISION_LOG.md](../../DECISION_LOG.md) y [LIMITATIONS.md](../../LIMITATIONS.md). El [informe de pruebas](test_report.md) documenta resultados de ejecución. Las comprobaciones con casos detectados se consultan con sus propios denominadores en [quality_checks.csv](quality_checks.csv).
