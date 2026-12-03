# Informe técnico de Financial Analytics

## M10-Q01 · Conciliación por pedido

En CO-01 hay 98.292 encabezados. El grano pedido compara fuentes completas después de sumar cada lado por separado. Un pedido con dos ítems y dos pagos conserva sus dos valores de cada lado; el producto cartesiano duplicaría ambos. En 97.564 comparables, 97.003 cierran exactamente, 270 tienen diferencia absoluta de un céntimo y 291 la superan. Los 728 restantes solo presentan pago. El denominador de KPI-34 es 97.564 y el valor es **0,2983 %**. El resultado depende del criterio de un céntimo y del universo común.

| Ámbito | Encabezados | Comparables | Cesta BRL | Pagos comparables BRL | Δ firmado BRL |
|---|---:|---:|---:|---:|---:|
| CO-01, todos | 98.292 | 97.564 | 15.649.015,08 | 15.651.746,12 | +2.731,04 |
| CO-01, entregados | 95.461 | 95.461 | 15.245.637,64 | 15.248.329,77 | +2.692,13 |
| Histórico completo | 99.441 | 98.665 | 15.843.409,78 | 15.846.280,17 | +2.870,39 |

Para cancelaciones hay 577 encabezados, 446 con valores comparables y 131 con solo pago. En los comparables su saldo es +32,01 BRL. Los restantes estados se publican por separado y pueden conservar cobertura baja. La suma absoluta CO-01 es 3.001,72 BRL. En el histórico asciende a 3.271,95 BRL, con 98.089 exactos, 273 al céntimo, 303 por encima, 775 solo pago y 1 solo ítem. Los datos no permiten fechar el cobro, deducir reembolsos ni resolver los motivos de los descuadres. El signo conserva la dirección; el absoluto evita que discrepancias opuestas se compensen en auditoría.

La composición de la cesta entregada es 13.069.228,77 BRL de mercancía y 2.176.408,87 BRL de flete, con media de 159,71 BRL por pedido con cesta completa. El flete supone el 14,28 % de ese valor. Los pagos comerciales en toda CO-01 (15.805.992,53 BRL) usan una población más amplia que los pagos del universo comparable. La diferencia entre esas dos cifras refleja la diferencia de universos. En febrero de 2017, 1.653 cestas entregadas suman 271.239,32 BRL. Noviembre de 2017 registra el mayor importe mensual de la ventana, 1.153.364,20 BRL en 7.289 cestas. Agosto de 2018 registra 985.491,64 BRL en 6.351 cestas. El crecimiento de la serie recoge cambios de volumen y composición y la ventana disponible es insuficiente para aislar estacionalidad. Las tablas de conciliación y de cesta conservan las series mensuales y los estados faltantes para detectar cambios sin recortar artificialmente la serie.

## M10-Q02 · Medios, cuotas y concentración

| Medio | Líneas | Pedidos con el medio | Importe BRL |
|---|---:|---:|---:|
| Crédito | 75.954 | 75.666 | 12.383.906,03 |
| Boleto | 19.524 | 19.524 | 2.835.607,78 |
| Voucher | 5.672 | 3.803 | 369.474,19 |
| Débito | 1.518 | 1.517 | 217.004,53 |
| Sin método definido | 2 | 2 | 0,00 |
| Total | 102.670 | 98.292 | 15.805.992,53 |

La suma de líneas por medio es aditiva. La de pedidos cuenta algunos pedidos en más de un medio. Hay 704 pedidos con varias líneas de un mismo medio y 2.220 con medios distintos. Los pedidos con varios pagos son el 2,97 % de los que tienen pago. Se conservan ocho registros de pago de importe cero y dos cuotas cero. De las 75.952 líneas de tarjeta de crédito con cuotas positivas, 25.195 constan con una cuota (33,17 %) y 50.757 con más de una (66,83 %). El número de cuotas declarado aporta información operativa sin explicar quién financió, cuánto le costó o cuándo se liquidó.

El HHI por importe de los métodos es 0,6468. Es una descripción del mix de medios, sin interpretación de competencia. Los top 1 %, 5 % y 10 % por importe de pedido concentran 10,52 %, 26,96 % y 38,28 % de los pagos. Un diseño de auditoría orientado al importe puede revisar un estrato alto y muestrear volumen y casos atípicos por separado. El proveedor de pago y el reparto por vendedor o por categoría precisarían reglas y fuentes adicionales. Para comparar meses úsese el mismo universo y compra civil como fecha proxy. No hay serie observada de liquidación.

## M10-Q03 · Sensibilidad de flete

| Escenario | Multiplicador | Flete simulado BRL | Δ BRL |
|---|---:|---:|---:|
| Base de control | 1,00 | 2.176.408,87 | 0,00 |
| Conservador aprobado | 0,98 | 2.132.880,69 | −43.528,18 |
| Central aprobado | 0,95 | 2.067.588,43 | −108.820,44 |
| Favorable aprobado | 0,90 | 1.958.767,98 | −217.640,89 |
| Sensibilidad ilustrativa +5 % | 1,05 | 2.285.229,31 | +108.820,44 |

Las cantidades son contrafactuales aritméticos sobre U entregado. Se mantienen mercancía, volumen, mezcla y ventana. El cálculo redondea al final. No se simulan cambios en el comportamiento de compradores, vendedores o transportistas. La hipótesis de que el flete cobrado se traduce en ahorro, aumento de margen o ROI requeriría nuevas fuentes. ROI comercial, beneficio y margen, comisiones de Olist y devoluciones permanecen como N/D. Comisiones de pago y reembolsos tampoco se pueden medir con estas fuentes. GMV, flete y pagos son conceptos observados con denominadores distintos de los ingresos y costes reales de Olist.

Evidencia principal en [conciliación](tables/reconciliation_summary.csv), [mensual](tables/reconciliation_month.csv), [bandas](tables/signed_delta_bands.csv), [cesta mensual](tables/basket_month.csv), [medios](tables/payment_methods.csv), [cuotas](tables/payment_installments.csv), [concentración](tables/payment_concentration.csv), [escenarios](tables/freight_scenarios.csv) y [contraste CSV](crosscheck.json).
