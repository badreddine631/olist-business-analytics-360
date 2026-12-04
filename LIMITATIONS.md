# Limitaciones y consecuencias analíticas

| Límite | Consecuencia | Evidencia o insumo necesario |
|---|---|---|
| Ventanas irregulares y censura derecha | La última fecha registrada sirve como corte técnico. La cobertura puede caer antes, especialmente en septiembre–octubre de 2018. No permite medir años completos ni etiquetar abandono de comprador. | Auditoría por mes y días presentes. Buscar fecha de corte operativa y estimar solo ventanas comparables. |
| Muestra de comercios y marketplaces observados | Los extractos no son un censo de Brasil, de Olist ni de todos los canales. No permiten medir cuota de mercado. | Denominadores externos con periodo, territorio y definición compatibles. |
| Captación muestreada y observación selectiva de acuerdos | El universo de leads, reglas de muestreo, leads definitivos perdidos, actividades no ganadas y seguimiento completo no constan. Comparar comerciales requeriría exposición y asignación. | CRM con fechas, estados, cierre, asignación, cambios de orden y cobertura. |
| Campos de captación autodeclarados | Los ingresos y el catálogo declarados no son ventas ni inventario observados. Ceros pueden representar valores de captura. | Semántica de campos, unidades y contraste con movimientos verificados. |
| Faltan inversión comercial y marketing spend | CAC, ROAS, ROI y atribución por pedido no pueden estimarse con estas fuentes. Una coincidencia por vendedor no atribuye una compra a su canal de captación. | Costes de campaña, trazas de exposición y modelo de atribución. |
| Falta contabilidad de Olist y vendedores | No se observan márgenes, comisiones, impuestos netos, coste real de envío, descuentos desglosados ni devoluciones conciliadas. El total factible de pagos no mide ingresos o beneficio de Olist. | Libro de liquidaciones, costes, descuentos, reembolsos y comisiones. |
| Timestamps y estados sin historial operacional | Una fecha de aprobación, transportista o entrega ausente requiere interpretación por estado. La precisión de promesa y zona horaria no están confirmadas. | Calendario de negocio, definición de promesa, hora y zona, historial de cambios y registros de origen. |
| Reseñas opcionales, múltiples y a grano de pedido | Sesgo de respuesta. No se identifica una valoración individual para un ítem o vendedor. | Regla explícita para múltiples reseñas, pedidos multivendedor y tamaños mínimos. |
| Prefijos y aproximación geográfica | Varias coordenadas pueden coincidir con un prefijo. Una distancia aproximada no mide una ruta ni ubica una dirección. | Referencia geográfica oficial, representación robusta y validación de cobertura. |
| Anonimización y privacidad | El editor declara anonimización. Los comentarios, ubicaciones, llaves y grupos pequeños se tratan como sensibles. | Evitar reidentificación. Revisar agregados y licencias antes de compartir. |
| Procedencia criptográfica parcial | Los hashes permiten verificar la copia de esta entrega. No hay digest público autenticado que ate los bytes a una versión del editor. | Manifiesto o digest oficial independiente, si se vuelve necesario. |
| Validez temporal | Los CSV describen una operación histórica, con reglas actuales posiblemente distintas. | Fuentes del periodo y confirmación contemporánea independiente si se requiere extrapolación. |

## Límites del diseño · v0.2

Cortes de cobertura y umbral espacial de 25 km son provisionales y versionados. Densidad diaria no acredita exhaustividad. Se desconoce el reloj de compra/acuerdo y la hora de primer contacto. Las líneas son proxy de unidades y el scorecard monovendedor recoge asociaciones. La política de grupos pequeños reduce exposición y exige comprobar reconstrucción por diferencia. Windows, PostgreSQL, restauración, roles, tiempos y caché se probarán al implementar. La aprobación de fase 01 comunicada por el propietario no aporta por sí sola evidencia de PowerShell o hash autenticado editorial.

## Límites operativos · v0.3

PostgreSQL y restauración/roles verificados en Linux nativo. T03-14 pendiente en Windows y Docker. El PNG coincide en Linux, su comparación no formó parte de la revisión Windows del propietario. Corte, geografía, semántica de importes, licencia del código e identidad criptográfica editorial siguen con las salvedades anteriores. Las latencias son observaciones del entorno de ensayo.


## Independent Windows validation update

The primary Docker route passed operational validation.
Native PostgreSQL on Windows and PowerShell remain untested.
Historical PNG binary identity differs, but RGB pixels match.
Local secret ACLs and Docker security-profile review remain open.

## Seguimiento Fase 04

- Historia comercial corta, enero de 2017 incompleto y siete referencias YoY. Las banderas MAD no identifican causas.
- Repetición y RFM dependen de duración, cobertura y truncamiento. Cohorte de primera compra observada no implica adquisición. Abandono permanente N/D.
- ABC y precios de línea no disponen de panel emparejado, disponibilidad o margen. Afiliaciones de cesta escasas y correlacionales.
- Los informes son agregados y calculados con finalidad privada. Las ACL locales, advertencia Docker, política de privacidad y licencia de una eventual publicación siguen pendientes. Los históricos pueden contener agregados publicados con reglas diferentes.
- La candidata v0.4 se ejecutó en Linux. Ruta Windows Docker de v0.3 confirmada por el propietario. PowerShell, instalación nativa Windows y auditoría independiente de la candidata aún pendientes. [Informe técnico](reports/phase04/technical_analysis.md)


## Independent Phase 04 validation update

The primary Windows Docker route passed analytical validation.
All 43 outputs were reproduced successfully.
The 14 figures have identical RGBA pixels across platforms,
although their binary hashes differ.
Native Windows PostgreSQL and PowerShell remain untested.
Local secret ACLs, Docker security-profile warning,
privacy and public distribution review remain open.

## Fase 05

La hora de promesa y zona son desconocidas. Preparación es proxy, distancia geodésica y flete de transacción no permiten inferir ruta o coste. No respuesta, composición y dependencia impiden causalidad. Scorecard depende de mínimos y pesos, y resultados multi se conservan a nivel pedido. Falta revisión humana de comentarios. Windows de la candidata y autorización de difusión siguen pendientes. [Informe técnico](reports/phase05/technical_analysis.md)


## Independent Phase 05 validation update

The primary Windows Docker route passed technical validation.
All 26 Phase 05 analytical outputs were reproduced.
Seven figures have identical RGBA pixels across platforms,
although their binary hashes differ.

M05-Q03 real thematic analysis remains NOT_RUN.
Human review, applied Cohen's Kappa and publication
approval remain BLOCKED.

P05-04 and P05-07 remain partial.
Native Windows PostgreSQL and PowerShell remain untested.
Local secret ACLs, Docker security-profile warning,
privacy and public distribution review remain open.

## Fase 06

CRM muestreado sin observación completa, posible truncamiento inicial y cobertura de vínculos incompleta. Actividad posterior no demuestra efecto causal. Sin mercado, atribución ni gasto observables, ROI, CAC, ROAS y cuota quedan N/D. Referencia CEP aproximada, sensibilidad muestral de medoide y límites administrativos cuyo año exacto no se confirma. No aplicar inferencia o monetización. Continúan pendientes revisiones Windows, ACL y licencias/publicación. [Informe](reports/phase06/technical_analysis.md)


## Owner clarification - Phase 06

Phase 05 has passed independent validation on the
primary Windows Docker route.

Phase 06 Windows validation remains pending.

M05-Q03, human review, applied Cohen's Kappa,
publication approval, local secret ACLs and Docker
security-profile review remain unresolved.


## Phase 06 - Approved numerical reproducibility limitation

The original strict Windows/Linux comparison returned FAIL
for tables/geo_sensitivity.csv.

Only 19 of 11312 cells differ. The maximum absolute
difference is 3e-13 km.

Decision D59 permits an absolute tolerance of 1e-10 km
exclusively for the following columns in this file:

- common_delta_p50
- common_delta_p90
- distance_p50
- distance_p90

Every other field must remain exactly identical.

The difference is consistent with residual floating-point
precision effects. Its exact mathematical origin has not
been independently isolated.

This exception does not authorize changes to source code,
original evidence or the strict comparator. It does not
automatically extend to other files, modules or phases.

CAC, ROAS and market share remain unavailable.

The Phase 05 M05-Q03 exception, human review, applied
Cohen's Kappa and dissemination approval remain pending.

Local secret ACLs, Docker security-profile review,
privacy, licensing and public dissemination restrictions
remain documented and unresolved.

## Phase 07

Real income, costs, refunds, ROI, profits, margins, fees, commissions and returns require external accounts or event data. Freight scenarios keep all other observed quantities fixed. Amounts are nominal BRL and purchase date is a payment timing proxy. Comparative ratings are conditional on eligible delivery and response. The adjusted analysis assumes measured covariates and does not establish a causal or purchase-time predictive relationship. These historical data do not establish current commercial conditions.

Independent Windows evaluation, the local secrets ACL and Docker security profile reviews remain pending. D59 retains only its approved historical scope and the original strict FAIL. The M05-Q03 privacy exception, human adjudication, Cohen kappa and publication clearance remain open, together with the historical CAC, ROAS and market share source limitations and project data licensing restrictions.


## Phase 07 - Independent owner validation clarification

The Windows Git Bash and Docker/WSL 2 route has passed
independent validation.

Native Windows PostgreSQL and the PowerShell-specific
workflow remain untested.

The approved freight reductions are hypothetical scenarios,
not estimates of actual operating savings or profits.

Financial metrics without adequate sources remain N/D.
Statistical associations do not demonstrate causality.

M05-Q03, P05-04, P05-07, human comment review,
applied Cohen's Kappa and dissemination approval remain open.

D59 retains its original scope. The historical strict
FAIL is preserved and no tolerance is extended to Phase 07.

Local secret ACLs, Docker security-profile review,
privacy, licensing and public dissemination remain unresolved.

## Phase 08

M12 recommendations and roadmap milestones are hypothetical. Ordinal impact and
effort are transparent estimates of prioritization, without budgets or ROI.
Prospective operational approval, pilot results, evidence dates and attributable
economic outcomes remain unavailable. Unsupported rates, ROI, profits, margins,
commissions, refunds, CAC, ROAS and market share remain subject to source coverage.
KPI-37 remains N/D without an approved reviewable portfolio.

M05-Q03 and P05-04/P05-07 stay partial, with human review, applied Cohen kappa and
publication approval still pending. D59 and its strict historical FAIL retain
their exact original scope. Observational results remain historical and subject
to causal and selection limits. Publication requires privacy, licensing and
disclosure review. Secrets ACLs, Docker security profile review, native
PostgreSQL installation on Windows and independent PowerShell workflow remain open.


## Phase 08 - Independent owner validation clarification

The Windows Git Bash and Docker/WSL 2 route has passed
independent validation.

Native Windows PostgreSQL and the PowerShell-specific
workflow remain untested.

The strategic initiatives and milestones are hypothetical.
KPI-37 remains N/D without an approved reviewable
business portfolio. ROI and other unsupported financial
metrics remain N/D.

The approved freight reductions and illustrative rate
scenarios do not demonstrate causal effects, real savings,
profits or achieved business improvements.

M05-Q03, P05-04, P05-07, human comment review,
applied Cohen's Kappa and dissemination approval remain open.

D59 retains its original scope. The historical strict
FAIL is preserved and no tolerance is extended to M12.

Local secret ACLs, Docker security-profile review,
privacy, licensing and public dissemination remain unresolved.
