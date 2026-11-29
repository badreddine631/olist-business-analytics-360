# Guía de aprendizaje y defensa · Fase 03

1. **Del diseño a tablas.** Compara el [modelo Fase 02](../../docs/phase02/DATA_MODEL.md) con [object_inventory.csv](object_inventory.csv). Un cliente de pedido no equivale a un comprador persistente. Los 462 acuerdos sin vínculo siguen en core, con un vínculo derivado nullable.
2. **COPY y tipos.** Sigue [source.py](../../scripts/phase03/source.py), [typing_rules.py](../../scripts/phase03/typing_rules.py) y [pipeline.py](../../scripts/phase03/pipeline.py). El ZIP conserva los bytes y COPY transmite lotes de registros tipados. Decimal/NUMERIC conserva céntimos y un CEP requiere cinco caracteres.
3. **PK, FK y UK.** Explora [migraciones](../../database/migrations/) y [promote.sql](../../database/phase03/promote.sql). Una reseña usa par de claves. Dos pagos del mismo pedido pueden tener ordinal diferente. Una FK permite que un padre carezca de hijos.
4. **Vistas y planes.** Compara [order_fact](../../database/migrations/003_order_and_line_marts.sql) con [reconciliation.sql](../../database/phase03/reconciliation.sql). Abre [planes](performance.json) y localiza escaneo, join y agregado. Relaciona filas estimadas y reales, buffers, memoria de ordenación y estado de caché.
5. **Publicación.** En [pipeline.py](../../scripts/phase03/pipeline.py) localiza staging temporal, lock, DML, invariantes y puntero. Distingue misma huella de mismo intento. Repeatable Read permite que un lector mantenga su versión mientras se publica o revierte otra.
6. **Permisos y recuperación.** Lee [005_access.sql](../../database/migrations/005_access.sql), [006_statistics.sql](../../database/migrations/006_statistics.sql) y [pruebas de motor](../../scripts/phase03/integration.py). Las vistas de consumo no permiten navegar al dato base. Un dump privado se recupera separado antes de mover el acceso.

## Ejercicios

| Ejercicio | Resultado esperado |
|---|---|
| Conciliar ítems y pagos por estado/mes | El mismo conjunto de pedidos exige dos sumas independientes. Agregar reseñas previamente o mantenerlas fuera. |
| Insertar en un fixture pago cero, cuota cero y ausencia | Cero permanece valor observado. NULL se excluye del importe completo en esa población. |
| Simular un CEP con empate entre dos UF y un duplicado | Un duplicado no vota dos veces. Sin estado dominante, distancia N/D. |
| Leer reseña CSV multilínea con espacios | Un ordinal lógico, formato estricto y diferencia entre campo vacío y espacios. |
| Comparar plan de consulta de pagos con y sin filtro de completitud | Explicar poblaciones distintas y separar coste de consulta de exactitud. |
| Interrumpir un escritor en una base de test tras DML | Puntero e importes previos intactos, rechazo del escritor rival y nuevo intento posible. |
| Restaurar en otra base y cambiar un parámetro de corte | Distinguir identidad lógica, release_key y metadato de intento. |

## Preguntas de entrevista

- **¿Por qué COPY y staging de candidato?** Reduce cruces cliente-servidor y valida claves, tipos y relaciones antes de publicar.
- **¿Cuándo se usa un céntimo de tolerancia?** Solo para etiquetar la diferencia entre fuentes completas. La igualdad línea-mart por cada fuente exige cero céntimos.
- **¿Para qué advisory lock si ya hay PK?** La PK evita duplicados en una tabla. El lock serializa una transición que afecta a varias tablas y a un puntero.
- **¿Por qué DML y Repeatable Read?** El lector antiguo puede seguir viendo sus filas durante una publicación atómica.
- **¿Qué guarda la cuarentena?** Hash/ordinal de origen por intento, regla y disposición. El valor original se conserva en su ámbito privado.
- **¿Qué prueba un restore?** Que huellas ordenadas y sumas se recuperan en otra base. IDs de intento y tiempos operativos no definen el contenido.
- **¿Qué significa una ausencia en el funnel?** Puede ser censura o falta de observación. El vínculo de vendedor y la ventana se evalúan por separado.

Work implementó y ejercitó la ruta Linux y las comprobaciones. El propietario ya validó el baseline en Windows y auditará la ejecución operativa local de v0.3.
