# Incidencias y riesgos · Fase 01

El nivel **crítico** identifica un efecto demostrado que puede invalidar un indicador central o comprometer integridad y recuperación. **Alto** indica impacto material en una población, plazo o atribución. **Medio** cubre cobertura parcial, semántica o coherencia localizada. **Bajo** indica efecto descriptivo sin perjuicio demostrado. Una incidencia verificada describe el extracto o su documentación. Un riesgo analítico anticipado queda sujeto a una futura definición aunque pueda cuantificarse con una prueba.

| ID | Nivel | Tipo | Evidencia y efecto | Resolución o revisión posible |
|---|---|---|---|---|
| I01 | Crítico | Riesgo cuantificado | 118.307 filas para 98.665 pedidos y +28,84% en pagos al unir tres tablas de hechos. [Fan-out](reports/phase01/fanout_checks.csv) | D02 prueba preagregación. Definir contratos de grano y reconciliación en fase 02. |
| I02 | Alto | Incidencia verificada | 303/98.665 pedidos comparables difieren en más de un céntimo. Hay 775 con solo pagos y 1 con solo ítems. [Reconciliación](reports/phase01/payment_reconciliation.csv) | Definir qué importe se usa según la pregunta y auditar origen si se dispone de más documentación. |
| I03 | Alto | Incidencia verificada | 1.359 marcas de transportista preceden a la aprobación entre 97.644 pares. En 680 casos se invierte el día. Faltan 8 fechas reales en 96.478 entregados. [Secuencia](reports/phase01/date_sequence.csv) · [Nulos](reports/phase01/order_status_dates.csv) | Determinar granularidad temporal, elegibilidad, marcadores y revisión de eventos. |
| I04 | Alto | Riesgo cuantificado | Comparar hora o fecha de promesa cambia 1.292 clasificaciones en 96.476 pares válidos. Los límites de envío de ítems alcanzan 2020. [Checks](reports/phase01/quality_checks.csv) | Documentar que la promesa es estimación y validar precisión y extremos antes de definir SLA. |
| I05 | Alto | Riesgo cuantificado | 17.781/19.015 prefijos tienen varios pares de coordenadas. Clientes → geo produciría 15.083.733 filas. [Geografía](reports/phase01/geolocation_diagnostics.csv) | Probar un representante robusto y una marca de ambigüedad frente a alternativas. |
| I06 | Alto | Incidencia verificada | 547 pedidos con varias reseñas y 789 IDs de reseña repetidos. El par es único. [Claves](reports/phase01/key_checks.csv) | Evaluar selección de reseña o análisis por reseña. Definir tratamiento explícito de pedidos multivendedor. |
| I07 | Alto | Riesgo de cobertura | 7.158 leads sin acuerdo observado, 462 acuerdos sin vendedor del extracto comercial, 17 acuerdos después de la última compra. [Captación](reports/phase01/funnel_diagnostics.csv) | Diseñar cohortes elegibles, sensibilidad al corte y casos sin enlace separados. |
| I08 | Medio | Incidencia verificada | Un acuerdo anterior a su día de contacto. Cuatro atributos de perfil o catálogo tienen cada uno más de 770 ausencias de 842. [Funnel](reports/phase01/funnel_diagnostics.csv) · [Perfil](reports/phase01/column_profile.csv) | Revisar precisión, incompletitud selectiva y semántica de ceros declarados. |
| I09 | Medio | Incidencia verificada | 610 productos sin categoría y 13 con categoría sin traducción. Cuatro pesos cero. [Traducciones](reports/phase01/translation_coverage.csv) · [Perfil](reports/phase01/column_profile.csv) | Mantener categoría y medir sensibilidad a faltantes y ceros por atributo. |
| I10 | Medio | Incidencia verificada | Se detectaron 261.831 observaciones geo exactas adicionales y 31 pares fuera del rectángulo heurístico. Hay 278 clientes y 7 vendedores sin prefijo coincidente. [Tablas](reports/phase01/table_profile.csv) · [Geo](reports/phase01/geolocation_diagnostics.csv) | Investigar peso de repetición e inconsistencias con una referencia territorial adecuada. |
| I11 | Alto | Riesgo de cobertura | Meses frontera de compra truncados y extremos con muy pocos registros. Noviembre de 2016 tiene cero observaciones. [Cobertura](reports/phase01/temporal_coverage.csv) | Predefinir meses comparables y pedir fecha de corte operacional si es posible. |
| I12 | Bajo | Discrepancia documental | Maestro indicaba solo el Deed. Hay cuatro PDF, incluidas fichas de Kaggle y código legal. Los 11 recuentos por tabla y el total sí coinciden. [Manifiesto](reports/phase01/source_manifest.csv) | Usar inventario auditado para continuidad. Copia original del maestro preservada. |
| I13 | Medio | Límite de verificación externa | Las fichas canónicas dinámicas no expusieron texto. La licencia se confirmó en las variantes indexadas y en las dos copias. Sin digests del editor. [Fuentes](docs/phase01/SOURCES.md) | Verificar términos y versión antes de cualquier uso público posterior. |
| I14 | Bajo | Observación | 9 pagos cero, 2 líneas de crédito con cero cuotas y espacios de borde en títulos y mensajes. [Métodos](reports/phase01/payment_methods.csv) · [Perfil](reports/phase01/column_profile.csv) | Conservar originales y definir reglas de interpretación con seguimiento de población. |
| I15 | Alto | Riesgo de publicación | Comentarios y ubicación pueden contener señales identificables. El propósito público del portafolio requiere revisar NC. [Atribución](THIRD_PARTY_NOTICES.md) | Mantener revisión previa, revisión de grupos pequeños y política de no reidentificación. |

## Seguimiento de diseño · v0.2 · 28/11/2026

La [matriz I01–I15](docs/phase02/ISSUE_TREATMENT.md) documenta evidencia, solución, alternativas, población, impacto, prueba y riesgo residual. I12 tiene inventario local confirmado. En I13 sigue parcial la procedencia criptográfica frente al editor. Las mitigaciones restantes se probarán al implementar.

| ID | Nivel | Incidencia de diseño o entorno | Estado / tratamiento |
|---|---|---|---|
| I16 | Bajo | Python 3.13.5 avisa de la futura retirada de PurePath.is_reserved en 3.15. | Reproducido en llamada aislada. Mantener Python 3.12 y programar cambio con regresión. D24. |
| I17 | Medio | Checkout Windows puede alterar hashes de texto con CRLF. | Atributos y preflight de integración. Comprobación de índice Linux con autocrlf true. Windows real pendiente. D23. |
| I18 | Medio | PostgreSQL y Docker CLI no estaban disponibles en el entorno. | El diseño se verificó documentalmente. Instalación, migraciones y rendimiento planificados. D21. |


## Independent Windows review

| ID | Priority | Issue | Status |
|---|---|---|---|
| I19 | High | Windows ZIP path normalization bypassed original-name validation. | RESOLVED |
| I20 | Medium | CRLF line endings prevented byte-for-byte JSON reproduction. | RESOLVED |

## Incidencias durante Fase 03

| ID | Problema | Resolución y estado |
|---|---|---|
| I21 | Compilación inicial sin bison y socket Unix bloqueado por entorno. | Cerrado para Work al instalar PostgreSQL 17.12 en carpeta privada e iniciar TCP loopback con SCRAM. D30. |
| I22 | Docker y Windows no disponibles para ejecución operativa. | Pendiente T03-14. Manual, manifiestos OCI y YAML comprobados; no se atribuye al propietario un test de v0.3. |
| I23 | Checkpoints frecuentes con WAL por defecto durante escrituras repetidas. | Constatado en entorno de ensayo, sin pérdida de filas ni céntimos. Medir en Windows antes de ajustar. |

Implementación y riesgos residuales de I01–I15 en [ISSUE_IMPLEMENTATION.md](docs/phase03/ISSUE_IMPLEMENTATION.md).


## Independent Windows review - Phase 03

| ID | Issue | Status |
|---|---|---|
| I22 | Windows and Docker validation pending | RESOLVED for primary Docker route |
| I24 | Ports 5432 and 5433 blocked | RESOLVED using port 15432 |
| I25 | JSON strings versus Decimal in test invocation | RESOLVED |
| I26 | Different PNG binary hashes | RGB pixels identical; encoding difference remains |

## Incidencias y riesgos Fase 04

| ID | Problema observado | Resolución, comprobación y residuo |
|---|---|---|
| I27 | El login analítico inicial no podía leer la release activa con privilegios heredados. | Se concedió USAGE y SELECT exclusivo de consume.release_status. Se probó la vista, la denegación de acceso a stg/ops y escritura y el snapshot. Sin nueva migración. |
| I28 | El fixture de TK-17 esperaba score 2 para un empate cuyo rango medio exige 3. | Se corrigió la expectativa del fixture derivándola del catálogo. Se reejecutaron las pruebas y el lector independiente confirma ambos cortes. |
| I29 | Los subtotales y meses diagnósticos podían reconstruir un tramo raro fuera de CO-01. | Complemento por bloque anterior/posterior y omisión cruzada del desglose de esos meses. Se añadió A04-PRIVACY-TOTALS. El histórico se conserva y la auditoría de publicación pública sigue pendiente. |
| I30 | Observación demasiado dispersa por SKU para promocionar pares de forma general. | Soporte 0,0304–0,0356% y sensibilidad de 2/1/0 pares, sin cambiar umbrales. Hallazgo, seguimiento futuro en fuentes adicionales. |


## Independent Windows review - Phase 04

| ID | Issue | Status |
|---|---|---|
| I31 | Different PNG binary hashes between Windows and Linux | All 14 figures have identical RGBA pixels; exact encoding cause unverified |

## Fase 05

| ID | Incidencia | Estado y evidencia |
|---|---|---|
| I32 | Dos adjuntos aportaron el mismo documento 05. | Cerrado por hashes idénticos y recuperación de WORK_EXECUTION_06.md de su referencia de origen. Se contrastó encabezado y protocolo. |
| I33 | El runtime restaurado requiere puerto 55439, loopback y base aislada olist_phase03. | Cerrado en Linux corrigiendo argv y nombre de base. El puerto local Windows sigue 15432. |
| I34 | Alias de fixture de contrato SQL colisionó en la sustitución inicial. | Cerrado con alias explícitos y reejecución de 26 controles. |
| I35 | Revisión temática humana y aprobación de difusión ausentes. | BLOCKED, excepción de continuidad prevista. Helpers puros, protocolo y hoja vacía. [Protocolo](docs/phase05/COMMENTS_PROTOCOL.md) |


## Independent Windows review - Phase 05

- No new implementation defects detected.
- Seven Phase 05 PNG files differ in binary encoding
  across platforms but have identical RGBA pixels.
- Exact encoding cause remains unverified.
- Existing M05-Q03 review and publication restrictions remain open.
- Local secret ACL and Docker security-profile review remain pending.

## Fase 06

| ID | Incidencia | Estado |
|---|---|---|
| I36 | Sesión aislada se reinició durante desarrollo. | PostgreSQL recuperó su WAL al reiniciar privado. Release, saldo y 37 huellas exactos. Evidencias repetidas con misma fuente. |
| I37 | Una barra del gráfico recibió nulo suprimido, y revisión de contenido confundió un decimal largo con posible ID. | Cerrado. Se omiten barras protegidas y el control de clave usa la celda completa. Regresión histórica y repetición final iguales. |
| I38 | Una elección de representante CEP está en empate numérico de distancia a mediana. | Se mantuvo el punto aprobado PostgreSQL y se registraron tolerancias. El cálculo de 25 km coincide con la cobertura original. |
| I39 | Formato y distribución del recurso administrativo. | Se obtuvo el blob íntegro de br-geojson, con SHA-256 y 27 códigos. Año de límites no individualizado. Cartografía separada de coordenadas de transacción. |


## Phase 06 - Independent Windows audit

| ID | Issue | Resolution |
|---|---|---|
| I40 | Residual cross-platform numerical differences in geo_sensitivity.csv: 19 of 11312 cells, maximum absolute difference 3e-13 km. | Accepted under owner-approved decision D59. Strict binary comparison remains FAIL. Numerical equivalence passed. Original code and evidence preserved. Exact mathematical origin not isolated. |

## Fase 07

| ID | Incidencia | Estado y resolución |
|---|---|---|
| I41 | PostgreSQL 17.12 no estaba instalado en el ejecutor. | Cerrada. Se usaron binarios nativos exactos extraídos de paquetes Debian en clúster local, con 37 huellas y saldos históricos. |
| I42 | M10-Q03 requería selección expresa de hipótesis. | Cerrada. El propietario aprobó −2 %, −5 % y −10 %. Se versionó la respuesta sin alterar el plan previo. |
| I43 | La exportación Git añade entradas de directorio y las herramientas Windows pueden introducir BOM o CRLF. | Resuelta y probada en Git con core.autocrlf=true sobre Linux. Validación nativa Windows pendiente. |
| I44 | La evaluación por timestamp altera materialmente la magnitud de la brecha. | Documentada. La regla civil contractual permanece principal y el análisis por timestamp se publica como sensibilidad. |


## Phase 07 - Independent owner audit

- I42: Owner-approved freight assumptions verified.
  The original pre-approval plan remains unchanged.
- I43: Git export, ZIP entry limits and BOM/CRLF handling
  passed the independent Windows Git Bash integration tests.
  PowerShell-specific execution remains untested.
- I44: Civil-day definition remains the primary rule;
  timestamp sensitivity remains documented.
- I40: Historical D59 difference reproduced without changes
  to its approved scope.

No new analytical implementation incident was identified
during the independent Phase 07 audit.

## Fase 08

| ID | Incidencia | Estado y resolución |
|---|---|---|
| I45 | La invocación inicial del auditor histórico Fase 01 como módulo no resolvía sus importaciones hermanas. El clúster aislado se reinició al retomar la sesión. | Cerrada. Ejecutar por ruta del archivo como en la auditoría histórica, verificar recuperación de PostgreSQL y repetir la regresión completa. Se conservaron las 37 huellas, la release, la conciliación y el run_id local. No se modificaron scripts históricos. |


## Phase 08 - Independent owner audit

- I45: The corrected Phase 01 audit invocation was
  independently verified on Windows.
- I40: Historical D59 reproduced with identical hashes,
  19 differing cells and maximum difference of 3e-13 km.
- A duplicate Phase 04 invocation was interrupted by
  KeyboardInterrupt. The first execution, its controls
  and independent crosscheck had already passed.
- The subsequent historical verifier accepted all
  43 Phase 04 outputs and 26 analytical controls.

The interrupted duplicate run is not counted as a
completed execution. No new analytical implementation
defect was identified in the Phase 08 owner audit.
