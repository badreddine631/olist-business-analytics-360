# Diccionario de datos · Fase 01

El [diccionario CSV](reports/phase01/data_dictionary.csv) contiene 11 tablas y 70 columnas. Incluye grano, función de clave o relación, tipos físico y lógico, unidad, nulabilidad, ejemplos seguros, reglas, procedencia de la definición y usos propuestos. Las definiciones de analista se identifican como inferencias. El [perfil de columnas](reports/phase01/column_profile.csv) conserva el detalle empírico.

Por tabla se presenta el nombre original, su interpretación y los nulos observados, con recorte y tratamiento de tokens vacíos solo en memoria.

## customers

Registro de cliente asignado al pedido.

| Campo original | Definición de trabajo | Tipo lógico | Nulos |
|---|---|---|---:|
| `customer_id` | Identificador de cliente asignado al pedido | texto identificador | 0 |
| `customer_unique_id` | Identificador persistente de comprador en la muestra | texto identificador | 0 |
| `customer_zip_code_prefix` | Prefijo CEP del comprador | texto CEP de 5 dígitos | 0 |
| `customer_city` | Ciudad del comprador en el registro | texto | 0 |
| `customer_state` | Unidad federativa del comprador | código UF | 0 |

## geolocation

Observación geográfica de prefijo.

| Campo original | Definición de trabajo | Tipo lógico | Nulos |
|---|---|---|---:|
| `geolocation_zip_code_prefix` | Prefijo CEP de la observación | texto CEP de 5 dígitos | 0 |
| `geolocation_lat` | Latitud registrada | real | 0 |
| `geolocation_lng` | Longitud registrada | real | 0 |
| `geolocation_city` | Localidad de la observación geográfica | texto | 0 |
| `geolocation_state` | Unidad federativa de la observación | código UF | 0 |

## order_items

Ítem de pedido.

| Campo original | Definición de trabajo | Tipo lógico | Nulos |
|---|---|---|---:|
| `order_id` | Identificador de pedido en la publicación | texto identificador | 0 |
| `order_item_id` | Posición del ítem dentro del pedido | entero anulable | 0 |
| `product_id` | Identificador de producto | texto identificador | 0 |
| `seller_id` | Identificador de vendedor en la publicación | texto identificador | 0 |
| `shipping_limit_date` | Límite de envío registrado para el ítem | timestamp sin zona conocida | 0 |
| `price` | Precio registrado del ítem | decimal exacto | 0 |
| `freight_value` | Flete registrado para el ítem | decimal exacto | 0 |

## payments

Registro de pago de pedido.

| Campo original | Definición de trabajo | Tipo lógico | Nulos |
|---|---|---|---:|
| `order_id` | Identificador de pedido en la publicación | texto identificador | 0 |
| `payment_sequential` | Secuencia del pago dentro del pedido | entero anulable | 0 |
| `payment_type` | Método registrado para el pago | categoría | 0 |
| `payment_installments` | Número de cuotas registrado | entero anulable | 0 |
| `payment_value` | Importe registrado para el pago | decimal exacto | 0 |

## reviews

Registro de reseña vinculado a pedido.

| Campo original | Definición de trabajo | Tipo lógico | Nulos |
|---|---|---|---:|
| `review_id` | Identificador de reseña en la publicación | texto identificador | 0 |
| `order_id` | Identificador de pedido en la publicación | texto identificador | 0 |
| `review_score` | Puntuación observada de la reseña | entero anulable | 0 |
| `review_comment_title` | Título opcional del comentario | texto restringido | 87658 |
| `review_comment_message` | Texto opcional de la reseña | texto restringido | 58274 |
| `review_creation_date` | Fecha de creación registrada para la reseña | timestamp sin zona conocida | 0 |
| `review_answer_timestamp` | Marca de respuesta registrada para la reseña | timestamp sin zona conocida | 0 |

## orders

Pedido.

| Campo original | Definición de trabajo | Tipo lógico | Nulos |
|---|---|---|---:|
| `order_id` | Identificador de pedido en la publicación | texto identificador | 0 |
| `customer_id` | Identificador de cliente asignado al pedido | texto identificador | 0 |
| `order_status` | Estado observado del pedido | categoría | 0 |
| `order_purchase_timestamp` | Compra registrada | timestamp sin zona conocida | 0 |
| `order_approved_at` | Aprobación registrada | timestamp sin zona conocida | 160 |
| `order_delivered_carrier_date` | Entrega registrada al transportista | timestamp sin zona conocida | 1783 |
| `order_delivered_customer_date` | Entrega registrada al comprador | timestamp sin zona conocida | 2965 |
| `order_estimated_delivery_date` | Fecha de entrega estimada | timestamp sin zona conocida | 0 |

## products

Producto.

| Campo original | Definición de trabajo | Tipo lógico | Nulos |
|---|---|---|---:|
| `product_id` | Identificador de producto | texto identificador | 0 |
| `product_category_name` | Categoría original en portugués | categoría | 610 |
| `product_name_lenght` | Longitud del nombre del producto | entero anulable | 610 |
| `product_description_lenght` | Longitud de la descripción del producto | entero anulable | 610 |
| `product_photos_qty` | Cantidad de fotos registrada | entero anulable | 610 |
| `product_weight_g` | Peso registrado | entero anulable | 2 |
| `product_length_cm` | Largo registrado | entero anulable | 2 |
| `product_height_cm` | Alto registrado | entero anulable | 2 |
| `product_width_cm` | Ancho registrado | entero anulable | 2 |

## sellers

Vendedor.

| Campo original | Definición de trabajo | Tipo lógico | Nulos |
|---|---|---|---:|
| `seller_id` | Identificador de vendedor en la publicación | texto identificador | 0 |
| `seller_zip_code_prefix` | Prefijo CEP del vendedor | texto CEP de 5 dígitos | 0 |
| `seller_city` | Ciudad del vendedor | texto | 0 |
| `seller_state` | Unidad federativa del vendedor | código UF | 0 |

## category_translation

Entrada de traducción.

| Campo original | Definición de trabajo | Tipo lógico | Nulos |
|---|---|---|---:|
| `product_category_name` | Categoría original en portugués | categoría | 0 |
| `product_category_name_english` | Traducción inglesa publicada | categoría | 0 |

## closed_deals

Acuerdo ganado observado.

| Campo original | Definición de trabajo | Tipo lógico | Nulos |
|---|---|---|---:|
| `mql_id` | Identificador del lead cualificado | texto identificador | 0 |
| `seller_id` | Identificador de vendedor en la publicación | texto identificador | 0 |
| `sdr_id` | Identificador del rol SDR vinculado al acuerdo | texto identificador | 0 |
| `sr_id` | Identificador del rol SR vinculado al acuerdo | texto identificador | 0 |
| `won_date` | Momento de acuerdo ganado | timestamp sin zona conocida | 0 |
| `business_segment` | Segmento registrado del negocio | categoría | 1 |
| `lead_type` | Tipo de lead registrado | categoría | 6 |
| `lead_behaviour_profile` | Perfil de conducta registrado, criterio interno desconocido | categoría | 177 |
| `has_company` | Indicador registrado de empresa, criterio exacto desconocido | booleano anulable | 779 |
| `has_gtin` | Indicador registrado sobre GTIN | booleano anulable | 778 |
| `average_stock` | Categoría o rango de existencias registrado, escala no confirmada | categoría | 776 |
| `business_type` | Tipo de negocio registrado | categoría | 10 |
| `declared_product_catalog_size` | Tamaño de catálogo declarado | entero anulable | 773 |
| `declared_monthly_revenue` | Ingresos mensuales declarados | decimal exacto | 0 |

## leads

Lead cualificado muestreado.

| Campo original | Definición de trabajo | Tipo lógico | Nulos |
|---|---|---|---:|
| `mql_id` | Identificador del lead cualificado | texto identificador | 0 |
| `first_contact_date` | Día del primer contacto registrado | fecha | 0 |
| `landing_page_id` | Identificador de la página de captura | texto identificador | 0 |
| `origin` | Origen registrado del lead | categoría | 60 |

## Extensión contractual · v0.2

El perfil histórico permanece arriba. Las [70 reglas originales](docs/phase02/contracts/source_columns.csv) añaden destino y tipo SQL, nulabilidad, unidad, formato, trim/nulos, preservación, flag y tratamiento por columna. La [especificación](docs/phase02/TRANSFORMATION_SPEC.md) describe severidad, orden y conservación. El [diccionario derivado](docs/phase02/contracts/derived_fields.csv) declara tipo, grano, fórmula y linaje. [objects.json](docs/phase02/contracts/objects.json) contiene claves, cardinalidades, restricciones, cobertura, índices propuestos y consumidores. Los nombres corregidos de longitud de producto solo se aplican en core.

## Contratos en PostgreSQL · v0.3

La [inspección del catálogo real](reports/phase03/database_columns.csv) verifica los 70 campos de origen y los objetos core/mart previstos. Los campos staging conservan número de registro, SHA de miembro y estado. El maestro y los perfiles previos se preservan. [Inventario y filas](reports/phase03/object_inventory.csv) · [Reglas ejecutadas](docs/phase03/ISSUE_IMPLEMENTATION.md)

## Campos derivados de Fase 04

| Campo | Grano | Definición |
|---|---|---|
| purchase_on | Pedido | Fecha civil de compra en PostgreSQL. Intervalos semiabiertos. |
| buyer_id | Identidad persistente | customer_unique_id en core.customer. Clave privada sin exportación analítica. |
| complete_orders, complete_amount | Pedido U o agregado declarado | Cestas completas D, count y sum price+freight de todas sus líneas válidas. |
| distinct_products, combinations | Cesta BASK agregada | Tamaño tras deduplicar productos y total de pares dentro de pedido. |
| cohort_size, month_age, observed | Cohorte y edad | Denominador fijo, mes relativo y B distintos activos. Según elegibilidad y supresión. |
| priced_units | Línea D o agregado | Ordinales con price válido. Denominador de media, cuantiles y descomposición. |
| privacy_state, state | Salida compartible | Etiqueta de disponibilidad, cobertura, censura o supresión. |
| metric_version, release_key | Evidencia | Semántica 04.1 e identidad de la base aprobada. |

[Metodología](docs/phase04/METHODOLOGY.md) · [Mapa KPI](docs/phase04/METRIC_IMPLEMENTATION.md)

## Métricas derivadas de Fase 05

`candidate`, `valid`, `missing`, `inverted`, `zero` describen estado por tramo. Los campos `joint`, `joint_late_day`, `joint_late_hour` representan denominador común y dos numeradores. `review_rows` cuenta hechos reseña, `with_review` cabeceras D con al menos uno y `score_valid` depende del grano. `associated_orders` es un total DISTINCT en el filtro activo. `mono`, `review_n`, `promised_n` son medidas privadas de perfil individual y sus distribuciones públicas requieren umbral. `distance_quality` distingue concordancia y disponibilidad. [Metodología](docs/phase05/METHODOLOGY.md)

## Campos Fase 06

`eligible`, `converted`, `censored` separan madurez de outcome en H. `mature_linked`, `active`, `without_activity` corresponden a F por acuerdo. `agreement_order_pairs`, `distinct_seller_order_pairs` y `order_ids_distinct` miden granos diferentes. `window_state` distingue salidas temporalmente elegibles, censura, inválidos y antes de CO-01. `common_delta_p50` mide cambio de distancia sobre intersección. `confirmed_uf` distingue concordancia de UF usable. El CEP se manipula como cadena de cinco caracteres en un entorno local, sin publicación de filas. [Metodología](docs/phase06/METHODOLOGY.md)

## Phase 07 analytical fields

| Field | Grain | Definition |
|---|---|---|
| item_total_brl | Order | Historical sum of complete price plus freight lines with coverage; eligible U further requires commercial validity and delivered status. |
| payment_delta_brl | Order | Historical TR-12 observed payments less item total when both totals are known. |
| order_reach | Method and population | Distinct orders with the method / distinct orders with any payment; overlaps across methods. |
| positive_method_lines | Method and population | Payment lines with strictly positive installments; zero, unknown and negative are accounted separately. |
| simulated_freight_brl | Scenario | Eligible U freight times the declared Decimal multiplier, rounded once to BRL cents. |
| effect estimate | Prespecified cohort | Late minus on-time average observed score; buyer-cluster bootstrap intervals in points. |
| model late_by_day | Model and covariance | Conditional coefficient in points or probability units, using observable pre-delivery covariates in a retrospective design. |

Phase 07 aggregate CSV field meanings and denominator rules are documented in [the methodology](docs/phase07/METHODOLOGY.md).

## Phase 08 strategy records

| Field | Grain | Meaning |
|---|---|---|
| original_finding / selector / values | Evidence record | Prior finding ID, exact aggregate row predicates and original cells. |
| priority / priority_if_gate_clears | Initiative | Rule-based class with the current dependency and after its hypothetical resolution. |
| robust_on_grid | Initiative | Whether all in-bounds ±1 impact and effort combinations retain the same class. |
| day / dependencies | Initiative milestone | Day since hypothetical program start and strictly earlier milestone IDs. |
| baseline_n / denominator / simulated_n | Scenario | Historical count, fixed eligible denominator and hypothetical count. For freight the baseline is aggregate BRL with denominator 1 and separate coverage. |
| approval / classification | Scenario or evidence | Distinguishes owner-approved D61, reference, illustrative assumptions, unavailable metrics and other evidentiary classes. |
| KPI-37 action and review dates | Action as of cutoff | Business approval and due date define eligibility; dated verified evidence defines numerator. |
