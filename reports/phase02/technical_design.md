# Diseño funcional y técnico · Olist Business Analytics 360°

**Fase 02 · v0.2 · 28/11/2026**

El diseño permite pasar de un extracto histórico a resultados explicables sobre comercio electrónico y captación de vendedores. Se conserva el snapshot v0.1 aprobado por el propietario. CRC y manifiestos confirman la copia del trabajo y los 11 CSV y cuatro PDF utilizados. La auditoría se reprodujo y generó los mismos 20 archivos. Ver [pruebas ejecutadas](test_report.md).

## Diseño y decisiones

| Decisión de diseño | Justificación y repercusión |
|---|---|
| PostgreSQL 17 local, Python 3.12 y capas separadas | El archivo original permite regenerar. Staging conserva nombres y linaje. Las tablas de núcleo protegen claves y las vistas exponen granos declarados. Se propone una transacción de publicación y rollback, con vistas antes de materializar. |
| Preagregar hechos por pedido sin perder sus diferencias | Sobre 98.665 pedidos comunes, el join directo infló pagos un 28,84%. La preagregación preservó 15.843.409,78 BRL de ítems+flete y 15.846.280,17 BRL de pagos. Los 303 deltas mayores de 1 céntimo se mantienen como diferencias diagnósticas. |
| Elegibilidad temporal por par y estado | Las 1.359 inversiones transportista/aprobación no invalidan un pedido para conteo o ventas. La comparación de promesa por día reduce sensibilidad a medianoche y mantiene variante por hora sobre la misma población de entrega válida. |
| Reseña principal y referencias geo reproducibles | El par de reseña/pedido preserva todos los registros. Última reseña válida con desempate y alternativas primera/media. Para geografía, mayoría UF y representante observado cercano a medianas con indicadores de calidad. Resúmenes de vendedor limitados a monovendedor como asociación. |
| Acuerdo con vendedor opcional y horizontes completos | Conservar los 462 acuerdos sin vendedor del extracto transaccional. Evaluar enlace y censura por separado. Un contacto sin acuerdo publicado y un vendedor no enlazado tienen estados observacionales propios. |
| Métricas de ítem y pedido con filtros distintos | Vendedor/categoría restringen ítems atribuibles. Pedidos asociados usan EXISTS y se recalculan como distintos. Pagos y ticket de pedido no se atribuyen a un ítem. |
| Ventanas y N/D explícitos | Febrero 2017 a agosto 2018 tiene 19 meses candidatos por densidad diaria. Se fija un corte candidato y se documenta sensibilidad. Las compras N/D, la censura, los vacíos y los ceros observados se presentan con motivos diferentes. |
| Minimización y publicación revisada | Agregados con umbral candidato de 10, supresión complementaria y revisión por artefacto. No reidentificación. Se mantiene la atribución y la decisión independiente sobre publicación y licencia del código. |

Las alternativas, consecuencias, prueba y responsable están en [DECISION_LOG.md](../../DECISION_LOG.md) y [tratamiento I01–I15](../../docs/phase02/ISSUE_TREATMENT.md). Los extremos de dominio, exclusiones y tipos se documentan en [transformaciones](../../docs/phase02/TRANSFORMATION_SPEC.md). El [modelo](../../docs/phase02/DATA_MODEL.md) usa 11 tablas de staging, 14 tablas core, 3 de operaciones y 13 vistas. Los seis diagramas incluyen fuentes editables y renders SVG. El catálogo tabular documenta 70 columnas originales y 171 campos de linaje derivados o proyectados. Los volúmenes históricos son referencias, sin medición aún de rendimiento de un motor PostgreSQL.

## Cobertura funcional

El [catálogo](../../KPI_CATALOG.md) mantiene KPI-01–09 y amplía a 49 indicadores. Define importes, tiempo, retención, cesta, captación, cobertura y rendimiento. CAC, ROI, ROAS, beneficio/margen, comisiones, cuota de mercado, abandono definitivo y devoluciones quedan como N/D en las fuentes actuales. Los 12 módulos se concretan en 32 [preguntas](../../docs/phase02/BUSINESS_QUESTIONS.md). Incluyen descomposición de mezcla, cohortes con censura, scorecard monovendedor, contrastes con dependencia e intervalos y un protocolo de recomendaciones verificables. Las 16 páginas y el consumo opcional Power BI se diseñan con rutas, filtros, vistas, wireframes y control de datos.

El paquete contiene contratos y validadores. Los prototipos ejecutados son comprobaciones documentales, cálculos aislados de fórmulas y regresión de la auditoría histórica. El pipeline productivo, la carga PostgreSQL, las métricas ejecutadas, el tablero, BI y los módulos analíticos corresponden a fases posteriores. Las [73 pruebas](../../docs/phase02/TEST_PLAN.md) distinguen el estado real de comprobaciones y ejecución planificada.

## Cuestiones abiertas

- Confirmar dominio y precisión de timestamps, reglas de promesa y corte operativo de compras y CRM. Los umbrales de cobertura, mayoría y dispersión se prueban con sensibilidad.
- Confirmar significado de discrepancias, ceros declarados, devoluciones, comisiones y costes si se obtienen fuentes suficientes.
- Probar setup y regresión Windows, retención/recuperación de datos, atomicidad y permisos. Fijar pins y medir rendimiento antes de introducir materialización.
- Revisar propósito y privacidad de datos/artefactos, sin asumir identidad de los bytes con el editor. Compromisos de publicación y licencia del código quedan para la revisión del propietario.

[Estado de aceptación P02](../../PROJECT_STATUS.md) · [Criterios de fase 03](../../docs/phase02/PHASE03_ACCEPTANCE.md) · [Traspaso](../../HANDOFF.md).
