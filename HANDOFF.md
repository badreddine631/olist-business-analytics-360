# Traspaso · Olist Business Analytics 360° v0.1

**Punto de entrada.** Descomprime `Olist_Business_Analytics_360_v0.1.zip` en una carpeta nueva. El ZIP contiene un directorio `olist-business-analytics-360`. El manifiesto `SNAPSHOT_MANIFEST.sha256` permite verificar cada archivo incluido salvo el propio manifiesto. El identificador del commit de la etiqueta local `v0.1` viaja como comentario del archivo ZIP generado por Git.

**Insumo.** Coloca `Proyecto1.zip` junto al directorio del repositorio o utiliza la ruta elegida en `--zip`. Si el archivo se llama `Proyecto1(1).zip`, adapta el comando del [README](README.md). Su SHA-256 esperado es `3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057`. Mantén el ZIP y sus 11 CSV como originales inmutables fuera del control de versiones.

**Ejecución.** El [README](README.md) contiene el entorno Python 3.12, dependencias, comandos de PowerShell y Linux, ubicación `.audit/run01` y comparación de evidencia. Para ver el inventario global, lee [PROJECT_STATUS.md](PROJECT_STATUS.md), [VALIDATION_LOG.md](VALIDATION_LOG.md) y el [informe de pruebas](reports/phase01/test_report.md). Los adjuntos previos quedan representados en [PROJECT_MASTER.md](PROJECT_MASTER.md), el [encargo conservado](docs/phase01/WORK_EXECUTION_01.md) y el [manifiesto de fuente](reports/phase01/source_manifest.csv).

**Orden de lectura.** [Resumen técnico](reports/phase01/technical_audit.md), [investigación de negocio](reports/phase01/business_research.md), [fuentes](docs/phase01/SOURCES.md), [relaciones observadas](docs/phase01/OBSERVED_SCHEMA.md), [decisiones](DECISION_LOG.md) e [incidencias](ISSUES_LOG.md). La [guía de aprendizaje](reports/phase01/learning_guide.md) proporciona ejercicios de reproducción.

**Contratos que deben preservarse.** Hashes, nombres de columnas, perfil bruto y registros de auditoría. Tratar los prefijos como texto. Mantener grano y cobertura de pedidos, ítems, pagos y reseñas. Preservar ambas sumas cuando se integren por pedido. Guardar aparte observaciones, errores de origen y pruebas. Proteger textos, identificadores individuales, geografía detallada y material de terceros.

**Entrada de Fase 02, sujeta a revisión y encargo separado.** Validar qué estado y fecha entran en cada indicador, cómo mantener múltiples reseñas y atribuir pedidos multivendedor, cuál es el corte comparable para acuerdos y pedidos, cómo ponderar o consolidar geografía y qué tratamiento reciben faltantes y ceros declarados. Quedan abiertas la verificación en Windows por el propietario, la identidad criptográfica frente a los originales del editor, la hora/zona de captura, la semántica de importes no reconciliados y la revisión de publicación. La primera fase establece la evidencia y el punto de restauración de la entrega.

Para comprobar el commit contenido en el ZIP, se puede abrir el archivo con `python -m zipfile -l` para listar archivos o utilizar:

```powershell
py -3.12 -c "from zipfile import ZipFile; print(ZipFile(r'..\Olist_Business_Analytics_360_v0.1.zip').comment.decode().strip())"
```
