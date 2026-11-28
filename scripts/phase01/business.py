"""Domain checks. Calculations remain diagnostic and preserve the input grain."""

import pandas as pd

from audit import distribution, json_text, key_counts, percent, quantiles


def ready(audit, table, *columns):
    return table in audit.clean and set(columns).issubset(audit.clean[table].columns)


def audit_business(audit):
    orders(audit)
    item_payment_checks(audit)
    reviews_products(audit)
    geography(audit)
    funnel(audit)
    if ready(audit, "customers", "customer_unique_id"):
        counts = key_counts(audit.clean["customers"], "customer_unique_id")
        audit.check("CUSTOMER_REPEAT", "customers", "Compradores con más de un registro de cliente",
                    counts.gt(1).sum(), len(counts), "medium", "observation",
                    "El recuento por customer_id no mide compradores únicos",
                    "Definir recompra sobre pedidos elegibles y ventanas comparables")


def orders(audit):
    columns = {
        "purchase": "order_purchase_timestamp", "approval": "order_approved_at",
        "carrier": "order_delivered_carrier_date", "delivery": "order_delivered_customer_date",
        "estimate": "order_estimated_delivery_date",
    }
    if not ready(audit, "orders", "order_status", *columns.values()):
        return
    dates = pd.DataFrame({role: audit.parsed["orders"][column] for role, column in columns.items()})
    dates["status"] = audit.clean["orders"]["order_status"].fillna("[missing]")
    pairs = [
        ("approval", "purchase"), ("carrier", "purchase"), ("delivery", "purchase"),
        ("carrier", "approval"), ("delivery", "approval"), ("delivery", "carrier"), ("estimate", "purchase"),
    ]
    for status, group in [("ALL", dates), *list(dates.groupby("status", sort=True))]:
        suffix = status.upper()
        for role in columns:
            required = role in {"purchase", "estimate"} or status == "delivered"
            missing = group[role].isna().sum()
            severity = "high" if required else "low"
            nature = "integrity" if required else "state_dependent"
            audit.output["order_status_dates"].append(dict(
                status=status, field=columns[role], orders=len(group), missing_or_invalid=int(missing),
                pct=percent(missing, len(group)), assumption="esperado" if required else
                "depende del estado o agregado de estados" if status == "ALL" else "depende del estado",
            ))
            audit.check(f"DATE_MISSING_{role}_{suffix}", "orders", f"{status}: fecha {role} ausente o inválida",
                        missing, len(group), severity, nature, "Reduce el denominador temporal elegible",
                        "Documentar ausencias por estado y no imputar fechas")
        for later, earlier in pairs:
            both = group[later].notna() & group[earlier].notna()
            reverse = group.loc[both, later].lt(group.loc[both, earlier])
            day_reverse = group.loc[both, later].dt.normalize().lt(group.loc[both, earlier].dt.normalize())
            audit.output["date_sequence"].append(dict(
                status=status, later_event=later, earlier_event=earlier, eligible=int(both.sum()),
                reversed_timestamp=int(reverse.sum()), reversed_calendar_day=int(day_reverse.sum()),
                reversed_only_within_day=int(reverse.sum()-day_reverse.sum()), pct=percent(reverse.sum(), both.sum()),
                note="Estimación, no evento real" if later == "estimate" else "Eventos registrados",
            ))
            audit.check(f"SEQ_{later}_{earlier}_{suffix}", "orders",
                        f"{status}: {later} anterior a {earlier} en timestamp",
                        reverse.sum(), both.sum(), "medium" if later == "estimate" else "high",
                        "time_semantics" if later == "estimate" else "integrity",
                        "Distorsiona duración o lectura de promesa", "Revisar secuencia y precisión de origen",
                        "Dos fechas presentes, orden temporal invertido")
    non_delivered = dates.loc[dates.status.ne("delivered")]
    audit.check("ACTUAL_DELIVERY_NOT_DELIVERED", "orders", "Fecha de entrega real en un estado distinto de delivered",
                non_delivered.delivery.notna().sum(), len(non_delivered), "medium", "state_dependent",
                "La marca y el estado pueden representar momentos distintos",
                "Conservar ambos campos y verificar la historia de estados")
    full = dates[["delivery", "estimate"]].dropna()
    timestamp_late = full.delivery.gt(full.estimate)
    day_late = full.delivery.dt.normalize().gt(full.estimate.dt.normalize())
    audit.check("ETA_HOUR_SENSITIVITY", "orders", "Entrega después de estimación por hora y no por día",
                (timestamp_late & ~day_late).sum(), len(full), "high", "analytical_risk",
                "La misma población cambia al comparar horas frente a fechas",
                "Definir promesa a nivel día o documentar resolución temporal", "Entrega en el mismo día estimado")


def domain_check(audit, table, column, checks):
    if not ready(audit, table, column):
        return
    valid = audit.parsed[table][column].dropna()
    for code, rule, predicate, severity, action in checks:
        count = predicate(valid).sum()
        audit.check(code, table, f"{column} {rule}", count, len(valid), severity, "domain",
                    "Cambia la población o la interpretación de la magnitud", action, rule)


def exact_cents(tokens, parsed):
    valid = tokens.loc[parsed.notna()]
    parts = valid.str.extract(r"^([+-]?)([0-9]+)(?:\.([0-9]{1,2}))?$")
    cents = parts[1].astype("int64") * 100 + parts[2].fillna("").str.pad(2, side="right", fillchar="0").astype("int64")
    return cents.where(parts[0].ne("-"), -cents).astype("Int64").reindex(tokens.index)


def item_payment_checks(audit):
    for table, fields in (("order_items", ("price", "freight_value")), ("payments", ("payment_value",))):
        for column in fields:
            domain_check(audit, table, column, [
                (f"NEG_{column}", "menor que cero", lambda x: x.lt(0), "high", "Investigar naturaleza y definición"),
                (f"ZERO_{column}", "igual a cero", lambda x: x.eq(0), "medium", "Separar cero válido de incidencia"),
            ])
    shipping_limit(audit)
    domain_check(audit, "payments", "payment_installments", [
        ("INSTALLMENTS_ZERO", "cero cuotas", lambda x: x.eq(0), "medium", "Revisar método de pago y significado del cero"),
        ("INSTALLMENTS_NEG", "cuotas negativas", lambda x: x.lt(0), "high", "Verificar registro y proveedor"),
    ])
    for table, column in (("order_items", "order_item_id"), ("payments", "payment_sequential")):
        domain_check(audit, table, column, [
            (f"ORDINAL_{table}", "ordinal inferior a uno", lambda x: x.lt(1), "high", "Revisar si existen posiciones no válidas"),
        ])
    if ready(audit, "payments", "payment_type", "payment_installments", "payment_value"):
        installments = audit.parsed["payments"]["payment_installments"]
        values = audit.parsed["payments"]["payment_value"]
        for method, group in audit.clean["payments"].groupby("payment_type", sort=True, dropna=False):
            selection = group.index
            audit.output["payment_methods"].append(dict(
                method=str(method), rows=len(group), missing_installments=int(installments.loc[selection].isna().sum()),
                zero_installments=int(installments.loc[selection].eq(0).sum()),
                zero_value=int(values.loc[selection].eq(0).sum()),
                installments_quantiles_json=json_text(quantiles(installments.loc[selection].dropna())),
                installments_frequency_json=json_text({int(k): int(v) for k, v in installments.loc[selection].value_counts().items()}),
            ))
    if not (ready(audit, "orders", "order_id", "order_status")
            and ready(audit, "order_items", "order_id", "price", "freight_value")
            and ready(audit, "payments", "order_id", "payment_value")):
        return
    raw_items, raw_payments = audit.clean["order_items"], audit.clean["payments"]
    orders_frame = audit.clean["orders"][["order_id", "order_status"]].dropna(subset=["order_id"])
    items = raw_items[["order_id"]].assign(cents=(
        exact_cents(raw_items["price"], audit.parsed["order_items"]["price"])
        + exact_cents(raw_items["freight_value"], audit.parsed["order_items"]["freight_value"])
    ))
    payments = raw_payments[["order_id"]].assign(
        cents=exact_cents(raw_payments["payment_value"], audit.parsed["payments"]["payment_value"]))
    item_rollup = monetary_rollup(items, "items")
    payment_rollup = monetary_rollup(payments, "payments")
    joined = orders_frame.merge(item_rollup, on="order_id", how="outer", validate="one_to_one").merge(
        payment_rollup, on="order_id", how="outer", validate="one_to_one")
    joined["order_status"] = joined.order_status.fillna("[no orders header/status]")
    for status, group in [("ALL", joined), *list(joined.groupby("order_status", sort=True))]:
        has_items = group.items_rows.notna()
        has_payments = group.payments_rows.notna()
        both = has_items & has_payments
        valid = both & group.items_valid.eq(group.items_rows) & group.payments_valid.eq(group.payments_rows)
        delta = (group.loc[valid, "payments_cents"] - group.loc[valid, "items_cents"]).astype("int64")
        outside = delta.abs().gt(1)
        audit.output["payment_reconciliation"].append(dict(
            status=status, orders_in_union=len(group), with_items=int(has_items.sum()), with_payments=int(has_payments.sum()),
            only_items=int((has_items & ~has_payments).sum()), only_payments=int((has_payments & ~has_items).sum()),
            neither=int((~has_items & ~has_payments).sum()), with_both=int(both.sum()), pct_with_both=percent(both.sum(), len(group)),
            comparable=len(delta), invalid_amount_in_both=int(both.sum()-len(delta)),
            exact=int(delta.eq(0).sum()), positive=int(delta.gt(0).sum()), negative=int(delta.lt(0).sum()),
            nonzero_within_one_cent=int((delta.abs().eq(1)).sum()), outside_one_cent=int(outside.sum()),
            pct_outside_one_cent=percent(outside.sum(), len(delta)), net_delta_cents=int(delta.sum()),
            delta_quantiles_cents_json=json_text(quantiles(delta)),
            abs_delta_quantiles_cents_json=json_text(quantiles(delta.abs())),
            abs_delta_buckets_json=json_text({"0": int(delta.eq(0).sum()), "1": int(delta.abs().eq(1).sum()),
              "2-100": int(delta.abs().between(2, 100).sum()), "101-1000": int(delta.abs().between(101, 1000).sum()),
              "1001+": int(delta.abs().gt(1000).sum())}),
        ))
        audit.check(f"PAY_RECON_{status}", "order_items–payments", f"{status}: diferencia absoluta > 1 céntimo",
                    outside.sum(), len(delta), "high", "unexplained_difference",
                    "Suma de pagos y suma de precio más flete no son intercambiables",
                    "Trazar casos por estado. No imputar una causa", "|pagos − ítems y flete| > BRL 0,01")

    if ready(audit, "reviews", "order_id"):
        fan_out(audit, orders_frame, items, payments, audit.clean["reviews"][["order_id"]], joined)


def shipping_limit(audit):
    if not (ready(audit, "order_items", "order_id", "shipping_limit_date")
            and ready(audit, "orders", "order_id", "order_purchase_timestamp", "order_approved_at")):
        return
    items = audit.clean["order_items"][["order_id"]].assign(
        limit=audit.parsed["order_items"]["shipping_limit_date"]).dropna(subset=["order_id"])
    orders_frame = audit.clean["orders"][["order_id"]].assign(
        purchase=audit.parsed["orders"]["order_purchase_timestamp"],
        approval=audit.parsed["orders"]["order_approved_at"]).dropna(subset=["order_id"])
    paired = items.merge(orders_frame, on="order_id", validate="many_to_one")
    for label in ("purchase", "approval"):
        scoped = paired[["limit", label]].dropna()
        reversed_times = scoped["limit"].lt(scoped[label])
        audit.check(f"ITEM_LIMIT_BEFORE_{label.upper()}", "order_items–orders",
                    f"Límite de envío anterior a {label}", reversed_times.sum(), len(scoped),
                    "medium", "time_semantics", "Puede distorsionar plazos concedidos al vendedor",
                    "Confirmar semántica y precisión de los relojes antes de definir plazo")
    cutoff = orders_frame.purchase.max()
    scoped = paired["limit"].dropna()
    audit.check("ITEM_LIMIT_AFTER_LAST_PURCHASE", "order_items–orders",
                "Límite de envío posterior a la última compra observada", scoped.gt(cutoff).sum(), len(scoped),
                "low", "coverage", "La fecha límite puede superar la última compra del extracto",
                "Validar plazos muy largos separadamente. Un plazo posterior es posible")
    scoped = paired[["limit", "purchase"]].dropna()
    long = (scoped["limit"] - scoped.purchase).dt.total_seconds().gt(90 * 86400)
    audit.check("ITEM_LIMIT_OVER_90D", "order_items–orders",
                "Límite de envío más de 90 días después de compra", long.sum(), len(scoped),
                "medium", "heuristic", "Plazos extremos afectan distribuciones",
                "Comprobar definición del límite y casos extremos sin descartarlos", "Umbral diagnóstico de 90 días")


def monetary_rollup(frame, label):
    groups = frame.dropna(subset=["order_id"]).groupby("order_id", sort=False).cents
    return pd.concat([groups.size().rename(label+"_rows"), groups.count().rename(label+"_valid"),
                      groups.sum(min_count=1).rename(label+"_cents")], axis=1).reset_index()


def fan_out(audit, orders_frame, items, payments, reviews, rolled):
    items = items.dropna(subset=["order_id"]).rename(columns={"cents": "items_cents"})
    payments = payments.dropna(subset=["order_id"]).rename(columns={"cents": "payments_cents"})
    reviews = reviews.dropna().assign(review_rows=1)
    order_ids = orders_frame[["order_id"]]
    # Common and explicit population keeps join inflation separate from coverage.
    scope = order_ids[order_ids.order_id.isin(items.order_id) & order_ids.order_id.isin(payments.order_id)]
    item_scope, payment_scope = items[items.order_id.isin(scope.order_id)], payments[payments.order_id.isin(scope.order_id)]
    base_i, base_p = int(item_scope.items_cents.sum()), int(payment_scope.payments_cents.sum())
    pre = scope.merge(rolled[["order_id", "items_cents", "payments_cents"]], on="order_id", validate="one_to_one")
    naive = scope.merge(item_scope, on="order_id").merge(payment_scope, on="order_id")
    with_reviews = naive.merge(reviews, on="order_id", how="left")
    for scenario, frame, row_count in (
        ("independent_raw", None, None), ("items_x_payments", naive, len(naive)),
        ("items_x_payments_x_reviews_left", with_reviews, len(with_reviews)), ("preaggregated_by_order", pre, len(pre)),
    ):
        items_total = int(frame.items_cents.sum()) if frame is not None else base_i
        payments_total = int(frame.payments_cents.sum()) if frame is not None else base_p
        audit.output["fanout_checks"].append(dict(
            scenario=scenario, order_population=len(scope), rows=row_count, item_source_rows=len(item_scope),
            payment_source_rows=len(payment_scope), items_total_cents=items_total, payments_total_cents=payments_total,
            items_delta_cents=items_total-base_i, payments_delta_cents=payments_total-base_p,
            items_delta_pct=percent(items_total-base_i, base_i), payments_delta_pct=percent(payments_total-base_p, base_p),
        ))
    if len(pre) != len(scope) or int(pre.items_cents.sum()) != base_i or int(pre.payments_cents.sum()) != base_p:
        raise AssertionError("Preaggregation changed the scoped row count or independent monetary totals")
    audit.check("FANOUT_naive", "orders–order_items–payments–reviews",
                "Pedidos de la población común repetidos por unión ingenua con reseñas",
                with_reviews.order_id.duplicated(keep=False).groupby(with_reviews.order_id).any().sum(),
                len(scope), "critical", "analytical_risk", "Duplica valores monetarios y sesga agregaciones",
                "Preagregar cada hecho por pedido y conciliar ambas sumas antes de integrar")


def reviews_products(audit):
    domain_check(audit, "reviews", "review_score", [
        ("REVIEW_SCORE", "fuera del rango 1–5", lambda x: ~x.between(1, 5), "high", "Excluir solo tras definir una regla aprobada"),
    ])
    if ready(audit, "reviews", "review_comment_title", "review_comment_message", "review_answer_timestamp", "review_creation_date"):
        frame = audit.clean["reviews"]
        counts = frame[["review_comment_title", "review_comment_message"]].notna().value_counts()
        for (title, text), count in counts.items():
            audit.output["review_text_coverage"].append(dict(
                title_present=bool(title), message_present=bool(text), review_rows=int(count),
                reviews_population=len(frame), pct=percent(count, len(frame)),
            ))
        creation, response = (audit.parsed["reviews"][c] for c in ("review_creation_date", "review_answer_timestamp"))
        both = creation.notna() & response.notna()
        audit.check("REVIEW_SEQUENCE", "reviews", "Respuesta antes de creación entre marcas válidas",
                    response.loc[both].lt(creation.loc[both]).sum(), both.sum(), "medium", "integrity",
                    "Afecta duración de respuesta", "Comprobar ambos relojes y su significado")
    for column in ("product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm",
                   "product_name_lenght", "product_description_lenght", "product_photos_qty"):
        domain_check(audit, "products", column, [
            (f"NEG_{column}", "magnitud negativa", lambda x: x.lt(0), "high", "Investigar valor incompatible con la unidad"),
            (f"ZERO_{column}", "magnitud cero", lambda x: x.eq(0), "medium", "Revisar si representa ausencia o cero real"),
        ])
    if ready(audit, "products", "product_category_name") and ready(
            audit, "category_translation", "product_category_name", "product_category_name_english"):
        products = audit.clean["products"].product_category_name
        translations = audit.clean["category_translation"].dropna(subset=["product_category_name", "product_category_name_english"])
        translated = products.isin(translations.product_category_name)
        missing = products.notna() & ~translated
        audit.check("PRODUCT_UNTRANSLATED", "products", "Categoría presente sin traducción inglesa no vacía",
                    missing.sum(), products.notna().sum(), "medium", "coverage",
                    "Puede excluir productos en un join con diccionario", "Conservar categoría en portugués")
        for label, mask in (("absent", products.isna()), ("untranslated", missing), ("translated", translated)):
            audit.output["translation_coverage"].append(dict(
                status=label, products=int(mask.sum()), denominator=len(products),
                distinct_categories=products[mask].nunique(), pct=percent(mask.sum(), len(products)),
            ))


def normalized_city(values):
    return (values.str.normalize("NFKD").str.encode("ascii", "ignore").str.decode("ascii")
            .str.lower().str.replace(r"[^a-z0-9]+", " ", regex=True).str.strip())


def geography(audit):
    fields = ("geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng", "geolocation_city", "geolocation_state")
    if not ready(audit, "geolocation", *fields):
        return
    for column, lower, upper in (("geolocation_lat", -90, 90), ("geolocation_lng", -180, 180)):
        domain_check(audit, "geolocation", column, [
            (f"GEO_WORLD_{column}", f"fuera del rango mundial [{lower}, {upper}]",
             lambda x, a=lower, b=upper: ~x.between(a, b), "high", "Separar coordenadas imposibles"),
        ])
    geo = audit.clean["geolocation"].loc[:, list(fields)].copy()
    geo.columns = ["prefix", "lat", "lng", "city", "state"]
    geo["lat"] = audit.parsed["geolocation"]["geolocation_lat"]
    geo["lng"] = audit.parsed["geolocation"]["geolocation_lng"]
    geo["normalized_city"] = normalized_city(geo.city)
    both = geo.lat.notna() & geo.lng.notna()
    # Deliberately broad diagnostic rectangle including offshore territory.
    out = both & (~geo.lat.between(-34, 6) | ~geo.lng.between(-74, -25))
    audit.check("GEO_BRAZIL_RECTANGLE", "geolocation", "Coordenadas fuera del rectángulo heurístico de Brasil",
                out.sum(), both.sum(), "medium", "heuristic", "Puede distorsionar mapas y distancias",
                "Validar contra polígono BR y referencias antes de corregir", "Lat fuera de [−34, 6] o lon fuera de [−74, −25]")
    prefix = geo.groupby("prefix", sort=False)
    coordinate_counts = geo.dropna(subset=["prefix", "lat", "lng"]).drop_duplicates(["prefix", "lat", "lng"]).groupby("prefix").size()
    city_raw_counts, city_norm_counts, state_counts = (prefix[c].nunique() for c in ("city", "normalized_city", "state"))
    geo_metrics = audit.output["geolocation_diagnostics"]
    for label, counts in (
        ("rows_per_prefix", prefix.size()), ("coordinate_pairs_per_prefix", coordinate_counts),
        ("raw_city_labels_per_prefix", city_raw_counts), ("normalised_city_labels_per_prefix", city_norm_counts),
        ("state_labels_per_prefix", state_counts),
    ):
        multi = int(counts.gt(1).sum())
        geo_metrics.append(dict(metric=label, cases=multi, denominator=len(counts), pct=percent(multi, len(counts)),
                                max_count=int(counts.max()) if len(counts) else 0, exact_distribution_json=distribution(counts)))
        audit.check(f"GEO_MULTI_{label}", "geolocation", f"{label}: prefijos con multiplicidad > 1",
                    multi, len(counts), "high", "analytical_risk", "Un prefijo puede dar varios candidatos",
                    "Definir una representación geográfica reproducible y auditar su cobertura", "Prefijo omitido")
    available = pd.Index(geo.prefix.dropna().unique())
    for table, stem in (("customers", "customer"), ("sellers", "seller")):
        names = (stem+"_zip_code_prefix", stem+"_city", stem+"_state")
        if not ready(audit, table, *names):
            continue
        side = audit.clean[table].loc[:, list(names)].copy()
        side.columns = ["prefix", "city", "state"]
        side["normalized_city"] = normalized_city(side.city)
        covered = side.prefix.isin(available)
        for attributes in (["state"], ["state", "city"], ["state", "normalized_city"]):
            keys = ["prefix", *attributes]
            eligible = covered & side[keys].notna().all(axis=1)
            keys_geo = pd.MultiIndex.from_frame(geo[keys].dropna().drop_duplicates())
            hits = pd.MultiIndex.from_frame(side.loc[eligible, keys]).isin(keys_geo)
            misses = int((~hits).sum())
            suffix = "_".join(attributes)
            geo_metrics.append(dict(metric=f"{table}_no_match_{suffix}", cases=misses, denominator=len(hits),
                                    pct=percent(misses, len(hits))))
            audit.check(f"GEO_{table}_{suffix}", table, "Prefijo cubierto, ninguna combinación coincide en " + suffix,
                        misses, len(hits), "medium", "coverage",
                        "La geografía aproximada puede discrepar de la localidad declarada",
                        "Examinar diferencias después de normalizar sin elegir coordenadas al azar")
        valid_prefix = side.prefix.notna()
        rescued = valid_prefix & ~covered & side.prefix.str.fullmatch(r"[0-9]{1,4}", na=False) & side.prefix.str.zfill(5).isin(available)
        geo_metrics.append(dict(metric=f"{table}_only_matched_after_padding", cases=int(rescued.sum()),
                                denominator=int(valid_prefix.sum()), pct=percent(rescued.sum(), valid_prefix.sum())))


def funnel(audit):
    domain_check(audit, "closed_deals", "declared_monthly_revenue", [
        ("LEAD_REVENUE_ZERO", "igual a cero", lambda x: x.eq(0), "medium", "Verificar valor declarado y ceros de captura"),
        ("LEAD_REVENUE_NEG", "valor negativo", lambda x: x.lt(0), "high", "Verificar semántica con el origen"),
    ])
    if not (ready(audit, "leads", "mql_id", "first_contact_date")
            and ready(audit, "closed_deals", "mql_id", "seller_id", "won_date")):
        return
    lead = audit.clean["leads"][["mql_id"]].assign(contact=audit.parsed["leads"]["first_contact_date"])
    closed = audit.clean["closed_deals"][["mql_id", "seller_id"]].assign(won=audit.parsed["closed_deals"]["won_date"])
    lead = lead.dropna(subset=["mql_id"])
    joined = closed.merge(lead, on="mql_id", how="left", validate="many_to_one")
    eligible = joined[["contact", "won"]].dropna()
    duration = (eligible.won - eligible.contact).dt.total_seconds() / 86400
    overlap_min = max(lead.contact.min(), closed.won.min())
    overlap_max = min(lead.contact.max(), closed.won.max())
    closed_mql = closed.mql_id.dropna()
    facts = audit.output["funnel_diagnostics"]

    def fact(metric, numerator, denominator, **kwargs):
        facts.append(dict(metric=metric, numerator=int(numerator), denominator=int(denominator),
                          pct=percent(numerator, denominator), **kwargs))

    fact("leads_without_observed_deal", (~lead.mql_id.isin(closed_mql)).sum(), len(lead))
    fact("linked_deals_with_two_dates", len(eligible), len(closed), quantiles_json=json_text(quantiles(duration)))
    fact("negative_contact_to_won_duration", duration.lt(0).sum(), len(duration))
    fact("date_range_overlap", lead.contact.between(overlap_min, overlap_max).sum(), lead.contact.notna().sum(),
         scope_min=str(overlap_min), scope_max=str(overlap_max))
    audit.check("FUNNEL_NEGATIVE_DURATION", "leads–closed_deals", "Acuerdo antes del día de contacto a medianoche",
                duration.lt(0).sum(), len(duration), "high", "integrity",
                "Invalida duración diagnóstica de esos acuerdos", "Revisar fechas y precisión de captura")
    sellers = key_counts(closed, "seller_id")
    fact("seller_ids_shared_by_agreements", sellers.gt(1).sum(), len(sellers))
    if not (ready(audit, "orders", "order_id", "order_purchase_timestamp")
            and ready(audit, "order_items", "order_id", "seller_id")):
        return
    purchases = audit.clean["orders"][["order_id"]].assign(
        purchase=audit.parsed["orders"]["order_purchase_timestamp"]).dropna()
    activities = audit.clean["order_items"][["seller_id", "order_id"]].dropna().drop_duplicates().merge(
        purchases, on="order_id", validate="many_to_one")
    eligible_agreements = closed.dropna(subset=["seller_id", "won"]).reset_index(drop=True)
    eligible_agreements.index.name = "agreement_row"
    activity = eligible_agreements.reset_index().merge(activities, on="seller_id")
    fact("deal_has_same_seller_dated_order", activity.agreement_row.nunique(), len(eligible_agreements))
    for label, mask in (("before_won", activity.purchase.lt(activity.won)),
                        ("at_or_after_won", activity.purchase.ge(activity.won))):
        fact(f"deals_with_{label}_activity", activity.loc[mask, "agreement_row"].nunique(), len(eligible_agreements))
    cutoff = purchases.purchase.max()
    remaining = (cutoff - eligible_agreements.won).dt.total_seconds() / 86400
    fact("deals_after_last_observed_purchase", remaining.lt(0).sum(), len(remaining), scope_max=str(cutoff))
    for days in (30, 60, 90):
        possible = remaining.ge(days)
        has_slot = activity.agreement_row.isin(remaining[possible].index)
        in_slot = activity.purchase.ge(activity.won) & activity.purchase.lt(activity.won + pd.Timedelta(days=days))
        fact(f"deals_with_at_least_{days}d_until_last_order", possible.sum(), len(remaining), scope_max=str(cutoff))
        fact(f"deals_with_activity_in_first_{days}d_given_sufficient_span",
             activity.loc[has_slot & in_slot, "agreement_row"].nunique(), possible.sum(), scope_max=str(cutoff))
