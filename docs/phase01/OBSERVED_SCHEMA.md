# Relaciones observadas

La cardinalidad en los diagramas representa máximos entre claves coincidentes, en el orden de los nodos de izquierda a derecha. Los mínimos, coberturas y diferencias en claves sin coincidencia quedan en [relationship_checks.csv](../../reports/phase01/relationship_checks.csv). La clave de unión y las relaciones de identificadores siguen el grano de las fuentes.

## Pedidos y registros asociados

```mermaid
flowchart TD
    O["Pedidos"]
    O ---|"R01 · customer_id · 1:1"| C["Clientes de pedido"]
    O ---|"R02 · order_id · 1:N"| I["Ítems"]
    O ---|"R05 · order_id · 1:N"| P["Pagos"]
    O ---|"R06 · order_id · 1:N"| R["Reseñas"]
    I ---|"R03 · product_id · N:1"| PR["Productos"]
    PR ---|"R07 · categoría · N:1"| TR["Traducciones"]
    I ---|"R04 · seller_id · N:1"| S["Vendedores"]
```

R13 agrupa los registros de clientes de pedido por identidad persistente del comprador. El autojoin medido solo evidencia el riesgo de multiplicación. R06 conserva multiplicidad por `review_id` y por `order_id`.

## Captación y geografía

```mermaid
flowchart TD
    D["Acuerdos ganados"]
    D ---|"R10 · mql_id"| L["Leads"]
    D ---|"R11 · seller_id"| S["Vendedores"]
    D ---|"R12 · seller_id"| I["Ítems"]
    S ---|"R09 · prefijo CEP · N:N"| G["Observaciones geográficas"]
    C["Clientes de pedido"] ---|"R08 · prefijo CEP · N:N"| G
```

Los enlaces R10–R12 requieren cotejar multiplicidades de claves coincidentes y de todas las claves. Los enlaces R08 y R09 usan un prefijo textual como referencia aproximada. Las coordenadas y etiquetas múltiples por prefijo impiden utilizarlo como clave única de la tabla geográfica. El [informe técnico](../../reports/phase01/technical_audit.md) interpreta la cobertura.
