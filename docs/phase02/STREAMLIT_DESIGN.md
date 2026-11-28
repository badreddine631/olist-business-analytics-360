# Diseño de Streamlit y consumo BI

[Contratos de las 16 páginas](contracts/pages.csv) · [Catálogo de indicadores](../../KPI_CATALOG.md)

Navegación prevista: **Inicio** (Home, Executive Overview), **Comercio** (Sales, Customer, Product, Financial), **Operaciones** (Logistics, Customer Experience, Seller Performance, Geospatial), **Captación** (Marketing, Sales Intelligence), **Estrategia** (Statistical Insights, Business Strategy) y **Control** (Data Quality, Metodología/Limitaciones). Cada página orienta una decisión y vincula contrato, cobertura y fuente. Los contratos CSV identifican vistas, visuales, estados/fechas, filtros, niveles y salida permitida.

## Wireframes de baja fidelidad

| Zona | Executive Overview | Financial | Data Quality |
|---|---|---|---|
| Cabecera | Executive Overview · periodo N/D | Financial · BRL · compra N/D | Estado de datos · release N/D |
| Controles | Periodo, UF de comprador, selector de corte | Periodo, UF, estado y método en panel de pagos | Serie, fuente, regla y severidad |
| Indicadores | Entregados N/D · GMV N/D · Ticket N/D | Ítems N/D · Pagos N/D · Comparables N/D | Filas verificadas N/D · Fechas aptas N/D |
| Gráfico | Evolución por mes con cobertura | Diferencia en BRL; distribución de medios separada | Días observados por mes y tabla de incidencias |
| Contexto | Fuente, unidad, n, restricciones activas, metodología | Clave de población, rollups y botón de exportación controlada | Fuente, prueba ejecutada o planificada y enlace a reglas |

| Zona | Página analítica | Captación | Metodología / Límites |
|---|---|---|---|
| Cabecera | Pregunta, periodo N/D, release y unidad | Contacto o acuerdo, horizonte, cohorte N/D | Criterios de cálculo, fecha y versión |
| Controles | Solo filtros compatibles. Ver selector de grano | Origen/contacto o acuerdo/vínculo según página | Búsqueda textual por KPI |
| Cuerpo | Resultado agregado N/D; gráfico y tabla accesible | Cohortes, actividad y cobertura. N/D por censura | Definición, exclusiones, fuentes, licencia y ejemplos |
| Pie | n, fuente, criterio de validez, estado de filtros | n y advertencia de muestra; fecha de corte | Enlaces a guía, QA y documentación |

## Comportamiento funcional

- La barra lateral conserva idioma y, dentro de páginas comerciales, un contexto período de compra/UF del comprador. Captación usa su contexto de contacto o acuerdo, separado. El estado de pedido se activa donde la población admite más de un estado. En indicadores fijos delivered se muestra estado informativo. Al cambiar de página se muestran solo filtros válidos. Se preserva la selección anterior dentro de su dominio, con indicación de incompatibilidad y opción de reset. Un filtro sin efecto no aparece como aplicado.
- Selección de vendedor, categoría y producto restringe actividad atribuible en ítems. Un visual de pedidos asociados usa EXISTS y lo indica. El KPI de pagos, ticket, conciliación global y puntuación a grano reseña no se recalculan como si esas dimensiones asignasen los hechos. Mostrar “N/D · filtro no aplicable” si un contexto intenta aplicar una combinación no soportada, y permitir quitarlo. Solo el panel de pagos recibe método.
- En carga, marcador con texto “Consultando” y sin valores caducados. Vacío con población y condición explicadas. Sin datos, error de conexión o consulta → N/D con motivo, acción local “Reintentar” y código de incidencia sin DSN o traceback. Cero con población observable lleva denominador; censura, insuficiencia, fuente ausente y supresión tienen motivos distintos. No rellenar con números ficticios.
- Interfaz responsiva de una columna en móvil y hasta tres KPI por fila amplia. Navegación por teclado, foco visible, nombres en controles, orden de lectura, contraste WCAG AA como objetivo a probar, unidades y rótulos accesibles, tabla equivalente para mapas y gráficos. Color adicional a texto/icono no sustituye estado. Leyendas y denominador en gráfico y exportación.
- Exportación local solo de agregados de la vista actual tras revisar tamaño, filtros y supresión. Incluir versión de métrica y datos, n publicable, fecha de corte, unidad BRL donde corresponda, fuente y aviso. Fase 09 verifica que exporte los mismos resultados que se ven y que no contagie filtros ni permita reconstruir celdas pequeñas.
- La función semántica recibe filtros tipados y parámetros. SQL parametrizado, límites de resultado y consultas agregadas a la base; nunca traer geolocalización cruda a interfaz. Interacciones sobre cestas se limitan al top de resultados, con universo explícito. Separar vista, dominio/calendario, modelos SQL y serialización.
- `st.cache_resource` para recurso de conexión apropiado y seguro entre sesiones; `st.cache_data` para agregados después de autorización, sin resultado privado de otro usuario. Clave incluye release_key, metric_version, configuración de privacidad, idioma si cambia pauta de salida, ventana, parámetros y contexto de permisos. TTL candidato 10 min y límite de entradas candidato 128 por proceso, validar memoria/latencia con carga real. Cambio de release obliga a clave distinta; al fallar refresh no mostrar dato anterior como vigente. Ejecución de consultas relacionadas en snapshot PostgreSQL coherente.
- Verificar 16 rutas, cambios de contexto, datos vacíos/desconectados, supresión, paridad con informe, accesibilidad y rendimiento en fase 09. Rendimiento y disponibilidad quedan por medir en entorno propio.

## Contrato futuro Power BI

Conexión privada a salidas locales autorizadas de grano claro o kit con tablas agregadas, diagrama, guía Windows y medidas verificables. Una dimensión de compra, una de contacto y una de acuerdo con rutas controladas según grano. Uno-a-muchos de dimensión a hechos, sin relaciones bidireccionales automáticas. Separar visuales que necesitan denominador de pedido, ítem, línea de pago o lead. Ocultar campos de claves internas y deshabilitar publicación de filas detalladas. Antes de distribuir PBIX o extractos evaluar si contienen datos importados. Las medidas previstas se expresan en semántica reproducible:

| Medida futura | Semántica | Prueba |
|---|---|---|
| GMV | Sumar precio solo de ítems elegibles con filtro de dimensiones de ítem. | KPI-01/TK-01. |
| Pago registrado | Sumar líneas elegibles filtradas por método y compra. Con filtro de producto o vendedor, no exponer KPI incompatible. | KPI-03/TK-03 y T10-01. |
| Ticket | Dividir suma de precio+flete de pedidos completos entre el número de esos pedidos, devolviendo BLANK cuando corresponda. | KPI-04/TK-04. |
| Retraso | Dividir tardíos por pares elegibles, con fecha calendario y selección por pedido. | KPI-05/TK-05. |
| Leads y acuerdos | Contar grano lead y condiciones de cohorte/horizonte antes de dividir. | KPI-07/TK-07 y T10-01. |

No se entregan consultas de producción ni artefactos BI en esta fase. El [plan de pruebas](TEST_PLAN.md) contiene la validación para fase 09/10.
