# Engineering Decision Log · v0.1

| ID | Situación y alternativas | Decisión aplicada | Comprobación y efectos pendientes |
|---|---|---|---|
| D01 | El inferido numérico podría perder ceros de prefijos. Pandas por defecto interpreta ciertos tokens como ausentes. | Extraer de forma temporal, leer primero texto con CSV estricto y hacer trim solo para análisis en memoria. Mantener los bytes y cabeceras. | SHA-256, CRC, pruebas de espacios y multilinea. Reglas de normalización productiva siguen abiertas. |
| D02 | Unir directamente ítems, pagos y reviews cambia el grano. Elegir base de ítem o de pago daría poblaciones distintas. | Fijar la población común, probar escenarios directos y agregación previa separada con suma en céntimos. | Conservación exacta de las dos fuentes, [fan-out](reports/phase01/fanout_checks.csv). El test mantiene la distinción entre discrepancia e inflación. |
| D03 | Ambos lados de reconciliación tienen precisión de céntimo. El error binario flotante y un umbral amplio podrían ocultar diferencias. | Convertir desde token válido a céntimos. Publicar igualdad, ±1 céntimo y diferencias mayores aparte. | Nueve tests del auditor, particiones y comparación por estado. Elegibilidad comercial por definir. |
| D04 | Fechas reales y estimadas tienen precisiones posiblemente distintas. El estado observado no incorpora su historial. | Medir por estado, en timestamp y por calendario, documentar cohortes elegibles. | 1.292 diferencias en clasificación de promesa. Falta hora operativa y semántica confirmada. |
| D05 | `review_id`, `order_id` y su combinación producen diferentes unicidades. | Mantener todas las reseñas y auditar las tres claves candidatas. | Clave compuesta única en esta copia. Quedan por evaluar reglas de negocio y sensibilidad. |
| D06 | Prefijo con una coordenada arbitraria eliminaría ambigüedad de forma irreversible. | Calcular multiplicidades, cobertura y una normalización temporal de ciudad. Evaluar mundo y rectángulo heurístico. | 17.781 prefijos con pares múltiples y 31 casos fuera de rectángulo. Pendiente geografía oficial si llega a ser necesaria. |
| D07 | El último pedido observado y una fecha de corte uniforme son alternativas de seguimiento y cambian elegibilidad. | Medir ventanas de 30/60/90 días frente a compra máxima como diagnóstico. | 17 acuerdos quedan después del corte. Densidad final muy baja, por lo que la prueba no valida seguimiento efectivo. |
| D08 | La licencia y alcance de datos pueden confundirse entre archivos, análisis y código. | Atribución separada y matriz por artefacto. Sin datos crudos, IDs, texto de reseñas ni PDFs de terceros en el snapshot. | Revisar portafolio y privacidad antes de publicación. Licencia del código pendiente. |
| D09 | La especificación previa omitía tres PDFs presentes. Editarla cambiaría la línea base. | Conservar maestro byte a byte, actualizar inventario y dejar constancia en I12. | Comparación byte a byte con el adjunto y [manifiesto de fuentes](reports/phase01/source_manifest.csv). |
| D10 | Grupos con métricas escasas podrían inducir conclusiones fuertes. | Mantener reglas, denominadores, ausencia de población y cautelas en las salidas. | Estados `DETECTED`, `NO_CASES` y `NO_POPULATION`. El perfilado estadístico describe, las pruebas de dominio evalúan coherencia. |

## Decisiones de diseño · v0.2 · 28/11/2026

| ID | Alternativas | Regla diseñada y justificación | Consecuencia, prueba y pendiente |
|---|---|---|---|
| D11 | Continuidad por remoto o snapshot | Tomar ZIP v0.1 aprobado, con CRC/manifiesto/hash y sin tocar maestro ni artefactos de fase 01. | T02-01/02. Commit de ZIP local conocido; identidad remota no comprobada. |
| D12 | Incremental, truncar o regenerar | Regeneración del extracto histórico y DML transaccional, puntero, lock e identidad lógica. Reduce complejidad y preserva rollback. | T03-04/05. Medir capacidad y tiempos posteriores. |
| D13 | Join directo y flotante o preagregar y Decimal | Mantener granos, NUMERIC exacto y preagregaciones separadas. Cero céntimos en invariantes; un céntimo solo para diagnóstico. | I01/I02 y T03-06/07. Quedan causas de diferencias de fuente. |
| D14 | SLA timestamp/calendario y exclusión transversal/por par | Principal por día por medianoche observada, sensibilidad de hora y cláusulas por tramo. | I03/I04 y T03-08. Confirmar zona y SLA. |
| D15 | Primera, última o media de reseñas | Conservar par y elegir última válida con desempate total y sensibilidad primera/media. Asociación de vendedor solo mono. | I06 y T03-09. Cobertura y selección requieren sensibilidad. |
| D16 | Arbitraria, promedio, mediana o medoide | Mayoría UF por tuplas distintas; representante observado cercano a medianas y dispersión. Evita elegir por orden de carga. | I05/I10 y T03-10. Umbral 25 km provisional. |
| D17 | Filtros directos, puente o semijoin | Importes por ítem, EXISTS para pedido asociado y límites de filtros de pagos/reseñas. | I01/I06, T04-01 y T10-01. No sumar asociados en grupos solapados. |
| D18 | Última compra técnica o corte por densidad y madurez | Feb-2017 a ago-2018 ventana de compra, cortes independientes de captación y seguimiento completo por horizonte. | I07/I11 y T03-11/13. Revisar validez y sensibilidad. |
| D19 | Métricas universales o reglas por población | O/D/U/P y cohortes con filtros explícitos. N/D y cero separados. Empates RFM/ABC y mínimos de cesta. | TK en 04–08. Auditar cobertura y cuantiles al implementar. |
| D20 | Comparación exploratoria o inferencia previa | Especificar hipótesis, IC, clusters, familias y sensibilidad por selección. Modelos explicativos con supuestos. | M11-Q01–03 y TK-36. Causalidad indeterminada. |
| D21 | Servicios gestionados o pila local | PostgreSQL 17, Python 3.12 y Streamlit por fases, Compose y alternativa nativa. Vistas antes de materializar. | T03-14, T09-01, T10-01 y T11-01. Pins exactos sujetos a instalación real. |
| D22 | Exportar detalles, ocultar nombres o suprimir agregados | Datos privados, umbral 10 contribuyentes, supresión complementaria y revisión por artefacto. | I13/I15 y T03-15/T09-02. Riesgo residual y publicación pendientes. |
| D23 | Renormalizar historia o fijar atributos | LF para texto nuevo y protección de bytes históricos. Manifiesto v0.1 archivado y copia limitada. | Verificación de índice Linux; Windows real pendiente. |
| D24 | Parchear aviso 3.13 o preservar auditoría | Reproducir aviso aislado y mantener Python 3.12 y auditor exacto. | T02-02. Ajustar después con tests de rutas Windows y regresión. |
| D25 | Inferir resultados ahora o diseñar decisiones trazables | Preguntas centrales/exploratorias y acciones con horizonte 30/90/180, evidencia y supuestos. | T02-03 y TK-37. Beneficios futuros requieren evidencia. |
| D26 | Imputar faltantes y ceros o preservarlos | Conservar cero observado, trim limitado, opcionales nullable y cuarentena estricta. | I08/I09/I14 y T03-02/11/12. Semántica de ceros abierta. |


## Independent review decisions

- D27: Validate original ZIP member names before accepting normalized paths. Preserve cross-platform security tests.
- D28: Explicitly generate JSON with LF line endings to guarantee deterministic evidence across operating systems.
