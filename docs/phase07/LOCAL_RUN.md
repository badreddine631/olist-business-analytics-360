# Ejecución local de la Fase 07

Requisitos: Python 3.12, PostgreSQL 17.12 y la release publicada por las migraciones 03.1. Use un checkout integrado mediante la [guía de integración](INTEGRATION.md). La ruta principal Windows reutiliza Docker Desktop y WSL 2 con escucha local en 127.0.0.1:15432. Véanse la [instalación de la Fase 03](../phase03/INSTALLATION.md), su [validación Windows](../../reports/phase03/windows_independent_validation.md), y la [guía de rol analítico](../phase06/LOCAL_RUN.md). Reutilice las credenciales locales con ACL y el rol analítico ya existente. Si la release activa coincide, no hace falta volver a cargar la fuente.

Antes de ejecutar, confirme el SHA-256 de Proyecto1.zip (3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057). Use la misma fuente para las validaciones independientes. En todos los comandos el directorio actual debe ser la raíz del proyecto. Si ya tiene un entorno virtual con Python 3.12, reutilícelo.

## Windows con Git Bash

```bash
docker compose up -d db
docker compose ps
py -3.12 -m venv .venv
pyexe=./.venv/Scripts/python.exe
"$pyexe" -m pip install -r requirements-phase07.txt
export OLIST_PG_HOST=127.0.0.1 OLIST_PG_PORT=15432 OLIST_PG_DATABASE=olist
export OLIST_PG_USER=olist_phase04 OLIST_PG_PASSWORD_FILE=.secrets/analyst.txt
export OLIST_RAW_ZIP='../Proyecto1.zip'
sha256sum "$OLIST_RAW_ZIP"
mkdir -p .audit
"$pyexe" -m scripts.phase07 --out .audit/p07 --performance
"$pyexe" -m scripts.phase07 --out .audit/p07_repeat
"$pyexe" -m scripts.phase04.reproduce .audit/p07 .audit/p07_repeat --out .audit/p07_reproduction.json
"$pyexe" -m scripts.phase07.crosscheck --zip "$OLIST_RAW_ZIP" --evidence .audit/p07 --out .audit/p07_crosscheck.json
"$pyexe" -m scripts.phase07.test_contracts --evidence .audit/p07 --out .audit/p07_contract_tests.json
"$pyexe" -m scripts.phase04.reproduce reports/phase07 .audit/p07 --out .audit/p07_cross_platform.json
"$pyexe" -m unittest discover -s tests
```

## Windows con PowerShell

```powershell
docker compose up -d db
docker compose ps
py -3.12 -m venv .venv
$pyexe='./.venv/Scripts/python.exe'
& $pyexe -m pip install -r requirements-phase07.txt
$env:OLIST_PG_HOST='127.0.0.1'
$env:OLIST_PG_PORT='15432'
$env:OLIST_PG_DATABASE='olist'
$env:OLIST_PG_USER='olist_phase04'
$env:OLIST_PG_PASSWORD_FILE='.secrets/analyst.txt'
$env:OLIST_RAW_ZIP='../Proyecto1.zip'
Get-FileHash -Algorithm SHA256 $env:OLIST_RAW_ZIP
New-Item -ItemType Directory -Force .audit | Out-Null
& $pyexe -m scripts.phase07 --out .audit/p07 --performance
& $pyexe -m scripts.phase07 --out .audit/p07_repeat
& $pyexe -m scripts.phase04.reproduce .audit/p07 .audit/p07_repeat --out .audit/p07_reproduction.json
& $pyexe -m scripts.phase07.crosscheck --zip $env:OLIST_RAW_ZIP --evidence .audit/p07 --out .audit/p07_crosscheck.json
& $pyexe -m scripts.phase07.test_contracts --evidence .audit/p07 --out .audit/p07_contract_tests.json
& $pyexe -m scripts.phase04.reproduce reports/phase07 .audit/p07 --out .audit/p07_cross_platform.json
& $pyexe -m unittest discover -s tests
```

## Linux y regresión histórica

Con un PostgreSQL local, configure las mismas variables con el puerto, base, roles y archivo de contraseña correspondientes. Cree un entorno virtual y sustituya el ejecutable Windows por .venv/bin/python. El ensayo se hizo en PostgreSQL nativo Linux. En una instalación nueva use las migraciones y carga documentadas en la Fase 03, nunca sobre la base de producción. Capture verify --fingerprint antes y después con un perfil que tenga permisos de auditoría sobre los objetos históricos, en una sesión distinta de la analítica. Compare las propiedades de release salvo run_id y el sufijo de empaquetado del servidor entre instalaciones. Compruebe 17.12 en ambos casos. El hash de release esperado es 48e813c021ad5813914b82a8f482bb772f2998e699ebbbb9f00bc0db6df845b5. En una misma instalación debe conservarse también run_id.

Verificación reproducible de PostgreSQL en una sesión de auditoría. Use la primera captura antes de la Fase 07 y la segunda tras sus pruebas. Seleccione vuestras credenciales de verificación de Fase 03 para ambos comandos. Después vuelva al rol analítico para el resto de verificaciones.

Git Bash

```bash
mkdir -p .audit
"$pyexe" -m scripts.phase03 verify --fingerprint > .audit/release-before.json
# Ejecutar la analítica con el rol de lectura y recuperar el perfil de auditoría.
"$pyexe" -m scripts.phase03 verify --fingerprint > .audit/release-after.json
"$pyexe" -m scripts.phase07.verify_release .audit/release-before.json .audit/release-after.json --out .audit/release-invariance.json
```

PowerShell

```powershell
New-Item -ItemType Directory -Force .audit | Out-Null
& $pyexe -m scripts.phase03 verify --fingerprint | Set-Content -Encoding utf8 .audit/release-before.json
# Ejecutar la analítica con el rol de lectura y recuperar el perfil de auditoría.
& $pyexe -m scripts.phase03 verify --fingerprint | Set-Content -Encoding utf8 .audit/release-after.json
& $pyexe -m scripts.phase07.verify_release .audit/release-before.json .audit/release-after.json --out .audit/release-invariance.json
```

Para las pruebas históricas, siga los comandos aprobados en las guías de fases [03](../phase03/INSTALLATION.md), [04](../phase04/LOCAL_RUN.md), [05](../phase05/LOCAL_RUN.md) y [06](../phase06/LOCAL_RUN.md). Utilice esta estructura para comparar después las 91 salidas con la regla histórica. En el siguiente bloque los comandos son compatibles con Git Bash. En PowerShell invoque cada línea con & $pyexe y sustituya "$OLIST_RAW_ZIP" por $env:OLIST_RAW_ZIP.

```bash
"$pyexe" -m scripts.phase01.audit --zip "$OLIST_RAW_ZIP" --out .audit/p01
"$pyexe" -m scripts.phase01.independent_crosscheck --zip "$OLIST_RAW_ZIP" --evidence .audit/p01
"$pyexe" -m scripts.phase01.verify_evidence reports/phase01 --compare .audit/p01
"$pyexe" -m scripts.phase02.validate_design
```


| Módulo de ejecución | Ruta de evidencia | Control adicional |
|---|---|---|
| Fase 01 | .audit/p01 | Validador de auditoría, contraste económico CSV y reproducción de 19 evidencias. |
| Fase 04 | .audit/p04 | contract_tests.json obtenido con scripts.phase04.test_contracts. |
| Fase 05 | .audit/p05 | contract_tests.json obtenido con scripts.phase05.test_contracts. |
| Fase 06 | .audit/p06 | contract_tests.json obtenido con scripts.phase06.test_contracts. |

```bash
python -m scripts.phase07.historical .audit --out .audit/p07_historical_reproduction.json
```

Compruebe JSON, estados y códigos de salida. D47 admite la igualdad RGBA. Para nuevas tablas de la Fase 07 hace falta igualdad de bytes. Un desacuerdo nuevo debe investigarse conservando las dos evidencias. El script histórico trata D59 solo en el archivo geográfico previsto y comprueba la aprobación del propietario y el FAIL estricto originales. Las instrucciones para Windows esperan su ejecución independiente. La disponibilidad de las ruedas Python 3.12 para Windows x64 se verificó en Linux.
