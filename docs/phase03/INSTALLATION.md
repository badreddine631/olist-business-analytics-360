# Instalación local · Windows y Linux

Entorno previsto PostgreSQL **17.12** y Python **3.12.x**. El cierre de Work usó PostgreSQL nativo 17.12 sobre Debian, con Python 3.12.14. Docker Compose y los comandos Windows se entregan para comprobación del propietario. Conserva Proyecto1.zip separado del repositorio y verifica su SHA-256 según HANDOFF.

## 1. Windows con Docker Desktop / WSL 2

1. En un Windows compatible, instala WSL 2 y Docker Desktop con el motor WSL 2. Confirma con `wsl --status` y `docker compose version`. Si el equipo o los términos de uso impiden Desktop, usa instalación nativa.
2. Abre PowerShell en la raíz de v0.3 integrada. Crea dos archivos secretos dentro de una carpeta privada y excluida. Guarda en cada uno una contraseña distinta, UTF-8 sin BOM y una única línea. Limita ACL a tu cuenta y al motor Docker local. Los archivos no se incluyen en Git.
3. Arranca motor y aplica las migraciones. Conserva el volumen entre ejecuciones.

```powershell
New-Item -ItemType Directory -Path .secrets -Force | Out-Null
Copy-Item .env.example .env
# Crea .secrets/pg-admin.txt y .secrets/pg-loader.txt antes de seguir.
$env:OLIST_SOURCE_FILE = (Resolve-Path 'C:/Users/Usuario/Desktop/Proyecto1.zip').Path
$env:OLIST_PG_PORT = '5432'
docker compose config --quiet
docker compose up -d --wait db
docker compose exec -T db pg_isready -h 127.0.0.1 -U olist_admin -d olist
docker compose run --rm migrator migrate
docker compose exec db psql -U olist_admin -d olist
```

En psql, crea el usuario de carga y establece con `\password` el mismo valor que guardaste en pg-loader.txt. Se introduce de forma interactiva. Si ya existe, revisa su pertenencia antes de cambiar credenciales.

```sql
CREATE ROLE olist_ingest LOGIN;
GRANT olist_loader TO olist_ingest;
\password olist_ingest
\q
```

```powershell
docker compose run --rm loader load --dry-run
docker compose run --rm loader load
docker compose run --rm loader verify
docker compose run --rm loader load
docker compose exec -T db psql -U olist_admin -d olist -c "SELECT * FROM consume.release_status"
docker compose stop
```

La segunda carga válida reporta `unchanged`. `docker compose stop` conserva el volumen y `docker compose up -d --wait db` lo reabre. Para retirar servicios y conservar datos usa `docker compose down`. **Eliminar volumen borra la base local**. Solo si deseas desinstalarla y ya tienes copia o puedes regenerar, usa `docker compose down --volumes`. El puerto se publica exclusivamente en loopback.

### Equivalentes Git Bash / Linux para Compose

```bash
mkdir -p .secrets
cp .env.example .env
# Crea los dos archivos privados y, en Linux, protege su modo.
chmod 600 .secrets/pg-admin.txt .secrets/pg-loader.txt
# Git Bash: usar una ruta absoluta que Docker Desktop pueda montar.
export OLIST_SOURCE_FILE='C:/Users/Usuario/Desktop/Proyecto1.zip'
# Linux: en su lugar, export OLIST_SOURCE_FILE="$(realpath ../Proyecto1.zip)"
export OLIST_CONTAINER_UID="$(id -u)" OLIST_CONTAINER_GID="$(id -g)"
docker compose config --quiet
docker compose up -d --wait db
docker compose run --rm migrator migrate
docker compose exec db psql -U olist_admin -d olist
# Ejecutar CREATE ROLE / GRANT / \password / \q anteriores.
docker compose run --rm loader load --dry-run
docker compose run --rm loader load
docker compose run --rm loader verify
docker compose stop
```

En Linux, UID/GID de los servicios CLI deben poder leer los ficheros secretos y el ZIP. En Git Bash usa los valores predeterminados si Docker Desktop resuelve los permisos de montaje con ellos. Si Git Bash reescribe argumentos de ruta de contenedor, prueba esos comandos desde PowerShell. Las salidas de CLI por stdout son agregadas. Los logs internos de los servicios bajo demanda viven en su sistema temporal. Guarda stdout localmente si necesitas el registro.

## 2. Windows nativo como alternativa

Instala PostgreSQL 17.12 o una revisión 17.x aprobada por el propietario. Añade el directorio bin del instalador al PATH **del proceso**, usa el servicio nativo y verifica escuchas en loopback. Configura SCRAM para las conexiones TCP locales, sin editar una instalación de terceros. Crea una base dedicada, por ejemplo `olist`, con el usuario de administración. Instala los pines Python en un venv. No hace falta elevar la consola para ejecutar el pipeline.

```powershell
py -3.12 -m venv .venv
$olistPython = '.\.venv\Scripts\python.exe'
& $olistPython -m pip install -r requirements-phase03.txt -r requirements-audit.txt
$env:OLIST_PG_HOST = '127.0.0.1'
$env:OLIST_PG_PORT = '5432'
$env:OLIST_PG_DATABASE = 'olist'
$env:OLIST_PG_USER = 'postgres'
$env:OLIST_PG_PASSWORD_FILE = (Resolve-Path '.secrets/pg-admin.txt').Path
$env:OLIST_RAW_ZIP = (Resolve-Path 'C:/Users/Usuario/Desktop/Proyecto1.zip').Path
$env:OLIST_WORK_DIR = (Join-Path (Get-Location) '.audit/Área de carga')
$env:OLIST_LOG_DIR = (Join-Path (Get-Location) '.audit/logs')
pg_isready -h $env:OLIST_PG_HOST -p $env:OLIST_PG_PORT
createdb -h $env:OLIST_PG_HOST -p $env:OLIST_PG_PORT -U postgres -W olist
& $olistPython -m scripts.phase03 migrate
psql -h $env:OLIST_PG_HOST -p $env:OLIST_PG_PORT -U postgres -d olist -W
# Ejecutar CREATE ROLE / GRANT / \password / \q anteriores.
$env:OLIST_PG_USER = 'olist_ingest'
$env:OLIST_PG_PASSWORD_FILE = (Resolve-Path '.secrets/pg-loader.txt').Path
& $olistPython -m scripts.phase03 load --dry-run
& $olistPython -m scripts.phase03 load
& $olistPython -m scripts.phase03 verify --fingerprint
& $olistPython -m unittest discover -s tests -v
```

Omite createdb si la base dedicada ya existe. Migra con un rol con capacidad de crear roles y esquemas. El rol de carga no puede crear objetos permanentes. Crea logins separados para analista o consumo y concede únicamente `olist_analyst` o `olist_consumer`, respectivamente. Evita asignarlos al login administrativo de otra aplicación.

## 3. Linux nativo y consultas de verificación

Usa PostgreSQL 17.x, Python 3.12 y los clientes psql, pg_dump, pg_restore y createdb. Inicia tu clúster dedicado con su servicio o pg_ctl. Work verificó PostgreSQL 17.12 con paquetes Debian en directorio de trabajo, initdb y loopback TCP con SCRAM. La sesión de prueba no requirió instalación global.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-phase03.txt -r requirements-audit.txt
export OLIST_RAW_ZIP="$(realpath ../Proyecto1.zip)"
export OLIST_PG_HOST=127.0.0.1 OLIST_PG_PORT=5432 OLIST_PG_DATABASE=olist
export OLIST_PG_USER=postgres OLIST_PG_PASSWORD_FILE="$PWD/.secrets/pg-admin.txt"
.venv/bin/python -m scripts.phase03 migrate
# Crear olist_ingest en psql y darle la contraseña de pg-loader.txt.
export OLIST_PG_USER=olist_ingest OLIST_PG_PASSWORD_FILE="$PWD/.secrets/pg-loader.txt"
.venv/bin/python -m scripts.phase03 load
.venv/bin/python -m scripts.phase03 verify --fingerprint
```

```sql
SELECT * FROM consume.release_status;
SELECT count(*) FROM stg.geolocation;                -- 1000163, con rol autorizado
SELECT count(*) FROM mart.order_fact;                -- 99441, con analista
SELECT count(*) FROM core.deal WHERE seller_id_linked IS NULL; -- 462
SELECT count(*),sum(item_total_brl),sum(payment_total_brl)
FROM mart.order_fact WHERE payment_delta_brl IS NOT NULL;
-- 98665, 15843409.78, 15846280.17
```

## 4. Recuperación, pruebas y diagnóstico

- **Regenerar** en una base vacía distinta con el mismo ZIP, migraciones y parámetros. Ejecutar migrate, load y verify --fingerprint. Comparar release_key, fingerprints, conteos y montos. Antes de cambiar conexión retener la base anterior.
- **Restaurar** en una base vacía de recuperación. Los roles de grupo deben existir con atributos limitados. Usar el rol administrativo, archivos en directorio privado y las herramientas del mismo major. No guardar dumps dentro de Git.

```bash
pg_dump -h 127.0.0.1 -U postgres -W -Fc -f /ruta/privada/olist.dump olist
createdb -h 127.0.0.1 -U postgres -W olist_restore
pg_restore -h 127.0.0.1 -U postgres -W --exit-on-error --single-transaction -d olist_restore /ruta/privada/olist.dump
# Cambia OLIST_PG_DATABASE a olist_restore, usa admin y ejecuta migrate.
# migrate repone permisos de base; verify --fingerprint comprueba el contenido.
```

- **Pruebas aisladas**. Con clúster de prueba y una base cargada como administrador, ejecutar `python -m scripts.phase03.integration --confirm-isolated --loader-user olist_ingest --loader-password-file .secrets/pg-loader.txt --recovery-db olist_restore_test`. El destino tiene que estar libre. El test revierte fixtures, simula un rollback, prueba concurrencia y crea una segunda base con copias temporales privadas. Para regenerar evidencia agregada usar `python -m scripts.phase03.evidence --out .audit/phase03-evidence` con un login de prueba capaz de consultar balances/compartimentos.
- **Puerto y readiness**. Si el puerto está ocupado, cambiar OLIST_PG_PORT en Compose o en el servidor nativo y alinear el proceso local. Usar pg_isready y revisar `docker compose logs db` o el log del servicio. Si Docker Desktop no ve un ZIP con espacios, revisar el path absoluto y los permisos de montaje. La prueba Linux usó paths con espacios y Unicode.
- **Credenciales y dependencias**. Un error de autenticación no se corrige debilitando pg_hba.conf. Confirmar usuario, archivo de secreto, volumen ya inicializado y nombre de la base. Revisar Python 3.12 y `pip check`. Si un secret no se lee desde Compose, alinear propietario/UID de los servicios o ACL local. El contenido del secreto no debe salir en argumentos, logs ni capturas.
- **Fallos durante carga**. Código 2 identifica entrada/configuración, 3 una invariante de integridad y 4 un error operativo o contención. Verificar el release activo y el historial de ops desde una cuenta autorizada. Si se cierra el cliente en mitad del proceso, la publicación se revierte y la próxima ejecución marca el intento abandonado. Cambios documentales requieren dry-run con opción explícita, revisión de las diferencias y autorización para avanzar. Si un CSV cambia se bloquea.
