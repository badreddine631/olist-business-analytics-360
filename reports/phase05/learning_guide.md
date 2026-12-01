# Guía de aprendizaje y defensa · Fase 05

1. Reproducir siguiendo [LOCAL_RUN](../../docs/phase05/LOCAL_RUN.md). Mostrar hash de fuente, release, cuenta efectiva y naturaleza de la transacción. Consultar `run_context.json` antes de comparar tablas.
2. Leer [orders.sql](../../sql/phase05/orders.sql), el bloque `mart.order_fact` y luego [phase05.py](../../src/analytics/phase05.py). Dibujar el grano de ítem/pago/reseña y las uniones. Seguir un pedido filtrado por categoría hasta EXISTS. Explicar por qué dos líneas no duplican el score o el pago.
3. Ejecutar [test_contracts.py](../../scripts/phase05/test_contracts.py) y [crosscheck.py](../../scripts/phase05/crosscheck.py). Identificar qué calcula el lector de CSV por procedimientos distintos. Calcular p50 manual en un fixture de cuatro valores y explicar por qué cuantiles son interpolados.
4. Recorrer [phase05_reports.py](../../src/analytics/phase05_reports.py) hasta el CSV, función de figura y hallazgo. Localizar una celda suprimida y un N/D de mínimo insuficiente. Revisar el [protocolo de texto](../../docs/phase05/COMMENTS_PROTOCOL.md) sin abrir comentarios reales.

| Ejercicio de defensa | Respuesta esperada |
|---|---|
| Transportista anterior a aprobación y entrega posterior a compra. | Preparación inválida y total puede seguir válido. Las medianas por tramo no se suman. |
| ¿Qué ocurre si la entrega fue 08:00 el día previsto y la promesa muestra medianoche? | Tardío por timestamp, en fecha por día; ambas usan el mismo denominador y una sola discrepancia. |
| Un pedido tiene dos reseñas válidas empatadas en timestamp y score distinto. | Se conserva una por orden binario ascendente de ID en KPI-26. Ambas contribuyen en KPI-27. |
| ¿A qué vendedor corresponde la reseña si el pedido tiene dos? | A la cesta. El resultado mono excluye ese pedido; la suma de price por vendedor sí conserva sus líneas. |
| Caso de vendedor con 50 promesas pero 29 scores. | Scorecard principal N/D. Sus medidas observadas aún se conservan; el score exige ambos mínimos. |
| ¿Qué gana una muestra con distancia disponible? | Comparabilidad de Haversine, con selección por cobertura de ambos extremos. Las líneas excluidas conservan flete. |
| ¿Qué datos faltan para explicar la brecha de score? | Como mínimo exposición, registros de transporte y no respuesta, además de marco de identificación si se quisiera inferir causalidad. |
| ¿Presencia de comentarios valida temas o sentimiento? | Solo comprueba si el texto existe tras trim; la revisión requiere dos humanos independientes, Kappa y aprobación de privacidad. |

En una exposición breve, presentar una decisión por módulo y defender su denominador. Mostrar contraejemplo mono/multi y una validación de céntimos. La implementación, contraste y documentación se elaboraron con asistencia de IA. El propietario revisa el método, reproduce en su entorno Windows y defiende el código y resultados personalmente. No tratar fixtures de aprendizaje como observaciones empresariales.
