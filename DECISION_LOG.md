# Engineering Decision Log · v0.1

| ID | Situación y alternativas | Decisión aplicada | Comprobación y efectos pendientes |
|---|---|---|---|
| D01 | El inferido numérico podría perder ceros de prefijos. Pandas por defecto interpreta ciertos tokens como ausentes. | Extraer de forma temporal, leer primero texto con CSV estricto y hacer trim solo para análisis en memoria. Mantener los bytes y cabeceras. | SHA-256, CRC, pruebas de espacios y multilinea. Reglas de normalización productiva siguen abiertas. |
| D02 | Unir directamente ítems, pagos y reviews cambia el grano. Elegir base de ítem o de pago daría poblaciones distintas. | Fijar la población común, probar escenarios directos y agregación previa separada con suma en céntimos. | Conservación exacta de las dos fuentes, [fan-out](reports/phase01/fanout_checks.csv). El test mantiene la distinción entre discrepancia e inflación. |
| D03 | Ambos lados de reconciliación tienen precisión de céntimo. El error binario flotante y un umbral amplio podrían ocultar diferencias. | Convertir desde token válido a céntimos. Publicar igualdad, ±1 céntimo y diferencias mayores aparte. | Nueve tests del auditor, particiones y comparación por estado. Elegibilidad comercial por definir. |
| D04 | Fechas reales y estimadas tienen precisiones posiblemente distintas. El estado observado no incorpora su historial. | Medir por estado, en timestamp y por calendario, documentar cohortes elegibles. | 1.292 diferencias en clasificación de promesa. Falta hora operativa y semántica confirmada. |
| D05 | `review_id`, `order_id` y su combinación producen diferentes unicidades. | Mantener todas las reseñas y auditar las tres claves candidatas. | Clave compuesta única en esta copia. Quedan por evaluar reglas de negocio y sensibilidad. |
| D06 | Prefijo con una coordenada arbitraria eliminaría ambigüedad de forma irreversible. | Calcular multiplicidades, cobertura y una normalización temporal de ciudad. Evaluar mundo y rectángulo heurístico. | 17.781 prefijos con pares múltiples y 31 casos fuera de rectángulo. Pendiente geografía oficial si llega a ser necesaria. |
| D07 | El último pedido observado y una fecha de corte uniforme son alternativas de seguimiento y cambian elegibilidad. | Medir ventanas de 30/60/90 días frente a compra máxima como diagnóstico. | 17 acuerdos quedan después del corte. Densidad final muy baja, por lo que la prueba no valida seguimiento efectivo. |
| D08 | La licencia y alcance de datos pueden confundirse entre archivos, análisis y código. | Atribución separada y matriz por artefacto. Sin datos crudos, IDs, texto de reseñas ni PDFs de terceros en el snapshot. | Revisar portafolio y privacidad antes de publicación. Licencia del código pendiente. |
| D09 | La especificación previa omitía tres PDFs presentes. Editarla cambiaría la línea base. | Conservar maestro byte a byte, actualizar inventario y dejar constancia en I12. | Comparación byte a byte con el adjunto y [manifiesto de fuentes](reports/phase01/source_manifest.csv). |
| D10 | Grupos con métricas escasas podrían inducir conclusiones fuertes. | Mantener reglas, denominadores, ausencia de población y cautelas en las salidas. | Estados `DETECTED`, `NO_CASES` y `NO_POPULATION`. El perfilado estadístico describe, las pruebas de dominio evalúan coherencia. |

## Decisiones de diseño · v0.2 · 28/11/2026

| ID | Alternativas | Regla diseñada y justificación | Consecuencia, prueba y pendiente |
|---|---|---|---|
| D11 | Continuidad por remoto o snapshot | Tomar ZIP v0.1 aprobado, con CRC/manifiesto/hash y sin tocar maestro ni artefactos de fase 01. | T02-01/02. Commit de ZIP local conocido; identidad remota no comprobada. |
| D12 | Incremental, truncar o regenerar | Regeneración del extracto histórico y DML transaccional, puntero, lock e identidad lógica. Reduce complejidad y preserva rollback. | T03-04/05. Medir capacidad y tiempos posteriores. |
| D13 | Join directo y flotante o preagregar y Decimal | Mantener granos, NUMERIC exacto y preagregaciones separadas. Cero céntimos en invariantes; un céntimo solo para diagnóstico. | I01/I02 y T03-06/07. Quedan causas de diferencias de fuente. |
| D14 | SLA timestamp/calendario y exclusión transversal/por par | Principal por día por medianoche observada, sensibilidad de hora y cláusulas por tramo. | I03/I04 y T03-08. Confirmar zona y SLA. |
| D15 | Primera, última o media de reseñas | Conservar par y elegir última válida con desempate total y sensibilidad primera/media. Asociación de vendedor solo mono. | I06 y T03-09. Cobertura y selección requieren sensibilidad. |
| D16 | Arbitraria, promedio, mediana o medoide | Mayoría UF por tuplas distintas; representante observado cercano a medianas y dispersión. Evita elegir por orden de carga. | I05/I10 y T03-10. Umbral 25 km provisional. |
| D17 | Filtros directos, puente o semijoin | Importes por ítem, EXISTS para pedido asociado y límites de filtros de pagos/reseñas. | I01/I06, T04-01 y T10-01. No sumar asociados en grupos solapados. |
| D18 | Última compra técnica o corte por densidad y madurez | Feb-2017 a ago-2018 ventana de compra, cortes independientes de captación y seguimiento completo por horizonte. | I07/I11 y T03-11/13. Revisar validez y sensibilidad. |
| D19 | Métricas universales o reglas por población | O/D/U/P y cohortes con filtros explícitos. N/D y cero separados. Empates RFM/ABC y mínimos de cesta. | TK en 04–08. Auditar cobertura y cuantiles al implementar. |
| D20 | Comparación exploratoria o inferencia previa | Especificar hipótesis, IC, clusters, familias y sensibilidad por selección. Modelos explicativos con supuestos. | M11-Q01–03 y TK-36. Causalidad indeterminada. |
| D21 | Servicios gestionados o pila local | PostgreSQL 17, Python 3.12 y Streamlit por fases, Compose y alternativa nativa. Vistas antes de materializar. | T03-14, T09-01, T10-01 y T11-01. Pins exactos sujetos a instalación real. |
| D22 | Exportar detalles, ocultar nombres o suprimir agregados | Datos privados, umbral 10 contribuyentes, supresión complementaria y revisión por artefacto. | I13/I15 y T03-15/T09-02. Riesgo residual y publicación pendientes. |
| D23 | Renormalizar historia o fijar atributos | LF para texto nuevo y protección de bytes históricos. Manifiesto v0.1 archivado y copia limitada. | Verificación de índice Linux; Windows real pendiente. |
| D24 | Parchear aviso 3.13 o preservar auditoría | Reproducir aviso aislado y mantener Python 3.12 y auditor exacto. | T02-02. Ajustar después con tests de rutas Windows y regresión. |
| D25 | Inferir resultados ahora o diseñar decisiones trazables | Preguntas centrales/exploratorias y acciones con horizonte 30/90/180, evidencia y supuestos. | T02-03 y TK-37. Beneficios futuros requieren evidencia. |
| D26 | Imputar faltantes y ceros o preservarlos | Conservar cero observado, trim limitado, opcionales nullable y cuarentena estricta. | I08/I09/I14 y T03-02/11/12. Semántica de ceros abierta. |


## Independent review decisions

- D27: Validate original ZIP member names before accepting normalized paths. Preserve cross-platform security tests.
- D28: Explicitly generate JSON with LF line endings to guarantee deterministic evidence across operating systems.

## Decisiones Fase 03

| ID | Decisión y alternativa | Efecto comprobado / pendiente |
|---|---|---|
| D29 | Baseline por bytes de v0.2_VALIDATED, preservar todo artefacto histórico. Hash de release usa alias unívocos del manifiesto, ordenados, reglas, parámetros y migraciones. | 98 archivos verificados, historial y commits privados conservados. Clave y huellas coinciden tras restore. |
| D30 | PostgreSQL nativo Debian 17.12 en TCP local, en lugar de compilación que requirió bison o socket Unix bloqueado. | Carga real y 14 pruebas T03 pass. Compose fijado por digest queda por ejecutar. |
| D31 | COPY a temporales y DML ordenado en lugar de INSERTs individuales o TRUNCATE. | 1.559.764 filas, lector concurrente estable, bloqueo de escritor rival y rollback recuperable. |
| D32 | 41 objetos contractuales más ops.schema_migration y ops.parameters. Dos vistas consume, función de distancia y procedimiento de estadísticas con operación fija. | Roles verificados, 0 concesiones PUBLIC y 11 denegaciones. El indicador candidato de privacidad se limita a cobertura mensual. |
| D33 | Preagregar fuentes independientes y clasificar con banda exacta de un céntimo para diagnóstico. | 110 particiones, 0 filas/centavos de desviación de cada importe frente a línea. |
| D34 | Comparar referencias geográficas con 10/25/50 km y piloto de 25 CEP. Mantener 25 km configurado. | Diferencia máxima piloto de 1,241775 km. Revisión espacial amplia en su fase. |
| D35 | Restaurar backup privado con herramientas 17.x y sin datos adjuntos, huellas ordenadas por grano. | 37 huellas, release y reconciliación verificadas en destino separado. Secuencia, tiempos e intentos quedan fuera de identidad lógica. |


## Independent Phase 03 decisions

- D36: Use Docker Desktop and WSL 2 as the primary Windows environment.
- D37: Use host port 15432 without changing the source code.
- D38: Execute operational mutation tests on a separate database.
- D39: Preserve the historical PNG despite binary encoding differences.

## Decisiones Fase 04

| ID | Decisión | Alternativa, evidencia y efecto residual |
|---|---|---|
| D40 | Leer líneas y cabeceras de core con CTE de grano fijo y calendario aprobado. | El mart de conciliación preagrega una población común y no sustituye GMV D. El contraste CSV comprueba poblaciones y céntimos. El uso de CTE y filtros sobre core tiene coste medido. |
| D41 | Conceder únicamente schema consume y vista release_status al login dedicado, con olist_analyst. Fijar snapshot REPEATABLE READ READ ONLY. | Leer ops o usar el loader amplía acceso. La sesión analítica comprueba rol efectivo y permisos. Progresa sin migración ni cambios en release. ACL local pendiente. |
| D42 | Fijar último mes íntegro y referencias por calendario. Usar decimales y fracciones en puente precio/mezcla/volumen. | El promedio simple de variaciones no conserva importes. Shapley o panel de SKU responden preguntas distintas. El orden contractual sigue dependiendo de la base. |
| D43 | Fijar RFM a 01/09/2018, igualar empates, reportar cambios de 3/6 meses y curvas a k=6 común. | Ventanas móviles o cohortes sin censura mezclan oportunidades de compra. El historial izquierdo limita origen. Contraste inspeccionó puntuaciones y denominadores. |
| D44 | Proteger salidas estáticas con mínimo de 10 compradores, complementos y exportación de rangos anónimos de cesta. | Conteos estáticos con filtros arbitrarios o filas de par posibilitan reconstrucción. Cuadros, código de privacidad y pruebas verifican las particiones de esta entrega. Publicación externa requiere otra revisión. |
| D45 | Mantener 80/95, 70/90 y 85/97 ABC con bloques empatados y cortes de cesta 20/30/50, exposiciones ≥30. | Cortes a posteriori, ABC por unidad y afinidad por lift aislado cambian interpretación. Dos pares superan el corte principal y ninguno el de 50. |
| D46 | Anclar integración a hash del manifiesto v0.3_VALIDATED y delta por bytes verificado. | Una sobreescritura ciega podría perder cambios locales. Se ensaya conflicto, reintento e índice con autocrlf. Aplicación explícita y atómica por archivo. |


## Independent Phase 04 decisions

- D47: Accept exact pixel equivalence for graphical cross-platform reproduction. Maintain strict byte-for-byte comparison for non-graphical outputs and preserve original historical artifacts.

## Fase 05

| ID | Decisión | Justificación y alternativa |
|---|---|---|
| D48 | Proyectar mart.order_fact, mart.item, mart.review y mart.geo_coverage en una transacción. | El mart ya implementa TR-09 y TR-11 por grano. Un join crudo multiplicaría pagos y reseñas. Se controla cobertura por fase y ninguna reescritura productiva. |
| D49 | Usar civil por defecto, timestamp solo sobre intersección, y no sumar medianas. | La promesa en medianoche altera 1.290 clasificaciones observadas. No se conoce el reloj real de promesa. |
| D50 | Franjas de distancia fijas con desconocido y cero separados, y tiempo solo mono. | Imputar CEP o duplicar días de pedidos multi escondería selección y variaría denominadores. Sensibilidad de franjas en tablas. |
| D51 | Usar dos mínimos propios y nueve escenarios de scorecard. | Un mínimo por ítems o reconocer la reseña a todos los vendedores diluye el contrato. Las bandas son descriptivas y no ranking público. |
| D52 | Aislar el protocolo de reseñas, publicar solo booleanos y usar excepción de continuidad. | Dos revisores y privacidad no están validados. No se normalizaron ni tokenizaron comentarios reales para análisis temático. |


## Independent Phase 05 decisions

- Reuse D47 for exact graphical pixel equivalence.
- Preserve all original analytical evidence.
- Accept the approved M05-Q03 exception without declaring
  human review or thematic analysis completed.
- Preserve the frozen v0.5 candidate for three-way integration.
- Keep v0.5 and v0.6 commits and tags separate.

## Fase 06

| ID | Decisión | Alternativa y límite |
|---|---|---|
| D53 | Ejecutar 06 solo tras verificar y congelar v0.5 con GO. | Reutilizar el árbol de trabajo en lugar del ZIP permitiría mezcla de fases. La excepción M05-Q03 queda documentada. |
| D54 | Comparar H y F con base fija a 90 días, conservar variantes dinámicas, corte y cohortes. | Dividir todo acuerdo por todo contacto o seguir ventanas inmaduras sesga denominadores. 2017 tiene cobertura de CRM incierta. |
| D55 | Usar preagregado vendedor-pedido, rango timestamp semiabierto y grupos para cada acuerdo. | El join por acuerdo con hechos crudos duplica líneas y oculta vínculos. Los recuentos distintos se muestran junto al resultado por ventana. |
| D56 | Comparar umbrales 10/25/50 con representante observado, ciudad estricta y mediana. Piloto de medoide exacto en muestra estratificada. | Un medoide global completo no era necesario para un piloto y sería cuadrático en el tamaño de cada CEP. Se conserva regla de referencia, con máximo de 500 candidatos solo en piloto. |
| D57 | Fijar cartografía br-geojson CC0 originada en IBGE, 27 UF y hash exacto. | Descarga dinámica dificulta reproducibilidad. Se usa soporte visual a escala nacional, sin inferir fronteras de la época ni ubicar individuos. |
| D58 | Revisar tres árboles, conservar correcciones unilaterales y exigir resolución explícita de continuidad. | El delta exacto de v0.5 podría sobreescribir la auditoría v0.5_VALIDATED. Se probó conflicto bloqueado y staging nuevo. |


## Phase 06 - Owner validation decision

| ID | Decision | Rationale |
|---|---|---|
| D59 | Approve absolute tolerance of 1e-10 km exclusively for common_delta_p50, common_delta_p90, distance_p50 and distance_p90 in tables/geo_sensitivity.csv. | Only 19 cells differ, with maximum difference 3e-13 km. All other fields are identical. Windows reproduction is byte-identical. Preserve original code, evidence, comparator and strict FAIL. No automatic extension to other files or phases. |

Explicit owner approval is recorded in
reports/phase06/windows_owner_exception_approval.json.

The numerical diagnosis and strict comparison are retained
as separate evidence files.

## Phase 07

| ID | Decision | Rationale |
|---|---|---|
| D60 | Keep TR-12 and separate observed payment lines, comparable orders and complete delivered baskets. | Compatible grains and valid amounts preserve economic identities and denominators. |
| D61 | Record owner-approved freight multipliers 0.98, 0.95 and 0.90 in a separate versioned configuration. | Preserve the prior plan, an arithmetic identity control and illustrative sensitivity; inputs do not estimate actual costs. |
| D62 | Use the Phase 07 statistical plan, cluster-level resampling, Holm for the seven confirmatory contrasts and BH separately. | Repeated buyers and prespecified families affect uncertainty. Secondary choices remain visible. |
| D63 | Use explanatory OLS in the monovendor cohort, with pre-period seller volume and robust covariance alternatives. | The business estimand is in rating points; the model adjusts observables and retains observational limits. |
| D64 | Verify at most 560 ZIP entries, 10 MiB per member and 40 MiB expanded; compare exact staged blobs. | Accommodates current Git exports with redundant directories while keeping bounded parsing and preserving owner bytes. |
| D65 | Keep six decimals for inference, a single BLAS thread, and D59 only as historically approved. | Clarifies precision in advance and maintains strict new output comparison. |


## Phase 07 - Owner validation of existing decisions

- D61: Verified the approved freight multipliers
  0.98, 0.95 and 0.90 against the versioned configuration.
  The 1.00 reference and illustrative 1.05 sensitivity
  remain distinct from the approved scenarios.
- D64: Verified bounded ZIP processing, exact Git blobs,
  conflict detection and safe integration on Windows.
- D65: Reproduced all 27 Phase 07 analytical outputs
  without introducing a new numerical exception.
- D59 remains limited to the four authorized columns
  of the historical Phase 06 geo_sensitivity.csv.

Preserve the original statistical plan, its SHA-256,
the original analytical evidence and historical strict FAIL.

## Phase 08

| ID | Decision | Rationale |
|---|---|---|
| D66 | Consume verified historical aggregate rows and preserve their selectors, releases and source hashes. | Reuses the existing warehouse and prevents accidental substitution of an alternate scope. |
| D67 | Fix a 1–3 impact/effort rubric before scoring, and compare within-range ±1 perturbations with and without evidence gates. | Keeps the judgment explicit and avoids monetary rankings without costs. |
| D68 | Import D61 exactly and model new rates as illustrative fixed-cohort changes. | Separates authorized freight arithmetic from unapproved hypotheses and preserves counts. |
| D69 | Implement KPI-37 over approved due actions as of cut, with verified evidence and a null result if the denominator is empty. | Keeps hypothetical milestones, project-owner methods approval and real business execution distinct. |
| D70 | Limit v0.8 to 620 ZIP entries at the existing per-member and expanded size bounds. | Allows full Git exports with directory entries and additional owner audit evidence. |


## Phase 08 - Owner validation of existing decisions

- D66: Historical aggregate lineage independently verified.
- D67: Ordinal impact-effort prioritization and sensitivity
  checks passed.
- D68: D61 freight assumptions preserved; new rate
  scenarios remain illustrative and unapproved.
- D69: KPI-37 correctly returns N/D without an approved
  reviewable business portfolio.
- D70: Bounded ZIP verification, exact Git integration
  and export tests passed on Windows Git Bash.

The Phase 08 owner audit requires no new numerical
exception. D59 retains its original scope and strict FAIL.

Project-owner methodology approval does not constitute
operational approval by Olist.
