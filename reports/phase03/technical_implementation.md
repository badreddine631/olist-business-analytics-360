# Implementación técnica · Fase 03 · v0.3

**Candidata a revisión del propietario · 28/11/2026**

La entrada fue v0.2_VALIDATED, con 98 archivos, 97 hashes de miembro y el comentario ZIP del commit bdcfa75e39a923302f89923bd2afe1c148bb3c0a. Ambos digests de entrada coinciden con los comunicados. El maestro, las evidencias previas y las correcciones Windows I19–I20/D27–D28 se conservaron byte a byte. [Verificación](baseline_verification.json) · [Manifiesto archivado](../../docs/phase03/PHASE02_VALIDATED_SNAPSHOT_MANIFEST.sha256)

## Ejecución comprobada

Se ejecutó PostgreSQL **17.12** de Debian 13 (x86-64), cliente 17.12, Python 3.12.14 y psycopg/psycopg-binary 3.2.13. Se extrajeron paquetes Debian en una carpeta privada. La compilación inicial de la fuente 17.9 requería bison. La primera sesión nativa 17.12 tampoco pudo crear un socket Unix. Se abrió un clúster de prueba en TCP 127.0.0.1:55439 con SCRAM y checksums de páginas. La carga definitiva usó un usuario distinto del de administración/migración. Docker y Windows son rutas documentadas pendientes de ejecución. Los manifiestos OCI de PostgreSQL y Python devolvieron HTTP 200 y se fijaron por digest. [Manual](../../docs/phase03/INSTALLATION.md)

| Control en la copia exacta | Resultado |
|---|---:|
| CSV / columnas originales / filas de staging | 11 / 70 / **1.559.764** |
| Objetos del contrato en PostgreSQL | **41** (11 stg, 14 core, 3 ops y 13 mart) |
| Compradores persistentes / registros de cliente | 96.096 / 99.441 |
| Pedidos / ítems / pagos / reseñas | 99.441 / 112.650 / 103.886 / 99.224 |
| Leads / acuerdos / acuerdos con vendedor sin vínculo transaccional | 8.000 / 842 / 462 |
| Prefijos de referencia / pares pedido-vendedor | 19.015 / 100.010 |
| Particiones independientes de mes y estado | **110**, sin diferencias de filas ni céntimos |

El inventario también incluye dos tablas auxiliares de operaciones y dos vistas restringidas. Dos rutinas calculan distancia y actualizan estadísticas con permiso delimitado. La cobertura de consumo es mensual, sin dimensiones de alto detalle ni totales redundantes. [Inventario con filas por objeto](object_inventory.csv) · [Columnas](database_columns.csv) · [Carga ejecutada](load_execution.json)

## Ingestión y publicación

1. Verificar inventario, nombres originales y normalizados, CRC, UTF-8 y cabeceras. Calcular SHA-256 desde un solo descriptor y leer cada miembro autorizado con límites. Los CSV usan nombres internos en un directorio privado temporal y los PDF no se copian al código.
2. COPIAR a candidatas temporales, registrando intento, ordinal lógico y SHA de fuente. Distinguir vacío, espacios, inválido y cero. Los originales quedan en el ZIP. Ante novedades estrictas queda una cuarentena por regla y ordinal sin valor de origen. La prueba exacta no cuarentenó filas.
3. Adquirir advisory lock exclusivo para el escritor. La identidad combina digests ordenados por alias de fuente unívoco, contratos, migraciones, código y parámetros activos. El DML ordenado, la validación y el cambio final de puntero suceden en una transacción. El rechazo se registra aparte. Repeatable Read conserva un snapshot estable.
4. Exponer 13 vistas de mart sin materializarlas. El consumidor accede a dos vistas de contenido limitado. Analista, loader y migrador cumplen papeles distintos. Se conservó la base de recuperación en el clúster de prueba durante las verificaciones. [DDL](../../database/migrations/) · [Código de carga](../../scripts/phase03/pipeline.py) · [Reglas I01–I15](../../docs/phase03/ISSUE_IMPLEMENTATION.md)

## Diagnósticos y sensibilidades

- **Importes.** Intersección de 98.665 pedidos. 15.843.409,78 BRL en ítems y flete, y 15.846.280,17 BRL en pagos. Contra sus líneas, ambas sumas del mart coincidieron en cada partición. Entre fuentes hay 98.089 exactos, 273 a un céntimo y 303 a más de un céntimo. Solo pagos y solo ítems fueron 775 y 1. El join diagnóstico ingenuo reprodujo 118.307 filas y 20.416.842,54 BRL de pagos. [Particiones](reconciliation_by_month_status.csv)
- **Eventos y reseñas.** 1.359 eventos de transportista antes de aprobación, ocho entregados sin fecha real y 1.292 marcas el mismo día tras medianoche sobre 96.476 pedidos del diagnóstico. La población operativa de promesa fue 96.470. Se preservaron 99.224 reseñas, 547 pedidos con varias y 789 IDs de reseña repetidos. La elección última/primera cambió el score en 201 pedidos y el resultado individual se restringe a monovendedor.
- **Geografía.** 17.781 prefijos con varios pares, 261.831 repeticiones exactas adicionales y 31 coordenadas fuera de heurística conservadas. Con 10, 25 y 50 km se obtuvieron 18.351, 18.749 y 18.822 prefijos usables. La comparación piloto conservó el mismo representante observado en 20 de 25 prefijos pequeños, con diferencia máxima 1,241775 km frente al medoide exacto. Los LEFT JOIN preservan clientes y vendedores y tienen 278 y 7 sin coincidencia. La referencia es aproximada. [Cobertura](geo_coverage.csv)
- **Ceros y faltantes.** 610 productos sin categoría y 13 sin traducción. Se mantuvieron cuatro pesos cero, nueve pagos cero, dos cuotas tarjeta cero, 383 fletes cero y 797 ceros declarados en CRM. La fuente no permite identificar su causa contable.
- **Calendario y captación.** 19 meses candidatos de compras, coincidentes al aplicar 95% de días en la misma ventana candidata. Enero 2017 tiene 27/31 días y noviembre 2016 cero registros. Los 7.158 leads sin acuerdo observado siguen disponibles. Corte técnico, candidato y prudente de agosto se comparan por 30/60/90 días con resultados por estado. Los cortes son hipótesis operativas. [Calendario](temporal_coverage.csv) · [CO-02](contact_eligibility.csv) · [CO-03](followup_eligibility.csv)

## Rendimiento y recuperación

La carga definitiva empleó **99,717 s**, incluidos **77,469 s de publicación**. El inventario midió 1,14 GB en relaciones con índices y 1,51 GB de base, incluido el efecto de una publicación de ensayo previa. Los planes de ejemplo bajo caché dieron 166,263 ms en cobertura mensual, 1.257,613 ms en el control de pagos e ítems y 40,704 ms en la ventana de acuerdos. La configuración de WAL por defecto produjo checkpoints frecuentes durante reemplazos. Medidas de este entorno, sin SLA ni proyección a Windows. [Planes ANALYZE/BUFFERS](performance.json)

La segunda carga idéntica quedó unchanged. Se bloqueó al escritor rival y, al inyectar un fallo tras escribir parcialmente, el lector mantuvo el puntero anterior y la transacción se revirtió. En el ensayo de restauración, pg_dump y pg_restore recuperaron en otra base **37 huellas lógicas de contenido**, el identificador de release y los importes exactos. Después se probó una publicación exitosa mientras una lectura anterior permanecía estable. [Ejecución](integration_results.json)

## Límites y pendientes

Validación operativa Windows y Compose, propiedad del corte calendario, semántica de tiempos y ceros, causa de discrepancias, verificación editorial, publicación y licencia del código. La atribución CC BY-NC-SA 4.0 y la política privada siguen en vigor. Fase 04 requiere autorización del propietario. [Informe de pruebas](test_report.md) · [Guía de aprendizaje](learning_guide.md) · [Integración](../../docs/phase03/INTEGRATION.md)

Referencias: [PostgreSQL COPY](https://www.postgresql.org/docs/17/sql-copy.html), [bloqueo explícito](https://www.postgresql.org/docs/17/explicit-locking.html), [COPY con Psycopg](https://www.psycopg.org/psycopg3/docs/basic/copy.html) y [contenedor oficial PostgreSQL](https://hub.docker.com/_/postgres).
