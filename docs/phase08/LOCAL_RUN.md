# Ejecución y auditoría local de la Fase 08

Use un checkout integrado mediante la [guía de integración](INTEGRATION.md). Requiere Python 3.12. La Fase 08 lee evidencias versionadas y no abre conexiones de PostgreSQL. La regresión de fases anteriores sí requiere la release 03.1 de PostgreSQL 17.12 y el ZIP original. Use el mismo rol de lectura de la [guía de Fase 07](../phase07/LOCAL_RUN.md). Windows puede reutilizar la vía ya auditada mediante Docker Desktop y WSL 2, puerto 15432 en loopback. Ejecute todos los comandos desde la raíz del proyecto.

## M12 en Git Bash

```bash
py -3.12 -m venv .venv
pyexe=./.venv/Scripts/python.exe
"$pyexe" -m pip install -r requirements-phase07.txt
mkdir -p .audit
"$pyexe" -m scripts.phase08 --out .audit/p08
"$pyexe" -m scripts.phase08 --out .audit/p08_repeat
"$pyexe" -m scripts.phase08.verify_outputs .audit/p08 .audit/p08_repeat --out .audit/p08_reproducibility.json
"$pyexe" -m scripts.phase08.verify_outputs reports/phase08 .audit/p08 --out .audit/p08_cross_platform.json
"$pyexe" -m scripts.phase08.test_contracts --evidence .audit/p08 --out .audit/p08_contracts.json
"$pyexe" -m scripts.phase08.crosscheck --evidence .audit/p08 --out .audit/p08_crosscheck.json
```

## M12 en PowerShell

```powershell
py -3.12 -m venv .venv
$pyexe='./.venv/Scripts/python.exe'
& $pyexe -m pip install -r requirements-phase07.txt
New-Item -ItemType Directory -Force .audit | Out-Null
& $pyexe -m scripts.phase08 --out .audit/p08
& $pyexe -m scripts.phase08 --out .audit/p08_repeat
& $pyexe -m scripts.phase08.verify_outputs .audit/p08 .audit/p08_repeat --out .audit/p08_reproducibility.json
& $pyexe -m scripts.phase08.verify_outputs reports/phase08 .audit/p08 --out .audit/p08_cross_platform.json
& $pyexe -m scripts.phase08.test_contracts --evidence .audit/p08 --out .audit/p08_contracts.json
& $pyexe -m scripts.phase08.crosscheck --evidence .audit/p08 --out .audit/p08_crosscheck.json
```

Linux usa python3.12 -m venv y .venv/bin/python. Revise las 16 salidas, el estado de cada uno de los 27 controles y el contraste de 20 observaciones, 103 celdas, 48 celdas de sensibilidad y los 22 registros de escenarios. La condición de comparación es la igualdad de bytes de CSV y JSON. Las figuras admiten igualdad de píxeles RGBA según D47. Cualquier divergencia inesperada debe investigarse preservando ambas copias. D59 solo aplica al archivo geográfico histórico y a las columnas aprobadas.

## Regresión completa de fases 01–07

Use Proyecto1.zip exacto, SHA-256 3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057. Si el servidor activo no aloja la release correcta, siga la [instalación aislada de Fase 03](../phase03/INSTALLATION.md). Capture la release y sus huellas antes y después de M12 siguiendo el perfil de verificación descrito en la [guía de Fase 07](../phase07/LOCAL_RUN.md). El rol de consulta analítica se usa en los comandos de módulos. El perfil de verificación se usa solo para verificar la release.

En Git Bash:

```bash
docker compose up -d db
docker compose ps
export OLIST_PG_HOST=127.0.0.1 OLIST_PG_PORT=15432 OLIST_PG_DATABASE=olist
export OLIST_PG_USER=olist_phase04 OLIST_PG_PASSWORD_FILE=.secrets/analyst.txt
export OLIST_RAW_ZIP='../Proyecto1.zip'
sha256sum "$OLIST_RAW_ZIP"
mkdir -p .audit
"$pyexe" -m unittest discover -s tests
"$pyexe" -m scripts.phase02.validate_design
"$pyexe" scripts/phase01/audit.py --zip "$OLIST_RAW_ZIP" --out .audit/p01
"$pyexe" scripts/phase01/independent_crosscheck.py --zip "$OLIST_RAW_ZIP" --evidence .audit/p01
"$pyexe" scripts/phase01/verify_evidence.py reports/phase01 --compare .audit/p01
"$pyexe" -m scripts.phase04 --out .audit/p04
"$pyexe" -m scripts.phase04.test_contracts --out .audit/p04/contract_tests.json
"$pyexe" -m scripts.phase04.crosscheck --zip "$OLIST_RAW_ZIP" --out .audit/p04/crosscheck.json
"$pyexe" -m scripts.phase05 --out .audit/p05
"$pyexe" -m scripts.phase05.test_contracts --out .audit/p05/contract_tests.json
"$pyexe" -m scripts.phase05.crosscheck --zip "$OLIST_RAW_ZIP" --out .audit/p05/crosscheck.json
"$pyexe" -m scripts.phase06 --zip "$OLIST_RAW_ZIP" --out .audit/p06
"$pyexe" -m scripts.phase06.test_contracts --out .audit/p06/contract_tests.json
"$pyexe" -m scripts.phase06.crosscheck --zip "$OLIST_RAW_ZIP" --out .audit/p06/crosscheck.json
"$pyexe" -m scripts.phase07 --out .audit/p07
"$pyexe" -m scripts.phase07.test_contracts --evidence .audit/p07 --out .audit/p07/contract_tests.json
"$pyexe" -m scripts.phase07.crosscheck --zip "$OLIST_RAW_ZIP" --evidence .audit/p07 --out .audit/p07/crosscheck.json
"$pyexe" -m scripts.phase08.historical .audit --out .audit/p08_historical_reproduction.json
```

En PowerShell:

```powershell
docker compose up -d db
docker compose ps
$env:OLIST_PG_HOST='127.0.0.1'
$env:OLIST_PG_PORT='15432'
$env:OLIST_PG_DATABASE='olist'
$env:OLIST_PG_USER='olist_phase04'
$env:OLIST_PG_PASSWORD_FILE='.secrets/analyst.txt'
$env:OLIST_RAW_ZIP='../Proyecto1.zip'
Get-FileHash -Algorithm SHA256 $env:OLIST_RAW_ZIP
New-Item -ItemType Directory -Force .audit | Out-Null
& $pyexe -m unittest discover -s tests
& $pyexe -m scripts.phase02.validate_design
& $pyexe scripts/phase01/audit.py --zip $env:OLIST_RAW_ZIP --out .audit/p01
& $pyexe scripts/phase01/independent_crosscheck.py --zip $env:OLIST_RAW_ZIP --evidence .audit/p01
& $pyexe scripts/phase01/verify_evidence.py reports/phase01 --compare .audit/p01
& $pyexe -m scripts.phase04 --out .audit/p04
& $pyexe -m scripts.phase04.test_contracts --out .audit/p04/contract_tests.json
& $pyexe -m scripts.phase04.crosscheck --zip $env:OLIST_RAW_ZIP --out .audit/p04/crosscheck.json
& $pyexe -m scripts.phase05 --out .audit/p05
& $pyexe -m scripts.phase05.test_contracts --out .audit/p05/contract_tests.json
& $pyexe -m scripts.phase05.crosscheck --zip $env:OLIST_RAW_ZIP --out .audit/p05/crosscheck.json
& $pyexe -m scripts.phase06 --zip $env:OLIST_RAW_ZIP --out .audit/p06
& $pyexe -m scripts.phase06.test_contracts --out .audit/p06/contract_tests.json
& $pyexe -m scripts.phase06.crosscheck --zip $env:OLIST_RAW_ZIP --out .audit/p06/crosscheck.json
& $pyexe -m scripts.phase07 --out .audit/p07
& $pyexe -m scripts.phase07.test_contracts --evidence .audit/p07 --out .audit/p07/contract_tests.json
& $pyexe -m scripts.phase07.crosscheck --zip $env:OLIST_RAW_ZIP --evidence .audit/p07 --out .audit/p07/crosscheck.json
& $pyexe -m scripts.phase08.historical .audit --out .audit/p08_historical_reproduction.json
```

La instalación local usa rutas de secretos propias, fuera del snapshot. La variante del comando desde el archivo de Fase 01 importa módulos hermanos. Compare 19 evidencias históricas, 21 pruebas unitarias, 98 controles, 118 salidas y 37 huellas PostgreSQL más conciliación. Anote los códigos de salida con sus evidencias. La Fase 08 se probó en Linux; los comandos de Windows corresponden a la auditoría independiente posterior de esta candidata.
