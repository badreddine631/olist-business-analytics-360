# Tratamiento de las incidencias I01–I15

[CSV verificable](contracts/issues.csv) · [Evidencia histórica](../../reports/phase01/) · [Transformaciones](TRANSFORMATION_SPEC.md)

Una mitigación de diseño delimita elegibilidad o evita amplificar una incidencia. Las cifras provienen de fase 01 y conservan allí sus poblaciones. La verificación de la implementación corresponde a las fases indicadas.


## I01 · Crítico · Mitigación diseñada

| Campo | Contrato |
|---|---|
| Evidencia | 98.665 pedidos comunes; 15.843.409,78 BRL de ítems+flete y 15.846.280,17 BRL de pagos; join directo con reseñas +28,84% de pagos. [fanout_checks.csv](../../reports/phase01/fanout_checks.csv) |
| Regla | TR-12: preagregar ítems/pagos/reseñas/vendedores por pedido, LEFT desde pedido, conservar ambas sumas exactas en intersección y por estado/mes |
| Alternativas/justificación | Join directo rechazado por multiplicación. EXISTS para filtros de asociación, sin asignar pagos. |
| Población | Pedido común de cabecera con ambos hechos completos |
| Campos/flags de contrato | item_total_brl,payment_total_brl,reconciliation_state |
| Efecto KPI | KPI-03,KPI-04,KPI-13,KPI-34 |
| Pruebas | T03-06,T03-07 |
| Riesgo residual | Faltan causas de diferencia entre fuentes y desglose por canal |
| Fase | 03 |

## I02 · Alto · Diseñada, causas pendientes

| Campo | Contrato |
|---|---|
| Evidencia | 303 de 98.665 >0,01 BRL; 273 a un céntimo; 775 solo pagos, 1 solo ítems. [payment_reconciliation.csv](../../reports/phase01/payment_reconciliation.csv) |
| Regla | TR-12: conservar fuentes, diferencias de céntimos exactos y estados disjuntos. Ausente queda NULL. |
| Alternativas/justificación | No imputar descuentos/reembolsos ni variar tolerancia para ocultar diferencias. |
| Población | Unión de cabecera y rollups, delta solo con ambos montos completos |
| Campos/flags de contrato | payment_delta_brl,reconciliation_state,item_rows,payment_rows |
| Efecto KPI | KPI-03,KPI-13,KPI-34 |
| Pruebas | T03-07,TK-34 |
| Riesgo residual | Semántica de discrepancias pendiente de liquidaciones |
| Fase | 03/07 |

## I03 · Alto · Mitigación diseñada

| Campo | Contrato |
|---|---|
| Evidencia | 1.359/97.644 transportista antes de aprobación, 680 por fecha; 8/96.478 delivered sin entrega; otros pares en evidencia. [date_sequence.csv](../../reports/phase01/date_sequence.csv) · [order_status_dates.csv](../../reports/phase01/order_status_dates.csv) |
| Regla | TR-09: mantener cinco timestamps y flags por pareja/grano, estado y elegibilidad por duración. |
| Alternativas/justificación | Excluir pedido íntegro subestima poblaciones válidas. Validación por tramo. |
| Población | Todas las cabeceras; numerador/denominador elegible por par |
| Campos/flags de contrato | order_quality_flags,approval_seconds,preparation_seconds,transit_seconds,delivery_seconds |
| Efecto KPI | KPI-11,KPI-24,KPI-05 |
| Pruebas | T03-08,TK-24 |
| Riesgo residual | Estado observado y reloj de origen desconocidos |
| Fase | 03/05 |

## I04 · Alto · Diseñada, precisión por confirmar

| Campo | Contrato |
|---|---|
| Evidencia | 1.292/96.476 cambian promesa por hora/día; fecha de plazo ítem alcanza abril de 2020. [quality_checks.csv](../../reports/phase01/quality_checks.csv) · [temporal_coverage.csv](../../reports/phase01/temporal_coverage.csv) |
| Regla | Por día principal, hora como sensibilidad con mismo denominador. Separar plazo de envío, estimación y evento real. |
| Alternativas/justificación | Fecha principal por precisión observada de medianoche; timestamp como variante explícita. |
| Población | Entrega delivered válida y promesa no anterior a compra |
| Campos/flags de contrato | late_by_day,late_by_timestamp,order_quality_flags,shipping_limit_at |
| Efecto KPI | KPI-05,KPI-25 |
| Pruebas | T03-08,TK-25 |
| Riesgo residual | Zona y SLA no confirmados; cohorte de diseño puede diferir del diagnóstico |
| Fase | 03/05 |

## I05 · Alto · Mitigación diseñada

| Campo | Contrato |
|---|---|
| Evidencia | 17.781/19.015 prefijos con varios pares; LEFT de 15.083.733 filas desde clientes. [geolocation_diagnostics.csv](../../reports/phase01/geolocation_diagnostics.csv) · [relationship_checks.csv](../../reports/phase01/relationship_checks.csv) |
| Regla | TR-08: referencia única de tuplas deduplicadas, mayoría UF/ciudad, representante observado cercano a medianas, p90 y fallbacks. |
| Alternativas/justificación | Comparar medianas, medoide exacto y umbrales 10/25/50 km. Medoide exacto aumenta coste y sirve a sensibilidad. |
| Población | Prefijos válidos. Distancia solo cuando puntos y concordancia satisfacen calidad. |
| Campos/flags de contrato | zip_prefix,dominant_state_share,p90_distance_km,geo_quality,distance_state |
| Efecto KPI | KPI-31,KPI-32 |
| Pruebas | T03-10,TK-32 |
| Riesgo residual | Referencia aproximada, sin rutas ni domicilios; umbral provisional |
| Fase | 03/06 |

## I06 · Alto · Mitigación diseñada

| Campo | Contrato |
|---|---|
| Evidencia | 547 order_id con repetición y 789 review_id repetidos. Clave par única.. [key_checks.csv](../../reports/phase01/key_checks.csv) · [review_text_coverage.csv](../../reports/phase01/review_text_coverage.csv) |
| Regla | TR-11: conservar par, última reseña cronológicamente válida para resumen y monovendedor para asociación. Mantener primera y media. |
| Alternativas/justificación | Última tiempo de respuesta reproducible; validar sensibilidad a primera/media y lectura por reseña. |
| Población | Reseña score 1–5 y tiempos válidos para score pedido; cobertura no depende de score. |
| Campos/flags de contrato | order_review_score,review_alt_first,review_alt_mean,seller_count |
| Efecto KPI | KPI-08,KPI-26,KPI-27,KPI-35 |
| Pruebas | T03-09,TK-26 |
| Riesgo residual | Selección de respuesta y atribución no causal |
| Fase | 03/05 |

## I07 · Alto · Diseñada, cobertura real pendiente

| Campo | Contrato |
|---|---|
| Evidencia | 7.158/8.000 leads sin acuerdo, 462/842 sin vendedor enlazado, 17 después de compra máxima. [funnel_diagnostics.csv](../../reports/phase01/funnel_diagnostics.csv) · [relationship_checks.csv](../../reports/phase01/relationship_checks.csv) |
| Regla | CO-02/03: cohortes y cortes independientes, 30/60/90, FK opcional derivada y censura explícita. |
| Alternativas/justificación | Corte técnico de compra máxima solo sensibilidad. Corte prudente por cobertura diaria; sin acuerdo no equivale a perdido. |
| Población | Contacto elegible, acuerdos enlazados y no enlazados visibles, exposición completa por horizonte. |
| Campos/flags de contrato | outcome_state,seller_id_linked,link_state,eligible_window,post_order_count |
| Efecto KPI | KPI-07,KPI-09,KPI-30 |
| Pruebas | T03-11,TK-07,TK-30 |
| Riesgo residual | Sin información CRM de pérdidas ni actividad fuera de muestra |
| Fase | 03/06 |

## I08 · Medio · Diseñada, interpretación pendiente

| Campo | Contrato |
|---|---|
| Evidencia | 1 acuerdo previo al contacto, 779/842 has_company nulos, 778 has_gtin, 776 average_stock, 773 catálogo, 797 ingresos declarados cero. [funnel_diagnostics.csv](../../reports/phase01/funnel_diagnostics.csv) · [column_profile.csv](../../reports/phase01/column_profile.csv) · [quality_checks.csv](../../reports/phase01/quality_checks.csv) |
| Regla | TR-16: fecha calendario y ciclo, incompletitud por variable, conservar cero observado y origen declarado. |
| Alternativas/justificación | Tratar ceros como faltantes pierde evidencia. Mantener ceros separados con sensibilidad y semántica desconocida. |
| Población | Acuerdos observados, exclusión de ciclo solo de fechas inválidas |
| Campos/flags de contrato | deal_timing_state,declared_revenue_state,cycle_days |
| Efecto KPI | KPI-07,KPI-29 |
| Pruebas | T03-11,TK-29 |
| Riesgo residual | Unidad de ingresos declarados y origen de ceros pendientes |
| Fase | 03/06 |

## I09 · Medio · Mitigación diseñada

| Campo | Contrato |
|---|---|
| Evidencia | 610 sin categoría, 13 productos en 2 categorías sin traducción, 4/32.949 pesos válidos de formato iguales a cero. [translation_coverage.csv](../../reports/phase01/translation_coverage.csv) · [quality_checks.csv](../../reports/phase01/quality_checks.csv) |
| Regla | TR-07: índice original en portugués, traducción nullable y dos estados. Peso/dimensiones positivos solo para métricas dependientes. |
| Alternativas/justificación | Etiqueta desconocida de presentación en vez de inventar categoría o traducción; no imputar peso. |
| Población | Todos los productos y líneas con datos dimensionales válidos |
| Campos/flags de contrato | category_code,category_label_en,weight_missing_or_nonpositive |
| Efecto KPI | KPI-12,KPI-20,KPI-48 |
| Pruebas | T03-12 |
| Riesgo residual | Cero original, medida real desconocida |
| Fase | 03/04 |

## I10 · Medio · Mitigación diseñada

| Campo | Contrato |
|---|---|
| Evidencia | 261.831 repetidas exactas adicionales, 31 fuera de heurística, 278 clientes y 7 vendedores sin vínculo. [table_profile.csv](../../reports/phase01/table_profile.csv) · [geolocation_diagnostics.csv](../../reports/phase01/geolocation_diagnostics.csv) · [relationship_checks.csv](../../reports/phase01/relationship_checks.csv) |
| Regla | TR-08: conservar raw, eliminar peso de duplicado exacto solamente para referencia, marcar heurística, LEFT sin imputación. |
| Alternativas/justificación | No filtrar por rectángulo los datos de origen; flag y comparar referencia con/sin exclusión para distancias. |
| Población | Todas las observaciones y los registros de cliente/vendedor sin match |
| Campos/flags de contrato | source_rows,distinct_points,geo_quality,distance_state |
| Efecto KPI | KPI-31,KPI-32 |
| Pruebas | T03-10 |
| Riesgo residual | El rectángulo no es una frontera oficial |
| Fase | 03/06 |

## I11 · Alto · Diseñada, corte operativo por revisar

| Campo | Contrato |
|---|---|
| Evidencia | 4 compras septiembre 2016, 0 noviembre 2016, 16 septiembre 2018, 4 octubre 2018; bordes incompletos. [temporal_coverage.csv](../../reports/phase01/temporal_coverage.csv) |
| Regla | CO-01: calendario continuo, 100% días en mes dentro de ventana operativa para comparar, sensibilidad 95% sin bordes históricos. |
| Alternativas/justificación | Todos los meses visibles como cobertura. No calcular YoY/MoM de mes no apto o base 0. |
| Población | Meses de serie compra. Ventana candidata febrero 2017 a agosto 2018. |
| Campos/flags de contrato | coverage_status,observed_days,comparison_ready |
| Efecto KPI | KPI-14,KPI-18 |
| Pruebas | T03-13,TK-14 |
| Riesgo residual | Densidad no demuestra cobertura comercial completa |
| Fase | 03/04 |

## I12 · Bajo · Inventario verificado

| Campo | Contrato |
|---|---|
| Evidencia | 11 CSV y cuatro PDF, maestro menciona solo Deed como documento disponible. [source_manifest.csv](../../reports/phase01/source_manifest.csv) |
| Regla | Historial inmutable. Usar manifiesto auditado y comparar todos los miembros por SHA. |
| Alternativas/justificación | Editar maestro perdería referencia original. Corrección de inventario en estado y logs. |
| Población | Los 15 miembros de archivo, más contenedor |
| Campos/flags de contrato | source_zip_sha256,source_file_sha256 |
| Efecto KPI | — |
| Pruebas | T02-01,T03-01 |
| Riesgo residual | Versiones editoriales desconocidas |
| Fase | 02/03 |

## I13 · Medio · Verificación externa parcial

| Campo | Contrato |
|---|---|
| Evidencia | Escaneos/índice confirman fichas y licencia; acceso dinámico limitado y digest del editor no disponible. [source_manifest.csv](../../reports/phase01/source_manifest.csv) |
| Regla | Separar procedencia declarada, contraste documental y huellas locales. Validar comparación con editor solo si aparece digest autenticado. |
| Alternativas/justificación | CRC y hash local verifican la copia local, no identidad editorial. |
| Población | Cada fuente y artefacto que se evalúe para publicar |
| Campos/flags de contrato | source_file_sha256,condiciones de aviso |
| Efecto KPI | — |
| Pruebas | T02-01,T09-02 |
| Riesgo residual | Identidad editorial y finalidad comercial abiertas |
| Fase | 02/09/12 |

## I14 · Bajo · Mitigación diseñada

| Campo | Contrato |
|---|---|
| Evidencia | 9 pagos cero; 2 líneas crédito con cuotas cero; 2 títulos y 27 mensajes solo espacios. [payment_methods.csv](../../reports/phase01/payment_methods.csv) · [column_profile.csv](../../reports/phase01/column_profile.csv) |
| Regla | TR-02/10/11: respetar cero, contar cuotas positivas por separado, trim de bordes, booleanos de presencia, texto original restringido. |
| Alternativas/justificación | Imputar cero/nulo cambiaría distribuciones. No inferir que sin texto equivale a insatisfacción. |
| Población | Línea de pago, reseña y campos afectados |
| Campos/flags de contrato | payment_zero_or_negative,installments_zero_or_negative,title_present,message_present |
| Efecto KPI | KPI-03,KPI-33,KPI-49 |
| Pruebas | T03-02,T03-12,TK-33 |
| Riesgo residual | Causa y significado de ceros desconocidos |
| Fase | 03/05/07 |

## I15 · Alto · Política diseñada, publicación no autorizada

| Campo | Contrato |
|---|---|
| Evidencia | Texto libre y CEP múltiple en fuentes. La licencia y las condiciones de uso siguen aplicando a artefactos. [review_text_coverage.csv](../../reports/phase01/review_text_coverage.csv) · [geolocation_diagnostics.csv](../../reports/phase01/geolocation_diagnostics.csv) |
| Regla | Agregados de uso local controlado, umbral base 10 entidades por celda; supresión complementaria, revisión manual, sin IDs, textos ni puntos. No reidentificación. |
| Alternativas/justificación | Umbral 10 reduce exposición de grupos pequeños con pérdida limitada de detalle, no certifica anonimato. Publicación se evalúa aparte. |
| Población | Celdas, filtros, logs, tablas, capturas, exportes y artefactos públicos |
| Campos/flags de contrato | display_state,denominator,release_key,registro de aprobación |
| Efecto KPI | Todos los KPI |
| Pruebas | T03-15,T09-02 |
| Riesgo residual | Diferenciación y riesgo de inferencia residual; licencia del código abierta |
| Fase | 03/09/12 |
