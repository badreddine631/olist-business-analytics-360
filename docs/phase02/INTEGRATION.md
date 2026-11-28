# Integración de v0.2 en el repositorio privado existente

El propietario revisará, creará commit/etiqueta y publicará según su práctica. Preservar `.git`, configuraciones, archivos locales y trabajo en curso. Trabajar en una rama local nueva desde la etiqueta privada v0.1 o desde la rama compatible que se vaya a reconciliar. El commit registrado dentro del ZIP v0.1 es `155a02b0091c8fe265e5a7d8f5b799dc93c494a3`. El remoto no fue comprobado. v0.2 se identifica por SHA-256 y manifiesto.

1. Extraer el ZIP a una carpeta temporal **fuera del repositorio**. Verificar CRC y hashes con scripts/phase02/verify_snapshot.py desde el directorio extraído, luego leer [lista de cambios](contracts/file_changes.csv). La política `.gitattributes` usa LF para texto v0.2 y `-text` para maestro/evidencias históricas. Evitar conversiones masivas y cambios retroactivos.
2. Revisar `git status --short`, `git diff` y `git diff --cached`. Si hay trabajo propio en archivos que van a actualizarse, conservarlo según la práctica local. Aplicar solo filas NEW y MODIFIED. No hay eliminaciones. Si aparecen diferencias CRLF en el árbol real, comparar con blobs del tag privado y la copia aprobada antes de decidir. Evitar `git add --renormalize .`.
3. En PowerShell, ajustar rutas y ejecutar la comprobación previa y la copia limitada. El primer bucle solo lee. Al reintentar, los archivos destino que ya coincidan con v0.2 se aceptan.

```powershell
$olistIncoming = 'C:/temp/olist-business-analytics-360'
$olistCheckout = 'C:/proyectos/olist-business-analytics-360'
$ErrorActionPreference = 'Stop'
$olistChanged = Import-Csv (Join-Path $olistIncoming 'docs/phase02/contracts/file_changes.csv')
foreach ($olistRow in $olistChanged) {
    $olistOld = Join-Path $olistCheckout $olistRow.path
    $olistNew = Join-Path $olistIncoming $olistRow.path
    if (!(Test-Path -LiteralPath $olistNew -PathType Leaf)) { throw "Falta $olistNew" }
    if (Test-Path -LiteralPath $olistOld -PathType Leaf) {
        $olistOldHash = (Get-FileHash -LiteralPath $olistOld -Algorithm SHA256).Hash.ToLowerInvariant()
        $olistNewHash = (Get-FileHash -LiteralPath $olistNew -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($olistOldHash -ne $olistNewHash -and $olistOldHash -ne $olistRow.baseline_sha256) {
            throw "Conflicto pendiente de revisión: $($olistRow.path)"
        }
    } elseif ($olistRow.status -eq 'MODIFIED') {
        throw "Falta archivo de referencia v0.1: $($olistRow.path)"
    }
}
foreach ($olistRow in $olistChanged) {
    $olistOld = Join-Path $olistCheckout $olistRow.path
    $olistNew = Join-Path $olistIncoming $olistRow.path
    New-Item -Path (Split-Path $olistOld) -ItemType Directory -Force | Out-Null
    Copy-Item -LiteralPath $olistNew -Destination $olistOld
}
Set-Location -LiteralPath $olistCheckout
git status --short
git diff --check
py -3.12 scripts/phase02/validate_design.py
```

4. Auditar los archivos protegidos contra el manifiesto v0.1 archivado. Si un checkout Windows previo convirtió LF a CRLF, comparar con el ZIP aprobado y revisar el blob de v0.1 antes de corregir. Los atributos se consultan con `git check-attr text eol -- PROJECT_MASTER.md reports/phase01/table_profile.csv`. Registrar resultados en Windows según ejecución real.

Verifica [README](../../README.md), [pruebas](../../reports/phase02/test_report.md) y [traspaso](../../HANDOFF.md). Aprobación de Fase 02 y autorización de Fase 03 se registran por separado.
