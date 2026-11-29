# Integrar v0.3 sobre el checkout privado validado

La **base exacta** es la exportación aprobada v0.2_VALIDATED, commit comunicado `bdcfa75e39a923302f89923bd2afe1c148bb3c0a`, SHA-256 `1c869e2bedc6858b7a12a719bd2dfe6d1aa2829aa5f458142dcb72e3aa6c6021`. La copia de Work previa a la revisión no sirve de base de integración. Archivos históricos y correcciones I19–I20/D27–D28 quedan preservados. El [manifiesto v0.2_VALIDATED](PHASE02_VALIDATED_SNAPSHOT_MANIFEST.sha256) y el [delta](file_changes.csv) documentan la continuidad.

1. En el checkout existente, revisar `git status --short` y el contenido de la etiqueta privada v0.2. Preservar trabajo local que aún no deba integrarse. El archivo .git, ramas y configuración no son parte de la superposición.
2. Extraer el ZIP v0.3 fuera de ese checkout. Desde el directorio extraído, ejecutar los verificadores en modo previo. El preflight compara los hashes de los archivos que cambiarían, avisa de conflictos y admite reintento. Revisar cualquier diferencia genuina manualmente. Un archivo que no figura en el delta se conserva.
3. Solo cuando el preflight sea correcto, ejecutar con --apply. Revisar y confirmar los cambios localmente después de la auditoría, según vuestro flujo.

```powershell
$olistZip = 'C:/temp/Olist_Business_Analytics_360_v0.3.zip'
$olistCheckout = 'C:/proyectos/olist-business-analytics-360'
py -3.12 -m scripts.phase03.verify_snapshot $olistZip
py -3.12 -m scripts.phase03.integrate_snapshot $olistZip $olistCheckout
py -3.12 -m scripts.phase03.integrate_snapshot $olistZip $olistCheckout --apply
git -C $olistCheckout status --short
git -C $olistCheckout diff --check
```

Git Bash/Linux usan los mismos argumentos con python3.12 y rutas adecuadas. El verificador no requiere driver ni PostgreSQL. El campo `see_verified_archive` se usa para el manifiesto y el propio delta para evitar un hash circular. Los dos son bytes verificables en el ZIP validado por el SHA externo, y el delta también está cubierto por el manifiesto. Los hashes anteriores de archivos modificados se registran completos. En Windows, ni la integración ni la instalación requieren renormalizar todo el repositorio o tocar configuración Git global. Ver [manual de instalación](INSTALLATION.md) y [criterios ejecutados](../../reports/phase03/test_report.md).
