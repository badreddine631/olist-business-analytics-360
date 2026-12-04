# Olist Business Analytics 360° — Cierre de la Fase 07 y autorización de la Fase 08

Autorizamos expresamente el inicio y la ejecución completa de la **Fase 08 — Business Strategy**, correspondiente al módulo M12 y a la futura versión v0.8.

Esta fase se desarrollará de manera independiente. No autorizamos todavía el desarrollo de Streamlit, Power BI ni ninguna fase posterior.

## 1. Devolución de nuestra auditoría independiente de la Fase 07

Hemos completado satisfactoriamente la auditoría independiente en Windows mediante Git Bash, Docker Desktop y WSL 2.

La Fase 07 ha sido integrada, validada, publicada en nuestro repositorio privado de GitHub y exportada como v0.7_VALIDATED.

Resultados verificados:

- 23/23 pruebas de integración y seguridad.
- Integración exacta de la línea base v0.6_VALIDATED.
- 0 conflictos de integración.
- Python 3.12.10.
- PostgreSQL 17.12.
- SciPy 1.17.0.
- NumPy 2.3.5.
- Threadpoolctl 3.6.0.
- 19 tablas agregadas, 6 figuras y 2 JSON analíticos.
- Primera ejecución: 82,719 segundos.
- Segunda ejecución: 80,096 segundos.
- 24/24 controles analíticos superados.
- Contraste financiero independiente con los CSV originales: PASS.
- Verificación estadística alternativa: PASS.
- Reproducibilidad Windows/Windows: 27 archivos idénticos byte a byte.
- Reproducibilidad Windows/Linux: 21 archivos idénticos byte a byte y 6 figuras con píxeles idénticos.
- Nuevas excepciones numéricas: 0.
- Correcciones de código analítico: 0.

Los resultados financieros y estadísticos de la Fase 07 han superado nuestra validación independiente.

## 2. Regresión histórica e integridad de PostgreSQL

Hemos vuelto a ejecutar todos los módulos y controles analíticos de las fases 04, 05 y 06.

Resultados:

- Fase 04: 26/26 controles.
- Fase 05: 26/26 controles.
- Fase 06: 22/22 controles.
- Regresión histórica: 74/74 controles.
- Reproducción de 91 salidas históricas: PASS conforme a las reglas aprobadas.
- 21/21 pruebas unitarias históricas.
- Validación del diseño de Fase 02: PASS.
- Auditoría original de Fase 01: PASS.
- 479 controles de calidad evaluados, manteniendo las 118 detecciones históricas.
- 19 evidencias históricas no gráficas reproducidas byte a byte.
- Contraste independiente CSV/Decimal: PASS.
- 37/37 huellas lógicas de PostgreSQL idénticas.
- Invariancia de PostgreSQL antes y después, incluido run_id: PASS.

La excepción histórica D59 se ha reproducido exactamente:

- Archivo: tables/geo_sensitivity.csv.
- 19 celdas diferentes.
- Diferencia absoluta máxima: 3 × 10⁻¹³ km.
- Mismos hashes históricos.
- FAIL binario original conservado.

La tolerancia aprobada de 10⁻¹⁰ km continúa limitada exclusivamente a las cuatro columnas autorizadas de dicho archivo.

No extender D59 a ninguna salida de la Fase 08.

## 3. Evidencias independientes incorporadas

Nuestra versión validada contiene siete archivos nuevos respecto a la candidata de Work:

- reports/phase07/windows_independent_validation.md
- reports/phase07/windows_contract_tests.json
- reports/phase07/windows_crosscheck.json
- reports/phase07/windows_reproducibility.json
- reports/phase07/windows_cross_platform_reproducibility.json
- reports/phase07/windows_historical_reproduction.json
- reports/phase07/windows_release_invariance.json

También hemos actualizado los ocho documentos de continuidad habituales, preservando su contenido histórico.

La aclaración cronológica sobre los escenarios de flete aprobados se ha incorporado al informe independiente, manteniendo intactos STATISTICAL_PLAN.md, su SHA-256, la configuración y las evidencias analíticas originales.

No ha sido necesario registrar nuevas incidencias, puesto que I42 y D61 documentaban correctamente la aprobación.

Leer estas evidencias y conservarlas íntegramente.

## 4. Línea base oficial y obligatoria

La única línea base autorizada es:

**Olist_Business_Analytics_360_v0.7_VALIDATED.zip**

Identificadores oficiales:

- Versión: v0.7.
- Commit: `5b36a42b3974b41b3bb1cb419a00e1406096c76b`.
- SHA-256 externo: `c2024ff71367535196b7bb6fc23cd0e906844c54278a076921f8fb9c3dfc95fc`.
- Archivos reales: 472.
- Hashes internos: 471.
- Entradas de directorios: 47.
- Entradas totales: 519.
- CRC, rutas y manifiesto: PASS.
- Rama main sincronizada con origin/main.
- Etiqueta anotada v0.7 publicada.

Repositorio privado:

https://github.com/badreddine631/olist-business-analytics-360

Verificar los identificadores sobre los bytes recibidos antes de comenzar.

No utilizar la candidata v0.7 original ni reconstruir una línea base alternativa.

La v0.7_VALIDATED contiene las aportaciones independientes del propietario y es el único punto de partida autorizado.

Archivar su manifiesto histórico sin modificarlo.

## 5. Integridad histórica obligatoria

Fuente original: Proyecto1.zip.

SHA-256:

`3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057`

Características verificadas:

- 11 tablas CSV.
- 70 columnas originales.
- 1.559.764 registros.
- 479 controles de calidad.
- 41 objetos de diseño.
- 171 campos derivados.
- 49 KPIs definidos.
- 32 preguntas empresariales.
- 6 diagramas.

Release de PostgreSQL:

`48e813c021ad5813914b82a8f482bb772f2998e699ebbbb9f00bc0db6df845b5`

- PostgreSQL 17.12.
- Versión de reglas: 03.1.
- Puerto Windows: 15432.
- Acceso analítico de solo lectura.

Cobertura acumulada de las fases 04–07:

- 11 de 12 módulos analíticos.
- 48 de 49 KPIs cubiertos, incluidos los documentados como N/D.
- 30 de 32 preguntas empresariales cubiertas, incluidas las limitaciones aprobadas.
- 98 controles analíticos superados.
- 118 salidas analíticas aceptadas.
- 82 archivos idénticos byte a byte entre plataformas.
- 35 figuras con píxeles idénticos.
- 1 archivo equivalente bajo D59.

No modificar las reglas, poblaciones, importes, evidencias originales ni contratos anteriores.

Mantener PROJECT_MASTER.md idéntico.

## 6. Objetivo empresarial de la Fase 08

Desarrollar exclusivamente M12 — Business Strategy.

El objetivo es transformar el trabajo analítico de las fases anteriores en una estrategia empresarial integral, coherente, defendible y trazable a evidencia.

El resultado debe tener utilidad como trabajo de consultoría analítica independiente sobre la muestra histórica de Olist.

No afirmar que Olist ha contratado, aprobado o ejecutado nuestras propuestas.

No presentar los resultados históricos como diagnóstico de la situación actual de la empresa.

No convertir el módulo en una colección de recomendaciones genéricas sin fundamento cuantitativo.

## 7. Contratos vinculantes de M12

Leer íntegramente:

- PROJECT_MASTER.md.
- KPI_CATALOG.md.
- DATA_DICTIONARY.md.
- docs/phase02/BUSINESS_QUESTIONS.md.
- docs/phase02/POPULATIONS.md.
- docs/phase02/TRACEABILITY.md.
- docs/phase02/contracts/questions.csv.
- docs/phase02/contracts/kpis.csv.
- docs/phase02/contracts/tests.csv.
- FINDINGS.md.
- HANDOFF.md.
- Los informes, métricas y evidencias de las fases 04–07.

Implementar las dos preguntas empresariales originales.

### M12-Q01 — Priorización de acciones empresariales

Pregunta central:

¿Qué acciones de revisión se justifican con evidencia y coste de ejecución?

KPIs asociados:

- KPI-05: entrega después de promesa por día.
- KPI-07: conversión comercial observada.
- KPI-08: cobertura de valoración.
- KPI-34: cobertura y diferencias de reconciliación.
- KPI-37: avance de iniciativas.

Desarrollar una cartera de recomendaciones y solicitudes de información a 30, 90 y 180 días, basada en los hallazgos versionados de M01–M11.

Cada recomendación debe enlazar con evidencia reproducible y un KPI.

### M12-Q02 — Escenarios estratégicos

Pregunta exploratoria:

¿Qué pasaría bajo supuestos explícitos de mejora o deterioro?

KPIs asociados:

- KPI-02: flete observado.
- KPI-05: entrega después de promesa por día.
- KPI-07: conversión comercial observada.
- KPI-30: actividad postacuerdo.
- KPI-37: avance de iniciativas.
- KPI-39: ROI comercial.

Desarrollar escenarios sobre cohortes fijas, con parámetros explícitos, rangos, fórmulas, sensibilidad y condiciones de validez.

Si falta una línea base fiable o una variable imprescindible, devolver N/D.

No inventar rentabilidad, impacto causal ni beneficios económicos.

Contrastar todos estos contratos con la línea base oficial antes de implementar.

## 8. Diagnóstico empresarial integral

Construir una síntesis transversal de los once módulos anteriores:

- M01 — Sales Analytics.
- M02 — Customer Analytics.
- M03 — Product Analytics.
- M04 — Logistics Analytics.
- M05 — Customer Experience.
- M06 — Seller Performance.
- M07 — Marketing Analytics.
- M08 — Sales Intelligence.
- M09 — Geospatial Analytics.
- M10 — Financial Analytics.
- M11 — Advanced Statistical Analysis.

Identificar fortalezas, problemas, riesgos, oportunidades y necesidades de información.

Utilizar hallazgos reales, no recomendaciones predeterminadas.

Considerar relaciones entre áreas, por ejemplo:

- Ventas, recurrencia y composición de clientes.
- Demanda, surtido y concentración.
- Desempeño de vendedores y logística.
- Retrasos y valoraciones.
- Captación de leads y actividad posterior de vendedores.
- Distribución territorial, flete y cumplimiento de plazos.
- Medios de pago y discrepancias monetarias.

Estos son ámbitos de integración, no conclusiones preestablecidas.

Cada conclusión debe respetar el grano, la población, la cobertura, las fechas y las limitaciones del resultado original.

No comparar directamente métricas obtenidas sobre poblaciones incompatibles.

Mostrar también los resultados contradictorios, negativos o insuficientes para justificar una acción.

## 9. Registro estructurado de iniciativas estratégicas

Crear un registro legible por máquina, reutilizable posteriormente en Streamlit y Power BI.

Cada iniciativa deberá incluir, como mínimo:

- ID único y estable.
- Título.
- Área empresarial.
- Problema u oportunidad.
- Hallazgo o hallazgos asociados.
- Módulo y pregunta de origen.
- KPIs asociados.
- Ruta exacta de la evidencia.
- Línea base observada.
- Población y periodo.
- Acción propuesta.
- Mecanismo hipotético de mejora.
- Responsable funcional hipotético.
- Horizonte temporal.
- Impacto potencial.
- Esfuerzo estimado.
- Justificación de las puntuaciones.
- Nivel de incertidumbre.
- Dependencias.
- Datos adicionales necesarios.
- Riesgos.
- Indicador de seguimiento.
- Criterio de éxito.
- Regla de validación.
- Criterio de descarte.
- Estado de la iniciativa.

Distinguir recomendaciones, propuestas de piloto, solicitudes de información y acciones condicionadas a evidencia adicional.

No asignar responsables reales de Olist ni afirmar que se han aprobado iniciativas empresariales.

No establecer un número artificial de iniciativas para aparentar mayor cobertura.

La selección debe estar justificada por la evidencia disponible.

## 10. Matriz impacto-esfuerzo

Implementar la matriz definida en M12-Q01.

Utilizar una escala rubricada de 1 a 3 para impacto y esfuerzo, conforme al contrato original.

El impacto potencial debe considerar la extensión de los procesos afectados y la evidencia disponible.

El esfuerzo debe considerar dependencias, complejidad operativa y volumen de trabajo manual.

Definir y documentar las rúbricas antes de aplicar las puntuaciones definitivas.

Clasificar las iniciativas de manera interpretable, identificando:

- Oportunidades de actuación relativamente rápida.
- Iniciativas estratégicas de mayor complejidad.
- Acciones de menor prioridad.
- Iniciativas condicionadas a datos adicionales.

No presentar las puntuaciones como estimaciones empíricas de retorno económico.

Realizar un análisis de sensibilidad que permita comprobar si las prioridades cambian cuando varían las valoraciones de impacto o esfuerzo.

Distinguir las prioridades robustas de las dependientes de supuestos subjetivos.

Los criterios metodológicos y sus justificaciones deberán quedar registrados.

## 11. Plan estratégico a 30, 90 y 180 días

Desarrollar un roadmap empresarial hipotético y coherente con las prioridades identificadas.

### Horizonte de 30 días

Priorizar diagnóstico, validación de datos, instrumentación, revisión operativa y preparación de pilotos.

### Horizonte de 90 días

Proponer pilotos, seguimiento de indicadores y evaluación intermedia, cuando las dependencias lo permitan.

### Horizonte de 180 días

Proponer criterios para ampliar, modificar, mantener o abandonar iniciativas.

Estos horizontes son relativos al hipotético inicio de un programa empresarial, no fechas reales de implantación en Olist.

Cada acción debe tener dependencias, entregables, responsable funcional hipotético y criterios de revisión.

No asumir recursos, equipos o presupuestos reales que no estén documentados.

Representar gráficamente el roadmap y proporcionar su correspondiente tabla estructurada.

## 12. Escenarios estratégicos y análisis de sensibilidad

Implementar un motor reproducible de escenarios conforme a M12-Q02.

Considerar las variables contempladas en el contrato:

- Flete observado.
- Tasa de retraso.
- Conversión comercial observada.
- Actividad posterior al acuerdo.
- Seguimiento de iniciativas.
- ROI comercial, exclusivamente como N/D mientras falten sus fuentes.

Cada escenario debe incluir:

- scenario_id estable.
- KPI relacionado.
- Fuente y línea base.
- Numerador y denominador cuando corresponda.
- Cohorte fija.
- Variable modificada.
- Rango de supuestos.
- Fórmula.
- Resultado simulado.
- Unidad.
- Horizonte aplicable.
- Sensibilidad.
- Condiciones de validez.
- Limitaciones.
- Responsable hipotético.
- Estado de aprobación del supuesto.

Distinguir variaciones relativas de cambios en puntos porcentuales.

Impedir tasas imposibles, denominadores inválidos, resultados negativos donde no procedan y combinaciones incompatibles.

Incluir escenarios de referencia, mejora y deterioro cuando sean adecuados al contrato.

No convertir una asociación estadística en una previsión causal.

Por ejemplo, la brecha observada entre retrasos y valoraciones no permite asegurar que reducir un determinado número de retrasos provocaría automáticamente una mejora proporcional de las valoraciones.

### Escenarios de flete previamente aprobados

Conservar la decisión D61:

- Referencia: multiplicador 1,00.
- Conservador: 0,98.
- Central: 0,95.
- Favorable: 0,90.

La sensibilidad adicional 1,05 sigue siendo ilustrativa y no constituye un escenario empresarial aprobado por el propietario.

Reutilizar los resultados financieros validados de la Fase 07, evitando duplicar su lógica.

La aprobación anterior no autoriza automáticamente esos multiplicadores para otros KPIs.

Para nuevos supuestos estratégicos, preparar propuestas justificadas y distinguir los escenarios puramente ilustrativos de los que requieran aprobación expresa del propietario.

No atribuir una aprobación al propietario que no se haya producido.

Si el contrato requiere una aprobación antes de ejecutar un escenario, solicitarla. Continuar con el trabajo no bloqueado cuando sea posible.

## 13. KPI-37 — Avance de iniciativas

Implementar el último contrato pendiente del catálogo.

Definición original:

Proporción de acciones aprobadas revisables al corte que cuentan con línea base y evidencia verificadas a la fecha de revisión.

El denominador corresponde a las acciones aprobadas revisables en la fecha considerada.

El numerador corresponde a las acciones de ese denominador que satisfacen los requisitos de evidencia y seguimiento.

Mantener la clasificación contractual REQUIERE_DATOS_EXTERNOS.

La ausencia de una cartera activa y aprobada debe producir N/D, no 0 % ni 100 %.

Las recomendaciones generadas durante esta fase son propuestas, no acciones aprobadas o ejecutadas por Olist.

La aprobación metodológica del propietario del proyecto no equivale a aprobación empresarial por Olist.

No contabilizar escenarios hipotéticos como revisiones ejecutadas.

Implementar el contrato TK-37 y los casos límite pertinentes, incluyendo:

- Ausencia de cartera aprobada.
- Dos propuestas sin aprobación.
- Acciones todavía no revisables.
- Acciones revisables con evidencia incompleta.
- Acciones revisables con evidencia válida.
- Identificadores duplicados.
- Fechas de corte.
- Denominador cero.

Se permite utilizar fixtures artificiales exclusivamente para comprobar el funcionamiento del contrato.

No publicar resultados empresariales sintéticos.

## 14. Separación entre resultados observados, hipótesis y decisiones

Mantener una clasificación explícita en todas las tablas, informes y visualizaciones:

1. Resultado observado y validado.
2. Asociación estadística.
3. Hipótesis empresarial.
4. Escenario hipotético.
5. Recomendación.
6. Iniciativa pendiente de aprobación.
7. Resultado real de implantación, únicamente si existe evidencia.
8. Métrica no disponible.

No inferir:

- Ingresos reales de Olist a partir del GMV.
- Beneficios o márgenes.
- Costes operativos a partir del flete.
- ROI comercial sin inversión y beneficio incremental.
- CAC o ROAS sin fuentes suficientes.
- Cuota de mercado sin denominador externo.
- Reducciones causales de retrasos o insatisfacción.
- Crecimiento garantizado.
- Presupuestos o ahorros reales.

Identificar qué fuentes adicionales permitirían validar cada propuesta.

## 15. Arquitectura y preparación para Streamlit

Mantener la arquitectura técnica existente.

M12 debe consumir principalmente resultados, hallazgos y métricas versionados de M01–M11.

No crear un nuevo pipeline de datos ni nuevas vistas de PostgreSQL únicamente para duplicar resultados existentes.

Cualquier nueva consulta necesaria deberá justificarse y ejecutarse mediante acceso analítico de solo lectura.

Crear una estructura reutilizable para la futura página Business Strategy de Streamlit.

Separar:

- Fuentes analíticas.
- Registro de hallazgos.
- Reglas de priorización.
- Supuestos de escenarios.
- Motor de cálculo.
- Registro de iniciativas.
- Resultados.
- Presentación.

Evitar codificar manualmente cifras que puedan recuperarse de las evidencias versionadas.

No desarrollar todavía la interfaz definitiva de Streamlit ni Power BI.

## 16. Entregables estratégicos obligatorios

Entregar, como mínimo:

- Informe ejecutivo integral de consultoría.
- Diagnóstico empresarial transversal.
- Informe técnico de Business Strategy.
- Registro estructurado de iniciativas.
- Matriz de impacto-esfuerzo.
- Rúbricas de priorización.
- Análisis de sensibilidad de prioridades.
- Roadmap a 30/90/180 días.
- Registro de supuestos.
- Tablas y visualizaciones de escenarios.
- Fichas de seguimiento de iniciativas.
- Implementación y pruebas de KPI-37.
- Registro de necesidades de datos adicionales.
- Matriz de trazabilidad de hallazgos a acciones.
- Informe de pruebas.
- Matriz de aceptación.
- Guía de ejecución local.
- Guía de integración segura.
- Guía de aprendizaje y defensa técnica.

Los informes deben explicar no solo qué recomendamos, sino por qué, con qué evidencia, bajo qué incertidumbre y cómo podría comprobarse su eficacia.

Incluir propuestas de evaluación mediante pilotos y diseños de validación adecuados, sin afirmar que se han ejecutado.

Mantener los informes en español y las convenciones de código, rutas técnicas y README en inglés.

## 17. Pruebas y auditoría independiente

Diseñar y ejecutar los controles contractuales y adicionales necesarios para M12.

Comprobar:

- Identidad y trazabilidad de los hallazgos originales.
- Correspondencia de líneas base con evidencias verificadas.
- Identificadores únicos.
- Integridad referencial entre iniciativas, hallazgos y KPIs.
- Validez de rúbricas y puntuaciones.
- Coherencia de la clasificación estratégica.
- Coherencia temporal y dependencias del roadmap.
- Fórmulas y límites de escenarios.
- Consistencia de numeradores y denominadores.
- Tratamiento correcto de N/D.
- Cumplimiento de TK-37.
- Reproducibilidad de resultados.
- Ausencia de afirmaciones empresariales sin evidencia.

Crear un contraste independiente que recupere las líneas base directamente de las evidencias históricas y recalcule los escenarios mediante una implementación alternativa.

No limitarse a invocar nuevamente la función original y declarar que existe una validación independiente.

Ejecutar dos veces M12 y verificar la reproducibilidad completa de sus salidas.

Mantener la regla D47 de equivalencia de píxeles RGBA para gráficos entre plataformas.

No introducir nuevas tolerancias sin justificación y aprobación cuando corresponda.

## 18. Regresión histórica

Repetir la regresión de las fases 01 a 07.

Verificar:

- 21 pruebas unitarias históricas.
- 98 controles analíticos acumulados.
- 118 salidas analíticas anteriores.
- 19 evidencias históricas byte a byte.
- 37 huellas lógicas de PostgreSQL.
- Reconciliación económica histórica.
- Invariancia de PostgreSQL antes y después de M12.

Mantener la excepción D59 dentro de su alcance autorizado y preservar el resultado estricto FAIL.

Reutilizar los verificadores históricos introducidos en la Fase 07 cuando corresponda, ampliándolos de manera compatible para incorporar dicha fase a la regresión.

No modificar evidencias históricas para conseguir coincidencias.

No declarar ejecutadas en Windows pruebas que solamente se hayan realizado en Linux.

## 19. Documentación y continuidad

Actualizar los documentos correspondientes:

- README.md.
- PROJECT_STATUS.md.
- CHANGELOG.md.
- DECISION_LOG.md.
- ISSUES_LOG.md.
- DATA_DICTIONARY.md.
- KPI_CATALOG.md.
- VALIDATION_LOG.md.
- LIMITATIONS.md.
- FINDINGS.md.
- TODO.md.
- HANDOFF.md.
- THIRD_PARTY_NOTICES.md.

Preservar íntegramente el historial.

No reutilizar identificadores de incidencias o decisiones.

Diferenciar las decisiones aprobadas por el propietario de las decisiones metodológicas tomadas durante el desarrollo.

Documentar cualquier divergencia respecto al contrato original.

Mantener PROJECT_MASTER.md inalterado.

La cobertura objetivo al finalizar será:

- 12/12 módulos analíticos.
- 49/49 KPIs cubiertos, incluidos N/D.
- 32/32 preguntas empresariales cubiertas.

Estas cifras no implican que todas las preguntas tengan resultados empíricos completos ni que todos los KPIs sean calculables. Mantener visible la salvedad M05-Q03.

## 20. Snapshot e integración de v0.8

Entregar:

**Olist_Business_Analytics_360_v0.8.zip**

Será una candidata pendiente de auditoría independiente.

Incluir:

- Raíz única del repositorio.
- Manifiesto SHA-256 completo.
- SHA-256 externo.
- Inventario de archivos.
- Delta contra nuestra v0.7_VALIDATED.
- Manifiesto histórico de la base.
- Verificador de la nueva versión.
- Integrador seguro.
- Preflight sin escrituras.
- Aplicación explícita.
- Detección de conflictos.
- Preservación de archivos locales ignorados.
- Compatibilidad con core.autocrlf=true.
- Verificación exacta de blobs Git.
- Pruebas de idempotencia.
- Compatibilidad UTF-8 BOM, LF y CRLF.

Mantener la convención see_verified_archive para evitar referencias circulares cuando corresponda.

### Advertencia sobre los límites de empaquetado

La v0.7_VALIDATED ha superado correctamente el verificador con 519 entradas totales, frente al límite de 560.

El margen disponible es de 41 entradas.

Revisar el límite de entradas, el tamaño individual y el tamaño descomprimido total en función del crecimiento real de v0.8.

Mantener límites finitos, seguros y justificados.

Preferir snapshots candidatos sin entradas redundantes de directorios, pero garantizar que nuestra posterior exportación mediante git archive también pueda verificarse correctamente.

Probar el empaquetado con el número real de archivos y directorios y contemplar un margen razonable para las futuras evidencias independientes del propietario.

No desactivar las protecciones de seguridad.

No realizar commits, publicar etiquetas ni modificar nuestro repositorio remoto en nombre del propietario.

Nosotros realizaremos posteriormente la auditoría, integración definitiva, commit, publicación y exportación de v0.8_VALIDATED.

## 21. Limitaciones que deben permanecer abiertas

Conservar explícitamente:

- M05-Q03.
- P05-04 y P05-07 parciales.
- Revisión humana de comentarios pendiente.
- Kappa de Cohen aplicado pendiente.
- Aprobación de difusión pendiente.
- Excepción histórica I40/D59.
- FAIL binario original.
- CAC, ROAS y cuota de mercado no estimables.
- ROI comercial, beneficio, margen, comisiones y devoluciones no estimables mientras falten fuentes.
- KPI-37 sin resultado empresarial real mientras no exista cartera aprobada y revisable.
- Limitaciones causales de los análisis observacionales.
- ACL de secretos locales pendientes.
- Revisión del perfil de seguridad de Docker.
- Instalación nativa de PostgreSQL en Windows no probada.
- Flujo específico de PowerShell no probado independientemente por el propietario.
- Privacidad, licencia y publicación pública.

No utilizar los comentarios reales pendientes de revisión para justificar nuevas conclusiones temáticas.

No introducir datos sintéticos como evidencia empresarial.

## 22. Condiciones de aceptación y cierre

Preparar una matriz de aceptación de Fase 08 con criterios explícitos para:

- Integridad de la línea base.
- Diagnóstico empresarial transversal.
- Trazabilidad de las iniciativas.
- Priorización impacto-esfuerzo.
- Roadmap estratégico.
- Escenarios y sensibilidad.
- KPI-37 y tratamiento de N/D.
- Pruebas y reproducibilidad.
- Regresión histórica.
- Integridad de PostgreSQL.
- Documentación.
- Empaquetado e integración.

Distinguir PASS, FAIL, PARCIAL, BLOCKED y NOT_RUN.

Entregar un resumen final que incluya:

- Preguntas empresariales implementadas.
- KPIs nuevos y reutilizados.
- KPIs no disponibles.
- Número de iniciativas estratégicas justificadas.
- Principales oportunidades y riesgos.
- Prioridades a 30, 90 y 180 días.
- Escenarios desarrollados.
- Supuestos aprobados y no aprobados.
- Resultados de sensibilidad.
- Controles ejecutados.
- Salidas reproducibles.
- Regresiones históricas.
- Nuevas incidencias y decisiones.
- Archivos nuevos, modificados y eliminados.
- Número de archivos y hashes.
- SHA-256 externo del snapshot.
- Instrucciones exactas para nuestra auditoría independiente en Windows.

Si algún requisito esencial no puede completarse, documentar la causa, evidencia, impacto y alternativas. No ocultar bloqueos ni declarar aprobaciones inexistentes.

**Queda autorizada la ejecución completa de la Fase 08 — Business Strategy.**

Trabaja directamente sobre nuestra v0.7_VALIDATED.

Preserva todas las fases anteriores y detente después de entregar la v0.8 candidata.

No iniciar la Fase 09 de Streamlit, la Fase 10 de Power BI ni ninguna fase posterior sin una nueva autorización expresa del propietario.