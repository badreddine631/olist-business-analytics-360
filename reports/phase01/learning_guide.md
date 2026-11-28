# Guía de aprendizaje · Auditoría histórica de Olist

Abre primero el [informe técnico](technical_audit.md). Después ejecuta el auditor siguiendo el [README](../../README.md) y usa las evidencias para contestar sin depender del informe.

| Concepto | Pregunta práctica | Evidencia del proyecto |
|---|---|---|
| Grano | ¿Qué representa exactamente una fila? | Un pedido puede tener varios ítems, pagos o reseñas. Un vendedor puede aparecer en muchos ítems. |
| Identidad y clave candidata | ¿La supuesta clave es única y completa para ese grano? | 99.441 `customer_id` enlazan 1:1 con pedidos y representan 96.096 `customer_unique_id`. |
| Nulos | ¿Es una ausencia esperable o compromete la métrica? | 8 de 96.478 entregados no tienen fecha real. Para un pedido enviado, esa fecha puede estar aún pendiente. |
| Sesgo y ventana | ¿Quién entra en el conjunto y cuánto tiempo se pudo observar? | 7.158 leads carecen de acuerdo observado. Entre los acuerdos, 17 ocurren después de la última compra. |
| Multiplicación de filas | ¿Cuántas veces reaparece el mismo pago? | El join directo con reseñas convierte 98.665 pedidos en 118.307 filas e incrementa pagos un 28,84%. |
| Reconciliación | ¿Los dos hechos coinciden cuando se comparan en el mismo grano? | 98.089 pedidos coinciden exactamente. Otros 273 difieren en un céntimo y 303 superan ese margen. |
| Prueba | ¿Pasó el auditor o el dato cumplió la regla? | Los scripts pueden ejecutarse correctamente y detectar 31 pares fuera del rectángulo brasileño. |

## Recorrido por el auditor

1. En `audit.py`, sigue `extract_zip`, `read_csv` y `profile_column`. Localiza dónde se protegen ceros iniciales y cómo se distingue el texto con espacios.
2. En `audit.py`, compara `profile_key` y `relationships`. Localiza los denominadores por fila, por fila no nula y por clave distinta.
3. En `business.py`, sigue `item_payment_checks`, `monetary_rollup` y `fan_out`. Identifica qué subconjunto fijo hace justa la comparación.
4. En `verify_evidence.py`, estudia cómo se verifican particiones y se comparan hashes de dos ejecuciones independientes. Prueba un cambio en una copia de un CSV agregado y verifica que el comparador lo detecta.

## Ejercicios

1. Calcula de nuevo los tres porcentajes de reconciliación con denominador 98.665. Repite con 99.441 y explica qué pregunta distinta responde ese segundo cálculo.
2. Con la distribución de multiplicidad de `R06`, reconstruye el número de reseñas y de pedidos observados. Explica por qué la unicidad de `(review_id, order_id)` permite auditar sin asignar una sola reseña a cada pedido.
3. Busca `carrier` frente a `approval` en [date_sequence.csv](date_sequence.csv). Calcula cuántas inversiones desaparecen al comparar días. Decide qué unidad elegirías si dos timestamps tuvieran precisión operativa desconocida.
4. Calcula cobertura de prefijo para clientes y vendedores por filas. Compara con coincidencia por claves distintas en R08 y R09. Explica por qué la diferencia puede importar para mapas.
5. Escribe una consulta SQL conceptual que preagregue el importe de ítems y pagos por separado mediante dos CTE y los una a pedidos. Define antes población y tratamiento de faltantes y revisa los totales contra [fanout_checks.csv](fanout_checks.csv).
6. Propón una población con 90 días de seguimiento postacuerdo y explica en qué cambiaría si el corte fuese agosto de 2018. Indica qué datos pedirías para afirmar que un lead terminó perdido.

## Preguntas para defender el trabajo

- **¿Por qué separar QA de ejecución?** Un test de software valida que se hizo el cálculo esperado. Un caso detectado describe el archivo. Confundirlos oculta incidencias o bloquea una auditoría que funciona.
- **¿Por qué dos sumas después de corregir el fan-out?** Cada total proviene de un hecho con cobertura y significado distintos. La comparación mantiene las diferencias presentes a la entrada.
- **¿Por qué mantener código postal como texto?** El prefijo es identificador. Conservar ceros da estabilidad del enlace y permite reproducir las comprobaciones de formato.
- **¿Por qué no afirmar causalidad?** El conjunto combina muestras observacionales y puntos de corte diferentes. Faltan exposición, asignación, desenlace y controles necesarios para distinguir causas.

La IA ayudó a redactar el código y la documentación, consultar fuentes y ejecutar verificaciones. El propietario debe reproducir el resultado, justificar denominadores y defender la interpretación de forma independiente.
