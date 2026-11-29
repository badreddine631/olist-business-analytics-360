# WORK EXECUTION 03 — Preparación de datos y PostgreSQL

**Proyecto:** Olist Business Analytics 360° · **Perfil principal:** Data Analyst  
**Entrada autorizada:** v0.2_VALIDATED · **Salida:** v0.3 candidata a revisión  
**Alcance:** Fase 03 exclusivamente. No publicar ni modificar el repositorio remoto.

## 1. Misión y fuentes de verdad

Implementa, ejecuta, prueba y documenta la infraestructura de preparación de datos definida en la Fase 02. La finalidad es disponer de datos reales, fiables y reproducibles para los 12 módulos analíticos posteriores, no convertir el proyecto en una demostración de ingeniería sin propósito empresarial.

Continúa en esta misma conversación de Work. Usa `Proyecto1.zip` original (11 CSV y cuatro PDF), el documento maestro y la nueva copia adjunta `Olist_Business_Analytics_360_v0.2_VALIDATED.zip`. Esta última, exportada del tag privado v0.2, sustituye como línea base de desarrollo al ZIP v0.2 que tú entregaste. No la confundas con aquel ZIP ni restaures sus archivos anteriores encima de la versión corregida.

Referencias comunicadas por el propietario:
- SHA-256 de la fuente: `3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057`.
- Tag v0.2: commit `bdcfa75e39a923302f89923bd2afe1c148bb3c0a`.
- SHA-256 de la exportación validada, transcrito de la terminal: `1c869e2bedc6858b7a12a719bd2dfe6d1aa2829aa5f458142dcb72e3aa6c6021`. Comprueba los bytes del adjunto; si no coincide, documenta y detén la incorporación hasta aclarar la identidad. No infieras el digest de un nombre.
- 98 archivos en Git, 97 entradas en el manifiesto activo. Verificar CRC, inventario, hashes, rutas y comentario de commit si está presente. No presupongas acceso al remoto privado.

Lee `PROJECT_MASTER.md`, `HANDOFF.md`, `PROJECT_STATUS.md`, `DECISION_LOG.md`, `ISSUES_LOG.md`, `VALIDATION_LOG.md`, `LIMITATIONS.md`, `KPI_CATALOG.md` y todos los contratos de `docs/phase02/`, particularmente `ARCHITECTURE.md`, `DATA_MODEL.md`, `TRANSFORMATION_SPEC.md`, `POPULATIONS.md`, `ISSUE_TREATMENT.md`, `TEST_PLAN.md`, `PHASE03_ACCEPTANCE.md` y `contracts/{objects.json,source_columns.csv,derived_fields.csv,tests.csv}`. Estos contratos son vinculantes salvo cambio técnico imprescindible, justificado, versionado y con análisis de impacto. No cambies el maestro sin permiso.

## 2. Continuidad y revisión del propietario

La v0.2 validada incorpora cambios locales que deben permanecer:
- `audit.py`: valida `orig_filename` además del nombre normalizado y genera el JSON con LF explícito.
- `tests/test_audit.py`: fixture de rutas ZIP reproducible en Windows; `tests/test_phase02_zip.py`: tres regresiones adicionales.
- `verify_snapshot.py` y `verify_baseline.py`: rechazo de nombres ZIP originales inseguros.
- Registros I19–I20, D27–D28 y revisión Windows en los documentos de seguimiento.
- Windows Python 3.12.10: 12 pruebas unitarias aprobadas, validador de diseño correcto, 19 evidencias no gráficas reproducidas byte a byte, crosscheck financiero independiente aprobado (incluidos 99.441 registros de compra/promesa), hashes del índice Git y ausencia de archivos inesperados comprobados. PNG no comparado; no declarar los 20 reproducidos en Windows.

Comprueba estas afirmaciones contra la copia adjunta y ejecuta la regresión disponible al inicio y al final. No modifiques evidencias de las fases anteriores, el manifiesto archivado de v0.1 ni el historial original de Work. Los scripts de fase 01 corregidos son una excepción documentada a la igualdad histórica, no una corrupción. El `file_changes.csv` de fase 02 describe su entrega previa a nuestra revisión: consérvalo como histórico, no como delta contra la versión validada. Archiva el manifiesto exacto v0.2 bajo `docs/phase03/PHASE02_VALIDATED_SNAPSHOT_MANIFEST.sha256`. Genera una nueva lista de cambios comparada con los 98 archivos de la v0.2 validada (NEW/MODIFIED/DELETED, hashes anterior/nuevo y motivo). Trata cualquier eliminación como excepción explícita.

Actualiza estados antiguos de `PROJECT_STATUS.md`, `HANDOFF.md`, `LIMITATIONS.md` y TODO sin reescribir los informes históricos: la fase 02 está aprobada por el propietario, Windows está validado para los controles indicados, no para PostgreSQL ni PNG. Evita duplicar IDs de incidencias/decisiones; comprueba el registro existente. La licencia, la identidad editorial de los bytes y la publicación pública siguen pendientes. Nunca incluyas CSV originales, ZIP de fuente, credenciales, bases de datos, dumps privados o registros sensibles en el entregable Git. Mantén `.gitattributes` y excluye entornos, datos, temporales, secretos, cachés y volúmenes.

## 3. Entorno reproducible y ejecución real

Implementa PostgreSQL 17.x con revisión exacta y Python 3.12.x; fija las dependencias instaladas (incluido psycopg 3 y dependencias transitivas cuando proceda). Mantén compatibilidad con Python 3.12.10 del propietario. Conserva los pins históricos de auditoría o justifica cualquier cambio mediante regresión. Registra OS, versiones, arquitectura, instalación y comandos reales. Utiliza Docker Compose v2 como ruta principal local si es viable y PostgreSQL nativo como alternativa documentada. Fija tag y digest de imagen cuando puedas verificarlos; no inventes digest. Entrega Dockerfile, compose, healthcheck, volumen persistente, servicios db y loader bajo demanda, `.env.example` sin secretos, requisitos/lock, instrucciones Windows PowerShell y Git Bash y ruta Linux. La app pertenece a fase 09, no arrancarla aquí.

Configura variables `OLIST_RAW_ZIP`, `OLIST_WORK_DIR`, `OLIST_LOG_DIR`, `OLIST_PG_HOST`, `OLIST_PG_PORT`, `OLIST_PG_DATABASE`, `OLIST_PG_USER`, `OLIST_PG_PASSWORD_FILE`, `OLIST_RULE_VERSION` y parámetros versionados del diseño; adapta justificadamente si procede. Conexión del host limitada a loopback, red interna para loader, secretos en archivos privados o mecanismo equivalente. No exponer base a Internet. Incluye comandos de arranque, parada sin borrar datos, carga, verificación, recuperación y desinstalación opcional con advertencia sobre pérdida de volumen. Prueba rutas con espacios, Unicode y errores de configuración.

Arranca un motor PostgreSQL real, ejecuta las migraciones, carga la fuente completa, consulta los resultados y ejecuta las pruebas de integración. Si Docker no está disponible en Work, usa PostgreSQL nativo si puedes; distingue ambas rutas y no marques Docker como ejecutado si no lo fue. Si tampoco puedes usar un motor real, entrega implementación comprobable en lo posible y marca los criterios operativos como BLOCKED/NOT_RUN con causa y pasos para reproducirlos localmente. No sustituyas PostgreSQL por SQLite o mocks para declarar superadas las pruebas de motor. No requieras servicios de pago.

## 4. Ingestión y staging

Diseña comandos claros y un punto de entrada CLI. Valida CRC, SHA-256 del contenedor y de miembros, inventario exacto, rutas originales y normalizadas, duplicados, colisiones de mayúsculas, entradas especiales/symlinks, escapes, rutas absolutas y reservadas Windows; comprueba límites de extracción y evita escribir fuera de directorio temporal controlado. Rechaza cambios de CSV; distingue diferencias documentales con revisión explícita. No debilites pruebas históricas. Lee CSV de manera estricta UTF-8/coma, preserva comillas, multilinea, ceros iniciales y ordinal lógico. No uses `extractall` sin controles. Prueba entradas inválidas con fixtures temporales claramente etiquetados; jamás datos sintéticos en resultados de negocio.

Implementa las 11 tablas `stg` del contrato con ordinal, hash de fuente, intento, estado de parseo y linaje. Conserva todos los registros de origen en staging: 1.559.764 filas y 70 columnas originales cubiertas. Tipos y campos derivados según contratos; distingue token vacío, espacio, inválido y cero. Usa Decimal/NUMERIC exacto para BRL; nada de float para importes. Mantén CEP de cinco caracteres, IDs como texto, fechas sin inventar zona horaria. No perder registros sin balance por tabla y regla. Cuarentena explícita y metadatos mínimos, acceso restringido. No convertir automáticamente atípicos en errores o corregir fechas, importes o coordenadas sin regla aprobada.

## 5. Modelo core y operaciones

Implementa los 41 objetos especificados (11 stg, 14 core, 3 ops, 13 mart) usando `objects.json` y contratos de columnas como inventario mínimo. Entrega migraciones SQL ordenadas y repetibles, PK, UK, FK, restricciones, índices justificados y comentarios de grano. Verifica contra `information_schema` y catálogos PostgreSQL; documenta todo objeto auxiliar o desviación. Orden de carga por dependencias. Separa roles propietario/migración, loader, analista privado y consumo restringido, sin permisos excesivos ni secretos. Carga mediante COPY/streaming o alternativa medida, no inserts fila a fila sin razón.

Conserva la identidad persistente `buyer_id` separada de `customer_id` del pedido. Preserva grano de ítem `(order_id,order_item_id)`, pago `(order_id,payment_sequential)` y reseña `(review_id,order_id)`. No exijas que todos los pedidos tengan todos los hijos. Mantén 8.000 leads y 842 acuerdos, incluidos 462 sin vínculo transaccional (FK derivada nullable); no infieras pérdida de lead ni ventas inexistentes. Conserva flags y exclusiones por métrica, no descartes un pedido globalmente por una anomalía en una duración.

## 6. Reglas de transformación y marts

Implementa TR y CO exactamente según contratos, parametriza reglas e incluye versión en la huella de release. Para cada incidencia I01–I15 identifica código, prueba, resultado y riesgo residual. Distingue implementar mitigación de resolver el defecto de origen. I19–I20 deben seguir en regresión.

- Monetario: agregar ítems y pagos independientemente por pedido antes de unir. Conservar precio, flete, total ítems+flete, pagos y delta separado; sin imputar o repartir pagos/reseñas por vendedor. Reconciliación desde líneas originales sobre misma población, por estado/mes y global. En diagnóstico histórico común: 98.665 pedidos; 15.843.409,78 BRL ítems+flete y 15.846.280,17 BRL pagos; 98.089 iguales, 273 con diferencia de un céntimo, 303 con diferencia superior. Diferencia de conservación de cada fuente: exactamente 0 céntimos y 0 filas; tolerancia de un céntimo solo clasifica diferencia entre fuentes. Replicar fan-out observado sin usarlo como métrica productiva.
- Tiempo: 1.359 transportista anterior a aprobación, flags por pares y elegibilidad; conservar ambos eventos. Promesa por día civil como regla provisional, variante por timestamp sobre igual población. Reproducir diagnóstico de 1.292 casos mismo día después de medianoche en su población original; no confundir con elegibilidad de KPI posterior. Sin inventar TZ. Fechas de estado y ausencias con motivo.
- Reseñas: conservar todas, selección determinista de última válida con desempates contractuales y sensibilidad primera/media, sin exposición de texto en marts públicos/consumo. No atribuir reseña del pedido multivendedor a cada vendedor como si fuera evaluación individual; aplicar contrato monovendedor.
- Geografía: dimensionar CEP a una fila como máximo, resolver mayoría UF y representante observado según diseño, conservar empates, dispersión, coordenadas inválidas y ausencia. Comparar joins sin crecimiento; 278 clientes y 7 vendedores sin CEP coincidente en origen. Medir sensibilidad de mayoría/dispersión, cobertura y no imputación; documentar qué queda para fase 06. No afirmar precisión de domicilio ni distancia de ruta real.
- Producto/categoría/pagos: distinguir 610 productos sin categoría y 13 sin traducción, cuatro pesos cero, nueve pagos cero, dos cuotas tarjeta cero y 383 fletes cero. Preservar original y elegibilidad. Ceros declarados de CRM (797) con significado desconocido. No inventar devoluciones, costes, margen ni comisiones.
- Calendario y captación: CO-01 candidato `[2017-02-01,2018-09-01)` con 19 meses de compras; ejecutar comparación de cobertura diaria, bordes y sensibilidad (enero 2017, 95% según contrato, corte prudente agosto cuando corresponda). CO-02 y CO-03 con ventanas semiabiertas, horizontes 30/60/90, estado de enlace y censura separados; reproduce diagnósticos de fase 01 usando su población, contrasta con ventana candidata sin mezclar ambos. Mantén corte, denominador y motivo de N/D visibles. Los cortes son hipótesis operativas, no garantías de cobertura de mercado.

Implementa 13 vistas de mart con grano declarado, sumas exactas, flags, campos necesarios y denominadores, sin materializarlas por defecto. Contratos compatibles con consumo Python/SQL, filtros y futuras métricas. Ejecuta consultas representativas y demuestra no duplicación; no implementes los 49 KPIs finales, dashboards ni conclusiones de módulos 04–12. Una prueba de fórmula o consulta de control no equivale a módulo entregado.

## 7. Idempotencia, publicación transaccional y recuperación

Implementa flujo de `ops` de arquitectura: advisory lock de escritor; `release_key` SHA-256 de hashes ordenados de CSV, versión esquema/reglas y parámetros serializados canónicamente; hash del contenedor por separado. Registrar intento antes de publicar, preparar candidato, publicar DML en una transacción, validar invariantes antes de activar release, rollback ante fallo y registro agregado del error en transacción independiente. No usar TRUNCATE en ruta que debe preservar lecturas concurrentes. Si la misma huella está activa, comprobar invariantes y registrar unchanged sin duplicar registros. Un fallo no debe consumir clave de release. Prueba dos cargas idénticas, fallo inyectado tras escritura parcial, contención de dos escritores, lectura concurrente multi-consulta con aislamiento apropiado y regeneración o backup/restauración en base separada. Compara huella lógica determinista, conteos y céntimos; ignora solo metadatos de intento y timestamps operativos explícitamente no deterministas. No pruebes fallos sobre bases ajenas ni borres volúmenes del propietario.

Registra tiempos de ingestión, volumen y tamaño por capa, memoria cuando medible y consultas representativas con EXPLAIN (ANALYZE, BUFFERS) cuando sea seguro, indicando hardware y condiciones. No inventes SLAs ni cifras. Justifica índices y cualquier optimización; no sacrifiques integridad por rendimiento.

## 8. Pruebas y criterios de aceptación

Ejecuta T03-01–T03-15 de `docs/phase02/contracts/tests.csv` y conserva sus IDs y criterios. Ejecuta también regresión de las 12 unitarias de v0.2, validador de diseño, 19 evidencias no gráficas y cálculo independiente financiero. PNG solo si entorno gráfico comparable; documenta resultado real. Amplía pruebas automatizadas de seguridad, tipado, contratos de BD, claves, null/cero, balances por tabla, cobertura, invariantes monetarios, concurrencia, idempotencia, recuperación, roles y límites temporales. Tests unitarios y tests de integración distinguibles; ejecutar contra PostgreSQL real en base aislada. Registra comandos, códigos de salida, esperado, real, fuente, tolerancia, duración y versión. No marques un test PASS por existir su código. Si añades pruebas al plan, conserva el snapshot de diseño y documenta extensión; separa comprobaciones históricas, operativas ejecutadas y futuras.

Criterios mínimos heredados de `PHASE03_ACCEPTANCE.md`:

| ID | Aceptación | Evidencia |
|---|---|---|
| P03-01 | Fuente exacta, 11 CSV, 70 columnas, 1.559.764 filas stg; entrada inválida bloqueada | T03-01–03 |
| P03-02 | PK/UK/FK válidas, linaje por fila, balances; 842 acuerdos y 462 no vinculados conservados | T03-03,09–12 |
| P03-03 | Granos de vistas correctos, CEP sin fan-out, conservación exacta por estado/mes y total | T03-06–07,09–11 |
| P03-04 | Flags temporales, ausencias y ceros, calendario y diagnósticos/sensibilidad documentados | T03-08,11–13 |
| P03-05 | Idempotencia, rollback, concurrencia y recuperación demostrados | T03-04–05 |
| P03-06 | Instalación principal Windows, alternativa si disponible, roles de consumo restringidos | T03-14–15 |

Windows real será validado por el propietario si Work no dispone de Windows. Separa resultados T03-14 y T03-15; falta de privacidad/aislamiento o conservación monetaria bloquea aprobación. Diferencia pruebas sintéticas controladas de evidencia sobre los datos reales. Si no se alcanza un criterio, explica causa, riesgo, solución intentada y siguiente comando de reproducción. No autorices tú la Fase 04.

## 9. Documentación, evidencias y aprendizaje

Entrega `reports/phase03/technical_implementation.md`, `test_report.md`, `learning_guide.md` y evidencias agregadas verificables (inventario de objetos real, balances de filas, reconciliación por estado/mes, diagnósticos, cobertura de CEP y funnel, resultados de sensibilidad, release_key, logs sanitizados, métricas de rendimiento, prueba de rollback/idempotencia/recuperación y roles). Incluye scripts y SQL exactos que generaron cada evidencia. Registra limitaciones residuales y separa datos observados de hipótesis. No incluyas datos identificables ni reseñas completas en logs, muestras o evidencias. No publiques los datos; atribución y licencia CC BY-NC-SA 4.0 permanecen. Privacidad del consumo: verificar denegaciones efectivas, incluidas rutas de acceso a objetos base, privilegios PUBLIC, funciones y vistas. El umbral candidato y la supresión complementaria siguen sujetos a revisión antes de exportación pública.

Manual Windows paso a paso desde v0.2 validada: instalar Docker Desktop/WSL2 o alternativa PostgreSQL nativa, Python 3.12 ya instalado, configurar secretos, arrancar motor, ejecutar carga desde `C:/Users/Usuario/Desktop/Proyecto1.zip` o ruta configurable, comprobar readiness, verificar tablas y resultados mediante SQL, ejecutar tests y parar. Proporciona comandos equivalentes Git Bash y PowerShell probables/revisados, distingue los ejecutados. Incluye diagnóstico de puertos, credenciales, rutas con espacios, permisos, dependencias, servicio no disponible y cómo repetir sin perder la release previa. No forzar cambios del sistema ni configuración global Git.

Guía de aprendizaje: explicar diseño vs implementación, COPY, NUMERIC/Decimal, granularidad, PK/FK/UK, normalización, vistas y planes de consulta, transacciones, isolation, advisory locks, idempotencia, cuarentena, datos ausentes, permisos y recuperación. Referenciar funciones/SQL concretos, ejercicios y preguntas de entrevista con respuestas razonadas. Explicar problemas reales, alternativas descartadas, coste/beneficio y cómo resolverlos; diferenciar aportación de Work y validación del propietario.

## 10. Entrega e integración Git

Entregar `Olist_Business_Analytics_360_v0.3.zip` con repositorio completo recuperable, código modular, migraciones, configuración y scripts, tests, evidencias e informes. Añadir `docs/phase03/WORK_EXECUTION_03.md` (este encargo), `INTEGRATION.md`, manifiesto archivado v0.2_VALIDATED, delta de archivos y validador de snapshot v0.3 compatible con los nuevos directorios (no reutilizar sin adaptar las restricciones de rutas de verify_snapshot v0.2; preservar éste para su versión histórica). Permitir `.env.example` sin secretos y CSV de evidencias/contratos explícitamente autorizados, nunca raw. Mantener invariantes de seguridad del verificador, unicidad de entradas y rutas, hashes exactos y correspondencia inventario-manifiesto. `SNAPSHOT_MANIFEST.sha256` nuevo cubre todos los archivos versionables salvo sí mismo; no generar sobre archivos ignorados. Verificar extracción y restauración en carpeta limpia, hashes del árbol e idealmente del índice Git simulado con política LF en Windows. Proporciona SHA-256 del ZIP y recuento real.

Actualiza README en inglés, documentos técnicos y guía en español, CHANGELOG, estado, registros de decisiones/incidencias/validación, diccionario, catálogo (estado de implementación sin afirmar KPIs completos), hallazgos, limitaciones, TODO y HANDOFF. Integra cambios de forma que el propietario pueda aplicarlos a su repositorio existente desde v0.2 sin perder `.git`, archivos locales ni trabajo propio. Proporciona preflight que compare hashes antes de escribir, lista de cambios exacta y comandos de integración. No cambiar GitHub ni crear commits/tags remotos. El propietario realizará auditoría, validación Windows, commit y etiqueta v0.3.

## 11. Protocolo de cierre

Entrega artefactos reales, no solo planificación. Resume P03-01–06 y T03-01–15 con PASS/FAIL/BLOCKED/NOT_RUN y evidencias. Indica qué motor y entorno se ejecutaron, filas por objeto, conciliaciones, prueba de recuperación, problemas encontrados y decisiones. Lista separada de limitaciones de entorno, decisiones no indicadas expresamente, pendientes del propietario y pendientes de fases futuras. Si necesitas dividir internamente la ejecución en tareas, mantén continuidad y no sacrifiques pruebas. No inventar resultados ni declarar aprobación independiente. No comenzar Fase 04: todavía no autorizada.
