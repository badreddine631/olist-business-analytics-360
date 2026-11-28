# Trazabilidad del maestro al diseño

Referencias a [PROJECT_MASTER.md](../../PROJECT_MASTER.md) y al [plan tabular](contracts/tests.csv). Los IDs P02 delimitan validación del diseño. La aceptación del propietario es un hito distinto.

| Requisito del maestro | Decisión | Especificación | Prueba / fase |
|---|---|---|---|
| §1 misión independiente, evidencia y contribución de IA | D11, D25 | [Informe](../../reports/phase02/technical_design.md), [guía](../../reports/phase02/learning_guide.md) | T02-03 en 02; A10 en 12 |
| §2 fases, gobierno, recuperación | D11, D12, D23 | [Pruebas ejecutadas](../../reports/phase02/test_report.md), [traspaso](../../HANDOFF.md) | T02-01/02; T03-04/05 |
| §3 procedencia e inventario | D11, D22 | [Verificación](../../reports/phase02/baseline_verification.json), TR-01 y [fuentes](../phase01/SOURCES.md) | T02-01 y T03-01 |
| §4 licencia, privacidad y publicación | D22 | [Avisos](../../THIRD_PARTY_NOTICES.md), I13/I15 | T03-15, T09-02, revisión de fase 12 |
| §5 arquitectura y entorno | D12, D13, D17, D21 | [Arquitectura](ARCHITECTURE.md), [modelo](DATA_MODEL.md) | T02-03, T03-02–06/14 |
| §6 M01–03 ventas, cliente y catálogo | D18, D19 | [Preguntas](BUSINESS_QUESTIONS.md), CO-01 y KPIs 01/06/14/17/18/20/21/22/23/48 | TK en 04 |
| §6 M04–06 logística, experiencia y vendedores | D14, D15, D17, D19 | I03/04/06, [preguntas](BUSINESS_QUESTIONS.md), KPIs 05/08/24/25/26/27/28/35/47/49 | T03-08/09 y TK en 05 |
| §6 M07–09 captación, inteligencia y geo | D16, D18 | I05/07/08/10, CO-02/03 y [preguntas](BUSINESS_QUESTIONS.md) | T03-10/11 y TK en 06 |
| §6 M10–11 finanzas y estadística | D13, D20 | I01/02/14, [preguntas](BUSINESS_QUESTIONS.md), KPIs 03/33/34/36 | T03-06/07 y TK en 07 |
| §6 M12 estrategia | D25 | M12-Q01/02 y KPI-37 | TK-37 y revisión de evidencias en 08 |
| §7 KPI, trazabilidad y N/D | D13, D17–19 | [Catálogo](../../KPI_CATALOG.md), [poblaciones](POPULATIONS.md), I01–15 | T02-03/04, T04-01 y TK por fase |
| §8 aplicación, filtros y accesibilidad | D17, D21, D22 | [UX y BI](STREAMLIT_DESIGN.md) y [páginas](contracts/pages.csv) | T02-03; T09-01/02 |
| §9 versiones y fases | D11, D23 | [Estado](../../PROJECT_STATUS.md) y [P03](PHASE03_ACCEPTANCE.md) | T02-01–04 y T03-01–15 |
| §10 estructura acumulada e idioma | D11, D23 | [README](../../README.md) e [integración](INTEGRATION.md) | Inspección del manifiesto en 02 |
| §11 QA, permisos y regresión | D12, D13, D22–24 | [Plan](TEST_PLAN.md), [ejecución](../../reports/phase02/test_report.md) | T02-01–04, T03-01–15, T09-02 y T11-01 |
| §12 documentación, defensa y BI | D21, D25 | [Guía](../../reports/phase02/learning_guide.md), [UX/BI](STREAMLIT_DESIGN.md), [informe](../../reports/phase02/technical_design.md) | T02-03, T10-01 y fase 12 |
| §13 cierre, handoff y hashes | D11, D23 | [Manifiesto](../../SNAPSHOT_MANIFEST.sha256), [cambios](contracts/file_changes.csv), [traspaso](../../HANDOFF.md) | Recuperación de ZIP en 02 |
| §14 A01 procedencia · A02 licencia | D11, D22 | Manifiestos y privacidad | T02-01, T03-01/15 y T09-02 |
| §14 A03 preguntas · A04 grano | D13, D17–20, D25 | Preguntas, catálogo y modelo | T02-03/04 y TK en 04–08 |
| §14 A05 reproducibilidad · A06 evidencia | D12, D24 | Validadores, pruebas y trazas | T02-02/03, T03-03–07 y 04–08 |
| §14 A07 Streamlit · A08 Power BI | D21, D22 | [Diseño UX y BI](STREAMLIT_DESIGN.md) | T09-01/02 y T10-01 |
| §14 A09 QA · A10 aprendizaje | D24, D25 | [Plan](TEST_PLAN.md) y [guía](../../reports/phase02/learning_guide.md) | T02-03/04, T11-01 y fase 12 |
| §14 A11 instalación · A12 revisión pública | D12, D22, D23 | [Arquitectura](ARCHITECTURE.md), [integración](INTEGRATION.md), [avisos](../../THIRD_PARTY_NOTICES.md) | T03-14, T09-02 y revisión en 12 |

La matriz [issues.csv](contracts/issues.csv) enlaza los 15 casos con evidencias, reglas y pruebas. Las referencias KPI y preguntas se validan con `scripts/phase02/validate_design.py`.
