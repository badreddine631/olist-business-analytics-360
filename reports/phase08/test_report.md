# Informe de pruebas de la Fase 08

## Entorno

Linux x64 con Python 3.12.16 y PostgreSQL nativo 17.12. La fuente original verificó SHA-256, CRC y 1.559.764 filas en 11 tablas con 70 columnas. Se instaló PostgreSQL en un clúster aislado, escucha TCP loopback 55439 y autenticación local trust solo en ese ensayo. Se aplicaron las migraciones 03.1 y se reutilizaron los roles existentes. El acceso a M01–M11 fue analítico de lectura. Para comprobar huellas e importes se usó el perfil de verificación. M12 ejecutó sobre evidencias agregadas verificadas y sin conexión al servidor. En el arranque de la auditoría histórica se invocó Fase 01 como módulo, lo que no resolvió sus importaciones hermanas. Se siguió la invocación por ruta del script, se reanudó PostgreSQL y todas las comprobaciones se repitieron. Las capturas de la misma instalación antes y después resultaron iguales incluido run_id.

## Registros ejecutados

| Alcance | Resultado real | Registro |
|---|---|---|
| Baseline v0.7_VALIDATED | PASS. Hash, Git comment, 472 archivos, 471 huellas de fichero, 47 directorios y 519 entradas. | integration_checks.txt |
| Fase 01 | PASS. 479 controles, con 118 detecciones históricas; 19 evidencias no gráficas byte a byte; contraste CSV/Decimal exacto. | historical_execution.txt |
| Fase 02 y unit tests | PASS. 41 objetos, 171 campos, 49 KPIs, 32 preguntas, 6 diagramas; 21/21 unit tests. | historical_execution.txt |
| Fases 04–07 | PASS. 26 + 26 + 22 + 24 controles con contrastes independientes sobre CSV. En Linux, 43 + 26 + 22 + 27 = 118 salidas anteriores byte a byte. | historical_execution.txt y historical_reproduction.json |
| Evidencia independiente histórica del propietario | Conservada con el manifiesto original. Los resultados cruzados aceptados siguen siendo 82 byte a byte, 35 figuras RGBA y una equivalencia D59. El FAIL binario original se conserva. | ../phase07/windows_independent_validation.md y ../phase06/windows_cross_platform_reproducibility.json |
| Invariancia de PostgreSQL | PASS. Release, regla, 37 huellas e importes coinciden con la historia y antes/después, incluido run_id dentro de esta instalación. | release_invariance.json |
| Contratos M12 | PASS 27/27. Incluyen 15 casos de TK-37, 5 controles adicionales del cálculo y reglas, y 7 controles de publicación. | contract_tests.json |
| Contraste independiente M12 | PASS. 20 filas de 11 módulos, 103 celdas, 48 variantes de prioridad y 22 registros de escenario verificados sin tolerancias nuevas. | crosscheck.json |
| Dos ejecuciones M12 | PASS. 10 CSV, 3 PNG y 3 JSON, los 16 byte a byte. | reproducibility.json |
| Integración, bloqueos y límites | PASS con Git aislado y core.autocrlf=true. Se comprobó divergencia en árbol e índice, repetición, preservación de archivo ignorado, BOM y LF/CRLF, blobs y exportación desde el índice. | integration_checks.txt |
| Windows v0.8, ACL y revisión de seguridad Docker | NOT_RUN en este trabajo. | ../../docs/phase08/LOCAL_RUN.md y ../../docs/phase08/INTEGRATION.md |
| KPI-37 real | BLOCKED por ausencia de cartera aprobada. El contrato de cálculo y sus estados han pasado las pruebas. | metrics.json |
| Revisión humana y Kappa M05-Q03 | PARCIAL histórica. | ../phase05/acceptance.json |

La reproducción usa la misma configuración y no requiere entradas artificiales. Se aplicó la excepción D59 solo a sus archivos y columnas históricos cuando correspondía. La reproducción de Fase 08 permite la equivalencia por píxeles RGBA según D47; en ambas ejecuciones Linux coincidieron los bytes. Los fixtures se usan únicamente en las comprobaciones. Los casos de Docker y PowerShell se dejan para la ruta independiente del propietario. Véase la [matriz de aceptación](acceptance.json).

La publicación de resultados se revisó para que todas las iniciativas aparezcan como propuestas, todas las simulaciones como ejercicios con sus estados de aprobación y ningún dato financiero de implantación como resultado observado. Se inspeccionaron los tres gráficos y sus tablas correspondientes.
