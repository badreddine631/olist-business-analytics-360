# Atribución y licencias de terceros

**Atribución propuesta para material autorizado.** Datos de **Olist**, *Brazilian E-Commerce Public Dataset by Olist* y *Marketing Funnel by Olist*, publicados en Kaggle bajo **CC BY-NC-SA 4.0 Internacional**. Para esta fase se calcularon estadísticas agregadas, comprobaciones de integridad, comparaciones temporales y reconciliaciones. Los archivos originales del propietario se conservaron byte a byte. Proyecto independiente, sin participación ni aval de Olist. Añadir en cada artefacto compartido un enlace razonable a fuente y licencia, identificar cambios y conservar avisos aplicables que hubiera suministrado el licenciante.

- [Olist, Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- [Olist, Marketing Funnel by Olist](https://www.kaggle.com/datasets/olistbr/marketing-funnel-olist)
- [Creative Commons, Deed](https://creativecommons.org/licenses/by-nc-sa/4.0/) y [código legal en español](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.es)

Las copias de ambas fichas dentro del ZIP y sus variantes indexadas muestran la misma licencia. Las páginas canónicas respondieron al acceso, pero su contenido dinámico no ofreció texto legible mediante la apertura directa. El Deed sirve de resumen. Se consultaron el código legal web y la copia del propietario, con atención a las secciones 1–4. Los hashes distinguen estos archivos locales, sin una referencia criptográfica del editor autenticada. La fecha de consulta y sus límites se registran en [SOURCES.md](docs/phase01/SOURCES.md).

La licencia concede facultades sobre los derechos cubiertos con finalidad no comercial. NoComercial se evalúa por la finalidad principal de uso, incluida la ventaja comercial o compensación monetaria. Al compartir material licenciado, la sección 3(a) exige atribución y avisos aplicables. Al compartir material adaptado, la sección 3(b) exige una licencia con los mismos elementos o compatible. La sección 4 establece reglas adicionales si aplican derechos sui generis sobre bases de datos y se incorpora o comparte una parte sustancial. La licencia no garantiza permisos de privacidad, imagen o marcas. Esta nota es operativa y no constituye asesoramiento jurídico.

| Artefacto | Uso en v0.1 | Comprobación previa a una eventual publicación |
|---|---|---|
| CSV original, incluso muestra | Lectura privada desde el ZIP del propietario | No incluirlo en repositorios ni adjuntos públicos por defecto. Revisar finalidad, atribución, derechos y privacidad antes de cualquier redistribución. |
| Base derivada o extracto sustancial | Diagnósticos temporales en memoria | Evaluar adaptación, derechos de base y CompartirIgual. Revisar privacidad y mantener no publicación por defecto. |
| Código independiente | Scripts propios de auditoría, sin filas crudas ni copias de PDFs | Mantener procedencia de dependencias. El propietario decidirá la licencia del código. Verificar si ejemplos, textos o activos incorporan material de terceros. |
| Informe o agregado | XLS/CSV de datos fuente excluidos. La entrega privada contiene tablas agregadas y prosa propia | Examinar si cifras, tablas, material adaptado o grupos pequeños revelan contenido protegido o identificable. Considerar finalidad del portafolio, atribución y permisos. |
| Captura de un informe, web o app | Las capturas adjuntas solo sirven como evidencia del propietario | Verificar material visible, marca, texto, IDs, mapas y granularidad. No inferir autorización por ser una captura. |
| App pública | Evaluación pendiente en una fase autorizada | Una demo accesible, un endpoint y una exportación pueden compartir datos. Revisar finalidad, permiso aplicable, filtrado, privacidad y términos antes de desplegar. |

La evaluación del portafolio depende de su uso concreto. Solicitar permiso al titular si la finalidad comercial o los derechos dejan dudas relevantes. Conciliar necesidades de empleo, contratación, monetización y difusión antes de subir artefactos. Conservar solo evidencia agregada para esta entrega. Suprimir comentarios, IDs individuales, coordenadas puntuales de ejemplo y cruces que permitan reidentificar. Los cuantiles geográficos corresponden a columnas completas y no forman pares de una persona o una dirección.

## Aplicación prevista · v0.2

Mantener ingestión, staging, texto, IDs y puntos exactos en el ámbito local restringido. Para agregados, umbral candidato de 10 contribuyentes distintos por celda, supresión complementaria y revisión de cortes, filtros, mapas y capturas. El umbral no acredita anonimato. No compartir CSV, bases derivadas, extractos ni credenciales. Evaluar finalidad, material incorporado, atribución y privacidad por informe, captura, kit BI y aplicación. Licencia del código y publicación pendientes del propietario. [Diseño de consumo](docs/phase02/STREAMLIT_DESIGN.md).

## v0.3

Procesamiento real local con credenciales separadas y dos vistas de consumo restringido. El ZIP contiene metodología y evidencias agregadas. Las etapas de consumo público, licencia del código y eventual publicación siguen bajo revisión del propietario. No se incluyeron CSV de origen, dumps ni secretos.

## Uso en Fase 04

Las figuras se generan en Matplotlib y NumPy a partir del modelo local. Versiones y dependencias están fijadas en [requirements-phase04.txt](requirements-phase04.txt). El análisis utiliza el dataset público de Olist sin redistribuir los originales y conserva la atribución histórica CC BY-NC-SA 4.0. La entrega es privada. Antes de cualquier publicación, verificar licencias, atribución, datos derivados y privacidad. El trabajo es independiente de Olist.

## Fase 05

Mismas fuentes Olist y licencia CC BY-NC-SA 4.0, runtime fijado y dependencias de visualización heredadas. Se conserva el acceso privado, con exclusión de texto y coordenadas de la entrega. Stopwords portugués constituyen una lista corta definida para el proyecto. Una publicación requiere revisión de datos derivados, derechos, privacidad y propósito.

## Fase 06

Límites administrativos grano UF: br-geojson, Henrique Malvar, basado en IBGE, CC0 1.0 según el distribuidor. Blob, SHA-256, fecha de acceso y CRS en [Cartografía](docs/phase06/CARTOGRAPHY.md). El recurso no se usa como fuente comercial ni para validar frontera histórica. El mapa no exporta puntos Olist. Licencia de datos Olist y revisión privada/pública mantienen su estado independiente.

## Phase 07 analytical dependencies

SciPy 1.17.0 (BSD-3-Clause) supplies numerical linear algebra and reference distributions.
threadpoolctl 3.6.0 (BSD-3-Clause) constrains BLAS thread pools.
The pinned historical regression dependencies also include pandas 2.2.3 (BSD-3-Clause)
and pytz 2026.6 (MIT). Their distribution wheels retain notices and dependencies' licenses.
Availability of Windows x64 wheels for CPython 3.12 was checked from Linux. This does
not substitute for the owner's independent Windows runtime check. The snapshot does
not redistribute the PostgreSQL packages, dependency wheels or source datasets.

## Phase 08

M12 uses the already pinned Phase 07 Python environment. No new dependency,
source dataset or external commercial information is redistributed. The source,
privacy and licensing restrictions above apply to the derived aggregate evidence
and any eventual public use.
