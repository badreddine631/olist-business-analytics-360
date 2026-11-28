"""Run Phase 01 from an immutable supplied ZIP. Writes only audit evidence."""

import argparse
import csv
import hashlib
import json
import re
import shutil
import stat
import tempfile
from collections import defaultdict
from pathlib import Path, PurePosixPath, PureWindowsPath
from zipfile import BadZipFile, ZipFile

import numpy as np
import pandas as pd

from schema import (
    COLUMNS, ECOMMERCE, EDITOR_FIELDS, FOLDER, LEGAL_CODE, LICENSE, MARKETING,
    RELATIONSHIPS, STATES, TABLES, UNKNOWN_FIELDS,
)

EXPECTED_TOTAL = 1559764
DOCUMENTS = {
    "CC_BY_NC_SA_4.0_License.pdf": (LICENSE, "Creative Commons", "Resumen Deed en inglés"),
    "Brazilian E-Commerce Public Dataset by Olist.pdf": (ECOMMERCE, "Olist", "Copia local de la ficha"),
    "Marketing Funnel by Olist.pdf": (MARKETING, "Olist", "Copia local de la ficha"),
    "Código legal - Atribución_Reconocimiento-NoComercial-CompartirIgual 4.0 Internacional - Creative Commons.pdf":
        (LEGAL_CODE, "Creative Commons", "Copia local del código legal en español"),
}
QUANTILES = dict(min=0, p01=.01, p25=.25, median=.5, p75=.75, p95=.95, p99=.99, max=1)
RULES = {
    "id": "Identificador publicado de 32 caracteres hexadecimales",
    "postal": "Prefijo textual con exactamente cinco dígitos",
    "state": "Código de UF de Brasil en mayúsculas",
    "city": "Texto de localidad con variantes de escritura posibles",
    "category": "Etiqueta textual original",
    "private": "Texto libre, sin exportación de valores",
    "date": "Fecha ISO AAAA-MM-DD sin zona",
    "datetime": "Marca ISO AAAA-MM-DD hh:mm:ss sin zona",
    "integer": "Magnitud entera, admite sufijo decimal .0 en el CSV",
    "real": "Número finito",
    "money": "Magnitud decimal finita con hasta dos cifras decimales",
    "boolean": "Literal true/false sin distinción de mayúsculas",
}
LOGICAL = dict(id="texto identificador", postal="texto CEP de 5 dígitos", state="código UF",
               city="texto", category="categoría", private="texto restringido", date="fecha",
               datetime="timestamp sin zona conocida", integer="entero anulable", real="real",
               money="decimal exacto", boolean="booleano anulable")
NUMBER_SYNTAX = r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?"


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def percent(numerator, denominator):
    return round(100 * numerator / denominator, 6) if denominator else None


def json_text(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def quantiles(values):
    if values.empty:
        return {label: None for label in QUANTILES}
    return {label: round(float(value), 8)
            for label, value in zip(QUANTILES, values.quantile(list(QUANTILES.values())))}


def csv_output(path, records):
    if not records:
        raise ValueError(f"No records to write for {path.name}")
    fields = list(dict.fromkeys(key for row in records for key in row))
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def safe_members(archive):
    seen = set()
    for member in archive.infolist():
        name = member.filename
        raw_parts = name.rstrip("/").split("/")
        windows = PureWindowsPath(name)
        kind = stat.S_IFMT(member.external_attr >> 16)
        if ("\\" in member.orig_filename or "\\" in name or "\x00" in member.orig_filename or windows.drive
                or any(part in {"", ".", ".."} or ":" in part for part in raw_parts)
                or any(PureWindowsPath(part).is_reserved() or part.endswith((" ", "."))
                       for part in raw_parts)
                or kind not in {0, stat.S_IFREG, stat.S_IFDIR}):
            raise ValueError(f"Unsafe ZIP member: {name!r}")
        key = name.rstrip("/").casefold()
        if key in seen:
            raise ValueError(f"Duplicate ZIP path: {name!r}")
        seen.add(key)
        yield member, PurePosixPath(name)


def extract_zip(source, destination):
    with ZipFile(source) as archive:
        members = list(safe_members(archive))
        failed = archive.testzip()
        if failed:
            raise ValueError(f"ZIP CRC failed: {failed}")
        for info, relative in members:
            target = destination.joinpath(*relative.parts)
            if not target.resolve().is_relative_to(destination.resolve()):
                raise ValueError(f"ZIP destination escapes extraction root: {relative}")
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(info) as stream, target.open("xb") as output:
                shutil.copyfileobj(stream, output)


def read_csv(path):
    """Keep raw string tokens, including whitespace, literal NA and initial zeros."""
    with path.open("rb") as stream:
        encoding = "utf-8-sig" if stream.read(3) == b"\xef\xbb\xbf" else "utf-8"
    with path.open(encoding=encoding, newline="") as stream:
        start = stream.read(8192).splitlines()[0]
        separator = csv.Sniffer().sniff(start, delimiters=",;\t|").delimiter
        stream.seek(0)
        reader = csv.reader(stream, delimiter=separator, strict=True)
        columns = next(reader)
        if not columns or len(columns) != len(set(columns)):
            raise ValueError("Empty or duplicate header name")
        rows = []
        errors = []
        for row in reader:
            if len(row) != len(columns):
                errors.append(reader.line_num)
            else:
                rows.append(row)
    if errors:
        raise ValueError(f"{len(errors)} width errors; physical lines ending records: {errors[:10]}")
    return pd.DataFrame(rows, columns=columns, dtype="string"), encoding, separator


def physical_type(nonempty):
    if nonempty.empty:
        return "empty"
    sample_types = nonempty.drop_duplicates()
    if sample_types.str.fullmatch(r"[+-]?[0-9]+").all():
        return "integer lexeme"
    if sample_types.str.fullmatch(NUMBER_SYNTAX).all():
        return "decimal/exponential lexeme"
    if sample_types.str.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}").all():
        return "ISO date lexeme"
    if sample_types.str.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}").all():
        return "ISO datetime lexeme"
    if sample_types.str.lower().isin(["true", "false"]).all():
        return "boolean lexeme"
    return "text or mixed lexemes"


def parse_values(values, kind):
    if kind in {"integer", "real", "money"}:
        parsed = pd.to_numeric(values, errors="coerce").astype("Float64")
        valid = parsed.notna() & np.isfinite(parsed).fillna(False) & values.str.fullmatch(NUMBER_SYNTAX, na=False)
        if kind == "integer":
            valid &= parsed.mod(1).eq(0).fillna(False)
        if kind == "money":
            valid &= values.str.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]{1,2})?", na=False)
        return parsed.where(valid), valid
    if kind in {"date", "datetime"}:
        pattern = "%Y-%m-%d" if kind == "date" else "%Y-%m-%d %H:%M:%S"
        syntax = r"[0-9]{4}-[0-9]{2}-[0-9]{2}" + (r" [0-9]{2}:[0-9]{2}:[0-9]{2}" if kind == "datetime" else "")
        parsed = pd.to_datetime(values.where(values.str.fullmatch(syntax, na=False)), format=pattern, errors="coerce")
        return parsed, parsed.notna()
    if kind == "id":
        return values, values.str.fullmatch(r"[a-fA-F0-9]{32}", na=False)
    if kind == "postal":
        return values, values.str.fullmatch(r"[0-9]{5}", na=False)
    if kind == "state":
        return values, values.isin(STATES)
    if kind == "boolean":
        return values, values.str.lower().isin(["true", "false"])
    return values, values.notna()


def key_counts(frame, names):
    keys = names.split("+")
    return frame.dropna(subset=keys).groupby(keys, sort=False, observed=True).size()


class Audit:
    def __init__(self):
        self.output = defaultdict(list)
        self.raw = {}
        self.clean = {}
        self.parsed = {}

    def check(self, code, table, rule, count, population, severity, nature, impact, action, example=""):
        n, d = int(count), int(population)
        if not 0 <= n <= d:
            raise ValueError(f"Invalid population in check {code}: {n}/{d}")
        self.output["quality_checks"].append(dict(
            check_id=code, table=table, rule=rule, numerator=n, denominator=d, pct=percent(n, d),
            severity=severity, nature=nature, result=("DETECTED" if n else "NO_CASES") if d else "NO_POPULATION",
            impact=impact, later_action=action, safe_example=example,
        ))

    def load(self, source, root):
        manifest = self.output["source_manifest"]
        manifest.append(dict(path="Proyecto1.zip", kind="input archive", bytes=source.stat().st_size,
                             sha256=sha256(source), read_status="CRC_VALIDATED", read_errors=0, author="Paquete del propietario",
                             source_url="", license="Ver archivos individuales", version="No verificada",
                             notes="Nombre canónico del encargo, incluye CSV y documentación",
                             source_consulted="2026-11-28"))
        for file in sorted(root.rglob("*"), key=lambda item: item.relative_to(root).as_posix()):
            if not file.is_file():
                continue
            rel = file.relative_to(root).as_posix()
            name = file.name
            row = dict(path=rel, kind="other", bytes=file.stat().st_size, sha256=sha256(file),
                       version="No verificada", read_errors=0, source_consulted="2026-11-28")
            table = next((key for key, spec in TABLES.items()
                          if rel == f"Proyecto1/datasets/{FOLDER[key]}/{spec[2]}.csv"), None)
            if table:
                public_url = MARKETING if FOLDER[table] == "marketing_funnel" else ECOMMERCE
                row.update(kind="dataset", author="Olist", source_url=public_url, license="CC BY-NC-SA 4.0",
                           license_url=LICENSE)
                try:
                    frame, encoding, separator = read_csv(file)
                except (OSError, UnicodeError, csv.Error, ValueError, StopIteration) as error:
                    row.update(read_status="ERROR", read_errors=1, notes=str(error))
                else:
                    self.raw[table] = frame
                    row.update(read_status="READ", rows=len(frame), columns=len(frame.columns), encoding=encoding,
                               delimiter=separator, column_names_json=json_text(list(frame.columns)))
            elif name in DOCUMENTS:
                url, author, note = DOCUMENTS[name]
                with file.open("rb") as stream:
                    valid_signature = stream.read(5) == b"%PDF-"
                row.update(kind="documentation", author=author, source_url=url, notes=note,
                           read_status="PDF_SIGNATURE_OK" if valid_signature else "BAD_PDF_SIGNATURE",
                           read_errors=int(not valid_signature), license="Ver aviso separado de documentación")
            manifest.append(row)
        for table in sorted(TABLES.keys() - self.raw.keys()):
            self.check(f"INPUT_{table}", table, "Tabla esperada no disponible para perfilado", 1, 1, "critical",
                       "integrity", "Perfil e integración incompletos", "Revisar manifiesto y ZIP de entrada")
        missing_deed = not any(row["path"].endswith("/CC_BY_NC_SA_4.0_License.pdf")
                               and row["read_status"] == "PDF_SIGNATURE_OK" for row in manifest)
        self.check("INPUT_DEED", "archive", "PDF Deed ausente o firma PDF inválida", missing_deed, 1,
                   "high", "integrity", "Evidencia local de licencia incompleta", "Revisar archivo de origen")

    def profile(self):
        for table, frame in self.raw.items():
            expected_rows, expected_columns, _, grain, keys = TABLES[table]
            clean = frame.apply(lambda col: col.str.strip().replace("", pd.NA))
            self.clean[table] = clean
            parsed = self.parsed[table] = {}
            exact_extra = int(frame.duplicated().sum())
            exact_any = int(frame.duplicated(keep=False).sum())
            self.output["table_profile"].append(dict(
                table=table, rows=len(frame), expected_rows=expected_rows, row_difference=len(frame)-expected_rows,
                columns=len(frame.columns), expected_columns=expected_columns, read_errors=0,
                exact_duplicate_extra_rows=exact_extra, exact_duplicate_rows_all=exact_any,
                grain=grain, original_columns_json=json_text(list(frame.columns)),
            ))
            self.check(f"SIZE_{table}", table, "Recuento o ancho difiere del maestro", (len(frame), len(frame.columns))
                       != (expected_rows, expected_columns), 1, "critical", "integrity",
                       "Altera comparabilidad de la entrega", "Verificar versión y cabecera")
            self.check(f"EXACT_{table}", table, "Registros brutos repetidos después de la primera aparición",
                       exact_extra, len(frame), "medium", "observation",
                       "La frecuencia por fila puede depender de repeticiones", "Conservar y definir unidad observacional",
                       "Igualdad en todas las columnas")
            for names, expectation in keys.items():
                if not set(names.split("+")).issubset(clean.columns):
                    self.check(f"KEY_SCHEMA_{table}_{names}", table, "Falta columna de clave candidata", 1, 1,
                               "critical", "integrity", "Clave no evaluable", "Revisar cabecera del archivo")
                    continue
                self.profile_key(table, clean, names, expectation)
            for column in frame:
                parsed[column] = self.profile_column(table, column, frame[column], clean[column], grain, keys)

    def profile_key(self, table, frame, names, expectation):
        counts = key_counts(frame, names)
        repeated = counts[counts.gt(1)]
        missing = len(frame) - int(counts.sum())
        extras = int((repeated - 1).sum())
        severity = "high" if expectation == "key" else "medium"
        self.output["key_checks"].append(dict(
            table=table, key=names, expectation=expectation, rows=len(frame), null_key_rows=missing,
            distinct_nonnull_keys=len(counts), repeated_keys=len(repeated), extra_rows=extras,
            rows_with_repeated_key=int(repeated.sum()), max_multiplicity=int(counts.max()) if len(counts) else 0,
            multiplicity_json=distribution(counts),
        ))
        self.check(f"KEY_NULL_{table}_{names}", table, "Fila sin algún componente de clave",
                   missing, len(frame), severity, "integrity", "Pérdida de enlace",
                   "Revisar ausencia según grano y fuente")
        self.check(f"KEY_DUP_{table}_{names}", table, "Filas adicionales sobre claves no nulas",
                   extras, len(frame)-missing, severity, "integrity" if expectation == "key" else "observation",
                   "La repetición cambia el grano de una unión", "No imponer unicidad antes de validar el grano",
                   "Clave enmascarada con multiplicidad > 1")

    def profile_column(self, table, column, raw, values, grain, keys):
        kind, unit, description, use = COLUMNS.get(column, ("private", "", "Semántica pendiente", "Revisar fuente"))
        nonempty = values.dropna()
        nonempty_raw = raw.loc[nonempty.index]
        missing = int(values.isna().sum())
        blank = int(raw.eq("").sum())
        spaces_only = missing - blank
        padded = int((nonempty_raw != nonempty).sum())
        leading = int(nonempty.str.fullmatch(r"0[0-9]+").sum()) if kind != "id" else None
        shortened = int(nonempty.str.fullmatch(r"[0-9]{1,4}").sum()) if kind == "postal" else None
        parsed, valid = parse_values(values, kind)
        invalid = int((values.notna() & ~valid).sum())
        subtype = physical_type(nonempty_raw)
        stats = {}
        if kind in {"integer", "real", "money"}:
            magnitudes = parsed.dropna()
            stats = quantiles(magnitudes)
            if len(magnitudes):
                q1, q3 = magnitudes.quantile([.25, .75])
                iqr = q3 - q1
                # Degenerate IQR is descriptive, not a reliable outlier threshold.
                if iqr > 0:
                    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
                    count = int((magnitudes.lt(lower) | magnitudes.gt(upper)).sum())
                    self.check(f"IQR_{table}_{column}", table, f"{column} fuera de cercas de Tukey [{lower:.10g}, {upper:.10g}]",
                               count, len(magnitudes), "low", "statistical", "Puede afectar medias y escalas",
                               "Revisar contexto, sin eliminación automática", "Magnitud bajo/sobre cerca robusta")
        elif kind in {"date", "datetime"}:
            if valid.any():
                stats.update(temporal_min=str(parsed.min()), temporal_max=str(parsed.max()))
            self.temporal(table, column, parsed)
        common = ""
        example = ""
        if (kind in {"category", "state", "boolean", "city"} or column == "review_score") and len(nonempty):
            counts = nonempty.value_counts().sort_index().sort_values(ascending=False, kind="stable")
            common = json_text({str(value): int(count) for value, count in counts.head(15).items()})
            # Detailed geographic values are never exported. Keep only the frequency shape.
            if kind == "city":
                common = json_text([int(count) for count in counts.head(15)])
                example = "[localidad omitida]"
            else:
                example = str(counts.index[0])
            if kind != "city":
                self.output["category_frequencies"].extend(dict(
                    table=table, column=column, category=str(value), count=int(count),
                    nonnull_population=len(nonempty), pct=percent(count, len(nonempty)),
                ) for value, count in counts.items())
            else:
                for multiplicity, category_count in counts.value_counts().sort_index().items():
                    self.output["category_frequencies"].append(dict(
                        table=table, column=column, category="[localidades agrupadas por frecuencia]",
                        count=int(multiplicity), number_of_categories=int(category_count),
                        nonnull_population=len(nonempty), pct=percent(multiplicity, len(nonempty)),
                    ))
        elif kind == "id":
            example = "[identificador enmascarado]"
        elif kind == "postal":
            example = "[CEP de cinco dígitos enmascarado]"
        elif kind == "private":
            example = "[contenido omitido]"
        elif kind == "real" and table == "geolocation":
            example = "[coordenada omitida]"
        elif stats:
            example = f"Mediana agregada: {stats['median']}" if "median" in stats else "Mes inicial: " + stats["temporal_min"][:7]

        distinct = int(nonempty.nunique())
        self.output["column_profile"].append(dict(
            table=table, column=column, rows=len(raw), storage_type="CSV string token",
            physical_inferred=subtype, logical_type=LOGICAL[kind], unit=unit,
            distinct_nonnull_trimmed=distinct, distinct_nonblank_raw=int(nonempty_raw.nunique()),
            duplicate_nonnull_extras=len(nonempty)-distinct, nulls=missing, null_pct=percent(missing, len(raw)),
            empty_tokens=blank, whitespace_only_tokens=spaces_only, padded_nonempty=padded,
            nonparseable_expected=invalid, leading_zero_digit_tokens=leading, possible_short_postal_codes=shortened,
            safe_example=example, top_frequencies_json=common, **stats,
        ))
        roles = [f"{names} ({expected})" for names, expected in keys.items() if column in names.split("+")]
        for relation_id, left, left_key, right, right_key, _ in RELATIONSHIPS:
            if (table, column) in {(left, left_key), (right, right_key)}:
                roles.append(relation_id)
        definition_source = "Editor (ficha Olist)" if (table, column) in EDITOR_FIELDS else "Inferencia del analista"
        if column in UNKNOWN_FIELDS:
            definition_source = "Inferencia parcial. Definición exacta o unidad desconocida"
        self.output["data_dictionary"].append(dict(
            table=table, original_column=column, description=description, definition_source=definition_source,
            grain=grain, key_or_relation=" | ".join(roles), physical_type=subtype, logical_type=LOGICAL[kind], unit=unit,
            nullable_observed=bool(missing), nulls=missing, null_pct=percent(missing, len(raw)),
            quality_rule=RULES[kind], safe_example=example, potential_use=use,
            source_url=MARKETING if FOLDER[table] == "marketing_funnel" else ECOMMERCE,
        ))
        self.check(f"NULL_{table}_{column}", table, f"{column} vacío o solo espacios", missing, len(raw), "medium",
                   "observation", "Reduce población utilizable. Puede ser ausencia esperable",
                   "Evaluar por población y significado antes de imputar", "Token vacío o espacio")
        self.check(f"FORMAT_{table}_{column}", table, f"{column}: {RULES[kind]}",
                   invalid, len(nonempty), "medium", "integrity", "Puede impedir tipado o vínculo",
                   "Revisar variantes sin cambiar raw", f"Token fuera de formato {kind}, valor omitido")
        self.check(f"SPACE_{table}_{column}", table, f"{column} tiene espacios en extremos de token no vacío",
                   padded, len(nonempty), "low", "observation", "Puede fragmentar frecuencias y uniones",
                   "Mantener raw y evaluar normalización trazable", "[espacio]valor[espacio]")
        if kind == "postal":
            self.check(f"POSTAL_SHORT_{table}", table, "Prefijo de uno a cuatro dígitos, posible pérdida de ceros",
                       shortened, len(nonempty), "high", "observation", "Puede alterar el enlace territorial",
                       "Tipar como texto y evaluar relleno solo tras validar origen", "[CEP abreviado omitido]")
        return parsed

    def temporal(self, table, column, parsed):
        dates = parsed.dropna()
        if dates.empty:
            return
        periods = dates.dt.to_period("M")
        counts = periods.value_counts()
        low, high = dates.min(), dates.max()
        for month in pd.period_range(low, high, freq="M"):
            observed = dates.loc[periods.eq(month)]
            self.output["temporal_coverage"].append(dict(
                table=table, column=column, month=str(month), rows=int(counts.get(month, 0)),
                total_parsed=len(dates), invalid_or_missing=len(parsed)-len(dates),
                first_observed=str(observed.min()) if len(observed) else "",
                last_observed=str(observed.max()) if len(observed) else "",
                observed_days=observed.dt.normalize().nunique(), calendar_days=month.days_in_month, missing_calendar_days=month.days_in_month-observed.dt.normalize().nunique(),
                boundary_month=month in {low.to_period("M"), high.to_period("M")},
                partial_observed_boundary=(month == low.to_period("M") and low.day > 1)
                or (month == high.to_period("M") and high.day < month.days_in_month),
            ))

    def relationships(self):
        for relation_id, left, left_key, right, right_key, action in RELATIONSHIPS:
            if left not in self.clean or right not in self.clean:
                continue
            a, b = self.clean[left], self.clean[right]
            if left_key not in a or right_key not in b:
                continue
            left_counts, right_counts = key_counts(a, left_key), key_counts(b, right_key)
            common = left_counts.index.intersection(right_counts.index)
            paired_left, paired_right = left_counts.loc[common], right_counts.loc[common]
            matched_left, matched_right = int(paired_left.sum()), int(paired_right.sum())
            left_nonnull, right_nonnull = int(left_counts.sum()), int(right_counts.sum())
            cardinality = multiplicity_label(left_counts) + ":" + multiplicity_label(right_counts)
            paired_cardinality = multiplicity_label(paired_left) + ":" + multiplicity_label(paired_right)
            pairs = int((paired_left * paired_right).sum())
            self.output["relationship_checks"].append(dict(
                relationship_id=relation_id, left_table=left, left_key=left_key, left_grain=TABLES[left][3],
                right_table=right, right_key=right_key, right_grain=TABLES[right][3],
                cardinality_all_keys=cardinality, cardinality_matched_keys=paired_cardinality,
                left_rows=len(a), right_rows=len(b), left_null_key_rows=len(a)-left_nonnull,
                right_null_key_rows=len(b)-right_nonnull, left_distinct_keys=len(left_counts),
                right_distinct_keys=len(right_counts), matched_distinct_keys=len(common),
                left_matched_rows=matched_left, right_matched_rows=matched_right,
                left_match_pct_all_rows=percent(matched_left, len(a)), right_match_pct_all_rows=percent(matched_right, len(b)),
                left_match_pct_nonnull_rows=percent(matched_left, left_nonnull),
                right_match_pct_nonnull_rows=percent(matched_right, right_nonnull),
                left_match_pct_distinct_keys=percent(len(common), len(left_counts)),
                right_match_pct_distinct_keys=percent(len(common), len(right_counts)),
                left_unmatched_nonnull_rows=left_nonnull-matched_left, right_unmatched_nonnull_rows=right_nonnull-matched_right,
                left_unmatched_keys=len(left_counts)-len(common), right_unmatched_keys=len(right_counts)-len(common),
                left_multiplicity_json=distribution(left_counts), right_multiplicity_json=distribution(right_counts),
                matched_left_multiplicity_json=distribution(paired_left), matched_right_multiplicity_json=distribution(paired_right),
                inner_join_rows=pairs, left_join_rows=pairs+len(a)-matched_left,
                risk="row multiplication" if pairs > matched_left else "coverage and grain",
                later_action=action,
            ))
            for side, total, hits in (("left", left_nonnull, matched_left), ("right", right_nonnull, matched_right)):
                self.check(f"{relation_id}_{side.upper()}_UNMATCHED", f"{left}–{right}",
                           f"Lado {side}: filas con clave no nula y sin correspondencia",
                           total-hits, total, "medium", "coverage",
                           "El inner join excluiría esas filas", action, "Clave individual enmascarada")


def multiplicity_label(counts):
    if counts.empty:
        return "0"
    return "N" if counts.max() > 1 else "1"


def distribution(counts):
    return json_text({int(x): int(n) for x, n in counts.value_counts().sort_index().items()})


def main():
    from business import audit_business
    from chart import draw_coverage

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, required=True, help="Path to the owner-supplied Proyecto1.zip")
    parser.add_argument("--out", type=Path, required=True, help="Directory for aggregated output; use a fresh folder")
    parser.add_argument("--work-dir", type=Path, help="Optional existing parent for temporary byte-exact extraction")
    args = parser.parse_args()
    source = args.zip.resolve()
    if args.out.resolve() == source.parent:
        parser.error("Choose an output directory other than the ZIP input directory")
    args.out.mkdir(parents=True, exist_ok=True)
    audit = Audit()
    with tempfile.TemporaryDirectory(prefix="olist-phase01-", dir=args.work_dir) as folder:
        root = Path(folder)
        try:
            extract_zip(source, root)
        except (BadZipFile, OSError, ValueError, RuntimeError) as error:
            csv_output(args.out / "source_manifest.csv", [dict(path="Proyecto1.zip", kind="input archive",
                       bytes=source.stat().st_size if source.is_file() else None,
                       sha256=sha256(source) if source.is_file() else None,
                       read_status="EXTRACTION_ERROR", notes=str(error))])
            raise SystemExit(f"Extraction failed: {error}") from error
        audit.load(source, root)
        audit.profile()
        audit.relationships()
        audit_business(audit)

    rows = sum(len(frame) for frame in audit.raw.values())
    columns = sum(len(frame.columns) for frame in audit.raw.values())
    audit.check("INPUT_TOTAL", "archive", "El total de registros difiere del maestro",
                rows != EXPECTED_TOTAL, 1, "critical", "integrity", "Conciliación de insumos incompleta",
                "Comparar table_profile con PROJECT_MASTER")
    for filename, records in audit.output.items():
        csv_output(args.out / (filename + ".csv"), records)
    summary = dict(archive_sha256=sha256(source), crc="VALIDATED", tables=len(audit.raw), rows=rows, columns=columns,
                   expected_rows=EXPECTED_TOTAL, expected_columns=sum(spec[1] for spec in TABLES.values()),
                   manifest_records=len(audit.output["source_manifest"]), checks=len(audit.output["quality_checks"]),
                   relationships=len(audit.output["relationship_checks"]),
                   required_tables_missing=sorted(TABLES.keys() - audit.raw.keys()),
                   detected_checks=sum(result["result"] == "DETECTED" for result in audit.output["quality_checks"]))
    (args.out / "audit_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    if audit.output["temporal_coverage"]:
        draw_coverage(audit.output["temporal_coverage"], args.out / "order_purchase_coverage.png")
    print(json.dumps(summary, ensure_ascii=False))
    input_incomplete = summary["required_tables_missing"] or any(
        check["result"] == "DETECTED" and check["check_id"].startswith(("SIZE_", "KEY_SCHEMA_", "INPUT_"))
        for check in audit.output["quality_checks"]
    )
    return 2 if input_incomplete else 0


if __name__ == "__main__":
    raise SystemExit(main())
