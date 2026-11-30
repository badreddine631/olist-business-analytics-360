# Integración de v0.4 sobre v0.3_VALIDATED

La base publicada por el propietario corresponde al commit `543992cd185c2a4b96b3d67099cb5c5565c3d76f`, con SHA-256 externo `cbb20d1facf932db997f0bf403a3679ddeb432842c2f5cb5a148b46698d62372`. El manifiesto original se guarda [con sus bytes exactos](PHASE03_VALIDATED_SNAPSHOT_MANIFEST.sha256). El [delta](file_changes.csv) incluye cada alta y modificación. Verificar el SHA-256 externo suministrado para la candidata antes de extraer.

Desde una extracción fuera del checkout habitual ejecutar los comandos siguientes. Las primeras dos operaciones solo leen. La tercera requiere `--apply`. El verificador usa biblioteca estándar y comprueba CRC, rutas, inventario y todos los hashes internos. El preflight detecta divergencias y enlaces simbólicos. Repite la comprobación de cada ruta antes de sustituirla atómicamente por archivo. Si se interrumpe, volver a ejecutar el preflight. Los archivos ya aplicados y exactos son aceptados. No renormalizar el repositorio.

```powershell
$olistZip='C:/temp/Olist_Business_Analytics_360_v0.4.zip'
$olistCheckout='C:/proyectos/olist-business-analytics-360'
(Get-FileHash $olistZip -Algorithm SHA256).Hash.ToLowerInvariant()
py -3.12 -m scripts.phase04.verify_snapshot $olistZip
py -3.12 -m scripts.phase04.integrate_snapshot $olistZip $olistCheckout
py -3.12 -m scripts.phase04.integrate_snapshot $olistZip $olistCheckout --apply
git -C $olistCheckout status --short
git -C $olistCheckout diff --check
```

```bash
olist_zip=/c/temp/Olist_Business_Analytics_360_v0.4.zip
olist_checkout=/c/proyectos/olist-business-analytics-360
sha256sum "$olist_zip"
python -m scripts.phase04.verify_snapshot "$olist_zip"
python -m scripts.phase04.integrate_snapshot "$olist_zip" "$olist_checkout"
python -m scripts.phase04.integrate_snapshot "$olist_zip" "$olist_checkout" --apply
git -C "$olist_checkout" status --short
git -C "$olist_checkout" diff --check
```

El valor `see_verified_archive` evita autorreferencias entre el manifiesto y el delta. El delta se comprueba por el manifiesto y este por la suma externa. Para reproducir desde PostgreSQL y auditar realizar [LOCAL_RUN](LOCAL_RUN.md). El propietario decide la integración, commit, etiqueta v0.4 y revisión posterior.
