# Olist Business Analytics 360° — Cierre de las fases 05 y 06 y autorización de la Fase 07

Autorizamos expresamente el inicio y la ejecución completa de la **Fase 07 — Financial Analytics & Advanced Statistical Analysis**, correspondiente a los módulos M10 y M11 y a la futura versión v0.7.

Esta fase se desarrollará de manera independiente. No autorizamos todavía el inicio de la Fase 08 ni de ninguna fase posterior.

## 1. Devolución de nuestra auditoría independiente de las fases 05 y 06

Hemos finalizado satisfactoriamente la auditoría independiente en Windows mediante Git Bash, Docker Desktop y WSL 2.

Ambas versiones han sido integradas, publicadas en nuestro repositorio privado de GitHub, etiquetadas y exportadas.

### Fase 05 — v0.5

- Commit: `575b78889679b670c9b28118a13b54b52e23fd74`.
- ZIP validado: 323 archivos y 322 hashes internos.
- SHA-256: `df523d88c570575d0a3c9945837517a15579c35b7b6263f833f52a62b1bafefd`.
- 26 controles analíticos superados.
- Validación independiente con los CSV originales superada.
- 26 salidas reproducidas byte a byte entre ejecuciones Windows.
- Comparación Windows/Linux: 19 archivos idénticos byte a byte y 7 figuras con píxeles idénticos.
- Ninguna corrección del código analítico necesaria.

Se mantiene la excepción aprobada de M05-Q03. Los criterios P05-04 y P05-07 permanecen parciales, pendientes del análisis temático real de comentarios, revisión humana, aplicación del Kappa de Cohen y aprobación de difusión.

### Fase 06 — v0.6

- Integración de tres vías realizada correctamente.
- 75 cambios sin conflicto en el preflight.
- 8 documentos de continuidad reconciliados.
- 0 conflictos bloqueantes.
- Informe independiente de la Fase 05 preservado byte a byte.
- M07, M08 y M09 ejecutados correctamente.
- 12 tablas agregadas y 8 figuras generadas.
- 22 controles analíticos superados.
- Validación independiente CSV/PostgreSQL superada.
- Primera ejecución: 56,137 segundos.
- Segunda ejecución: 52,568 segundos.
- Contraste independiente: 15,653 segundos.
- 22 salidas reproducidas byte a byte entre ejecuciones Windows.
- Regresión completa de las fases anteriores superada.
- Ninguna corrección del código analítico necesaria.

## 2. Incidencia I40 y decisión D59

Durante nuestra auditoría independiente detectamos una discrepancia entre las ejecuciones Windows y Linux.

La comparación estricta de las 22 salidas de la Fase 06 obtuvo:

- 13 archivos idénticos byte a byte.
- 8 figuras con píxeles idénticos.
- 1 archivo diferente.

El único archivo afectado fue `tables/geo_sensitivity.csv`.

La comparación detallada mediante Decimal obtuvo:

- 404 filas y 28 columnas.
- 11.312 celdas comparadas.
- 11.293 celdas idénticas.
- 19 diferencias exclusivamente numéricas.
- Ninguna diferencia no numérica.
- Diferencia absoluta máxima: 3 × 10⁻¹³ km.

El propietario aprobó expresamente una excepción metodológica con tolerancia absoluta máxima de 10⁻¹⁰ km, limitada exclusivamente a las siguientes columnas de ese archivo:

- `common_delta_p50`.
- `common_delta_p90`.
- `distance_p50`.
- `distance_p90`.

La discrepancia es compatible con efectos residuales de precisión en coma flotante entre plataformas, aunque no se ha aislado la operación matemática exacta responsable.

Hemos conservado el código fuente, las evidencias originales y el resultado FAIL del comparador estricto.

Esta incidencia y decisión están registradas como I40 y D59.

Las siguientes evidencias forman parte de nuestra versión validada:

- `reports/phase06/windows_independent_validation.md`
- `reports/phase06/windows_cross_platform_reproducibility.json`
- `reports/phase06/windows_numerical_equivalence.json`
- `reports/phase06/windows_owner_exception_approval.json`

D59 no constituye una autorización general para aplicar tolerancias numéricas a otros módulos, columnas, archivos o fases. Cualquier nueva excepción requerirá justificación, evidencia y aprobación expresa del propietario.

## 3. Incidencias adicionales de integración y empaquetado

Durante el cierre documental encontramos un problema de lectura UTF-8 BOM en nuestro script auxiliar de regeneración del delta. Fue resuelto mediante una lectura compatible con UTF-8-SIG, preservando la codificación original.

También detectamos que `git archive` genera entradas de directorios que cuentan dentro del límite de seguridad de `checked_members`.

Nuestra exportación inicial contenía:

- 396 archivos reales.
- 41 entradas de directorios.
- 437 entradas totales.
- Límite del verificador: 430 entradas.

Por ello, el verificador rechazó inicialmente el ZIP.

Resolvimos el problema eliminando exclusivamente las 41 entradas redundantes de directorios, conservando las rutas y los contenidos de los 396 archivos byte a byte.

El ZIP resultante superó el verificador original, sin modificar sus límites de seguridad, el código fuente, el manifiesto ni la etiqueta Git.

La copia original generada por Git permanece conservada.

Para la Fase 07, revisar la adecuación de los límites de entradas, tamaño individual y tamaño descomprimido en función del crecimiento real del proyecto. Mantener límites finitos, razonables y justificados. No desactivar las protecciones existentes.

Preferimos generar snapshots sin entradas redundantes de directorios y probar tanto su verificación como su futura exportación desde Git en Windows.

## 4. Línea base oficial y obligatoria

La única línea base autorizada es el archivo adjunto:

`Olist_Business_Analytics_360_v0.6_VALIDATED.zip`

Identificadores oficiales:

- Versión: v0.6.
- Commit: `294b8e3b65a3243efd4d5efc3418e05541666358`.
- SHA-256: `7c8088c61033899f1629fb728f265a7140c24c4f25e6e55b4ac609766f0259c0`.
- Archivos: 396.
- Hashes internos: 395.
- CRC, rutas y manifiesto SHA-256: verificados.
- Rama main sincronizada con GitHub.
- Etiqueta v0.6 publicada.

Repositorio privado:

https://github.com/badreddine631/olist-business-analytics-360

Verificar los identificadores sobre los bytes recibidos antes de comenzar.

No utilizar la candidata v0.6 original ni reconstruir una línea base alternativa.

Archivar el manifiesto histórico de nuestra v0.6_VALIDATED y conservar todas nuestras aportaciones independientes.

Leer íntegramente PROJECT_MASTER.md, HANDOFF.md, PROJECT_STATUS.md, KPI_CATALOG.md, los registros de continuidad y los contratos de la Fase 02 correspondientes a M10 y M11.

## 5. Integridad histórica obligatoria

El dataset original sigue siendo `Proyecto1.zip`, con SHA-256:

`3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057`

Características verificadas:

- 11 tablas CSV.
- 70 columnas originales.
- 1.559.764 registros.
- 479 controles de calidad de datos.
- 41 objetos de diseño.
- 171 campos derivados.
- 49 KPIs definidos.
- 32 preguntas empresariales.
- 6 diagramas.
- 21 pruebas unitarias históricas.
- 19 evidencias históricas no gráficas reproducibles byte a byte.
- 37 huellas lógicas de PostgreSQL.
- 74 controles analíticos superados en las fases 04, 05 y 06.

La release de PostgreSQL que debe conservarse es:

`48e813c021ad5813914b82a8f482bb772f2998e699ebbbb9f00bc0db6df845b5`

- PostgreSQL 17.12.
- Versión de reglas: 03.1.
- Puerto local Windows: 15432.
- Acceso analítico mediante rol de solo lectura.

Las 91 salidas analíticas anteriores se han aceptado conforme a las siguientes reglas:

- 61 archivos idénticos byte a byte.
- 29 figuras con píxeles idénticos.
- 1 archivo equivalente exclusivamente bajo la excepción D59.

No modificar las poblaciones, definiciones, importes económicos, huellas históricas ni evidencias originales sin una justificación explícita y una aprobación independiente cuando corresponda.

## 6. Alcance de la Fase 07

Implementar exclusivamente:

- M10 — Financial Analytics.
- M11 — Advanced Statistical Analysis.

Extraer de los contratos de la Fase 02 las preguntas empresariales, IDs de KPIs, poblaciones, pruebas y criterios correspondientes a estos módulos.

Presentar una matriz de cobertura que identifique los KPIs nuevos, los reutilizados y aquellos que necesariamente permanezcan como N/D.

No inventar preguntas ni redefinir contratos por comodidad. Si existen contradicciones o limitaciones, documentarlas.

La cobertura acumulada actual es de 9 de 12 módulos, 40 de 49 KPIs —incluidos los no disponibles documentados— y 24 de 32 preguntas empresariales.

Actualizar estas cifras al finalizar utilizando la cobertura efectivamente conseguida.

## 7. M10 — Financial Analytics

Desarrollar un análisis financiero y transaccional riguroso sobre los datos reales de Olist.

### Reconciliación económica

- Reconciliar precios de mercancías, fletes y pagos observados.
- Mantener separados los granos de pedido, ítem y pago.
- Evitar duplicaciones provocadas por relaciones uno a muchos.
- Analizar discrepancias monetarias y sus poblaciones.
- Diferenciar pedidos entregados, cancelados y otros estados.
- Reconciliar resultados por estado, periodo y población elegible.
- Utilizar céntimos enteros o Decimal cuando corresponda, evitando errores de precisión monetaria.

### Métodos de pago y cuotas

Analizar la distribución de métodos de pago, importes, frecuencia, utilización de cuotas, concentración y pedidos con múltiples registros de pago.

Distinguir entre participación por transacciones, pedidos e importes. No atribuir automáticamente pagos a categorías de producto ni vendedores sin una regla de atribución validada.

Las cuotas observadas no permiten conocer por sí solas el coste financiero soportado por Olist, el comprador o la entidad de financiación.

### Análisis económico y concentración

Analizar la evolución de los importes observados, la composición del valor de los pedidos, la concentración del volumen y los patrones financieros que permitan los contratos existentes.

Mantener las diferencias conceptuales entre:

- GMV de mercancías.
- Flete observado.
- Pagos observados.
- Ingresos reales de Olist.
- Beneficio, margen y costes.

No presentar GMV como ingresos propios de Olist.

No inventar comisiones, márgenes, beneficios, costes financieros, devoluciones ni rentabilidades reales que no puedan obtenerse del dataset.

### Simulaciones financieras

Cuando estén justificadas por las preguntas y contratos del proyecto, desarrollar escenarios reproducibles mediante supuestos explícitos.

Incluir escenarios conservadores, centrales y favorables cuando resulte metodológicamente adecuado, con análisis de sensibilidad y separación clara entre datos observados y variables hipotéticas.

No presentar ahorros simulados como ahorros reales demostrados.

## 8. M11 — Advanced Statistical Analysis

Esta fase debe superar el análisis descriptivo de los módulos anteriores e incorporar una investigación estadística rigurosa, interpretable y útil para la toma de decisiones.

### Diseño estadístico previo

Definir y guardar el plan de análisis antes de ejecutar los contrastes definitivos:

- Pregunta empresarial.
- Hipótesis nula y alternativa.
- Población elegible.
- Unidad de análisis.
- Variables explicativas y respuesta.
- Exclusiones.
- Nivel de significación.
- Tamaño de efecto de interés.
- Método estadístico.
- Tratamiento de la dependencia.
- Corrección por comparaciones múltiples.
- Criterios de interpretación.

Distinguir los análisis confirmatorios de los exploratorios. No seleccionar hipótesis únicamente porque produzcan resultados estadísticamente significativos.

### Contrastes, intervalos y tamaños de efecto

Implementar los contrastes apropiados para las preguntas definidas en la Fase 02.

No aplicar automáticamente pruebas paramétricas sin comprobar sus supuestos y la estructura de dependencia de los datos.

Utilizar, cuando corresponda, métodos robustos, no paramétricos, intervalos de confianza, bootstrap u otras alternativas justificadas.

Presentar tamaños de efecto e intervalos, además de p-valores y tamaños muestrales.

Controlar el problema de comparaciones múltiples mediante procedimientos adecuados a las familias de hipótesis definidas.

### Regresiones explicativas

Desarrollar modelos estadísticos interpretables y justificados por las preguntas empresariales.

La selección de modelos deberá depender de la naturaleza de la variable respuesta, sus distribuciones, los contratos existentes y la disponibilidad real de datos.

Examinar cuando corresponda:

- Especificación del modelo.
- Multicolinealidad.
- Heterocedasticidad.
- Residuos.
- Observaciones influyentes.
- Dependencia entre observaciones.
- Calidad del ajuste.
- Incertidumbre de los coeficientes.
- Robustez ante cambios de población y especificación.

Evitar fuga de información y atribuciones incorrectas entre pedidos, clientes, vendedores y productos.

No tratar como independientes observaciones que comparten pedido, comprador o vendedor cuando esa dependencia sea relevante para la inferencia.

### Sesgos y sensibilidad

Evaluar los efectos de datos faltantes, censura temporal, sesgo de respuesta, selección de población, heterogeneidad y valores extremos.

Comparar resultados bajo alternativas metodológicas justificadas.

No excluir observaciones únicamente para obtener significación estadística.

### Interpretación

Diferenciar explícitamente significación estadística de relevancia empresarial.

Mostrar también resultados negativos, no concluyentes o contrarios a las hipótesis iniciales.

No afirmar relaciones causales a partir de asociaciones observacionales.

El objetivo principal es proporcionar evidencia explicativa útil para un Data Analyst, no añadir modelos de Machine Learning complejos sin una necesidad empresarial definida.

## 9. Arquitectura y reproducibilidad

Mantener la arquitectura existente de PostgreSQL, SQL, Python y contratos analíticos.

Reutilizar los componentes anteriores cuando sea apropiado, evitando duplicar lógica o redefinir KPIs.

Crear únicamente los componentes necesarios de la Fase 07.

Incorporar dependencias estadísticas justificadas y versiones fijadas. Documentar sus licencias y compatibilidad con Python 3.12 y Windows.

Mantener una vía de ejecución local equivalente a las fases anteriores.

Controlar semillas, orden de observaciones, paralelismo, configuraciones numéricas y fuentes de no determinismo.

Definir la precisión de las salidas estadísticas antes de generar la evidencia oficial. Justificarla según la utilidad analítica y la precisión del método, no mediante ajustes posteriores destinados únicamente a obtener hashes coincidentes.

Ejecutar dos veces los módulos y comprobar la reproducibilidad de todas las salidas.

Mantener la regla D47 para gráficos equivalentes por píxeles RGBA cuando corresponda.

No extender automáticamente D59 a los nuevos resultados estadísticos.

## 10. Pruebas y auditoría independiente

Desarrollar y ejecutar los controles contractuales y adicionales necesarios para M10 y M11.

Incluir comprobaciones sobre:

- Reconciliación exacta de importes.
- Ausencia de fan-out monetario.
- Denominadores y poblaciones.
- Métodos de pago múltiples.
- Tratamiento de valores ausentes.
- Hipótesis y especificaciones estadísticas.
- Tamaños de efecto e intervalos.
- Corrección por comparaciones múltiples.
- Reproducibilidad de métodos aleatorios.
- Resultados ante casos límite.
- Consistencia entre tablas, métricas y visualizaciones.

Crear un contraste independiente de los resultados financieros con los CSV originales y verificaciones alternativas de los resultados estadísticos centrales, sin limitarse a reutilizar las mismas funciones que generan las métricas.

Ejecutar las regresiones de las fases 01 a 06 y comprobar:

- 21 pruebas unitarias históricas.
- 74 controles analíticos anteriores.
- 91 salidas analíticas históricas según sus reglas de aceptación.
- 37 huellas lógicas PostgreSQL.
- Reconciliación monetaria original.
- 19 evidencias históricas byte a byte.

Registrar los resultados reales de cada ejecución.

No declarar superadas las pruebas de Windows que únicamente se hayan ejecutado en Linux.

## 11. Documentación y entregables

Entregar, como mínimo:

- Informe ejecutivo financiero.
- Informe técnico de Financial Analytics.
- Informe técnico de Advanced Statistical Analysis.
- Plan estadístico previo y metodología.
- Tablas y visualizaciones reproducibles.
- Resultados de hipótesis, intervalos y tamaños de efecto.
- Diagnósticos y análisis de sensibilidad.
- Informe de pruebas.
- Matriz de aceptación.
- Trazabilidad de preguntas y KPIs.
- Guía de ejecución local.
- Guía de integración segura.
- Guía de aprendizaje y defensa técnica de la fase.

La guía de aprendizaje debe permitir al propietario comprender y defender las decisiones financieras y estadísticas, las consultas SQL, el código Python, los modelos, los supuestos y la interpretación empresarial.

Incluir ejemplos con los datos reales agregados del proyecto y ejercicios prácticos.

Actualizar los documentos de continuidad correspondientes, preservando el historial y los IDs anteriores.

No modificar PROJECT_MASTER.md.

Mantener el código, nombres técnicos y README en inglés, y los informes ejecutivos, técnicos y didácticos en español, siguiendo las convenciones del proyecto.

## 12. Snapshot e integración de la v0.7

Entregar un ZIP completo:

`Olist_Business_Analytics_360_v0.7.zip`

Será una candidata pendiente de nuestra auditoría independiente.

Debe incluir:

- Raíz única del repositorio.
- Manifiesto SHA-256 exacto.
- SHA-256 externo del ZIP.
- Inventario completo.
- Delta de integración contra nuestra v0.6_VALIDATED.
- Manifiesto histórico de la base.
- Verificador de la nueva versión.
- Integrador con preflight y aplicación explícita.
- Detección de conflictos antes de escribir.
- Compatibilidad con Git Bash y Windows.
- Gestión correcta de UTF-8 BOM y LF/CRLF.
- Protección de archivos locales y credenciales.
- Verificación de hashes en el índice Git.

Mantener la convención `see_verified_archive` cuando corresponda para evitar referencias circulares.

No sobrescribir indiscriminadamente archivos ni eliminar evidencias anteriores.

Contemplar el crecimiento del número de entradas del ZIP y probar los límites de seguridad aplicables.

No realizar commits, publicar etiquetas ni modificar nuestro repositorio remoto en nombre del propietario.

Nosotros realizaremos posteriormente la integración, auditoría independiente, commit, publicación y exportación de v0.7_VALIDATED.

## 13. Limitaciones que deben permanecer abiertas

Conservar expresamente:

- La excepción M05-Q03.
- Los criterios parciales P05-04 y P05-07.
- La revisión humana pendiente de comentarios.
- El Kappa de Cohen pendiente.
- Las restricciones de difusión de comentarios reales.
- I40 y D59, con el FAIL binario original.
- CAC, ROAS y cuota de mercado como N/D si faltan fuentes.
- Las limitaciones relativas a ingresos, beneficio, comisiones y costes reales.
- Las cuestiones pendientes de ACL de secretos locales.
- La revisión del perfil de seguridad de Docker.
- Las limitaciones de validación nativa en Windows y PowerShell.
- Las restricciones de privacidad, licencia y publicación pública.

No utilizar datos sintéticos como resultados empresariales. Los datos artificiales únicamente podrán utilizarse como fixtures controlados para pruebas.

## 14. Condiciones de cierre

Antes de entregar, comprobar que todos los requisitos de M10 y M11 están trazados a resultados, evidencias y criterios de aceptación.

Diferenciar claramente PASS, FAIL, PARCIAL, BLOCKED y NOT_RUN.

Entregar un resumen final que incluya:

- Preguntas empresariales implementadas.
- KPIs nuevos y reutilizados.
- KPIs no disponibles y justificación.
- Principales hallazgos financieros.
- Principales resultados estadísticos.
- Controles ejecutados.
- Incidencias y decisiones nuevas.
- Regresiones históricas.
- Número de archivos nuevos, modificados y eliminados.
- Número de archivos y hashes del snapshot.
- SHA-256 externo.
- Instrucciones exactas para nuestra auditoría independiente en Windows.

Si algún requisito esencial no puede completarse, documentar la evidencia, causa, impacto y alternativas, sin ocultarlo ni declararlo aprobado.

**Queda autorizada la ejecución completa de la Fase 07.**

Trabaja directamente sobre nuestra v0.6_VALIDATED, preservando íntegramente las fases anteriores.

Detente al finalizar y entregar la v0.7 candidata. No inicies M12, la Fase 08, Streamlit definitivo ni Power BI hasta recibir una nueva autorización expresa del propietario.