# Informe de pruebas · Fase 02

**Entorno, 28/11/2026:** Linux, Python 3.12.14, pandas 2.2.3, NumPy 2.3.5, Matplotlib 3.10.8, Graphviz 2.42.4 y Git 2.56.1. Para la observación de obsolescencia también Python 3.13.5. Los comandos se ejecutan desde el repositorio recuperado y las rutas de ZIP se adaptan a la copia local.

| Control | Estado | Resultado |
|---|---|---|
| T02-01, integridad | PASSED | ZIP v0.1 con CRC, 52 archivos y 51 miembros del manifiesto verificados. Fuente exacta, CRC, 11 CSV y cuatro PDF, todos con hashes iguales. Maestro y encargo conservados. [JSON](baseline_verification.json) |
| T02-02, regresión v0.1 | PASSED | Nueve unitarias, invariantes, cálculo independiente CSV/Decimal y corrida completa. 11 tablas, 1.559.764 registros, 70 columnas, 479 comprobaciones. Coincidencia byte a byte de 20 outputs, PNG incluido. [Salida](phase01_regression.txt) |
| T02-03, contratos | PASSED | 11 orígenes, 70 mapeos, 41 objetos y 171 campos derivados, FK/tipos y referencias. 49 KPIs, 32 preguntas, I01–I15, 16 páginas, 73 pruebas tabuladas. Seis diagramas con SVG reproducido. [Salida](design_validation.txt) |
| T02-04, comprobaciones controladas | PASSED | Once comprobaciones aisladas de importes, NULL/cero, fan-out, fechas, empate geo/reseñas, horizontes, censura, privacidad y espacios. Los diagnósticos reales usados para referencias fueron contrastados con evidencia v0.1. |
| Política Git y restauración | PASSED | Índice y checkout temporales con autocrlf true en Linux. Bytes recuperados idénticos a los empaquetados. Archivo v0.2 reabierto, SHA por archivo, diff frente a v0.1 y validadores desde recuperación. |
| Aviso de Python | PASSED | Se reprodujo aisladamente el aviso de PurePath.is_reserved en 3.13.5, programado para retirarse en 3.15. No se modificó auditor ni se ejecutó regresión completa con 3.13. |
| Windows real y verificaciones operativas | NOT_RUN | El entorno fue Linux. T03/TK/T09/T10/T11 conservan estado NOT_RUN. No se arrancó PostgreSQL, Docker ni Streamlit. |
| Identidad v0.1 privada remota | NOT_RUN | Uso de snapshot local aprobado, commit del ZIP documentado. GitHub privado bajo gestión del propietario. |

## Comandos de reproducción

```bash
python scripts/phase02/verify_baseline.py --snapshot ../Olist_Business_Analytics_360_v0.1.zip --raw ../Proyecto1.zip --master PROJECT_MASTER.md
python -m unittest discover -s tests -v
python scripts/phase01/verify_evidence.py reports/phase01
python scripts/phase01/independent_crosscheck.py --zip ../Proyecto1.zip --evidence reports/phase01
python scripts/phase01/audit.py --zip ../Proyecto1.zip --out .audit/phase02-regression
python scripts/phase01/verify_evidence.py .audit/phase02-regression --compare reports/phase01 --check-chart
python scripts/phase02/validate_design.py --render-check
python scripts/phase02/verify_snapshot.py ../Olist_Business_Analytics_360_v0.2.zip
python3.13 -Wdefault -c 'from pathlib import PureWindowsPath; print(PureWindowsPath("CON").is_reserved())'
```

La verificación de los SVG requiere un Graphviz igual para comparar bytes. El validador básico admite otra versión o ausencia de Graphviz sin solicitar render. Los comandos PowerShell están en el [README](../../README.md).

## Incidencias de ejecución

El binding de Python para Graphviz no estaba instalado. Se escribieron archivos DOT y se empleó el binario dot disponible, con seis salidas SVG coherentes y revisión visual del modelo. La primera validación detectó una coma sin citar en el CSV de páginas. Se corrigió la celda y se repitió la validación. La revisión del índice detectó una marca de espacio final y que los dos logs TXT no estaban cubiertos explícitamente por LF. Se ajustaron los atributos y el documento y se repitió el checkout. La obsolescencia de Python no cambia resultados de la versión 3.12 reproducida. El alcance no incluye migraciones ni cálculo final de KPIs.

La [matriz completa](../../docs/phase02/contracts/tests.csv) distingue controles pasados y pruebas futuras. En la línea base se conservan sus observaciones de calidad y denominadores.
