# Modelo de datos propuesto

Los contratos de campos y objetos se entregan en [objects.json](contracts/objects.json), [source_columns.csv](contracts/source_columns.csv) y [derived_fields.csv](contracts/derived_fields.csv). `objects.json` identifica para cada objeto el esquema, grano, tipos, campos, nulabilidad, PK (clave lógica en vistas), UK, FK, cardinalidad, índices candidatos, restricciones, volumen, linaje, política de ausencias y consumidores. La convención de grano sigue la fuente para hechos, y cada relación FK se describe desde hijo hacia padre.

![Modelo conceptual](diagrams/conceptual.svg)

## Núcleo comercial

| Objeto | Grano / PK | Relaciones y ausencias |
|---|---|---|
| `core.orders` | Pedido / `order_id` | `customer_id` FK obligatoria y UK observada. Estados y fecha compra estrictos. Eventos opcionales y flags por regla analítica. |
| `core.customer` | Registro cliente del pedido / `customer_id` | FK nullable a `core.buyer.buyer_id` usando el `customer_unique_id` publicado. CEP, UF y ciudad pertenecen al registro. |
| `core.buyer` | Identidad persistente observada / `buyer_id` | No tiene dirección única. Unión opcional desde cliente. |
| `core.order_item` | Ítem / `(order_id,order_item_id)` | Pedido, producto y vendedor esperados. Importes de la línea exactos, con elegibilidad separada. |
| `core.payment` | Línea / `(order_id,payment_sequential)` | Pedido obligatorio. Método y cuotas registrados, concepto cero separado de ausencia. |
| `core.review` | Reseña vinculada / `(review_id,order_id)` | Cada par único en la línea base, `review_id` repetible. Texto restringido a staging y raw. |
| `core.product`, `core.category` | Producto / `product_id`; etiqueta original / `category_code` | FK opcional de producto a categoría presente. La dimensión reúne etiquetas originales de productos y diccionario. Traducción opcional. |
| `core.seller`, `core.order_seller` | Vendedor / `seller_id`; par pedido-vendedor / `(order_id,seller_id)` | Puente derivado por pares observados y recuento de líneas. Atribución monetaria por ítem. |
| `core.geo_prefix` | Referencia derivada / `zip_prefix` | Lectura por CEP con LEFT JOIN. Staging admite múltiples observaciones por CEP y preserva ceros iniciales. |
| `core.calendar` | Día / `calendar_date` | Dimensión temporal compartida. El estado de cobertura procede de `mart.coverage_month`. |

## Núcleo de captación

`core.lead` y `core.deal` quedan separados. Ambos usan `mql_id`; cada lead tiene cero o un acuerdo observado. `core.deal.seller_id` conserva el valor válido publicado aunque no exista en `core.seller`. La FK recae solo sobre `seller_id_linked`, derivada y anulable. Un vendedor puede relacionarse con varios acuerdos en el contrato, aunque en esta línea base no se comparte. `sdr_id` y `sr_id` son roles del acuerdo observado. Carecen de población de exposición para productividad. Los cortes de captación y transacciones son independientes.

![Modelo lógico](diagrams/logical.svg)

## Diseño físico y contratos de mart

![Modelo físico comercial](diagrams/physical_commerce.svg)

![Modelo físico de captación y soporte](diagrams/physical_support.svg)

Los 11 objetos `stg.*` retienen cabeceras originales, incluido `product_name_lenght` y `product_description_lenght`. Las proyecciones del núcleo corrigen esos nombres con mapeo explícito. Staging usa PK `(load_run_id,source_record_no)` por tabla; no impone claves de negocio. Las fechas de eventos usan `timestamp(0) without time zone`; contactos con precisión de día se guardan como `date`. Los importes de línea usan `numeric(16,2)`. La suma usa `numeric` sin precisión de salida impuesta. El contrato valida escala antes de cast porque un cast puede redondear. Identificadores publicados se mantienen como texto de longitud comprobada, sin conversión a UUID por su forma.

Para `mart.order_fact` anclar siempre en `core.orders`. Crear por separado `item_rollup`, `payment_rollup`, `review_rollup` y `seller_rollup`, cada uno con una fila por `order_id`. Unir por LEFT y validar longitud y unicidad antes de sumar. Usar `COUNT(*)` de cabecera para el grano pedido y conteos de hijo separados, con ausencia distinguible de cero observado. Las vistas hermanas `mart.item`, `mart.payment` y `mart.review` sirven a nivel de la línea correspondiente. `mart.product_day`, `mart.seller_day`, `mart.buyer_day` y `mart.sales_day` tienen claves compuestas explícitas. `mart.lead` y `mart.deal_followup` preservan censura y contacto. `mart.coverage_month`, `mart.geo_coverage` y `mart.data_quality` sirven denominadores y auditoría.

| Medida | Aditividad y aplicación práctica |
|---|---|
| Cantidad de ítems, precio, flete | Aditivas entre conjuntos disjuntos de ítems con población y ventana iguales. Vendedor y categoría filtran ítems atribuibles. |
| Pagos de línea e importe pagado de pedido | Aditivos en conjuntos de pagos/pedidos disjuntos, con definición de cobertura. Un vendedor o categoría no recibe un pago al compartir el pedido. Vista global por estado, fecha de compra proxy y método desde línea. |
| Pedido, comprador distinto y pedido asociado | Pedido base aditivo por fecha de compra y estado exclusivo. Pedidos asociados a vendedores/categorías y compradores distintos por región o periodo son no aditivos a través de grupos solapados. Usar EXISTS o unión de claves y DISTINCT en el grano de destino. |
| Ratios, puntuaciones, percentiles y cestas | No aditivos. Recomponer numerador/denominador sobre población elegible, o calcular desde micrograno interno. |
| Segmento RFM a fecha de referencia y seguimiento B2B | Semiaditivo solo entre grupos disjuntos en un mismo corte cuando la medida sea de conteo. No sumar snapshots por fecha ni horizontes acumulados. |

**Regla de filtros.** Filtros de ítem (vendedor/categoría/producto) restringen los importes de ítem. KPI-10 puede mostrar un pedido asociado distinto vía `EXISTS`, con etiqueta. KPI de pago y ticket de pedido quedan deshabilitados con esos filtros. En reseñas o logística por vendedor/categoría, el resultado primario para atribución de vendedor es monovendedor. Una selección de producto o categoría para resultados de pedido solo puede presentarse como asociación de la cesta completa y no permite sumar sobre categorías. Métodos de pago se aplican solo a línea, no se reasignan a ítems. Mostrar estas condiciones junto al filtro o visual.

## Consumo BI

Fact orders, fact items, fact payments, fact reviews, fact lead y fact deal follow-up como datasets independientes con sus claves. Compartir dimensión fecha (compra para comercio y roles separados para fechas de contacto/acuerdo), dimensión producto/categoría hacia ítem y dimensión vendedor hacia ítem. Para vendedor y resultados de pedido, usar una tabla agregada monovendedor que evita una relación M:M; el puente de pedido-vendedor sirve a consulta específica validada, con filtros unidireccionales y sin propagación a pagos/reseñas. Desactivar autodetección ambigua y cruzar en la capa de medida adecuada. El [diseño de consumo](STREAMLIT_DESIGN.md) especifica las medidas semánticas candidatas.
