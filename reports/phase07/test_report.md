# Informe de pruebas de la Fase 07

## Entorno ensayado

Python 3.12.16 y PostgreSQL nativo 17.12 en Linux, sobre instalación aislada y puerto loopback 55439. Las migraciones originales cargaron 1.559.764 filas de 11 tablas con 70 columnas desde el ZIP de SHA-256 documentado. La release y la versión de reglas 03.1 son las históricas. Se utilizó autenticación local trust exclusivamente en el clúster aislado, con escucha TCP en loopback. Las consultas de la Fase 07 usaron un usuario limitado que hereda olist_analyst, tiene permiso de lectura sobre consume.release_status y carece de uso de staging. Los pasos de validación de huellas usaron un perfil local de auditoría. La instalación exigió resolver la disponibilidad del paquete 17.12 en el entorno. Se extrajeron los paquetes Debian a un directorio temporal y se ejecutaron los binarios exactos. El entorno de ejecución y las credenciales se mantienen fuera del ZIP.

## Resultados

| Control | Resultado | Evidencia |
|---|---|---|
| Fase 01 | PASS. CRC y SHA del archivo, 479 comprobaciones y 19 evidencias no gráficas byte a byte; conciliación directa CSV/Decimal. | historical_execution.txt |
| Fase 02 | PASS. 41 objetos, 171 campos derivados, 49 KPIs, 32 preguntas, 6 diagramas. | historical_execution.txt |
| Pruebas unitarias históricas | PASS 21/21. | historical_execution.txt |
| Fase 03 | PASS. 37 huellas, release, versión y economía esperadas. La instalación nueva tiene su propio run_id. Antes y después coinciden en todos los campos. | release_invariance.json |
| Fases 04, 05 y 06 | PASS 26 + 26 + 22 controles, incluidos contrastes CSV de las tres fases. Las 43 + 26 + 22 salidas coinciden byte a byte en Linux. | historical_execution.txt, historical_reproduction.json |
| Fase 07, contratos y coherencia de salidas | PASS 24/24. Incluye seis gráficos PNG válidos, población y evidencia de gráficos de conciliación, cuotas e intervalos. | contract_tests.json |
| Fase 07, contraste independiente | PASS. 99.441 pedidos verificados, 132 cortes financieros, 11 celdas método y 53 celdas cuotas, cero tolerancia en céntimos. La alternativa estadística usa 2.400 réplicas Poisson y QR con FWL/CR1. | crosscheck.json |
| Reproducción Fase 07 | PASS. 19 tablas, 6 figuras, métricas y contexto. Las 27 salidas son idénticas byte a byte. | reproducibility.json |
| ZIP e integración | PASS. CRC, rutas seguras, límites, delta completo, conflictos de índice y trabajo, protección de información local, segunda aplicación, BOM y LF/CRLF, blobs y exportación con entradas de directorio bajo core.autocrlf=true. | integration_checks.txt |
| Windows Fase 07 | NOT_RUN. Ruedas binarias Python 3.12 Windows x64 disponibles para 18 paquetes. Pendientes instalación, ejecución de los comandos y comparación Windows/Linux. | ../../docs/phase07/LOCAL_RUN.md |
| ACL y perfil de Docker | NOT_RUN en este trabajo. Cuestiones históricas pendientes de revisión local. | ../../LIMITATIONS.md |
| Comentarios M05-Q03 | PARTIAL histórico. Revisión humana, Kappa y aprobación de difusión pendientes. | ../phase05/acceptance.json |
| Comparación estricta de I40 | FAIL histórico del propietario, con D59 concentrada en cuatro columnas de la evidencia geográfica. | ../phase06/windows_cross_platform_reproducibility.json |

Las ejecuciones finales tardaron 97,898 y 103,216 s. Los tiempos dependen del entorno de ensayo. Se guardan fuera del conjunto reproducible. Una tolerancia equivalente a medio decimal de publicación se usa para contrastar el estimador independiente con la representación de seis decimales. Se exige igualdad de bytes en nuevas tablas entre ejecuciones y se admite igualdad RGBA en figuras según D47. El intervalo de la alternativa Poisson queda próximo al del bootstrap original dentro de la diferencia predefinida de 0,02 puntos. Esa comprobación usa métodos diferentes. No cambia la regla de reproducción de archivos. Los controles de las Fases 04–06 incluyen el criterio operativo de cada módulo; los casos operativos históricos de Docker, backup y ACL de Windows conservan la evidencia y el estado de su auditoría anterior.

Los estados y artefactos se recogen en la [matriz de aceptación](acceptance.json). El encargo y el repositorio completo siguen sujetos a auditoría independiente del propietario.
