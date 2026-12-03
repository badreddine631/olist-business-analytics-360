# Guía de aprendizaje y defensa técnica · Fase 07

## 1. Reproducir la evidencia

Use la [guía local](../../docs/phase07/LOCAL_RUN.md) para arrancar PostgreSQL 17.12 y repetir la release histórica. Verifique la fuente y el ZIP candidato. Ejecute primero el contraste del artefacto y la conciliación histórica, después dos ejecuciones analíticas. Compare el archivo metrics.json, las tablas y las figuras. Registre por separado tiempos y diferencias. Trabaje con el rol de solo lectura y mantenga los CSV original y de auditoría en las rutas locales previstas.

## 2. Explicar la conciliación con SQL

Lea finance_orders.sql y payments.sql desde el grano original. Después abra la migración histórica 003. Siga las columnas item_price_brl, freight_brl, item_total_brl, payment_total_brl y payment_delta_brl. Identifique el criterio que exige completitud de cada fuente y vea cómo se hereda. Dibuje dos ramas que se agregan antes de unirlas y pruebe la cardinalidad de cada rama.

**Ejercicio.** Suponga ítems por 30 y 70 BRL, fletes por 0 BRL y pagos por 40 y 60 BRL. Escriba dos GROUP BY por pedido y únalos. Obtendrá 100 BRL en cada lado. Una unión de las cuatro filas duplica los dos importes a 200. Un saldo de cero obtenido de esa forma no prueba conservación. Sobre las tablas reales compruebe que 97.003 + 270 + 291 = 97.564 y que el valor de KPI-34 es 291/97.564. Explique qué población incluye a los 728 restantes. Compare el saldo firmado con la suma absoluta.

## 3. Reconstruir y discutir un supuesto financiero

Use payment_methods.csv para calcular 75.954/102.670, 75.666/98.292 y 12.383.906,03/15.805.992,53. Explique cuál se puede sumar por método y por qué las coberturas de pedido se solapan. Obtenga de payment_installments.csv la proporción de crédito en varias cuotas sobre 75.952 líneas con dato positivo. Observe el lugar de los dos ceros.

En freight_scenarios.csv compruebe con Decimal que los 2.176.408,87 BRL por 0,95 se redondean a 2.067.588,43 BRL. Aplique la identidad a 1,00 y cambie un supuesto de ejemplo mediante el parámetro del CLI. La salida marca cada supuesto de CLI como pendiente de verificación. Prepare la respuesta a «¿qué faltaría para afirmar que Olist ahorró ese dinero?». La respuesta requiere costes liquidados, atribución, volumen bajo el escenario y condiciones contractuales.

## 4. Defender estadística e interpretación

Lea STATISTICAL_PLAN.md y localice los pasos en inference.py. Calcule con stat_confirmatory.csv 2,271669 − 4,291379. Para explicar el bootstrap, imagine que los pedidos de una compradora se mueven juntos cada vez que se selecciona su grupo. Re-muestrear filas individualmente alteraría el diseño. Interprete el IC [−2,060; −1,981], el umbral de 0,25 puntos, la multiplicidad y el p-valor inferior a 1e-300. El intervalo se construye con el bootstrap y el contraste usa incertidumbre agrupada por influencia. La corrección Holm controla errores en la familia predefinida; el procedimiento BH se aplica a una exploración separada.

**Ejercicio.** Con el CSV de sensibilidades compare −2,019710 por día frente a −1,727945 por timestamp. Calcule la diferencia de magnitud (0,291765 puntos) y explique qué pedidos cambian de grupo. Proponga declarar en qué reloj medir un SLA antes de evaluar una mejora. Discuta qué significa 97,66 % frente a 99,46 % de cobertura y por qué las cotas para no respondentes no son un intervalo de confianza.

## 5. Leer el modelo y auditarlo

Trace el diseño score ~ retraso + log_cesta + mes + UF + grupo de vendedor. Compare −2,080112 sin ajuste con −2,001058 ajustado en los mismos 51.678 pedidos. Verifique que el tamaño histórico del vendedor se mide antes del periodo de ajuste. Recalcule la incertidumbre alternando comprador, vendedor y doble vía. Lea VIF, residuos, Cook y R² con sus funciones. Una covariable puede tener intervalo que incluya cero, mientras que la asociación de retraso persiste. Analice qué aportaría medir promesa, comunicaciones, transportista y composición de producto para un diseño causal futuro.

**Ejercicio.** Busque el rango de residuos del modelo en model_diagnostics.csv y trace las desviaciones de residual_deciles.csv. Compare con el gráfico publicado. Explore score ≤ 2 en el modelo lineal de probabilidad. El coeficiente ajustado de 0,528042 son 52,80 puntos porcentuales. Discuta el significado de una predicción fuera de [0,1] y del ajuste residual moderado.

## 6. Preguntas de defensa

- ¿Por qué 15.805.992,53 BRL de pagos registrados no son los 15.651.746,12 BRL de pagos comparables? Señale el denominador de cada suma y su fecha proxy.
- ¿Cómo auditaría un descuadre? Cite un estado, su cobertura, el signo y la fuente adicional de liquidación.
- ¿Por qué el retraso se usa en un modelo retrospectivo? Identifique cuándo se conoce y qué confusión queda.
- ¿Qué diferencias cabe aceptar en una comparación de sistemas? Explique RGBA D47, la excepción D59 en su archivo histórico y la regla estricta actual.
- ¿Qué permisos y evidencia prueban que se preservó PostgreSQL? Señale el rol de solo lectura, el bloqueo de acceso a staging, la release, las 37 huellas y el origen de la evidencia independiente.

Los valores anteriores se pueden localizar en [los informes técnicos](financial_analysis.md) y [estadísticos](statistical_analysis.md), las salidas agregadas y los comandos de las guías.
