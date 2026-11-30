# Implementación de los 19 indicadores aprobados

Los ID, poblaciones y limitaciones originales se conservan en [kpis.csv](../phase02/contracts/kpis.csv). La versión de implementación es **04.1**. `Metrics.result` acepta Window y Filters tipados. La capa de informes protege celdas antes de escribir evidencia. Las claves privadas de productos o pares nunca se guardan.

| ID | Implementación y denominador | Grano y decisión de filtro |
|---|---|---|
| KPI-01 | Suma de price válido, cero conservado, N/D sin válido | Ítem D, admite UF y filtro de ítem |
| KPI-02 | Suma de freight válido, cero conservado, N/D sin válido | Ítem D, admite UF y filtro de ítem |
| KPI-04 | Suma price+freight completa / cantidad U | Pedido D completo y UF. No admite filtros de ítem o pago |
| KPI-06 | Compradores con ≥2 pedidos D / B | Comprador persistente, UF de las transacciones seleccionadas |
| KPI-10 | Recuento por estado y por fecha de compra | Cabecera o pedidos asociados distintos cuando filtra ítem, no aditivo por grupo |
| KPI-11 | Número de pedidos con estado delivered | Cabecera o asociados. No exige fecha de entrega |
| KPI-12 | Líneas D observadas, proxy de unidades | Clave order_id y ordinal. Admite filtro de ítem y UF |
| KPI-14 | (GMV actual − GMV base) / GMV base, base positiva | Mes calendario completo apto en ambos periodos con mismo filtro. Serie añade equivalente de cabeceras |
| KPI-15 | GMV top-k / GMV del grupo completo | Rangos por vendedor, categoría y UF, k 5/10/20 y curva |
| KPI-16 | B distintos de toda la ventana | Comprador. Los totales propios de UF/mes no se suman |
| KPI-17 | Score por rango medio y segmentos RFM | Comprador, ventanas 3/6 meses sin filtros. Descriptivo |
| KPI-18 | B activos k / cohorte B fija | Cohorte y edad con cobertura y censura explícitas |
| KPI-19 | Suma price+freight de U para B | Cabecera U agrupada por comprador. Sin interpretación de CLV |
| KPI-20 | Clase del bloque, acumulado anterior / GMV positivo | Producto, admite ámbito compatible de líneas D. Evidencia por clase |
| KPI-21 | Cestas con AB / todas las cestas BASK | Pares únicos A<B, min 30 por producto y 20 de AB |
| KPI-22 | Dos razones, AB / A y AB / B | Pares BASK, mismos mínimos |
| KPI-23 | AB × N / (A × B) | Pares BASK, mismos mínimos |
| KPI-44 | N/D motivado por falta de evento permanente | No admite filtros. Ningún evento futuro imputado |
| KPI-48 | Suma de price válido / líneas D de price válido | Proxy por ítem, admite filtros de línea/UF |

KPI-03 solo tiene una barrera de incompatibilidad en esta fase. KPI-13 conserva su evidencia histórica. `metrics.json` contiene ID, versión, release, intervalo y referencia cuando procede, atribución, filtros aplicados/rechazados, población, unidad, valor, n, numerador, denominador, exclusiones, cobertura, fuente, consulta y advertencias. `available` permite cero observado. `empty`, `no_observation`, `no_comparable`, `censored`, `suppressed`, `restricted`, `below_support`, `incompatible_filter` e `incompatible_window` explicitan condiciones distintas. Los valores monetarios son cadenas decimales en JSON. En cohortes la evidencia anota mes activo y cohorte y en KPI-20 el numerador de exportación es el GMV de la clase, mientras que el servicio local devuelve el acumulado anterior por bloque.

La API se puede usar desde un informe o notebook sin duplicar SQL. En la ejecución publicada se incluyen las principales ventanas y sensibilidades mediante la configuración versionada. Una petición filtrada desde un proceso local no equivale a un permiso de compartir sus filas.
