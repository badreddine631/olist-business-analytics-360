# Integración de v0.6 y reconciliación con la auditoría del propietario

**Verificar los tres árboles e integrar en una copia.** El delta original se construyó contra [el manifiesto v0.5 congelado](PHASE05_FROZEN_SNAPSHOT_MANIFEST.sha256). El SHA externo de esa base es `cf7027c62b1f46a69434bcc8951fbc82b645bc9357397b6808886431254e27ec`. La integración directa de candidata solo corresponde a esa base exacta para reproducir la prueba.

```powershell
$base='C:/temp/Olist_Business_Analytics_360_v0.5.zip'
$owner='C:/temp/Olist_Business_Analytics_360_v0.5_VALIDATED.zip'
$next='C:/temp/Olist_Business_Analytics_360_v0.6.zip'
$reviews='C:/temp/phase06-reviewed-docs'
$stage='C:/temp/olist-phase06-staged'
Get-FileHash $base,$owner,$next -Algorithm SHA256
py -3.12 -m scripts.phase05.verify_snapshot $base
py -3.12 -m scripts.phase05.verify_snapshot $owner
py -3.12 -m scripts.phase06.verify_snapshot $next
py -3.12 -m scripts.phase06.reconcile_owner $base $owner $next
```

El preflight comprueba hash de base, contenido de los tres manifiestos, CRC, rutas y coincidencia del manifiesto archivado. Código 0 si no hay solapamiento, 3 si hay conflictos revisables de continuidad, y 2 ante solapamiento de código, configuración o evidencia, eliminación o añadido fuera de los ámbitos permitidos. Las adiciones del propietario se permiten en docs/phase05 y reports/phase05 con formatos de auditoría revisados. Las modificaciones unilaterales y las adiciones se enumeran como OWNER_PRESERVED. Una tabla o figura analítica original de Fase 05 con bytes divergentes queda bloqueada para revisión de equivalencia, incluida la regla D47, aunque no haya solapamiento. Cualquier solapamiento de código/evidencia requiere revisión y resolución fuera de este procedimiento. No usar --apply hasta resolverlo y obtener una base acordada.

Para los MD enumerados en `REVIEW_REQUIRED`, comparar base, propietario y candidata con un editor de tres vías. Copiar a `$reviews` únicamente el contenido combinado explícitamente revisado, respetando nombres y rutas, LF y anotaciones de auditoría. Estas resoluciones son la única entrada manual del comando. El modo de escritura crea una carpeta nueva, independiente del checkout.

```powershell
py -3.12 -m scripts.phase06.reconcile_owner $base $owner $next --resolutions $reviews --out $stage --apply
```

El staging contiene el árbol completo y regenera el manifiesto y delta contra los bytes de vuestra v0.5_VALIDATED real. No modifica Git, historial ni árbol activo. Para revisar, extraer también v0.5_VALIDATED en ubicación separada, comparar árboles con `git diff --no-index` y comprobar hashes del delta. Desde Git Bash, los mismos comandos funcionan con `python`, rutas /c y `sha256sum`. Aplicar a una rama privada de trabajo solo la lista revisada de cambios, guardar cambios locales y confirmar con `git status --short` y `git diff --check`. Antes de etiqueta v0.6, ejecutar [la guía local](LOCAL_RUN.md), las regresiones 04/05 afectadas y vuestra auditoría Windows. Revisar especialmente auditorías nuevas, correcciones de código y diferencias de evidencia. Conservar commits y etiquetas separados.

Prueba sobre la v0.5 exacta, sin divergencia del propietario, desde fuera del checkout y con `$checkout` apuntando a copia Git limpia de v0.5.

```powershell
py -3.12 -m scripts.phase06.integrate_snapshot $next $checkout
py -3.12 -m scripts.phase06.integrate_snapshot $next $checkout --apply
```

La prueba controlada de tres vías usa una auditoría ficticia para validar preservación y bloqueo. Ninguna evidencia generada afirma que la futura auditoría del propietario ya existe.
