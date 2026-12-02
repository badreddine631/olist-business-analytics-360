# Guía de aprendizaje y defensa · Fase 06

1. Verificar la candidata v0.5 congelada y el estado de la puerta, revisar [LOCAL_RUN](../../docs/phase06/LOCAL_RUN.md) y reproducir las tablas. Registrar el corte de contactos, corte de acuerdo y ventana de compra antes de comparar.
2. Abrir [leads.sql](../../sql/phase06/leads.sql), [followup.sql](../../sql/phase06/followup.sql) y [phase06.py](../../src/analytics/phase06.py). Dibujar las llaves mql_id y vendedor-pedido. Entender cuándo la ventana se censura y cuándo se conserva un cero.
3. Comparar [el cálculo de referencias](../../src/analytics/phase06_geo.py) con el [material de Fase 03](../../database/phase03/geo_reference.sql). Explicar cuándo se excluye por fecha, enlace, mayoría, dispersión y concordancia. Los atributos geográficos solo se muestran agregados.
4. Usar [las pruebas por ID](contract_tests.json) y el [contraste CSV](crosscheck.json) para reproducir las fórmulas independientemente. Conservar documentos de auditoría en área privada y no versionar coordenadas o claves.

| Ejercicio | Respuesta para defensa |
|---|---|
| Contacto 01/03, acuerdo misma fecha, exactamente día 30 o anterior. | Mismo día entra en KPI-07 y ciclo 0; día 30 se excluye de h=30; evento anterior inválido fuera de D. |
| ¿Qué ocurre sin acuerdo registrado con plazo maduro? | H conserva el lead en D y no lo marca convertido. Su destino final se desconoce. |
| Comparar h=60 y h=90 con corte julio y D dinámico. | D pasa de 4.812 a 3.430, por eso N puede bajar. En cohorte fija, N sube de 379 a 406 para D=3.430. |
| Acuerdo enlazado sin compra entregada, acuerdo sin vínculo y acuerdo con ventana incompleta. | Solo el primero cuenta como cero en F y N/D en distribución de tiempos. Los otros permanecen fuera de F. |
| Dos acuerdos de un vendedor cubren el mismo pedido con tres líneas. | Cada ventana individual conserva el evento y sus importes de línea. Los pares vendedor-pedido distintos cuentan una vez en el total único. |
| Un CEP tiene votos de dos UF empatados y otro tiene puntos repetidos. | Sin mayoría estricta no se imputa punto de la UF; se deduplican tuplas antes de votar y pares antes de elegir representante. |
| ¿Cuál es la diferencia entre punto observado, mediana y medoide? | Punto de los datos cercano a la mediana por ejes, punto sintético de coordenadas medianas y punto de los datos que minimiza suma de distancias. |
| ¿Por qué cambia p50 km al exigir ciudad? | Cambian los ítems elegibles aunque la distancia en casos comunes no cambie. Hay que separar cambio de muestra y desplazamiento de puntos. |
| ¿Puede estimarse ROAS, cuota o eficacia de SDR? | Faltan inversión y trazas, universo de mercado compatible y datos de asignación/exposición respectivamente. N/D contractual donde aplica. |

Preparar una defensa de tres cifras, cada una con ventana, numerador, denominador, diseño de contraste y una condición que invalidaría su uso. Explicar un test exacto de frontera y uno de reconciliación. La candidata fue elaborada con apoyo de IA. El propietario ejecuta verificación independiente, domina los pasos y documenta cambios, límites y política de publicación antes de etiqueta.
