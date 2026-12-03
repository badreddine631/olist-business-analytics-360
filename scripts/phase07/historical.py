"""Reproduce the 91 prior outputs, preserving and limiting the owner's D59 exception."""
import argparse
from collections import Counter
import csv
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

from scripts.phase04.__main__ import log_json
from scripts.phase04.reproduce import compare
from src.analytics.contracts import ROOT

FILE="tables/geo_sensitivity.csv"
COLUMNS={"common_delta_p50","common_delta_p90","distance_p50","distance_p90"}
MAXIMUM=Decimal("1e-10")


def d59(reference,actual):
    with reference.open(encoding="utf-8-sig",newline="") as a,actual.open(encoding="utf-8-sig",newline="") as b:
        x,y=csv.reader(a),csv.reader(b)
        hdr=next(x)
        if hdr!=next(y) or len(set(hdr))!=len(hdr):
            return None
        differences=0
        amount=Decimal(0)
        try:
            for ra,rb in zip(x,y,strict=True):
                if len(ra)!=len(hdr) or len(rb)!=len(hdr):
                    return None
                for field,v,w in zip(hdr,ra,rb,strict=True):
                    if v==w:
                        continue
                    if field not in COLUMNS:
                        return None
                    left,right=Decimal(v),Decimal(w)
                    if not left.is_finite() or not right.is_finite() or abs(left-right)>MAXIMUM:
                        return None
                    amount=max(amount,abs(left-right))
                    differences+=1
        except (InvalidOperation,ValueError):
            return None
    return dict(cells=differences,max_abs_km=str(amount))


def review(directory):
    approval=json.loads((ROOT/"reports/phase06/windows_owner_exception_approval.json").read_text(encoding="utf-8"))
    owner_strict=json.loads((ROOT/"reports/phase06/windows_cross_platform_reproducibility.json").read_text(encoding="utf-8"))
    if (approval["owner_exception_approval"]!="APPROVED" or approval["file"]!=FILE or
            set(approval["allowed_columns"])!=COLUMNS or Decimal(approval["tolerance_km"])!=MAXIMUM or owner_strict["status"]!="FAIL"):
        raise ValueError("The exact D59 owner evidence must be present")
    outcomes=[]
    total=Counter()
    for phase in ("04","05","06"):
        source=ROOT/("reports/phase"+phase)
        run=directory/("p"+phase)
        matched=compare(source,run)
        windows=[]
        for row in matched["files"]:
            if phase=="06" and row["path"]==FILE and row["result"]=="different":
                numerical=d59(source/FILE,run/FILE)
                if numerical is not None:
                    row["result"]="D59"
                    row["numeric"]=numerical
            windows.append(row)
        counts=Counter(r["result"] for r in windows)
        total.update(counts)
        tests=json.loads((run/"contract_tests.json").read_text(encoding="utf-8-sig"))
        rows=tests["checks"]
        passed=sum(r.get("result",r.get("status",r.get("state"))).upper() in {"PASS","PASSED"} for r in rows)
        outcomes.append(dict(phase=phase,outputs=dict(counts),strict_current=matched["status"],controls_passed=passed,
                             controls_total=len(rows),different=[r for r in windows if r["result"] in {"different","D59"}]))
    return dict(status="PASS" if total["different"]==0 and sum(total.values())==91 and
                sum(r["controls_passed"] for r in outcomes)==74 else "FAIL",
                controls_passed=sum(r["controls_passed"] for r in outcomes),reproduced=dict(total),
                owner_historical_strict_D59=owner_strict["status"],runs=outcomes)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    evidence=review(a.directory)
    log_json(a.out,evidence)
    print(evidence["status"])
    raise SystemExit(evidence["status"]!="PASS")
