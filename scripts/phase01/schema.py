"""Input names and reviewable column semantics for the historical release."""

ECOMMERCE = "https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce"
MARKETING = "https://www.kaggle.com/datasets/olistbr/marketing-funnel-olist"
LICENSE = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
LEGAL_CODE = LICENSE + "legalcode.es"

# Expected record count, expected column count, file stem, grain, candidate keys.
TABLES = {
    "customers": (99441, 5, "olist_customers_dataset", "Registro de cliente asignado al pedido",
                  {"customer_id": "key", "customer_unique_id": "repeat"}),
    "geolocation": (1000163, 5, "olist_geolocation_dataset", "Observación geográfica de prefijo",
                    {"geolocation_zip_code_prefix": "repeat"}),
    "orders": (99441, 8, "olist_orders_dataset", "Pedido",
               {"order_id": "key", "customer_id": "key"}),
    "order_items": (112650, 7, "olist_order_items_dataset", "Ítem de pedido",
                    {"order_id+order_item_id": "key"}),
    "payments": (103886, 5, "olist_order_payments_dataset", "Registro de pago de pedido",
                 {"order_id+payment_sequential": "key"}),
    "reviews": (99224, 7, "olist_order_reviews_dataset", "Registro de reseña vinculado a pedido",
                {"review_id": "candidate", "order_id": "candidate",
                 "review_id+order_id": "candidate"}),
    "products": (32951, 9, "olist_products_dataset", "Producto", {"product_id": "key"}),
    "sellers": (3095, 4, "olist_sellers_dataset", "Vendedor", {"seller_id": "key"}),
    "category_translation": (71, 2, "product_category_name_translation",
                             "Entrada de traducción", {"product_category_name": "key"}),
    "closed_deals": (842, 14, "olist_closed_deals_dataset", "Acuerdo ganado observado",
                     {"mql_id": "key", "seller_id": "candidate"}),
    "leads": (8000, 4, "olist_marketing_qualified_leads_dataset", "Lead cualificado muestreado",
              {"mql_id": "key"}),
}

FOLDER = {key: "marketing_funnel" if key in {"closed_deals", "leads"} else "brazilian_ecommerce"
          for key in TABLES}

# Kind, unit, proposed definition, potential use. Wording is analyst interpretation
# unless explicitly attributed in the generated dictionary.
COLUMNS = {
    "customer_id": ("id", "", "Identificador de cliente asignado al pedido", "Unión pedidos–clientes"),
    "customer_unique_id": ("id", "", "Identificador persistente de comprador en la muestra", "Recompra y cohortes"),
    "customer_zip_code_prefix": ("postal", "5 dígitos", "Prefijo CEP del comprador", "Cobertura territorial"),
    "customer_city": ("city", "", "Ciudad del comprador en el registro", "Consistencia territorial"),
    "customer_state": ("state", "UF", "Unidad federativa del comprador", "Agregación territorial"),
    "geolocation_zip_code_prefix": ("postal", "5 dígitos", "Prefijo CEP de la observación", "Agrupación geográfica"),
    "geolocation_lat": ("real", "grados", "Latitud registrada", "Aproximación geográfica"),
    "geolocation_lng": ("real", "grados", "Longitud registrada", "Aproximación geográfica"),
    "geolocation_city": ("city", "", "Localidad de la observación geográfica", "Variantes y ambigüedad"),
    "geolocation_state": ("state", "UF", "Unidad federativa de la observación", "Contraste territorial"),
    "order_id": ("id", "", "Identificador de pedido en la publicación", "Uniones y reconciliación"),
    "order_status": ("category", "", "Estado observado del pedido", "Poblaciones elegibles"),
    "order_purchase_timestamp": ("datetime", "fecha y hora", "Compra registrada", "Cohortes por compra"),
    "order_approved_at": ("datetime", "fecha y hora", "Aprobación registrada", "Tramo compra–aprobación"),
    "order_delivered_carrier_date": ("datetime", "fecha y hora", "Entrega registrada al transportista", "Tramo de preparación"),
    "order_delivered_customer_date": ("datetime", "fecha y hora", "Entrega registrada al comprador", "Tránsito y entrega"),
    "order_estimated_delivery_date": ("datetime", "fecha y hora", "Fecha de entrega estimada", "Cumplimiento de promesa"),
    "order_item_id": ("integer", "ordinal", "Posición del ítem dentro del pedido", "Clave compuesta y conteo"),
    "product_id": ("id", "", "Identificador de producto", "Unión y análisis de catálogo"),
    "seller_id": ("id", "", "Identificador de vendedor en la publicación", "Integración embudo–transacciones"),
    "shipping_limit_date": ("datetime", "fecha y hora", "Límite de envío registrado para el ítem", "Ventana concedida al vendedor"),
    "price": ("money", "BRL operativa", "Precio registrado del ítem", "Valor de mercancía"),
    "freight_value": ("money", "BRL operativa", "Flete registrado para el ítem", "Reconciliación y flete observado"),
    "payment_sequential": ("integer", "ordinal", "Secuencia del pago dentro del pedido", "Clave compuesta"),
    "payment_type": ("category", "", "Método registrado para el pago", "Mezcla de pagos"),
    "payment_installments": ("integer", "cuotas", "Número de cuotas registrado", "Cuotas observadas"),
    "payment_value": ("money", "BRL operativa", "Importe registrado para el pago", "Comparación con ítems y flete"),
    "review_id": ("id", "", "Identificador de reseña en la publicación", "Diagnóstico de identidad"),
    "review_score": ("integer", "puntos", "Puntuación observada de la reseña", "Experiencia a grano de pedido"),
    "review_comment_title": ("private", "", "Título opcional del comentario", "Cobertura de texto"),
    "review_comment_message": ("private", "", "Texto opcional de la reseña", "Cobertura de texto"),
    "review_creation_date": ("datetime", "fecha y hora", "Fecha de creación registrada para la reseña", "Secuencia de reseña"),
    "review_answer_timestamp": ("datetime", "fecha y hora", "Marca de respuesta registrada para la reseña", "Secuencia de reseña"),
    "product_category_name": ("category", "", "Categoría original en portugués", "Unión con traducciones"),
    "product_name_lenght": ("integer", "caracteres, inferido", "Longitud del nombre del producto", "Completitud de atributos"),
    "product_description_lenght": ("integer", "caracteres, inferido", "Longitud de la descripción del producto", "Completitud de atributos"),
    "product_photos_qty": ("integer", "fotos", "Cantidad de fotos registrada", "Completitud de atributos"),
    "product_weight_g": ("integer", "g", "Peso registrado", "Validación dimensional"),
    "product_length_cm": ("integer", "cm", "Largo registrado", "Validación dimensional"),
    "product_height_cm": ("integer", "cm", "Alto registrado", "Validación dimensional"),
    "product_width_cm": ("integer", "cm", "Ancho registrado", "Validación dimensional"),
    "seller_zip_code_prefix": ("postal", "5 dígitos", "Prefijo CEP del vendedor", "Cobertura territorial"),
    "seller_city": ("city", "", "Ciudad del vendedor", "Consistencia territorial"),
    "seller_state": ("state", "UF", "Unidad federativa del vendedor", "Agregación territorial"),
    "product_category_name_english": ("category", "", "Traducción inglesa publicada", "Etiquetas bilingües"),
    "mql_id": ("id", "", "Identificador del lead cualificado", "Integración lead–acuerdo"),
    "sdr_id": ("id", "", "Identificador del rol SDR vinculado al acuerdo", "Exposición comercial, si llega a conocerse"),
    "sr_id": ("id", "", "Identificador del rol SR vinculado al acuerdo", "Exposición comercial, si llega a conocerse"),
    "won_date": ("datetime", "fecha y hora", "Momento de acuerdo ganado", "Ciclo y ventanas posteriores"),
    "business_segment": ("category", "", "Segmento registrado del negocio", "Composición del embudo"),
    "lead_type": ("category", "", "Tipo de lead registrado", "Composición del embudo"),
    "lead_behaviour_profile": ("category", "", "Perfil de conducta registrado, criterio interno desconocido", "Composición y completitud"),
    "has_company": ("boolean", "", "Indicador registrado de empresa, criterio exacto desconocido", "Completitud del perfil"),
    "has_gtin": ("boolean", "", "Indicador registrado sobre GTIN", "Completitud del catálogo"),
    "average_stock": ("category", "desconocida", "Categoría o rango de existencias registrado, escala no confirmada", "Completitud del perfil"),
    "business_type": ("category", "", "Tipo de negocio registrado", "Composición del embudo"),
    "declared_product_catalog_size": ("integer", "productos, inferido", "Tamaño de catálogo declarado", "Completitud, no inventario observado"),
    "declared_monthly_revenue": ("money", "unidad monetaria sin confirmar", "Ingresos mensuales declarados", "Completitud, no transacciones"),
    "first_contact_date": ("date", "fecha", "Día del primer contacto registrado", "Cohortes de captación"),
    "landing_page_id": ("id", "", "Identificador de la página de captura", "Cobertura por página"),
    "origin": ("category", "", "Origen registrado del lead", "Cobertura por canal"),
}

EDITOR_FIELDS = {
    ("customers", "customer_unique_id"), ("closed_deals", "seller_id"),
    ("closed_deals", "mql_id"), ("leads", "mql_id"),
}
UNKNOWN_FIELDS = {"average_stock", "lead_behaviour_profile", "has_company", "declared_monthly_revenue"}
STATES = set("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())

RELATIONSHIPS = [
    ("R01", "orders", "customer_id", "customers", "customer_id", "Unir a cliente de pedido y después evaluar identidad persistente."),
    ("R02", "order_items", "order_id", "orders", "order_id", "Mantener el grano del ítem al enriquecer."),
    ("R03", "order_items", "product_id", "products", "product_id", "Validar cobertura antes de analizar categorías."),
    ("R04", "order_items", "seller_id", "sellers", "seller_id", "Preservar ventas multivendedor."),
    ("R05", "payments", "order_id", "orders", "order_id", "Preagregar pagos por pedido para comparaciones monetarias."),
    ("R06", "reviews", "order_id", "orders", "order_id", "Definir política de múltiples reseñas y conservar originales."),
    ("R07", "products", "product_category_name", "category_translation", "product_category_name", "Mantener original y distinguir categoría ausente de categoría sin traducción."),
    ("R08", "customers", "customer_zip_code_prefix", "geolocation", "geolocation_zip_code_prefix", "Resolver ubicación representativa o marca de ambigüedad antes de unir."),
    ("R09", "sellers", "seller_zip_code_prefix", "geolocation", "geolocation_zip_code_prefix", "Resolver ubicación representativa o marca de ambigüedad antes de unir."),
    ("R10", "leads", "mql_id", "closed_deals", "mql_id", "Conservar leads sin acuerdo observado y controlar censura."),
    ("R11", "closed_deals", "seller_id", "sellers", "seller_id", "Interpretar no coincidencias como cobertura salvo evidencia adicional."),
    ("R12", "closed_deals", "seller_id", "order_items", "seller_id", "Separar actividad por ventana posterior al acuerdo."),
    ("R13", "customers", "customer_unique_id", "customers", "customer_unique_id", "Medir repetición por comprador. Evitar autojoin en una vista de pedido."),
]
