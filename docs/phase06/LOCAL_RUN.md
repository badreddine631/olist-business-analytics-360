# Ejecución local de la Fase 06

Partir del checkout privado e integrar primero la candidata según [INTEGRATION](INTEGRATION.md). Se mantiene la ruta Windows Docker Desktop y WSL 2 validada por el propietario para la Fase 03. Docker publica solo `127.0.0.1:15432 → 5432`. Si la release activa ya coincide, no repetir carga. La [guía de Fase 03](../../reports/phase03/windows_independent_validation.md) conserva evidencia de esa operación. Preparar Python 3.12 y disponer del ZIP original con SHA-256 `3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057`. Los nombres anotados en ejemplos son relativos al checkout.

En Git Bash

```bash
py -3.12 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements-phase06.txt
docker compose up -d db
docker compose ps
docker compose exec db psql -U olist_admin -d olist
```

En PowerShell

```powershell
py -3.12 -m venv .venv
& ./.venv/Scripts/python.exe -m pip install -r requirements-phase06.txt
docker compose up -d db
docker compose ps
docker compose exec db psql -U olist_admin -d olist
```

Sustituir servicio, usuario y base por los valores de vuestra configuración si difieren. Usar sesión admin únicamente para otorgar los permisos explícitos. Reutilizar vuestro login analítico validado olist_phase04. Si ya existe, omitir creación, GRANT y cambio de contraseña, y conservar su fichero de secreto local. La contraseña se introduce con `\password`. Guardarla como primera línea en `.secrets/analyst.txt` mediante editor local con acceso de la cuenta responsable, con ACL aplicadas por el propietario. Mantener este archivo y la fuente fuera del control de versiones.

```sql
CREATE ROLE olist_phase04 LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
GRANT olist_analyst TO olist_phase04;
GRANT USAGE ON SCHEMA consume TO olist_phase04;
GRANT SELECT ON consume.release_status TO olist_phase04;
\password olist_phase04
\q
```

Git Bash

```bash
export OLIST_PG_HOST=127.0.0.1 OLIST_PG_PORT=15432 OLIST_PG_DATABASE=olist
export OLIST_PG_USER=olist_phase04 OLIST_PG_PASSWORD_FILE=.secrets/analyst.txt
export OLIST_RAW_ZIP='../Proyecto1.zip'
./.venv/Scripts/python.exe -m scripts.phase06 --zip "$OLIST_RAW_ZIP" --out .audit/phase06 --performance
./.venv/Scripts/python.exe -m scripts.phase06.test_contracts --out .audit/phase06/contract_tests.json
./.venv/Scripts/python.exe -m scripts.phase06.crosscheck --zip "$OLIST_RAW_ZIP" --out .audit/phase06/crosscheck.json
./.venv/Scripts/python.exe -m scripts.phase06 --zip "$OLIST_RAW_ZIP" --out .audit/phase06-repeat
./.venv/Scripts/python.exe -m scripts.phase04.reproduce .audit/phase06 .audit/phase06-repeat --out .audit/phase06/reproducibility.json
./.venv/Scripts/python.exe -m unittest discover -s tests
```

PowerShell

```powershell
$env:OLIST_PG_HOST='127.0.0.1'
$env:OLIST_PG_PORT='15432'
$env:OLIST_PG_DATABASE='olist'
$env:OLIST_PG_USER='olist_phase04'
$env:OLIST_PG_PASSWORD_FILE='.secrets/analyst.txt'
$env:OLIST_RAW_ZIP='../Proyecto1.zip'
& ./.venv/Scripts/python.exe -m scripts.phase06 --zip $env:OLIST_RAW_ZIP --out .audit/phase06 --performance
& ./.venv/Scripts/python.exe -m scripts.phase06.test_contracts --out .audit/phase06/contract_tests.json
& ./.venv/Scripts/python.exe -m scripts.phase06.crosscheck --zip $env:OLIST_RAW_ZIP --out .audit/phase06/crosscheck.json
& ./.venv/Scripts/python.exe -m scripts.phase06 --zip $env:OLIST_RAW_ZIP --out .audit/phase06-repeat
& ./.venv/Scripts/python.exe -m scripts.phase04.reproduce .audit/phase06 .audit/phase06-repeat --out .audit/phase06/reproducibility.json
& ./.venv/Scripts/python.exe -m unittest discover -s tests
```

Revisar código de salida y `status` de los JSON. Usad el mismo servidor 17.12 y usuario de la Fase 04. La versión entregada se ejecutó en PostgreSQL nativo Linux. La prueba operativa de estas instrucciones de Fase 06 en Windows corresponde a la revisión independiente de la candidata. Una anomalía debe investigarse comparando release, hash original, opciones y diferencias exactas. Los tiempos y las métricas de buffer son propios de cada entorno.

La reconstrucción CEP se hace en memoria desde el ZIP exacto. La cartografía está fijada localmente. Repetir regresiones Fase 04 y 05 con sus comandos, incluyendo contraste y comparación de gráficos. La auditoría de la v0.6 debe realizarse tras reconciliar la v0.5_VALIDATED real.
