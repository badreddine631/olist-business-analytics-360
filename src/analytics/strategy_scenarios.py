"""Contract KPI-37 and fixed-cohort arithmetic for Business Strategy."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
import json

from .strategy import DAYS, RELEASE, unique

REPORT_PRECISION = Decimal("0.000001")
STATES = {"proposed", "active", "completed", "withdrawn"}


@dataclass(frozen=True)
class Review:
    reviewed_on: date
    baseline_verified_on: date | None
    evidence_verified_on: date | None
    baseline_ref: str | None
    evidence_ref: str | None
    kind: str = "actual"

    def __post_init__(self):
        if self.kind not in {"actual", "hypothetical"} or type(self.reviewed_on) is not date:
            raise ValueError("Invalid review kind or date")
        for verified in (self.baseline_verified_on, self.evidence_verified_on):
            if verified is not None and type(verified) is not date:
                raise ValueError("Verification dates must be civil dates")

    def valid(self, cutoff, approval_day):
        if self.kind != "actual" or not approval_day <= self.reviewed_on <= cutoff:
            return False
        return all(
            isinstance(ref, str) and ref.strip() and verified is not None and verified <= self.reviewed_on
            for ref, verified in (
                (self.baseline_ref, self.baseline_verified_on),
                (self.evidence_ref, self.evidence_verified_on),
            )
        )


@dataclass(frozen=True)
class Action:
    id: str
    horizon: int
    state: str
    responsible: str | None = None
    version: str | None = None
    approval_authority: str | None = None
    approved_on: date | None = None
    approval_ref: str | None = None
    review_due_on: date | None = None
    withdrawn_on: date | None = None
    completed_on: date | None = None
    reviews: tuple[Review, ...] = ()

    def __post_init__(self):
        if (not isinstance(self.id, str) or not self.id or self.id != self.id.strip()
                or type(self.horizon) is not int or self.horizon not in DAYS or self.state not in STATES):
            raise ValueError("Invalid action identity, horizon, or lifecycle state")
        for value in (self.approved_on, self.review_due_on, self.withdrawn_on, self.completed_on):
            if value is not None and type(value) is not date:
                raise ValueError("Action dates must be civil dates")
        if self.state == "proposed" and (self.approved_on or self.approval_ref or self.withdrawn_on):
            raise ValueError("A proposal cannot carry approval or withdrawal")
        if self.state != "proposed":
            fields = (self.responsible, self.version, self.approval_authority, self.approval_ref)
            if (not all(isinstance(value, str) and value.strip() for value in fields)
                    or not self.approved_on or not self.review_due_on or self.approved_on > self.review_due_on):
                raise ValueError("Approved action requires version, owner, approval evidence and valid due date")
        if ((self.state == "withdrawn") != bool(self.withdrawn_on)
                or self.withdrawn_on and self.approved_on > self.withdrawn_on):
            raise ValueError("Invalid withdrawal history")
        if ((self.state == "completed") != bool(self.completed_on)
                or self.completed_on and self.approved_on > self.completed_on):
            raise ValueError("Invalid completion history")
        if any(not isinstance(review, Review) for review in self.reviews):
            raise ValueError("Expected typed reviews")

    def state_at(self, cutoff):
        if self.withdrawn_on is not None and self.withdrawn_on <= cutoff:
            return "withdrawn"
        if self.completed_on is not None and self.completed_on <= cutoff:
            return "completed"
        return "proposed" if self.state == "proposed" else "active"

    def eligible(self, cutoff):
        return (self.approval_authority == "olist_business"
                and self.state != "proposed" and self.approved_on <= cutoff
                and self.review_due_on <= cutoff
                and (self.withdrawn_on is None or self.withdrawn_on > cutoff))


def kpi_37(actions, cutoff, *, horizon=None, state=None):
    """Count approvals and review evidence as of cut. Fixture inputs never enter the default report."""
    if type(cutoff) is not date or (horizon is not None and (type(horizon) is not int or horizon not in DAYS)):
        raise ValueError("Invalid cut or horizon")
    if state is not None and state not in STATES:
        raise ValueError("Invalid lifecycle filter")
    actions = tuple(actions)
    if len({action.id for action in actions}) != len(actions):
        raise ValueError("Duplicate action ID")
    due = [
        action for action in actions if (horizon is None or action.horizon == horizon)
        and action.eligible(cutoff)
        and (state is None or action.state_at(cutoff) == state)
    ]
    n = sum(any(review.valid(cutoff, action.approved_on) for review in action.reviews) for action in due)
    return {
        "metric_id": "KPI-37", "metric_version": "08.1", "release_key": RELEASE, "population": "STR",
        "classification": "observed_validated" if due else "unavailable_metric",
        "cutoff": cutoff.isoformat(), "applied_filters": {k: v for k, v in {"horizon": horizon, "state": state}.items() if v is not None},
        "denominator": len(due), "numerator": n if due else None,
        "value": Decimal(n) / len(due) if due else None, "unit": "ratio",
        "state": "available" if due else "unavailable",
        "reason_nd": None if due else "No hay acciones aprobadas por Olist revisables al corte.",
        "availability_contract": "REQUIERE_DATOS_EXTERNOS",
    }


def rate_outcome(n, d, mode, parameter):
    """Compute one rate and its count on a fixed population, rejecting out-of-range scenarios."""
    parameter = Decimal(parameter)
    if not parameter.is_finite() or mode not in {"relative", "percentage_points"}:
        raise ValueError("Invalid scenario assumption")
    if n is None and (d is None or d == 0):
        return None
    if type(n) is not int or type(d) is not int or d <= 0 or not 0 <= n <= d:
        raise ValueError("Expected valid integer numerator and positive denominator")
    if mode == "relative" and parameter < -1:
        raise ValueError("Relative change cannot be below -100 percent")
    count = Decimal(n) * (1 + parameter) if mode == "relative" else Decimal(n) + Decimal(d) * parameter / 100
    if not 0 <= count <= d:
        raise ValueError("Target rate outside [0,1] before discretization")
    new_n = int(count.to_integral_value(rounding=ROUND_HALF_UP))
    value = (Decimal(new_n) / d).quantize(REPORT_PRECISION, rounding=ROUND_HALF_UP)
    delta_pp = (Decimal(new_n - n) * 100 / d).quantize(REPORT_PRECISION, rounding=ROUND_HALF_UP)
    return new_n, value, delta_pp


def rate_scenarios(index, profiles):
    unique(profiles, "kpi")
    rows = []
    for profile in profiles:
        reading = index[profile["finding"]]
        base = reading["values"]
        n, d = (int(base[profile[k]]) for k in ("numerator", "denominator"))
        parameters = [Decimal(x) for x in profile["targets"]]
        if (len(set(parameters)) != len(parameters) or len(parameters) != 5
                or parameters[0] != 0 or sum(x > 0 for x in parameters) != 2):
            raise ValueError("Expected reference and two sensitivities on each side")
        for direction, parameter in zip(profile["directions"], parameters, strict=True):
            new_n, outcome, delta = rate_outcome(n, d, profile["mode"], parameter)
            formula = "round_half_up(N*(1+x))/D" if profile["mode"] == "relative" else "round_half_up(N+D*x/100)/D"
            rows.append(dict(
                id=f"SC-{profile['prefix']}-{direction.upper()}", question="M12-Q02",
                kpi=profile["kpi"], finding=reading["id"], source=reading["source"], selector=reading["selector"],
                cohort=reading["population"], period=reading["period"], baseline_n=n, denominator=d,
                baseline_value=rate_outcome(n, d, profile["mode"], 0)[1],
                mode=profile["mode"], parameter=parameter, parameter_low=min(parameters), parameter_high=max(parameters),
                variable=profile["numerator"], formula=formula, simulated_n=new_n, simulated_value=outcome,
                change_pp=delta, unit="ratio", review_day=profile["review_day"],
                measurement_horizon_days=profile["measurement_horizon_days"], rationale=profile["rationale"],
                validity=profile["validity"], limitation=profile["limitation"], owner_hypothetical=profile["owner_hypothetical"],
                approval="identity_control" if parameter == 0 else "illustrative_unapproved",
                classification="hypothetical_scenario", direction=direction, state="available"))
    return rows


def freight_scenarios(source, finding, config):
    relative = config["freight_evidence"]
    ledger = json.loads(source.text(config["freight_ledger"]))
    actual = unique(source.rows(relative), "scenario")
    all_modes = {
        "base": (ledger["baseline_multiplier"], "arithmetic_control", "identity_control"),
        "conservative": (ledger["owner_approved_multipliers"][0], "owner_approved_for_simulation", "owner_approved_D61"),
        "central": (ledger["owner_approved_multipliers"][1], "owner_approved_for_simulation", "owner_approved_D61"),
        "favorable": (ledger["owner_approved_multipliers"][2], "owner_approved_for_simulation", "owner_approved_D61"),
        "upside_freight": (ledger["extra_unapproved_sensitivity_multiplier"], "illustrative_sensitivity", "illustrative_unapproved"),
    }
    if set(actual) != set(all_modes):
        raise ValueError("Unexpected validated freight scenarios")
    span = sorted(Decimal(value[0]) for value in all_modes.values())
    rows = []
    for scenario, (parameter, provenance, approval) in all_modes.items():
        historical = actual[scenario]
        if (historical["factor"] != parameter or historical["assumptions"] != provenance
                or historical["n"] != finding["values"]["n"]
                or historical["observed_freight_brl"] != finding["values"]["observed_freight_brl"]):
            raise ValueError("Phase 07 freight record and owner approval differ")
        rows.append(dict(
            id=f"SC-FREIGHT-{scenario.upper()}", question="M12-Q02", kpi="KPI-02", finding=finding["id"],
            source=relative, selector={"scenario": scenario}, cohort=finding["population"], period=finding["period"],
            baseline_n=Decimal(historical["observed_freight_brl"]), denominator=1,
            baseline_value=Decimal(historical["observed_freight_brl"]), coverage_orders=int(historical["n"]),
            variable="flete agregado de U en BRL", mode="multiplier", parameter=Decimal(parameter),
            parameter_low=span[0], parameter_high=span[-1], formula="round_half_up(flete observado U × multiplicador, 0.01)",
            simulated_n=None, simulated_value=Decimal(historical["simulated_freight_brl"]),
            change_brl=Decimal(historical["change_brl"]), unit="BRL", review_day=180, measurement_horizon_days=None,
            rationale="Consumo directo de la sensibilidad de Fase 07 bajo D61.", validity="Misma cohorte U, moneda, volumen y cesta.",
            limitation="Flete nominal observado, sin tarifas, costes ni elasticidad de demanda.",
            owner_hypothetical="Finanzas y logística", approval=approval,
            classification="hypothetical_scenario", direction=scenario, state="available"))
    return rows


def scenarios(source, observation_index, config, progress):
    if Decimal(config["publication_precision"]) != REPORT_PRECISION:
        raise ValueError("Scenario publication precision differs from configured precision")
    rows = freight_scenarios(source, observation_index["OBS-18"], config)
    rows.extend(rate_scenarios(observation_index, config["profiles"]))
    for kpi, population, owner, reason in (
        ("KPI-37", "STR", "Gobierno del programa", progress["reason_nd"]),
        ("KPI-39", "EXT", "Finanzas", "Faltan inversión, beneficio incremental atribuible y contrafactual."),
    ):
        rows.append(dict(
            id=f"SC-ND-{kpi[-2:]}", question="M12-Q02", kpi=kpi, finding=None,
            source="docs/phase02/contracts/kpis.csv", selector={"id": kpi}, cohort=population,
            period="Sin ventana operativa registrada", baseline_n=None,
            denominator=progress["denominator"] if kpi == "KPI-37" else None, baseline_value=None,
            variable=None, mode=None, parameter=None, parameter_low=None, parameter_high=None, formula=None,
            simulated_n=None, simulated_value=None, unit="ratio", review_day=180, measurement_horizon_days=None,
            rationale=reason, validity="Aportar fuentes externas verificables.",
            limitation=reason, owner_hypothetical=owner, approval="not_applicable",
            classification="unavailable_metric", direction=None, state="unavailable"))
    unique(rows, "id")
    return rows
