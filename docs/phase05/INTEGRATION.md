# Integración de v0.5 sobre v0.4_VALIDATED

Base validada del propietario, v0.4 commit `2283e38d0920616a421803bcf3c305ec29780031`. SHA-256 `99dbf7862c984bcd4c9d58d1d41be54c9de068427e9179db97ee581959ce0702`, 255 archivos y 254 hashes. El [manifiesto archivado](PHASE04_VALIDATED_SNAPSHOT_MANIFEST.sha256) conserva bytes exactos. El [delta](file_changes.csv) registra cada alta o modificación.

Extraer la candidata en un directorio distinto del checkout. Revisar SHA externo y estado Git antes de aplicar. Preflight solo lee y detecta diferencias por huella y enlaces. Aplicación explícita comprueba otra vez cada objetivo y reemplaza atómicamente por archivo. Si se interrumpe, repetir preflight. Preserva .git y archivos locales ajenos. El SHA del delta queda cubierto por el manifiesto, y el ZIP por el SHA externo.

```powershell
$olistZip='C:/temp/Olist_Business_Analytics_360_v0.5.zip'
$olistCheckout='C:/projects/olist-business-analytics-360'
Get-FileHash $olistZip -Algorithm SHA256
py -3.12 -m scripts.phase05.verify_snapshot $olistZip
py -3.12 -m scripts.phase05.integrate_snapshot $olistZip $olistCheckout
py -3.12 -m scripts.phase05.integrate_snapshot $olistZip $olistCheckout --apply
git -C $olistCheckout status --short
```

En Git Bash, usar `sha256sum`, sustituir `py -3.12` por `python` y ajustar rutas al entorno. La restauración se verifica en una copia limpia antes de aplicar al checkout. Auditoría independiente y aprobación posterior del propietario. [Reproducción](LOCAL_RUN.md)
