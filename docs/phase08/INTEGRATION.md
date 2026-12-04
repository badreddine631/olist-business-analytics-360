# Integración segura de la Fase 08

## Versiones y comprobación

La candidata parte únicamente de v0.7_VALIDATED, commit 5b36a42b3974b41b3bb1cb419a00e1406096c76b, 472 archivos y 471 hashes. El SHA-256 oficial de ese ZIP es c2024ff71367535196b7bb6fc23cd0e906844c54278a076921f8fb9c3dfc95fc. El [encargo](WORK_EXECUTION_08.md) y el [manifiesto archivado íntegro](PHASE07_VALIDATED_SNAPSHOT_MANIFEST.sha256) conservan la trazabilidad. El inventario de la candidata es SNAPSHOT_MANIFEST.sha256 en su raíz. El [delta](file_changes.csv) registra cada alta o modificación con motivo y hashes. Las dos referencias circulares se resuelven con see_verified_archive. El hash externo de la candidata acompaña la descarga.

Verifique el hash antes de extraer. Descomprima la candidata en un directorio separado para usar sus scripts. Haga una copia de revisión o un worktree de la etiqueta v0.7. Si una copia tiene cambios locales, consérvela y utilice un worktree nuevo para el análisis. No cambie la rama principal como paso del ensayo.

## Git Bash

Ejemplo con rutas absolutas desde la raíz de la candidata ya comprobada.

```bash
candidate='/c/Auditoria/Olist_Business_Analytics_360_v0.8.zip'
baseline='/c/Auditoria/Olist_Business_Analytics_360_v0.7_VALIDATED.zip'
checkout='/c/Auditoria/wt-olist-v08'
sha256sum "$baseline" "$candidate"
py -3.12 -m scripts.phase08.verify_snapshot "$candidate"
py -3.12 -m scripts.phase08.test_snapshot "$baseline" "$candidate"

# Desde la raíz de vuestro repositorio, crear el worktree de revisión.
git worktree add --detach "$checkout" v0.7
git -C "$checkout" rev-parse HEAD

# Volver a la raíz descomprimida de la candidata para invocar estos scripts.
py -3.12 -m scripts.phase08.integrate_snapshot "$candidate" "$checkout" --preflight
py -3.12 -m scripts.phase08.integrate_snapshot "$candidate" "$checkout" --apply
git -C "$checkout" status --short
```

## PowerShell

```powershell
$candidate='C:/Auditoria/Olist_Business_Analytics_360_v0.8.zip'
$baseline='C:/Auditoria/Olist_Business_Analytics_360_v0.7_VALIDATED.zip'
$checkout='C:/Auditoria/wt-olist-v08'
Get-FileHash -Algorithm SHA256 $baseline,$candidate
py -3.12 -m scripts.phase08.verify_snapshot $candidate
py -3.12 -m scripts.phase08.test_snapshot $baseline $candidate

# Desde vuestro repositorio.
git worktree add --detach $checkout v0.7
git -C $checkout rev-parse HEAD

# Desde la raíz descomprimida de la candidata.
py -3.12 -m scripts.phase08.integrate_snapshot $candidate $checkout --preflight
py -3.12 -m scripts.phase08.integrate_snapshot $candidate $checkout --apply
git -C $checkout status --short
```

Compruebe el HEAD antes del preflight. El integrador valida todos los bytes contra los estados de partida o de candidata en el árbol de trabajo, realiza la misma comparación de blobs para las rutas versionadas del índice y bloquea rutas divergentes y conflictos sin resolver. Si una ruta modificada está ya en el índice en versión candidata y el árbol vuelve a la base, se detiene por cambio no preparado. Cualquier divergencia requiere revisar las tres versiones y preservar las aportaciones del propietario. El integrador no hace git add, commits, etiquetas ni operaciones remotas. Aplica reemplazos atómicos por archivo. Si se interrumpe por error de E/S, revise el preflight y repita en el worktree aislado. Los archivos que ya coincidan se reconocen y el proceso completa los pendientes sin borrar archivos. Si se modifica el worktree a la vez desde otro programa, el preflight debe repetirse.

## Índice y exportación futura

Revise el delta y seleccione únicamente los archivos autorizados. En **el worktree de auditoría aislado**, una vez comprobado que no existen archivos adicionales para preparar, es posible usar git add -A. Evite en todo caso forzar archivos ignorados. La comprobación de índice exige los blobs de la candidata exacta. Las aportaciones legítimas de la futura auditoría requieren su propio delta y manifiesto, preservando aquí los originales.

Git Bash

```bash
git -C "$checkout" status --short
git -C "$checkout" add -A
py -3.12 -m scripts.phase08.integrate_snapshot "$candidate" "$checkout" --check-index
tree=$(git -C "$checkout" write-tree)
git -C "$checkout" archive --format=zip --prefix=olist-business-analytics-360/ --output=/c/Auditoria/v08-index-export.zip "$tree"
py -3.12 -m scripts.phase08.verify_snapshot /c/Auditoria/v08-index-export.zip
```

PowerShell

```powershell
git -C $checkout status --short
git -C $checkout add -A
py -3.12 -m scripts.phase08.integrate_snapshot $candidate $checkout --check-index
$tree=git -C $checkout write-tree
git -C $checkout archive --format=zip --prefix=olist-business-analytics-360/ --output=C:/Auditoria/v08-index-export.zip $tree
py -3.12 -m scripts.phase08.verify_snapshot C:/Auditoria/v08-index-export.zip
```

El ensayo con write-tree comprueba la exportación de los blobs sin crear un commit. Una vez integrada y auditada vuestra versión, conservad el nuevo hash externo y el commit documentado. La verificación del ZIP revisa inventario, rutas, CRC, límites y SHA-256. El ZIP candidato omite directorios redundantes. El límite de 620 entradas admite directorios explícitos de Git y un margen para evidencias independientes. La v0.7_VALIDATED ya tiene 519 entradas. El ensayo usa el inventario real de v0.8 y registra ambos recuentos en integration_checks.txt. Se mantienen 10 MiB por miembro y 40 MiB descomprimidos. El delta admite UTF-8 BOM y tanto LF como CRLF al leer. Los hashes siguen siendo de bytes exactos. El archivo de atributos fija un formato LF y las excepciones binarias para preservar el encargo y el manifiesto histórico. No se debe ejecutar una renormalización masiva. Si un checkout presenta CRLF divergente, revise primero el blob y el atributo aplicable y reintente en un worktree limpio.

La extracción y exportación ensayadas se ejecutaron en Linux con core.autocrlf=true. Se documentan ambas rutas de Windows para la auditoría independiente.
