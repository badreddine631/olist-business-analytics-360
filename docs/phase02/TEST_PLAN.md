# Plan de pruebas del diseño y su implementación

La [matriz completa](contracts/tests.csv) contiene ID, alcance, precondición, datos, procedimiento, salida esperada, tolerancia, severidad, fase y estado. `PASSED` describe una comprobación de diseño ejecutada. `NOT_RUN` describe trabajo futuro. Una observación de calidad conocida puede formar parte de la salida esperada, incluso si una métrica la excluye.

| Serie | Alcance | Evidencia |
|---|---|---|
| T02-01–04 | CRC/manifiestos, reproducción v0.1, consistencia documental, cálculos controlados | [Informe ejecutado](../../reports/phase02/test_report.md) |
| T03-01–05 | Contratos de entrada, tipado, filas, ID, rollback, concurrencia y restauración | Reporte por intento, por tabla y log de fase 03 |
| T03-06–08 | Conservación monetaria exacta y secuencia temporal | Sumas por fuente, periodo/estado, flags por par |
| T03-09–13 | Reviews, geografía, captación, dimensiones, ceros y calendario | Claves, coberturas, exclusiones y sensibilidad |
| T03-14–15 | Setup Windows e aislamiento de acceso | Logs reales por ruta y roles |
| T04-01 y TK-01–49 | Indicadores y filtros | Fixtures de borde y cálculo independiente en fase correspondiente |
| T09–T11 | App, accesibilidad, privacidad, informes, BI y rendimiento | Resultados en sus respectivas fases |

## Reconciliación por mes y estado

1. Desde cada fuente tipada vigente formar conjuntos de `order_id` con todas las líneas necesarias completas, aplicando cabecera, periodo y estado. Intersectar los dos conjuntos antes de sumar. Guardar cardinalidad y exclusiones por lado.
2. Calcular independientemente `SUM(price+freight_value)` y `SUM(payment_value)` desde cada línea con un semijoin al mismo conjunto y asignar compra/estado desde cabecera. Usar NUMERIC o Decimal exacto.
3. Comparar con `mart.order_fact` agrupado sobre misma intersección. La diferencia mart menos línea debe ser **0 céntimos por fuente**, por cada estado/mes y globalmente. El delta pagos menos ítems puede ser distinto. Exactamente un céntimo forma grupo propio. Una unión vacía sigue sin valor.
4. Verificar grano, recuentos y partición disjunta de estados. Si se rompen clave, cobertura o importes esperados, cerrar con salida distinta de cero y mantener release anterior.

Registrar Python/PostgreSQL, revisión, entorno, hashes, fixtures, ruta, código de salida, esperado/real, población y tolerancia. Ignorar exclusivamente timestamps operativos e IDs de intento al comparar idempotencia lógica. Cuantiles/geo requieren definición y tolerancia flotante fijadas previamente. N/D, cero, censura, supresión y filtros incompatibles deben ser distinguibles. Los fixtures sintéticos sirven para comprobar fórmulas.
