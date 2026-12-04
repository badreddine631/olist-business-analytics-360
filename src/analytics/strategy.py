"""Resolve a versioned evidence registry and prioritize proposals without querying the warehouse."""

from collections import Counter
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
BASELINE_SHA = "1de5ae51c8a7428dba7606057c0b1ab24a41ec01167a2a6ba8a89cf167e7af19"
RELEASE = "48e813c021ad5813914b82a8f482bb772f2998e699ebbbb9f00bc0db6df845b5"
SOURCE_SHA = "3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057"
RUBRIC_SHA = "52636ec328c675a67830c9ccff8944612468bcab8f30e42284113d148c1a27a7"
BASELINE = "docs/phase08/PHASE07_VALIDATED_SNAPSHOT_MANIFEST.sha256"
RUBRIC = "docs/phase08/PRIORITIZATION_RUBRIC.md"
DAYS = (30, 90, 180)
KINDS = {"recommendation", "pilot_proposal", "conditional_action", "information_request"}


class SourceEvidence:
    """Read only from the identical audited baseline evidence bytes."""

    def __init__(self, root=ROOT):
        self.root = root
        raw = (root / BASELINE).read_bytes()
        if sha256(raw).hexdigest() != BASELINE_SHA:
            raise ValueError("Archived v0.7_VALIDATED manifest has changed")
        self.paths = dict((path, digest) for digest, path in (
            line.split("  ", 1) for line in raw.decode("utf-8-sig").splitlines()
        ))
        self.cache = {}

    def text(self, relative):
        if relative not in self.cache:
            content = (self.root / relative).read_bytes()
            if sha256(content).hexdigest() != self.paths.get(relative):
                raise ValueError(f"Evidence differs from owner baseline: {relative}")
            self.cache[relative] = content.decode("utf-8-sig")
        return self.cache[relative]

    def rows(self, relative):
        return list(csv.DictReader(self.text(relative).splitlines(keepends=True)))

    def row(self, relative, selector):
        matches = [r for r in self.rows(relative) if all(r.get(k) == v for k, v in selector.items())]
        if len(matches) != 1:
            raise ValueError(f"Expected one historical row: {relative} {selector}")
        return matches[0]


def strategy_config(name, root=ROOT):
    return json.loads((root / "config" / f"phase08_{name}.json").read_text(encoding="utf-8"))


def unique(items, key):
    index = {item[key]: item for item in items}
    if len(index) != len(items):
        raise ValueError(f"Duplicate {key}")
    return index


def findings(source, specifications):
    questions = unique(source.rows("docs/phase02/contracts/questions.csv"), "id")
    unique(specifications, "id")
    rows = []
    for spec in specifications:
        phase = spec["original_finding"][1:3]
        prefix = f"reports/phase{phase}/"
        if not spec["source"].startswith(prefix + "tables/"):
            raise ValueError("Finding table must be in its historical phase")
        context = json.loads(source.text(prefix + "run_context.json"))
        if (context.get("release_key"), context.get("source_sha256")) != (RELEASE, SOURCE_SHA):
            raise ValueError("Finding release or original source mismatch")
        index_path = prefix + "findings.csv"
        original = source.row(index_path, {"id": spec["original_finding"]})
        question = questions[spec["question"]]
        if (original["question"] != spec["question"] or question["phase"] != phase
                or not question["id"].startswith(spec["module"] + "-")
                or spec["classification"] not in {"observed_validated", "statistical_association"}):
            raise ValueError(f"Invalid origin for {spec['id']}")
        data = source.row(spec["source"], spec["selector"])
        if any(data.get(field) in ("", None) for field in spec["fields"]):
            raise ValueError(f"Unavailable source field: {spec['id']}")
        rows.append({
            **spec, "source_sha256": source.paths[spec["source"]], "release_key": RELEASE,
            "original_registry": index_path, "original_registry_sha256": source.paths[index_path],
            "kpis": question["kpis"].split(","), "values": {field: data[field] for field in spec["fields"]},
        })
    if {r["module"] for r in rows} != {f"M{k:02d}" for k in range(1, 12)}:
        raise ValueError("M01–M11 must be represented")
    return rows


def priority(impact, effort, gate):
    if any(type(x) is not int or x not in (1, 2, 3) for x in (impact, effort)):
        raise ValueError("Impact and effort must each be integers 1–3")
    if gate:
        return "evidence_conditioned"
    if impact == 1 or (impact, effort) == (2, 3):
        return "lower_priority"
    if effort == 1 or (impact, effort) == (3, 2):
        return "quick_action"
    return "strategic"


def score_sensitivity(item):
    impact, effort = item["impact"], item["effort"]
    levels = lambda n: range(max(1, n - 1), min(3, n + 1) + 1)
    return [
        {"initiative_id": item["id"], "impact": i, "effort": e,
         "priority": priority(i, e, item["evidence_gate"]),
         "priority_if_gate_clears": priority(i, e, None)}
        for i, e in product(levels(impact), levels(effort))
    ]


def roadmap(initiatives):
    milestones = {}
    for item in initiatives:
        if [step["day"] for step in item["roadmap"]] != list(DAYS):
            raise ValueError(f"Expected 30/90/180 milestones: {item['id']}")
        prev = None
        for step in item["roadmap"]:
            key = f"{item['id']}@{step['day']}"
            prior = ([prev] if prev else []) + step["prerequisites"]
            if len(prior) != len(set(prior)):
                raise ValueError(f"Repeated prerequisite: {key}")
            milestones[key] = {**step, "id": key, "initiative_id": item["id"], "dependencies": prior,
                               "owner_hypothetical": item["owner_hypothetical"], "evidence_gate": item["evidence_gate"],
                               "classification": "pending_approval"}
            prev = key
    for step in milestones.values():
        for key in step["dependencies"]:
            if key not in milestones or milestones[key]["day"] >= step["day"]:
                raise ValueError(f"Missing or non-prior roadmap dependency: {key}")
    return sorted(milestones.values(), key=lambda row: (row["day"], row["initiative_id"]))


def portfolio(source, observations, proposals):
    rubric = (source.root / RUBRIC).read_bytes()
    if sha256(rubric).hexdigest() != RUBRIC_SHA:
        raise ValueError("Prioritization rubric differs from the pre-scoring record")
    index = unique(observations, "id")
    items = unique(proposals, "id")
    kpis = unique(source.rows("docs/phase02/contracts/kpis.csv"), "id")
    result, variants = [], []
    for item in proposals:
        key = item["id"]
        if not re.fullmatch(r"STR-\d{2}", key) or item["kind"] not in KINDS or item["activation_day"] not in DAYS:
            raise ValueError(f"Invalid initiative ID, type, or horizon: {key}")
        related = [index[fid] for fid in item["findings"]]
        if not related or len(related) != len(set(item["findings"])) or item["primary_finding"] not in item["findings"]:
            raise ValueError(f"Invalid source findings for {key}")
        source_kpis = {kpi for row in related for kpi in row["kpis"]}
        if not item["kpis"] or set(item["kpis"]) - kpis.keys() or not (set(item["kpis"]) & source_kpis):
            raise ValueError(f"Missing or invalid KPI linkage for {key}")
        if key in item["dependencies"] or set(item["dependencies"]) - items.keys():
            raise ValueError(f"Invalid initiative dependency for {key}")
        for field in ("problem", "action", "mechanism", "impact_reason", "effort_reason", "data_required",
                      "tracking", "validation_rule", "success", "discard_rule", "risks", "owner_hypothetical"):
            if not isinstance(item[field], str) or not item[field].strip():
                raise ValueError(f"Empty {field}: {key}")
        own_priority = priority(item["impact"], item["effort"], item["evidence_gate"])
        sensitivity = score_sensitivity(item)
        counts = dict(sorted(Counter(r["priority"] for r in sensitivity).items()))
        base = index[item["primary_finding"]]
        result.append({**item, "question": "M12-Q01", "state": "proposal_only",
                       "classification": "pending_approval", "action_classification": "recommendation",
                       "mechanism_classification": "business_hypothesis", "priority": own_priority,
                       "priority_if_gate_clears": priority(item["impact"], item["effort"], None),
                       "sensitivity_outcomes": counts, "robust_on_grid": len(counts) == 1,
                       "baseline": {k: base[k] for k in ("id", "population", "period", "values")},
                       "sources": [{k: row[k] for k in ("id", "module", "question", "source", "selector")} for row in related]})
        variants.extend(sensitivity)
    milestones = roadmap(result)
    milestone_edges = {(row["initiative_id"], link.split("@")[0])
           for row in milestones for link in row["dependencies"] if link.split("@")[0] != row["initiative_id"]}
    if {(item["id"], dep) for item in result for dep in item["dependencies"]} != milestone_edges:
        raise ValueError("Roadmap and initiative cross-dependencies disagree")
    return result, variants, milestones
