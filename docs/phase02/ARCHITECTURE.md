# Arquitectura local propuesta

La solución es una consultoría de análisis histórico. SQL define poblaciones declaradas y agregados reutilizables. Python coordina ingestión, pruebas, estadística y generación de artefactos. Streamlit consume los mismos contratos que los informes. Los componentes posteriores siguen el orden del maestro.

![Arquitectura](diagrams/architecture.svg)

## Capas y responsabilidades

| Capa | Entrada y salida | Depende de | Límite |
|---|---|---|---|
| Raw local | ZIP inmutable, manifiesto y archivos legibles temporales. `data/raw/Proyecto1.zip` es ruta por defecto configurable | Fuente del propietario, CRC y digest | Sin repositorio Git, base pública ni transformaciones persistentes. ZIP documental distinto requiere revisión de los miembros. |
| `stg` | 11 tablas tipadas, ordinal lógico, hash por CSV, intento y estado | Lectura CSV UTF-8/coma estricta | Conserva registro tipado y trazabilidad hasta raw. Acceso restringido a texto y coordenadas. |
| `core` | 14 tablas relacionales con hechos y dimensiones, más operaciones en `ops` | `stg`, reglas de dominio y carga ordenada | Protege claves estrictas y separa vínculos opcionales. Sin corrección silenciosa de casos comerciales. |
| `mart` | 13 vistas con grano contractual, montos, medidas auxiliares y cobertura | `core` y `ops` | Preagregaciones y numeradores/denominadores. Sin materialización hasta medir. |
| Analítica | Funciones Python y SQL parametrizado, resultado con filtros, fecha, denominador, `release_key` y `metric_version` | `mart`, catálogo y plan de métodos | Definición de negocio en capa común. Notebooks de exploración consumirán las mismas funciones al consolidar resultados. |
| Consumo | Informes, Streamlit + Plotly, kit Power BI opcional | Contratos de analítica y política de exportación | UI presenta unidades, poblaciones y cobertura; nunca reconstruye joins o decide el significado de un KPI. |

El [catálogo de objetos](contracts/objects.json) es el contrato de nombres. El [diseño de datos](DATA_MODEL.md) incluye claves y dependencias. El [flujo de carga](diagrams/data_flow.svg) distingue la validación de entrada y la publicación transaccional.

## Entorno previsto para las fases correspondientes

| Pieza | Referencia propuesta | Comprobación pendiente |
|---|---|---|
| Python y auditoría | Python 3.12.x, evidencia real 3.12.14. Se conservan pandas 2.2.3, NumPy 2.3.5 y Matplotlib 3.10.8 de fase 01. | Instalar en venv Windows y reproducir agregados. |
| PostgreSQL | 17.x, la revisión de seguridad disponible al implementar; misma serie en Docker y alternativa nativa. Psycopg 3.2.x como candidato a driver, con pin exacto y lock tras resolver entorno. | Verificar `COPY` por streaming, Decimal, rollback e instalación en fase 03. Fijar tag exacto y digest de imagen en esa fase. |
| Base local con Docker | Compose v2, Docker Desktop con WSL 2 si el equipo y sus términos lo permiten. Servicios futuros `db` con volumen privado, `loader` on demand y `app` solo en fase 09. | Validar WSL 2, espacio, arquitectura y readiness mediante healthcheck. Usar alternativa nativa si Desktop no procede. |
| Alternativa local | PostgreSQL 17.x instalado desde la distribución oficial que corresponda. Iniciar servidor y crear base y roles locales con comandos de fase 03. Python 3.12 en venv y `psycopg` fijado. | Probar autenticación local, rutas con espacios y backup/restore en Windows; conectar por TCP loopback. |
| Aplicación y métodos | Streamlit 1.x + Plotly 6.x como rango de selección en 09, SciPy/Statsmodels al cerrar el método estadístico y su entorno en 07. | Resolver pins y probar API/accesibilidad en fases 07/09; los rangos son una propuesta, no un lock de compatibilidad validado. |

Plan de configuración sin valores secretos en Git: `OLIST_RAW_ZIP`, `OLIST_WORK_DIR`, `OLIST_LOG_DIR`, `OLIST_PG_HOST`, `OLIST_PG_PORT`, `OLIST_PG_DATABASE`, `OLIST_PG_USER`, `OLIST_PG_PASSWORD_FILE` (ruta local con ACL) y `OLIST_RULE_VERSION`. Parámetros de cobertura, horizontes y privacidad en archivo versionado sin secretos, incluidos en la huella lógica. En Compose el loader apunta a `db:5432` en red interna; si se habilita conexión del host, se vincula a `127.0.0.1`. La fase 03 entregará `.env.example` sin contraseñas, Compose versionado y manual PowerShell. El usuario local del tablero recibe SELECT solo sobre resultados autorizados o vistas de acceso adecuadas, sin acceso a `stg`, `ops.row_issue` ni las tablas identificables. Durante el desarrollo, un rol analista local de confianza trabaja en entorno privado para los cálculos que requieren claves. El rol loader dispone solo de permisos de carga, el operador gestiona mantenimiento.

## Publicación local, reproducibilidad y recuperación

1. Adquirir un bloqueo de sesión de escritor (advisory lock con clave de proyecto). Verificar CRC, inventario, hash por miembro, cabeceras y esquema. Construir `release_key=SHA256` de la serialización canónica de hashes CSV ordenados por ruta, versión de esquema, reglas y parámetros. Guardar también el hash del contenedor. Si coincide con el release activo, registrar `unchanged` y comprobar que no cambian filas/sumas. Un intento fallido no consume la clave.
2. Registrar intento en `ops.load_run` en una transacción corta. Preparar staging candidato con tablas temporales de la misma conexión y reportes agregados por etapa. Conservar ordinales completos; proteger directorio temporal y limpiarlo al cerrar. Al detectar problemas de formato o integridad, conservar metadatos mínimos de incidencias sin exponer tokens.
3. Aplicar transacción de escritura única para la publicación: retirar referencias y filas previas con DML ordenado, cargar dimensiones, hechos, puentes y stg tipado, validar recuentos/claves/reconciliación y actualizar `ops.active_release` al final. Los objetos de esquema se versionan por migraciones separadas y revisadas fuera de la entrada de datos. Usar una transacción `REPEATABLE READ` para lecturas multi-consulta que necesiten el mismo release. No usar `TRUNCATE` para la ruta concurrente. Si hay excepción, rollback de datos y puntero anterior intacto. Registrar fallo y sus incidencias mínimas en transacción separada, soltar bloqueo al cerrar la sesión.
4. Regeneración completa para el único extracto histórico. Una carga incremental añade complejidad de duplicados, ventanas y late arrivals sin beneficio probado. Si llegan nuevos extractos, revisar primero identidad, población y reglas de reconciliación. Recuperación: restaurar backup privado en base separada o regenerar desde ZIP + reglas fijadas; comparar `release_key`, huellas ordenadas por claves, recuentos y céntimos. Tras verificación, cambiar configuración de lectura y conservar rollback hasta revisión.

Logs estructurados por run/tabla/regla, con timestamp operativo UTC, duración, recuentos, severidad, salida y versión, sin textos de reseña, IDs externos, tokens de carga, coordenadas ni DSN. Errores estructurales o invariantes duros abortan con código no cero. Para comprobar rendimiento en fase 03/09, medir EXPLAIN ANALYZE, tiempos, memoria y tamaño de resultados en consultas reales, con casos frío/caliente. Preferir vistas y agregados parametrizados. Materializar solo consultas repetidas que excedan el objetivo que se acuerde, con refresco al publicar y comparaciones exactas frente a la vista.

## Referencias de producto

- [Política de versiones PostgreSQL](https://www.postgresql.org/support/versioning/), [NUMERIC](https://www.postgresql.org/docs/17/datatype-numeric.html) y [aislamiento de transacciones](https://www.postgresql.org/docs/17/transaction-iso.html).
- [Instalación y condiciones de Docker Desktop en Windows](https://docs.docker.com/desktop/setup/install/windows-install/). Usar alternativa nativa si no encaja.
- [Caché de Streamlit](https://docs.streamlit.io/develop/concepts/architecture/caching), [esquema estrella de Power BI](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema) y [atributos de Git](https://git-scm.com/docs/gitattributes).

Consulta 28/11/2026. Estas referencias sustentan comportamiento de herramientas y decisiones. La instalación, cargas y mediciones se comprueban en sus fases de ejecución.
