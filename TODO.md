# Pendientes tras v0.1

- Obtener revisión y reproducción independiente del propietario en Windows. Registrar fecha y diferencias si aparecen.
- Acordar elegibilidad por estado y fecha, grano de pedido, ítems, pagos y reseñas, y política de conservación de importes.
- Acordar ventanas completas de compra y captación, sensibilidad al corte y población de seguimiento por acuerdo.
- Decidir cómo representar prefijos con varias ubicaciones y cómo conservar categorías sin traducción.
- Diseñar, cuando se autorice la fase 02, contratos de KPI, arquitectura, modelo conceptual revisado y plan de pruebas de calidad.
- Confirmar antes de eventual publicación finalidad, atribución, uso de agregados, riesgo de reidentificación y licencia del código independiente.

## Después de v0.2

- v0.2 fue auditada en Windows y aprobada por el propietario. Integrar la nueva candidata sobre la copia corregida.
- Confirmar cortes, promesa, atribución multivendedor, ausencia de actividad, umbral geográfico y política de privacidad. Si falta información, mantener parámetros provisionales versionados.
- Fase 03 implementada en Linux. Probar instalación, recuperación y permisos en Windows antes de aprobar la candidata.
- Revisar publicación, licencia del código, huellas editoriales y semántica monetaria y CRM.

## Después de la candidata v0.3

- Ejecutar T03-14 en Windows con instalación Docker o nativa, revisar recuperación, permisos y rutas.
- Auditar y aplicar el delta contra v0.2_VALIDATED, crear vuestro commit y tag.
- Tras autorización expresa, abordar Fase 04. Mantener la semántica y trazabilidad de vistas y diagnosticar filtros antes de consolidar sus KPIs.


## Remaining tasks after independent Phase 03 validation

- Publish the validated v0.3 and export its snapshot.
- Review local secret ACLs and Docker security-profile warning.
- Retain native Windows and PowerShell routes as untested.
- Review publication rights, privacy and analytical assumptions.
- Begin Phase 04 only after explicit authorization.

## Tras la candidata v0.4

1. Auditar el ZIP, contrastar en Docker Desktop/WSL 2 y aplicar la integración solo después de revisar los cambios privados.
2. Registrar la reproducción Windows, resolver si se desea PowerShell y ACL locales, y realizar commit/etiqueta v0.4 en el repositorio del propietario.
3. Conservar autorización expresa como condición de inicio de Fase 05. El análisis de logística, módulos restantes, Streamlit y Power BI quedan para sus fases designadas.


## Remaining tasks after independent Phase 04 validation

- Publish validated v0.4 and export its snapshot.
- Review local secret ACLs and Docker security-profile warning.
- Retain native Windows and PowerShell routes as untested.
- Review privacy, publication rights and analytical assumptions.
- Begin Phase 05 only after explicit authorization.

## Tras candidata v0.5

Auditar ruta Windows y registrar aprobación por separado. Revisar ACL y privacidad. Si el propietario autoriza tematización, designar dos revisores y conservar muestras solo en sala privada local. La Fase 06 parte de v0.5 congelada tras pasar la puerta del protocolo, y su integración posterior requiere reconciliar las correcciones reales de v0.5_VALIDATED. Fase 07 pendiente de nueva autorización.


## Remaining tasks after independent Phase 05 validation

- Publish validated v0.5 and export its snapshot.
- Reconcile v0.6 using the three-way integration procedure.
- Perform restricted thematic analysis when authorized.
- Complete review by two human reviewers and applied Kappa.
- Review publication approval, privacy and licensing.
- Review local secret ACLs and Docker security-profile warning.
- Retain native Windows and PowerShell routes as untested.
- Do not begin Phase 07 without explicit authorization.
