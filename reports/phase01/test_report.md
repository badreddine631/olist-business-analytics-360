# Informe de pruebas · Fase 01

**Fecha:** 28/11/2026. **Entorno:** Linux, Python 3.12.14, Pandas 2.2.3, NumPy 2.3.5, Matplotlib 3.10.8 y Git 2.56.1. Los resultados de abajo corresponden a la revisión empaquetada salvo donde se indica.

## Comandos reproducibles

Desde la raíz del repositorio, con el ZIP original al lado. Ajustar el nombre si se guardó con `(1)`.

```bash
python -m unittest discover -s tests -v
python scripts/phase01/audit.py --zip ../Proyecto1.zip --out .audit/final01
python scripts/phase01/audit.py --zip ../Proyecto1.zip --out .audit/final02
python scripts/phase01/verify_evidence.py .audit/final02 --compare .audit/final01 --check-chart
python scripts/phase01/verify_evidence.py .audit/final02 --compare reports/phase01 --check-chart
python scripts/phase01/independent_crosscheck.py --zip ../Proyecto1.zip --evidence reports/phase01
```

El [README](../../README.md) incluye PowerShell y comparación sin bytes del PNG cuando la pila de gráficos es distinta.

| Control | Estado de ejecución | Salida o comprobación |
|---|---|---|
| Pruebas unitarias | PASSED | 9 tests. Extracción byte a byte, rutas inseguras, colisión por mayúsculas, BOM, literalización de datos, filas multilínea, ancho incorrecto, claves incompletas, céntimos y geografía. |
| Corrida final 1 | PASSED | 50,200 s. Salida 0. CRC validado, 11 tablas, 1.559.764 registros, 70 columnas, 13 relaciones y 479 checks. |
| Corrida final 2 | PASSED | 56,067 s. Salida 0. Mismas cantidades, mismos bytes con revisión del contenido. |
| Invariantes y reproducción final | PASSED | `Evidence invariants PASSED (11 tables, 70 columns, 479 checks)` y `Byte-for-byte reproduction PASSED (20 evidence files)`. Incluye 18 CSV, JSON y PNG. |
| Cálculo independiente | PASSED | Implementación separada con CSV y Decimal reprodujo discrepancias, fan-out, cobertura mensual de 99.441 compras y estimaciones a medianoche. |
| Adjuntos inmutables | PASSED | `cmp` devolvió 0 para maestro y encargo. El SHA-256 del ZIP de entrada coincidió antes y después de las corridas. |
| PDF de investigación | PASSED | PDF A4 de dos páginas, reabierto y renderizado con Poppler, con revisión visual. |
| Recuperación del snapshot | PASSED | ZIP generado desde la etiqueta local v0.1. CRC, inventario, contenido, referencias y SHA-256 por archivo contrastados después de reabrir y extraer. |
| PowerShell en Windows | NOT_RUN | Entorno de cierre Linux. Verificación del propietario pendiente. |
| Identidad de bytes con el editor | NOT_RUN | No se dispuso de hash o manifiesto autenticado. La verificación documental por las fichas y sus PDF sí se hizo. |

Durante la preparación, una comparación entre revisiones distintas del auditor detectó cambios de cinco archivos debido a comprobaciones adicionales para envío y frecuencia de puntuaciones. Se repitieron ambas corridas de la misma revisión final en directorios nuevos y coincidieron. El primer exportador PDF tuvo un fallo porque el formato de XeLaTeX no estaba instalado. Se generó y verificó la versión final con ReportLab y Poppler. El comando de cronometraje externo no estaba instalado y se usó el temporizador de Bash en las corridas registradas.

De los 479 checks de datos, **118** detectaron casos, **331** quedaron sin casos y **30** carecían de población elegible. Los 118 incluyen observaciones esperables, análisis estadísticos y reglas diagnósticas que pueden solaparse. Cada check conserva numerador, denominador y tipo en [quality_checks.csv](quality_checks.csv). Sus estados describen los registros.
