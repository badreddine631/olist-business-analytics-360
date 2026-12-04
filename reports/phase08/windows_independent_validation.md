# Fase 08 - Auditoria independiente en Windows

Fecha de cierre tecnico: 2026-12-04.

## 1. Alcance y entorno

Validacion independiente del modulo M12 Business Strategy.

- Windows, Git Bash, Docker Desktop y WSL 2.
- Python 3.12.10.
- PostgreSQL 17.12.
- Puerto local 15432.
- Reglas 03.1.
- Dependencias de Fase 07 reutilizadas.
- Sin incompatibilidades de dependencias.
- M12 consume evidencias historicas versionadas.

## 2. Linea base e integracion

Base: v0.7_VALIDATED.

Commit:
5b36a42b3974b41b3bb1cb419a00e1406096c76b

SHA-256 de la base:
c2024ff71367535196b7bb6fc23cd0e906844c54278a076921f8fb9c3dfc95fc

SHA-256 de la candidata:
e9e03cf156f0be4d8e15b111d02373311e5ba2197ae5b64e73bef247551af58c

- 522 archivos y 521 hashes originales.
- 50 archivos nuevos, 15 modificados, 0 eliminados.
- 65 cambios integrados sin conflictos.
- 24 comprobaciones de integracion y seguridad superadas.
- Exportacion Git de prueba: 574 entradas.
- Limite de seguridad del verificador: 620 entradas.

## 3. Ejecucion analitica

- M12-Q01 y M12-Q02 implementadas.
- 20 hallazgos historicos.
- 8 iniciativas estrategicas propuestas.
- 10 tablas, 3 figuras y 3 JSON.
- 27/27 controles analiticos superados.
- Contraste independiente: PASS.
- 103 celdas historicas verificadas.
- 48 combinaciones de prioridad verificadas.
- 22 registros de escenarios contrastados.
- 20 escenarios calculados y 2 N/D.
- Sin nuevas tolerancias numericas.

## 4. Escenarios e iniciativas

Las iniciativas son propuestas hipoteticas, no acciones
aprobadas o implantadas por Olist.

D61 conserva los multiplicadores aprobados:
0.98, 0.95 y 0.90.

La referencia 1.00 y la sensibilidad ilustrativa 1.05
se mantienen diferenciadas.

Los cambios de retraso, conversion y actividad posacuerdo
son escenarios aritmeticos ilustrativos sobre cohortes fijas.

No constituyen predicciones causales, beneficios reales
ni estimaciones de ahorro operativo.

## 5. KPI-37

- Contrato implementado y probado.
- Estado: unavailable.
- Disponibilidad: REQUIERE_DATOS_EXTERNOS.
- Fecha de corte: 2026-12-03.
- Numerador: null.
- Denominador: 0.
- Valor: null (N/D).

No existe cartera empresarial aprobada y revisable.

KPI-39, ROI comercial, permanece N/D por falta de fuentes.

## 6. Reproducibilidad

| Comparacion | Bytes | Pixeles | D59 |
|---|---:|---:|---:|
| Fase 08 Windows/Windows | 16 | 0 | 0 |
| Fase 08 Windows/Linux | 13 | 3 | 0 |
| Regresion Fase 04 | 29 | 14 | 0 |
| Regresion Fase 05 | 19 | 7 | 0 |
| Regresion Fase 06 | 13 | 8 | 1 |
| Regresion Fase 07 | 21 | 6 | 0 |

strategy_payload.json es identico byte a byte.

No fue necesaria ninguna nueva excepcion numerica.

## 7. Regresion historica

| Fase | Controles | Salidas |
|---|---:|---:|
| 04 | 26/26 | 43/43 |
| 05 | 26/26 | 26/26 |
| 06 | 22/22 | 22/22 |
| 07 | 24/24 | 27/27 |

Los cuatro contrastes independientes fueron superados.

Tiempos de las ejecuciones historicas completadas:

- Fase 04: 16.779 segundos.
- Fase 05: 23.952 segundos.
- Fase 06: 52.401 segundos.
- Fase 07: 79.030 segundos.

La primera ejecucion de Fase 04, sus controles y su
contraste independiente finalizaron correctamente.

Una segunda invocacion duplicada fue interrumpida mediante
KeyboardInterrupt durante la consulta de cohortes.
No se considera una segunda ejecucion completada.

El verificador historico confirmo posteriormente las
43 salidas de Fase 04 y sus 26 controles.

No se identifico un defecto analitico asociado.

D59 conserva el FAIL estricto, los mismos hashes,
19 celdas diferentes y diferencia maxima de 3e-13 km.

La tolerancia autorizada de 1e-10 km permanece limitada
a las cuatro columnas originales de geo_sensitivity.csv.

## 8. Regresion de fases 01-03

- 21/21 pruebas unitarias historicas: PASS.
- Validacion de diseno: PASS.
- 11 tablas CSV y 70 columnas originales.
- 1559764 registros.
- 479 controles de calidad evaluados.
- 118 detecciones historicas conservadas.
- 19 evidencias historicas identicas byte a byte.
- Contraste independiente CSV/Decimal: PASS.
- Correccion de invocacion registrada en I45: verificada.

## 9. PostgreSQL

- 37 huellas logicas identicas.
- Release historica conservada.
- Conciliacion economica intacta.
- Invariancia antes y despues de M12: PASS.
- Invariancia despues de todas las regresiones: PASS.
- run_id conservado.
- SHA-256 de las capturas antes/despues identicos.

Los nombres de campos phase07 del verificador se conservan
por reutilizacion del contrato existente.

## 10. Cobertura acumulada

- Modulos analiticos: 12/12.
- Contratos de KPIs cubiertos: 49/49.
- Preguntas empresariales cubiertas: 32/32.
- Controles analiticos: 125/125.
- Salidas analiticas aceptadas: 134/134.
- Identidad binaria: 95.
- Identidad de pixeles: 38.
- Equivalencia numerica historica D59: 1.

La cobertura incluye preguntas parciales y KPIs N/D.

## 11. Limitaciones

- M05-Q03, P05-04 y P05-07 permanecen parciales.
- Revision humana, Kappa aplicado y difusion pendientes.
- D59 conserva su alcance autorizado y FAIL estricto.
- KPI-37 operativo y ROI comercial permanecen N/D.
- No se afirman efectos causales ni iniciativas implantadas.
- No se ha probado PostgreSQL nativo en Windows.
- No se ha probado el flujo especifico de PowerShell.
- ACL de secretos y perfil de seguridad Docker pendientes.
- Privacidad, licencia y publicacion publica pendientes.

## 12. Conclusion

Auditoria tecnica independiente de Fase 08: PASS.

Regresion historica completa: PASS bajo D59.

Nuevas excepciones numericas: 0.
Correcciones de codigo analitico: 0.

Pendiente de cierre documental, publicacion Git
y exportacion del snapshot validado.

La Fase 09 de Streamlit requiere autorizacion separada.

## 13. Evidencias independientes

- windows_contract_tests.json
  SHA-256: 2811d44fd6f0c256644bbe5b4984c4bd40cfb920f8b8abc235aaa76c99ab3510
- windows_crosscheck.json
  SHA-256: 936c74d30d7761203a2737c52d8a91bb0791393fdb78b43a033ef669074178f2
- windows_reproducibility.json
  SHA-256: 20640e98bf135849cf29964e9d404ee4dda64e678b48365c05d393d2701ee175
- windows_cross_platform_reproducibility.json
  SHA-256: e0d00ad5dcecdf1de202e0b715f80f85d9f14bb520a4b76db0ea3a27bde6b200
- windows_historical_reproduction.json
  SHA-256: 74b4061c2a09e9c6dce815d9bedd4f8b0586efd72ccc0aadade8ffee8b366e80
- windows_release_invariance.json
  SHA-256: 996e69efeaeb3a6501113e2eeec3ceadfd14cf841dd5c0799a845de42e92d949
- windows_final_release_invariance.json
  SHA-256: 996e69efeaeb3a6501113e2eeec3ceadfd14cf841dd5c0799a845de42e92d949
- windows_regression_p04_crosscheck.json
  SHA-256: ce206faaef6eefe3d02a107addf5b4e61cb203b1ff202a8e78ae0ef5e6a3c06c
- windows_regression_p05_crosscheck.json
  SHA-256: fb005dda4c3c084ca20197dee812845ae7fc3ace25ac6fc41a16545b84db0430
- windows_regression_p06_crosscheck.json
  SHA-256: 5d1d42669d1e9e1fa9ac77e649846ff01ff3dfc6a3a77585bdc33e76bf4d7e46
- windows_regression_p07_crosscheck.json
  SHA-256: c0f124f21b0778fcdf0cf30070195b843839f4035613e67633ff4545a22713cd
