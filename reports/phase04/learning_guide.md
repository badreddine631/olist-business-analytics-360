# Guía de aprendizaje y defensa

## Reproducir y explicar la ejecución

1. Seguir el [manual local](../../docs/phase04/LOCAL_RUN.md) y comprobar el SHA-256 de la fuente. En [run_context](run_context.json), nombrar qué bytes, qué release y qué intervalo generaron el resultado.
2. Leer [grains.sql](../../sql/phase04/grains.sql). Dibujar cabecera, cliente, ítem, pagos y reseña. Señalar la llave antes de cada unión. Seguir un pedido desde `selected_orders` hasta `complete_carts` y recordar de dónde sale la UF.
3. Usar [service.py](../../src/analytics/service.py) para pedir KPI-01, KPI-04 y KPI-10. Cambiar Scope con `Filters(uf="SP")` y luego con una categoría de las tablas. Explicar por qué las respuestas y los denominadores difieren. Inspeccionar `rejected_filters` y `reason_nd`. Experimentar localmente, guardar pruebas solo en .audit.
4. Abrir [calculations.py](../../src/analytics/calculations.py) y [report_data.py](../../src/analytics/report_data.py). Ubicar la fecha de referencia, variantes y máscara. Trazar una fila de tabla hasta su figura y hasta el SQL. Verificar la escala 0,029659… → 2,97%.
5. Ejecutar el [contraste](../../scripts/phase04/crosscheck.py) e identificar los pasos que implementa el lector independiente de [CSV](../../scripts/phase04/csv_oracle.py). Explicar por qué coincidencia a centavos y tolerancia para percentiles tienen tratamientos distintos.

## Ejercicios con soluciones comprobables

| Ejercicio | Resultado o explicación |
|---|---|
| En el fixture de [test_contracts](../../scripts/phase04/test_contracts.py), unir tres ítems con dos pagos para o1. | Seis filas. Pago suma 96 BRL cuando debería sumar 32. Agregar cada hijo por separado o comprobar existencia según pregunta. |
| Decidir dónde entra un pedido del 01/07/2018 a medianoche y otro de 31/05 a las 23:59:59. | Ambos quedan fuera de junio `[01/06,01/07)`. El primero entra en julio. |
| Comparar SKU distintos, unidades y compradores en junio del fixture. | A aparece dos veces en o1, son dos líneas y una referencia. o1 y o2 usan claves de cliente distintas pero el comprador persistente coincide. En solo SP el denominador de repetición es uno. |
| Rehacer el puente MoM con Decimal o racionales. | Comprobar que volumen + mezcla + precio + entradas + salidas = −29.376,82 BRL. Si usa CSV, aceptar diferencia de redondeo inferior a un céntimo. |
| Asignar F a [1, 1, 2] y luego a [1, 1]. | Con tres valores, las dos F=1 comparten rango medio 1,5/3 y score 3. Con dos iguales, el caso degenerado devuelve 3. |
| Cambiar el corte de RFM y comprobar la transición de compradores presentes en ambos cortes. | En la muestra, 7.391/18.390 conservan su segmento. La referencia es idéntica. La frecuencia y los rangos poblacionales cambian entre cortes. |
| Revisar cohorte agosto de 2018 e inventar solo como fixture un comprador de febrero que vuelve en abril y no en marzo. | En agosto la k=0 es 100% y k>0 se censura. Febrero puede observar k=1 en cero y k=2 positivo. La observación periódica no exige compras consecutivas. |
| Aplicar ABC al ejemplo 76, 9, 9, 6 y justificar A. | Al comenzar el empate de dos 9, acumulado anterior 76% y ambos son A. El bloque de 6 empieza en 94% y es B. Sumar clases para revisar conservación. |
| Calcular A→B, B→A y lift de una cesta que contiene líneas A,A,B más otras cestas. | A,A,B genera una coocurrencia. Con N=4, nA=2, nB=3 y nAB=1, soporte=1/4, confianzas=1/2 y 1/3, lift=2/3. Todas las cestas con producto cuentan para N. |
| Localizar un caso de supresión y explicar el complemento. | Si una línea tiene 4 contribuyentes y las otras 22 y 80, ocultar 4 y el complemento de 22 impide recuperarla restando del total. Una segunda publicación con otro filtro crearía otras ecuaciones. |

## Preguntas de entrevista y defensa

- **¿Por qué no usar sales_day para cualquier GMV?** La población común de conciliación del mart condiciona el importe. El contrato GMV D suma todas las líneas válidas de entregados dentro del filtro. Hay que aplicar el grano y la población antes de comparar.
- **¿Por qué un pedido multi-vendedor se cuenta por EXISTS?** Una vez por consulta, aunque lleve varias líneas del vendedor. La suma de grupos de pedidos asociados genera doble conteo si hay intersecciones.
- **¿Cuándo es comparable un mes?** Ambos meses enteros en calendario apto, misma definición, filtro y base positiva. Enero de 2017 da un ejemplo con transacciones válidas y cobertura insuficiente para comparar.
- **¿Qué significa que cohortes tengan un 0,48% en k=1?** Son 262 integrantes que compraron en el mes siguiente para las mismas 13 cohortes con seis meses aptos. No se infiere un evento de abandono.
- **¿Por qué un lift de 191 puede tener poco valor operativo?** La independencia esperada es muy baja, y solo 29–34 cestas sustentan los pares observados. Evaluar cobertura absoluta, repetición futura y costes antes de probar una acción.
- **¿La diferencia de precios de belleza indica inflación?** La media sube y el p50 baja. Los pesos de referencias cambian. Un análisis del mismo SKU y contexto comercial exigiría emparejamiento y una cobertura de panel conocida.
- **¿Qué protege el snapshot?** Todos los resultados leen la misma versión de filas y release durante una transacción. El login tampoco tiene capacidad para editar datos ni acceder directamente al esquema operativo.

En una defensa de cinco minutos, empezar por el intervalo y los tres granos. Explicar un contraejemplo de doble conteo y un N/D. Defender un hallazgo de cada módulo con su numerador, denominador, evidencia y límite. Acabar con una prueba futura falsable. La asistencia de IA implementó y documentó la candidata y la contrastó localmente. Corresponde al propietario revisar los cálculos, reproducir la ejecución en su ruta Windows, verificar los argumentos, repetir los ejercicios sin asistencia y asumir la decisión de integración.
