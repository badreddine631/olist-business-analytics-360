# Investigación empresarial · Fase 01

**Olist Business Analytics 360° · 28 de noviembre de 2026**

## Olist Store en Brasil, 2016–2018

Olist Store agrupaba la oferta de pequeños vendedores brasileños y les daba acceso a distintos marketplaces mediante un contrato. El comprador realizaba la compra en el canal. Olist notificaba al vendedor para preparar el pedido y el vendedor podía enviarlo directamente al comprador con socios logísticos. Según la descripción del conjunto publicado, tras la entrega o al vencimiento de la fecha estimada el comprador recibía una encuesta por correo y podía añadir una puntuación y comentarios. La marca, los contratos y el reparto de responsabilidades actuales requieren fuentes distintas. [S01](../../docs/phase01/SOURCES.md) · [Ficha del editor](https://www.kaggle.com/olistbr/brazilian-ecommerce)

En la cronología de la empresa, su antecedente Solidarium comercializaba artesanía y adoptó el nombre Olist en 2015. Olist sitúa en 2016 la llegada de su tienda oficial a los principales marketplaces y en 2017 el hito de 2.000 comercios socios. Ese hito corporativo y el conjunto de vendedores observados en los CSV tienen definiciones y ventanas distintas. [S05](../../docs/phase01/SOURCES.md) · [Cronología oficial](https://olist.com/sobre-nos/)

## Dos poblaciones conectadas por vendedor

| Población | Qué se publica | Qué conviene averiguar |
|---|---|---|
| Compradores y pedidos | Pedido, estado y eventos, ítems, vendedor, pagos, flete, reseñas y localización aproximada | Qué población está completa por etapa y cuál admite comparación mensual o territorial. |
| Vendedores y captación B2B | Solicitudes de contacto de potenciales vendedores cualificados, primer contacto, origen, página de captura y acuerdos ganados observados | Qué asociaciones sobreviven al enlace por vendedor, cuál es la ventana de observación y qué actividad puede analizarse después del acuerdo. |

El editor describe aproximadamente 100.000 pedidos de 2016–2018 y una muestra de 8.000 leads de captación entre junio de 2017 y junio de 2018. Afirma que los datos son reales y anonimizados, y que en el extracto comercial se sustituyeron referencias a empresas y socios en las reseñas. Los 8.000 leads proceden, según la ficha, de un muestreo aleatorio del universo de MQL, cuya selección exacta no se publica. El `mql_id` enlaza lead con acuerdo y el `seller_id` conecta, cuando aparece, con las transacciones. Los datos declarados sobre ingresos o catálogo pertenecen al ámbito de captación y tienen un significado distinto de las transacciones registradas. [S01–S02](../../docs/phase01/SOURCES.md) · [Ficha de captación](https://www.kaggle.com/datasets/olistbr/marketing-funnel-olist)

## Mercado brasileño

La encuesta TIC Domicílios estimó que el 38% de los usuarios de Internet compró productos o servicios en línea en 2016, frente al 34% en 2018. En 2018 la proporción fue del 36% entre usuarios urbanos y del 19% entre rurales. Son porcentajes de personas usuarias referidos a los 12 meses previos a cada encuesta. Sirven para situar la diversidad territorial y de acceso. La nota brasileña presentada en la OCDE en 2018 analiza el papel de las plataformas en facilitar búsqueda, acceso al mercado y transacciones. [S07–S09](../../docs/phase01/SOURCES.md) · [Cetic.br 2018](https://www.cetic.br/pt/tics/domicilios/2018/individuos/H2/expandido/) · [CADE/OCDE](https://one.oecd.org/document/DAF/COMP/WD%282018%2937/en/pdf)

## Oferta posterior y preguntas de análisis

La web contemporánea de Olist presenta ERP, integración de canales, comercio electrónico, servicios de envío y cuenta digital. Su cronología sitúa el lanzamiento de Envios da Olist en 2024. El flujo histórico de envío descrito por el editor se interpreta con los eventos de la publicación de 2016–2018. [S05–S06](../../docs/phase01/SOURCES.md) · [Oferta oficial](https://olist.com/)

| Pregunta para una fase autorizada | Riesgo de interpretar el dato sin la auditoría |
|---|---|
| ¿En qué ventanas se pueden comparar entregas y promesas? | La completitud depende del estado y las marcas pueden tener precisión de día u hora. |
| ¿Qué pedidos aceptan una reconciliación de pagos e ítems? | Pagos fraccionados, múltiples ítems y reseñas multiplican filas. El importe de flete observado tiene un significado distinto del coste logístico interno. |
| ¿Qué experiencia se asocia al pedido y qué atribución admite? | La reseña está en grano de pedido, que puede contener varios vendedores. La respuesta a la encuesta puede ser selectiva. |
| ¿Qué acuerdos admiten seguimiento comparable? | La coincidencia por vendedor y los días disponibles después del acuerdo condicionan el análisis. Se desconoce el resultado final de leads sin acuerdo publicado. |
| ¿Qué geografía es suficiente para dar contexto a demanda y logística? | El prefijo puede tener varias coordenadas. Conviene medir cobertura y ambigüedad antes de calcular distancias. |

Estas preguntas son hipótesis de trabajo de una auditoría independiente. Quedan pendientes la definición operativa de promesa, zona horaria, cancelaciones y devoluciones, modelo de comisiones, reglas de liquidación y universo completo de captación. El [informe técnico](technical_audit.md) documenta resultados sobre los archivos entregados y el [registro de fuentes](../../docs/phase01/SOURCES.md) detalla las verificaciones documentales.
