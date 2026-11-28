# Poblaciones, cobertura y cortes

Todas las ventanas son semiabiertas `[inicio, fin)`. En comercio el eje de atribución por defecto es la compra civil del pedido, incluso en pagos sin fecha propia. La condición delivered describe estado observado, independiente de que conste fecha real. Los visuales de evento real requieren una vista y definición explícitas. El modo de diagnóstico utiliza todas las filas de origen y se etiqueta aparte. Ni el corte máximo técnico ni el calendario garantizan cobertura real de mercado.

| ID | Regla versionada candidata | Sensibilidad y exclusiones |
|---|---|---|
| CO-01 | Comparación principal de compras con 100% de días con compra observada y totalmente dentro de `[2017-02-01,2018-09-01)`. Intervalo de 19 meses según auditoría. Para MoM ambos meses completos y consecutivos civiles; para YoY meses homólogos a doce meses. Ventanas de fecha arbitrarias usan solo descriptivos con advertencia si cruzan tramos débiles. | Variante ≥95% de días observados dentro de la ventana declarada, o ampliación a enero 2017 como variante rotulada que todavía no alcanza 95%. Fechas máximas técnicas de diagnóstico no amplían ventana productiva. Mes sin observaciones conserva conteo de registros 0 y comparación N/D. |
| CO-02 | Contactos descriptivos `[2017-07-01,2018-06-01)`, junio 2017 solo diagnóstico de borde; para conversión comparable principal contactos `[2018-01-01,2018-06-01)` y acuerdos observables antes de `2018-11-01`. Exigir `contact+h <= 2018-11-01` para horizontes 30/60/90 (90 primario). Acuerdo válido observado desde contacto y antes de `contact+h`, misma fecha válida. | Diciembre 2017 tiene actividad de acuerdos muy escasa y posible truncamiento inicial. Analizar contactos de 2017 como sensibilidad con etiqueta de cobertura incierta. No afirmar observación completa de CRM ni pérdida de leads. Revisión con fecha de corte fuente si aparece. |
| CO-03 | Seguimiento de compra por acuerdo con evento válido y ocurrido en ventana comercial operativa. Exigir vendedor enlazado y `won_at + h días <= 2018-09-01 00:00:00`, `won_at >= 2017-02-01`; actividad de pedido entregado y par pedido-vendedor en `[won_at,won_at+h)`. Mantener usuarios sin vendedor/censurados en panel de cobertura. | Repetir diagnóstico con último timestamp de compra observado, y variante a fecha más prudente de 2018-08-01 para examinar densidad final. Reports separados para todos los estados vs entregados. Fechas/horas comparables solo bajo semántica provisional del mismo reloj de datos. |

## Poblaciones reutilizables

| Código | Definición |
|---|---|
| O | Todas las cabeceras únicas dentro de fecha de compra y estado seleccionado si aplica. Sin exigir hijo. Principal CO-01. |
| D | Subconjunto de O con status delivered. Sin exigir entrega fechada salvo regla de la métrica. A grano de ítem o línea según contrato. |
| U | Pedido D con ≥1 ítem y todas las líneas con price y freight_value tipados no negativos. Importe de cesta completa. |
| P | Líneas de pago en O, corte por fecha de compra y estado seleccionado. Diagnóstico de conciliación TR-12 usa sus propias reglas de completitud, incluidos negativos tipados. El método de pago solo filtra líneas. |
| L | Pedido O en estados elegibles de TR-09 y fechas válidas para cada par. Para promesa y entrega principal: delivered, compra ≤ entrega, y fecha calendario de promesa ≥ fecha calendario de compra. Las dos variantes de retraso usan el mismo pedido elegible. |
| B | Pedidos D con buyer_id no nulo. Aplicar fecha de compra y calcular al grano comprador si el indicador lo solicita. |
| RFM | B en `[2018-03-01,2018-09-01)`, fecha de referencia 2018-09-01. M usa pedidos U del mismo comprador. Se registra completitud. Si hay algún pedido completo se suma el gasto conocido y se marca cobertura parcial si U es subconjunto. Sin pedidos completos el score monetario queda N/D. Sensibilidad ventana 3 meses y población con todos los pedidos completos. |
| RET | Cohorte del primer mes observado de B en ventana comparativa; para mes relativo k exigir mes civil completo observado y elegible CO-01, y denominador fijo por cohorte. Sin futuras observaciones aptas, N/D y censura. |
| CMP | Comparables CO-01 y misma definición/KPI, filtros, población y escala. Base cero/negativa → N/D en cambio relativo. |
| BASK | Pedidos D con ≥1 ítem y producto válido. Incluir compras unitarias y definir conjunto full-basket antes de portafolio de pares. |
| ACQ | Contactos de CO-02. Para ciclo, acuerdos válidos fechados antes del corte de acuerdos, incluso fuera de horizonte H; reportar el corte al seleccionar fecha de contacto. |
| H | Lead de contacto comparable CO-02, plazo completo y sin acuerdo publicado conocido inválido. Sin acuerdo se conserva como no observado en el plazo. |
| F | Acuerdos elegibles y enlazados bajo CO-03 a horizonte fijo. Para tiempo hasta primera actividad, distribución condicionada a evento observado. |
| GEO | Total de registros de cliente o vendedor publicado. Cohortes no temporales, cálculos por UF de ese registro y lado. |
| STAT | Pedido de L con score de pedido válido, ventana CO-01, estratos y dependencias declarados por pregunta. |
| STR | Acciones estratégicas aprobadas con responsable, versión y periodo de revisión fijado. Datos ausentes del dataset histórico. |
| EXT | Fuentes externas/operativas necesarias aún ausentes. N/D mientras falte el estimando correspondiente. |
