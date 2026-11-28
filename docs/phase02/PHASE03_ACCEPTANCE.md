# Entrada y aceptación de Fase 03

**PENDIENTE.** Se requiere aprobación de v0.2 y autorización expresa del propietario. Contratos vigentes: [modelo](DATA_MODEL.md), [transformaciones](TRANSFORMATION_SPEC.md), [poblaciones](POPULATIONS.md), [incidencias](ISSUE_TREATMENT.md), [plan tabular](contracts/tests.csv). Confirmar ZIP, contexto y entorno. Mantener la historia.

| ID | Criterio medible | Pruebas | Salida si falla |
|---|---|---|---|
| P03-01 | CRC, hashes, 11 CSV, 70 cabeceras totales y 1.559.764 filas de staging de la línea base. Duplicado de archivo, error estructural o cambio de CSV detienen. | T03-01–03 | Código 2 o 3. Reporte de regla sin datos sensibles. |
| P03-02 | PK/UK/FK estrictas válidas, trazabilidad por fila y balance de promovidas/cuarentena/solo staging. Conservar 842 acuerdos y los 462 sin vendedor del extracto. | T03-03, T03-09–12 | Código 3 y rollback, archivar informe. |
| P03-03 | Una fila por pedido, ítem, pago, reseña y lead en vistas correspondientes. Seguimiento en acuerdo×horizonte. Dimensión CEP y joins sin crecimiento. Comparar por estado/mes y totales exactos de ambas fuentes en población común. | T03-06–07, T03-09–11 | Código 3 y rollback ante duplicación o pérdida. |
| P03-04 | Flags por evento/estado, elegibilidad por duración, reglas de faltantes/cero y calendario con meses candidatos. Reproducir diagnósticos v0.1, etiquetar diferencia de población. | T03-08, T03-11–13 | Bloquear cambio de dato/política no versionado. Informar observación conocida sin reasignar. |
| P03-05 | Segunda carga misma huella no cambia conteos/importes. Interrupción conserva release anterior. Backup o regeneración separada reproduce huella lógica. | T03-04–05 | Código 4 operativo; rollback y evidencia de recuperación. |
| P03-06 | Instalación Windows, ruta principal probada y alternativa donde disponible. Rol de consumo sin raw/staging sensible ni secretos. | T03-14–15 | Pendiente/bloqueado con entorno/error si falta evidencia. Privacidad bloquea aprobación. |

Registrar por separado tolerancia diagnóstica y conservación estructural, que exige cero filas y cero céntimos de diferencia. Guardar la evidencia de 03 en su directorio, sin sobrescribir la de diseño.
