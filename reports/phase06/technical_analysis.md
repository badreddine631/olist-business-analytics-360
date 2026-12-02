# Fase 06 · Análisis de captación, seguimiento y territorio

PostgreSQL 17.12 en solo lectura, release histórica `48e813c021ad5813914b82a8f482bb772f2998e699ebbbb9f00bc0db6df845b5` y regla 03.1. El proceso partió de la v0.5 congelada con puerta GO. Los CSV se usaron en una segunda implementación no dependiente del SQL productivo para comprobar denominadores, vínculos e importes. [Metodología](../../docs/phase06/METHODOLOGY.md) · [Contraste](crosscheck.json)

## M07 · Marketing Analytics

### M07-Q01 · ¿Dónde se observan leads y acuerdos?

El extracto reconcilia **8.000 contactos y 842 acuerdos publicados**. En CO-02 descriptivo (julio 2017–mayo 2018) hay 7.996 contactos y 842 acuerdos asociados. Junio de 2017 es borde y sus celdas quedan protegidas. En enero–mayo de 2018 hubo **5.998 contactos**, 781 con un acuerdo publicado y uno conocido inválido. Con corte de observación de acuerdos al 01/11/2018, son 5.997 elegibles antes de los tres cierres. A 90 días hubo 677 acuerdos válidos dentro de h y 5.217 contactos sin acuerdo publicado. Otros contactos tienen acuerdo válido tras el horizonte o tras el corte. La razón 842/8.000 mezcla cobertura, acuerdos conocidos fuera de comparabilidad y plazos distintos.

Las tablas de origen, mes y página conservan denominador y resultado comparable con supresión. En la ventana principal, búsqueda orgánica aporta 1.736 contactos, pagada 1.182, social 1.051 y origen desconocido 861. En H90, orgánica 212/1.735 (12,22%), pagada 147/1.182 (12,44%), social 55/1.051 (5,23%) y desconocido 169/861 (19,63%). La tasa elevada del grupo desconocido apunta a revisar cómo se registra el canal antes de comparar eficiencia. Las páginas se agrupan con etiquetas ordinales y resto. Su posición depende de la ventana. Estas observaciones carecen de impresiones, clics, costes y trazas de atribución. CAC, ROAS y ROI publicitario quedan N/D. Captación puede exigir identificador de campaña, inversión, ventanas y reglas de atribución antes de reasignar presupuesto. La completitud del origen y el porcentaje de leads con seguimiento verificable serían primeras metas medibles. [Volumen](tables/contact_volume.csv) · [Estratos](tables/conversion_strata.csv) · [Figura](figures/m07_contactos.png)

### M07-Q02 · ¿Cuánto cambian horizonte, madurez y recorte?

| Corte de acuerdos y base | 30 d | 60 d | 90 d |
|---|---:|---:|---:|
| 01/11/2018, principal madurez dinámica y fija | 543/5.997 (9,05%) | 633/5.997 (10,56%) | 677/5.997 (11,29%) |
| 01/07/2018, dinámica | 543/5.997 (9,05%) | 536/4.812 (11,14%) | 406/3.430 (11,84%) |
| 01/07/2018, mismos contactos maduros a 90 d | 314/3.430 (9,15%) | 379/3.430 (11,05%) | 406/3.430 (11,84%) |

Con corte temprano, madurez dinámica censa 1.185 a 60 días y 2.567 a 90. Comparar 536 y 406 como deterioro confundiría la base. La curva fija sí muestra 65 acuerdos adicionales entre 30 y 60 y otros 27 antes de 90. Con corte principal, aparecen 90 y 44 adicionales en esas transiciones. Para julio–diciembre 2017 maduran 1.998 contactos con 13 acuerdos válidos antes de 90 días (0,65%). El contraste frente a 2018 es sensible a inicio de captura. Existe diciembre 2017 como zona débil de la serie de acuerdos; se conserva la cobertura de días y el diagnóstico sin cuantificar celdas escasas. El análisis no identifica estacionalidad ni retención de leads. Para decisiones de canal, comparar plazos predefinidos en una ventana fija y comprobar profundidad de captura temporal con un CRM consolidado. [Horizontes](tables/conversion_horizons.csv) · [Calendario](tables/observational_calendar.csv) · [Figura](figures/m07_conversion.png)

## M08 · Sales Intelligence

### M08-Q01 · ¿Cómo era el ciclo observado y qué perfil se puede interpretar?

En los 842 acuerdos vinculados por mql_id en CO-02, **835** tienen evento válido antes de 01/11/2018. La mediana es **14 días civiles** y el p90 **154,2**. La media está influida por cola y cobertura. Un contacto y acuerdo del mismo día aporta cero incluso si se desconoce la hora de contacto. En 2018, la mediana de enero es 17 días entre 151 acuerdos válidos y la de abril 9 días entre 180. Las filas de contacto temprano tienen poco soporte y captura incierta. En tipo de lead `online_medium`, p50 12 y p90 155,1 (330 acuerdos válidos); `online_small`, 17 y 169,2 (77). Estas diferencias descriptivas dependen de selección del acuerdo, mezcla y asignación de roles.

Hay 797 ceros declarados y 45 positivos en ingresos autodeclarados. Su significado depende del proceso de captura. Los dos grupos mantienen el código original de estado y no se usan para GMV, retorno ni ventas reales. SDR y SR constan en los 842 acuerdos, con 32 y 22 claves respectivamente. La salida usa cobertura y bandas anónimas con un mínimo de roles por banda, y no publica nombres o progreso individual. Ventas puede pedir duración por hito, cartera comparable y trazas de asignación. Medir porcentaje con perfil y eventos completos, y p50/p90 del mismo tipo de cohorte. [Ciclo](tables/sales_cycle.csv) · [Roles](tables/role_coverage.csv) · [Figura](figures/m08_ciclo.png)

### M08-Q02 · ¿Cuántos vendedores enlazados muestran actividad posterior?

Los **842** acuerdos históricos incluyen **462** sin seller enlazado y **380** enlazados con core.seller. Link no comprueba venta. Con corte operativo `2018-09-01 00:00`, las ventanas maduras D dinámicas dan 126/377 a 30 días (33,42%), 234/367 a 60 (63,76%) y 288/345 a 90 (83,48%). En común maduro a 90, son 109/345, 213/345 y 288/345. A los 90 días, **57/345** son enlazados maduros sin actividad D observada. El p50 al primer evento entre los 288 con evento es **39,09 días** (p90 76,76). No se imputa la hora de acuerdo ni se satisface N/D de tiempo con cero. Se conservan sin enlace, casos inválidos y censurados en panel de 842 por horizonte.

El corte prudente 01/08/2018 da **227/282** a 90 días (80,50%) y el técnico **314/371** (84,64%). Con todos los estados al corte principal, 290/345 muestran actividad. Esta última sensibilidad incluye cabeceras que no llegaron a estado delivered. Las ventanas tienen 2.218 pares distintos vendedor-pedido y 2.215 pedidos distintos a 90 días. El GMV **333.803,84 BRL** sumado en ventanas de acuerdo corresponde a líneas de esos vendedores. Se muestra como importe asociado, sin asignarlo al canal, a otro vendedor ni a un efecto del acuerdo. En esta población madura no hay vendedor repetido entre acuerdos; el fixture verifica que el método sí evita confundir pares únicos y recuento por acuerdo si aparecen repeticiones. La diferencia entre pares y pedidos prueba solapamiento por vendedores en una misma cesta. Ventas puede contrastar vínculo, fecha efectiva de alta, actividad previa y reglas de elegibilidad. Medir resolución de vínculos y activación con denominador rastreable, sin equiparar ausencia de observación a inactividad. [Escenarios](tables/followup_scenarios.csv) · [Estratos](tables/followup_strata.csv) · [Figura](figures/m08_actividad.png)

## M09 · Geospatial Analytics

### M09-Q01 · ¿Cómo se distribuyen actividad y cobertura territorial?

El total D en CO-01 contiene **95.461 pedidos**, **92.416 compradores persistentes**, **108.967 líneas** y **13.069.228,77 BRL** de mercancía. La suma de los importes por UF comprador o vendedor conserva el total íntegro. Cada lado mide algo distinto. SP tiene 38.797 compradores en su UF, 40.123 pedidos y **5.015.972,39 BRL** de demanda observada. En UF de vendedor, SP tiene 1.740 vendedores activos, 77.910 líneas y **8.430.558,66 BRL** atribuibles. Los compradores de varias UF y pedidos asociados a varios vendedores pueden aparecer en otros grupos. Por eso los totales propios de esos indicadores no se suman.

En GEO, 99.163/99.441 fichas de cliente y 3.088/3.095 fichas de vendedor encuentran prefijo; 98.817 y 3.047 son usables respectivamente. Se separa calidad del CEP, concordancia UF, falta de enlace y cobertura por lado. Los mapas codifican únicamente valores agregados por UF. Los vértices de la cartografía son administrativos, ajenos al dataset de transacciones. La cabecera GEO completa no mide compradores únicos ni permite estimar demanda de mercado. KPI-43 N/D. Planificación puede priorizar investigación de posibles zonas con diferencia de oferta/demanda y pedir un denominador externo compatible antes de estimar cuota. [Actividad](tables/territory.csv) · [Cobertura](tables/geo_population.csv) · [Compradores](figures/m09_compradores_uf.png) · [Vendedores](figures/m09_gmv_uf.png) · [Cobertura cartográfica](figures/m09_cobertura_uf.png)

### M09-Q02 · ¿Cuánto dependen distancias y cobertura de la referencia CEP?

| Escenario | Líneas del universo | Usables | p50 km | p90 km |
|---|---:|---:|---:|---:|
| Punto observado, p90 dispersión ≤10 km | 108.967 | 104.638 | 428,75 | 1.444,00 |
| Punto observado, ≤25 km | 108.967 | 107.191 | 430,44 | 1.446,99 |
| Punto observado, ≤50 km | 108.967 | 107.360 | 430,60 | 1.447,01 |
| Mediana por ejes, ≤25 km | 108.967 | 107.202 | 430,47 | 1.446,93 |
| Punto observado ≤25 km, ciudad concordante | 108.967 | 105.392 | 431,46 | 1.448,70 |
| Híbrido medoide en muestra | 2.404 | 2.373 | 928,54 | 2.465,21 |

El umbral estricto de ciudad excluye 1.799 líneas de la referencia primaria; el umbral 10 km excluye 2.553. La mediana recupera 11 líneas y sobre casos comunes su delta p50 es +0,002 km y p90 +0,097 km. No se compara el p50 del subconjunto medoide con el total. Entre casos geográficos comunes del subconjunto, el cambio p50 es 0 km y p90 +0,086 km. Sobre **461 prefijos** de 155 estratos, desplazamiento p90 de punto observado a medoide **0,272 km**. Se evaluaron 1.138.977 pares de candidatos en las matrices. Se excluyeron 17 prefijos con más de 500 candidatos del universo de piloto. El lector independiente verificó el objetivo del medoide en otra muestra de 49 prefijos. Se reconstruyeron las 19.015 referencias y una elección quedó en empate numérico, por lo que las variantes conservaron el punto PostgreSQL en el ancla.

El universo íntegro de cada variante conserva **2.176.408,87 BRL** de flete. En la principal, el flete sin distancia suma 37.626,97 BRL; en concordancia de ciudad sube a 75.432,47 BRL. Las tablas también muestran n y horas de entrega solo para monovendedor, con cada pedido representado una vez dentro de su banda. Ajustar la regla de calidad afecta muestra y composición territorial. Mantener referencia aprobada y reportar sensibilidad antes de evaluar corredores o explicar tarifas. [Sensibilidad](tables/geo_sensitivity.csv) · [Piloto medoide](tables/geo_medoid_sample.csv) · [Figura](figures/m09_sensibilidad.png) · [Cartografía y licencia](../../docs/phase06/CARTOGRAPHY.md)
