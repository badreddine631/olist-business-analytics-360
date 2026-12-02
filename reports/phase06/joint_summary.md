# Cierre conjunto · Fases 05 y 06

La v0.5 parte del ZIP v0.4_VALIDATED del propietario, commit 2283e38. La v0.6 se inició después de congelar y verificar 322 archivos de v0.5, SHA-256 `cf7027c62b1f46a69434bcc8951fbc82b645bc9357397b6808886431254e27ec`. Las verificaciones emplearon PostgreSQL 17.12 y Python 3.12.14 en Linux. Liberación y etiquetado independientes corresponden al propietario.

| Etapa | Cobertura | Estado local |
|---|---|---|
| Fase 05 | 13 KPI nuevos y 5 reutilizados; 9 preguntas; 26 controles totales | P05-01/02/03/05/06/08 PASS. P05-04/07 PARCIAL por M05-Q03. |
| Puerta 05 → 06 | Contratos, integridad, permisos, privacidad, reproducibilidad, contraste y restauración | GO. Única excepción prevista: temas reales NOT_RUN y revisión/Kappa/difusión BLOCKED. |
| Fase 06 | 8 ID nuevos y 6 reutilizados; 6 preguntas; 22 controles totales | P06-01 a P06-08 PASS local. CAC, ROAS y cuota de mercado N/D contractual. |

## 6 resultados para orientar auditoría y decisiones

| Módulo | Resultado histórico y decisión |
|---|---|
| M04 | Tránsito p90 454,30 horas sobre 95.434 pares. Retraso civil 6.509/95.453 y horario 7.799 sobre el mismo D. Priorizar evidencia operativa de tránsito y seguir la definición de fecha civil. |
| M05 | Medias 2,27 y 4,29 entre respondentes tardíos/no tardíos. Distintas tasas de respuesta. Revisar exposición y prácticas de comunicación antes de atribuir efectos. |
| M06 | 609/2.925 vendedores pasan el mínimo dual del score equilibrado. Usar de forma privada, con sensibilidad y observación independiente de ambos componentes. |
| M07 | 677/5.997 leads de enero–mayo de 2018 convierten en <90 días al corte 01/11/2018. Mantener el mismo D entre horizontes, cubrir origen desconocido y capturar inversión antes de calcular CAC/ROAS. |
| M08 | 288/345 acuerdos enlazados maduros muestran actividad D en h90. Los 462 sin vendedor enlazado se conservan. Revisar vínculo, ventanas y actividad inicial. |
| M09 | 107.191/108.967 líneas tienen distancia principal usable. Ciudad estricta reduce a 105.392. Mantener sensibilidad y conservar flete de universo completo. |

Se repitieron datos originales y regresión histórica en ambos checkpoints. Ambos mantuvieron las 37 huellas de PostgreSQL. Fase 06 preserva las 43 salidas de Fase 04 y 26 de Fase 05. El piloto geográfico de medoide es estratificado y tiene alcance muestral. La reproducción Windows de estas candidatas, ACL locales, advertencia Docker y revisión pública quedan pendientes.

La integración de v0.5 sobre v0.4_VALIDATED se prueba por bytes. La v0.6 exige preflight de tres vías sobre la futura v0.5_VALIDATED, con resolución explícita de solapamientos de continuidad. Luego se ejecutan pruebas afectadas y auditoría Windows antes de etiqueta aparte. [Ejecutivo v0.5](../phase05/executive_report.md) · [Ejecutivo v0.6](executive_report.md) · [Aceptación v0.5](../phase05/acceptance.json) · [Aceptación v0.6](acceptance.json) · [Integración de tres vías](../../docs/phase06/INTEGRATION.md)
