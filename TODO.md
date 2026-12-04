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

## Después de ambas candidatas

1. Auditar v0.5 Windows Docker/WSL 2, actualizar documentación preservando fuentes y registrar tag v0.5.
2. Reconciliar v0.6 con la futura v0.5_VALIDATED usando preflight de tres vías. Aplicar únicamente cambios revisados y ejecutar regresión y auditoría Windows antes de tag separado.
3. Mantener comentarios temáticos pendientes de validación humana/privacidad y ACL/advertencia Docker pendientes. Fase 07, aplicaciones y publicación pública requieren nueva autorización.


## Current tasks after Phase 05 publication

- Phase 05 Windows validation: completed.
- Phase 05 Git publication and snapshot export: completed.
- Complete reviewed Phase 06 reconciliation.
- Execute independent Phase 06 Windows validation.
- Publish and export v0.6 only after acceptance.
- Preserve the approved M05-Q03 exception.
- Do not begin Phase 07 without explicit authorization.


## Current owner tasks - Phase 06 closure

This section supersedes earlier pending validation tasks.

- [x] Complete three-way reconciliation.
- [x] Execute M07, M08 and M09 on Windows.
- [x] Pass 22 analytical checks.
- [x] Complete independent CSV/PostgreSQL crosscheck.
- [x] Reproduce 22 outputs on Windows.
- [x] Diagnose the cross-platform numerical difference.
- [x] Obtain explicit owner approval of D59.
- [x] Complete historical analytical regression.
- [x] Verify 37 PostgreSQL logical fingerprints.
- [x] Pass 21 historical unit tests.
- [x] Reproduce 19 historical evidence files.
- [x] Create independent validation report and evidence.
- [ ] Regenerate the reconciled integration delta.
- [ ] Regenerate the final SHA-256 manifest.
- [ ] Verify and stage the final snapshot.
- [ ] Commit, merge and publish v0.6.
- [ ] Export and verify v0.6_VALIDATED.
- [ ] Obtain explicit authorization for Phase 07.

The Phase 05 M05-Q03 exception and previously documented
security, privacy and publication limitations remain open.

## Phase 07 candidate handoff

- Audit the Phase 07 candidate in Windows with Git Bash, PowerShell and Docker/WSL 2. Record result differences, if any, before approval.
- Retain the prior open M05 qualitative review, kappa, publication permissions, secrets ACL and Docker profile checks.
- M12 and subsequent interfaces remain pending authorization. The current KPI remainder is KPI-37.


## Current owner tasks - Phase 07 closure

This section supersedes earlier pending validation states.

- [x] Publish and export the validated Phase 06 baseline.
- [x] Integrate the Phase 07 candidate.
- [x] Execute M10 and M11 on Windows.
- [x] Pass 24 analytical controls.
- [x] Complete independent financial/statistical verification.
- [x] Reproduce 27 outputs within and across platforms.
- [x] Repeat 74 historical analytical controls.
- [x] Reproduce 91 historical analytical outputs.
- [x] Verify PostgreSQL invariance including run_id.
- [x] Pass 21 historical unit tests.
- [x] Reproduce 19 historical evidence files.
- [x] Create the independent Phase 07 audit evidence.
- [x] Update owner continuity documentation.
- [ ] Verify and stage final snapshot.
- [ ] Commit, merge and publish v0.7.
- [ ] Export and verify v0.7_VALIDATED.
- [ ] Obtain explicit authorization for Phase 08.

Retain all prior unresolved qualitative, security,
privacy, licensing and publication limitations.

## Phase 08 candidate handoff

- Audit the v0.8 candidate independently in Windows and compare both repeated and cross-platform outputs.
- Keep the M05-Q03 qualitative review, Cohen kappa, publication permissions, secrets ACL and Docker profile checks open.
- Seek program approval and auditable data before interpreting KPI-37 or assessing a proposed pilot.
- The next phases require express authorization.


## Current owner tasks - Phase 08 closure

This section supersedes earlier pending validation states.

- [x] Publish and export the validated Phase 07 baseline.
- [x] Integrate the Phase 08 candidate.
- [x] Execute M12 on Windows.
- [x] Pass 27 analytical controls.
- [x] Complete the independent strategy crosscheck.
- [x] Verify KPI-37 and the treatment of N/D.
- [x] Reproduce 16 outputs within and across platforms.
- [x] Repeat 98 historical analytical controls.
- [x] Reproduce 118 historical analytical outputs.
- [x] Repeat four historical independent crosschecks.
- [x] Verify PostgreSQL invariance after M12.
- [x] Verify PostgreSQL invariance after all regressions.
- [x] Pass 21 historical unit tests.
- [x] Reproduce 19 historical evidence files.
- [x] Create the independent Phase 08 audit evidence.
- [x] Update owner continuity documentation.
- [ ] Verify and stage final snapshot.
- [ ] Commit, merge and publish v0.8.
- [ ] Export and verify v0.8_VALIDATED.
- [ ] Obtain explicit authorization for Phase 09.

Retain all prior unresolved qualitative, security,
privacy, licensing and publication limitations.
