"""Strict source-column conversion and minimal, value-free quality flags."""

from datetime import date, datetime
from decimal import Decimal
import math
import re
import unicodedata

ID = re.compile(r"[0-9A-Fa-f]{32}")
CEP = re.compile(r"[0-9]{5}")
INT = re.compile(r"[+-]?[0-9]+(?:\.0+)?")
MONEY = re.compile(r"[+-]?[0-9]{1,14}(?:\.[0-9]{1,2})?")
COORD = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
TIMESTAMP = re.compile(DATE.pattern + r" [0-9]{2}:[0-9]{2}:[0-9]{2}")
STATES = frozenset("AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split())
ORDER_STATES = frozenset("approved canceled created delivered invoiced processing shipped unavailable".split())
METHODS = frozenset("credit_card boleto voucher debit_card not_defined".split())
NUMERIC_FLAGS = frozenset({"price", "freight_value", "payment_value", "payment_installments",
                           "declared_monthly_revenue", "product_weight_g", "product_length_cm",
                           "product_width_cm", "product_height_cm"})


def convert(value, rule):
    if "\x00" in value:
        raise ValueError("embedded NUL")
    if rule in {"CAT", "CITY", "PRIVATE"}:
        return value
    if rule == "ID" and ID.fullmatch(value) or rule == "CEP" and CEP.fullmatch(value) or rule == "UF" and value in STATES:
        return value
    if rule == "INT" and INT.fullmatch(value):
        integer = int(value.split(".")[0])
        if -(2**31) <= integer < 2**31:
            return integer
    if rule == "MONEY" and MONEY.fullmatch(value):
        return Decimal(value)
    if rule == "COORD" and COORD.fullmatch(value):
        number = float(value)
        if math.isfinite(number):
            return number
    if rule == "DATE" and DATE.fullmatch(value):
        return date.fromisoformat(value)
    if rule == "TS" and TIMESTAMP.fullmatch(value):
        return datetime.fromisoformat(value)
    if rule == "BOOL" and value.lower() in {"true", "false"}:
        return value.lower() == "true"
    raise ValueError("token does not meet format")


def domain_issue(name, value, rules):
    if name in {"order_item_id", "payment_sequential"} and value <= 0:
        return "ordinal_invalid", "critical", "quarantine"
    if name == "order_status" and value not in ORDER_STATES:
        return "status_unknown", "critical", "quarantine"
    if name == "payment_type" and value not in METHODS:
        return "method_unknown", "medium", "retain"
    if name == "review_score" and not 1 <= value <= 5:
        return "score_invalid", "medium", "retain"
    if name in NUMERIC_FLAGS and value <= 0:
        return "zero_observed" if value == 0 else "negative", "low" if value == 0 else "medium", "retain"
    if name in {"geolocation_lat", "geolocation_lng"}:
        axis = 0 if name.endswith("lat") else 2
        worldwide = 90 if axis == 0 else 180
        if not -worldwide <= value <= worldwide:
            return "outside_world", "high", "retain"
        if not rules["geo_rect"][axis] <= value <= rules["geo_rect"][axis + 1]:
            return "outside_rectangle", "medium", "retain"
    return None


def parse_row(tokens, columns, rules):
    values, issues = [], []
    for column, token in zip(columns, tokens, strict=True):
        required = column["destination_nullable"] == "no" and column["format_rule"] != "PRIVATE"
        rule_id = column["rule_id"]
        value = token.strip()
        if not value:
            values.append(None)
            kind = "space_only" if token else "empty"
            issues.append((f"{rule_id}:{kind}", "critical" if required else "low",
                           "quarantine" if required else "retain"))
            continue
        try:
            converted = convert(value, column["format_rule"])
        except ValueError:
            values.append(None)
            issues.append((f"{rule_id}:malformed", "critical" if required else "medium",
                           "quarantine" if required else "retain"))
            continue
        values.append(converted)
        issue = domain_issue(column["source_column"], converted, rules)
        if issue:
            kind, severity, disposition = issue
            issues.append((f"{rule_id}:{kind}", severity, disposition))
    return values, issues


def normalized_city(value):
    if value is None:
        return None
    folded = unicodedata.normalize("NFKD", value.lower()).encode("ascii", "ignore").decode("ascii")
    return " ".join(re.findall(r"[a-z0-9]+", folded)) or None
