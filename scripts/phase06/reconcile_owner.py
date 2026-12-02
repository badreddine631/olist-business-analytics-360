"""Review three verified ZIP trees. Merged staging requires explicit continuity resolutions."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from scripts.phase03.source import SourceError, file_sha
from scripts.phase05.verify_snapshot import inspect_snapshot as inspect_v05
from .verify_snapshot import inspect_snapshot as inspect_v06, MANIFEST
from .integrate_snapshot import DELTA, checkout_file

FROZEN="cf7027c62b1f46a69434bcc8951fbc82b645bc9357397b6808886431254e27ec"
CONTINUITY=frozenset("README.md PROJECT_STATUS.md CHANGELOG.md DECISION_LOG.md ISSUES_LOG.md "
                     "DATA_DICTIONARY.md KPI_CATALOG.md VALIDATION_LOG.md LIMITATIONS.md FINDINGS.md "
                     "TODO.md HANDOFF.md THIRD_PARTY_NOTICES.md".split())


def snapshot(path,reader):
    with ZipFile(path) as archive:
        entries,_=reader(archive)
        return {name:archive.read(info) for name,info in entries.items()}


def plan(base,owner,candidate):
    blocked=[]
    conflicts=[]
    merged={}
    actions=[]
    if MANIFEST not in base or MANIFEST not in owner or MANIFEST not in candidate:
        raise SourceError("All three trees require an exact manifest")
    for key in sorted(base.keys()|owner.keys()|candidate.keys()):
        if key in {MANIFEST,DELTA}:
            continue
        before,left,right=base.get(key),owner.get(key),candidate.get(key)
        if key=="docs/phase06/PHASE05_FROZEN_SNAPSHOT_MANIFEST.sha256" and right!=base[MANIFEST]:
            raise SourceError("Phase 06 does not embed the exact frozen candidate manifest")
        if left is None and before is not None or right is None and before is not None:
            blocked.append((key,"Unreviewed deletion"))
            continue
        if before is None and left is not None and right is None:
            if not (key.startswith(("docs/phase05/","reports/phase05/"))):
                blocked.append((key,"Owner addition is outside the reviewed Phase 05 audit paths"))
                continue
            if Path(key).suffix.lower() not in {".md",".txt",".csv",".json",".png",".sha256"}:
                blocked.append((key,"Unexpected type in the owner audit path"))
                continue
        if left==right:
            merged[key]=left
        elif left==before:
            merged[key]=right
            actions.append((key,"candidate"))
        elif right==before:
            if before is not None and key.startswith(("reports/phase05/tables/", "reports/phase05/figures/")):
                blocked.append((key,"Existing analytical evidence diverges; check D47 and confirm the accepted baseline"))
                continue
            merged[key]=left
            actions.append((key,"owner_preserved"))
        elif key in CONTINUITY:
            conflicts.append(key)
        else:
            blocked.append((key,"Overlapping code, configuration, evidence or non-allowlisted change"))
    return merged,conflicts,blocked,actions


def hash_bytes(value):
    return sha256(value).hexdigest() if value is not None else ""


def stage(owner,merged,output,resolutions,conflicts):
    if output.exists():
        raise SourceError("Choose a new staging directory")
    for name in conflicts:
        key=checkout_file(resolutions.resolve(),name)
        if not key.is_file():
            raise SourceError(f"Missing reviewed resolution: {name}")
        merged[name]=key.read_bytes()
    with TemporaryDirectory(prefix="olist-reconciliation-",dir=output.parent) as scratch:
        root=Path(scratch)/"stage"
        root.mkdir()
        delta=root/DELTA
        delta.parent.mkdir(parents=True)
        with delta.open("w",encoding="utf-8-sig",newline="") as handle:
            report=csv.writer(handle,lineterminator="\n")
            report.writerow(("status","path","baseline_sha256","new_sha256","reason"))
            for key,value in sorted({**merged,MANIFEST:None,DELTA:None}.items()):
                if key in {MANIFEST,DELTA} or value!=owner.get(key):
                    report.writerow(("MODIFIED" if key in owner else "NEW",key,hash_bytes(owner.get(key)),
                                     "see_verified_archive" if key in {MANIFEST,DELTA} else hash_bytes(value),
                                     "Reviewed three-way integration"))
        merged[DELTA]=delta.read_bytes()
        for key,content in merged.items():
            destination=checkout_file(root,key)
            destination.parent.mkdir(parents=True,exist_ok=True)
            destination.write_bytes(content)
        (root/MANIFEST).write_text("".join(f"{hash_bytes(data)}  {name}\n" for name,data in sorted(merged.items())),
                                    encoding="utf-8",newline="\n")
        root.rename(output)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frozen",type=Path)
    parser.add_argument("owner",type=Path)
    parser.add_argument("candidate",type=Path)
    parser.add_argument("--apply",action="store_true")
    parser.add_argument("--resolutions",type=Path)
    parser.add_argument("--out",type=Path)
    opts=parser.parse_args()
    if file_sha(opts.frozen)!=FROZEN:
        raise SourceError("Frozen candidate has a different SHA-256")
    frozen,owner,candidate=[snapshot(path,verify) for path,verify in (
        (opts.frozen,inspect_v05),(opts.owner,inspect_v05),(opts.candidate,inspect_v06))]
    merged,conflicts,blocked,actions=plan(frozen,owner,candidate)
    for label,value in (("Frozen",opts.frozen),("Owner",opts.owner),("Candidate",opts.candidate)):
        print(label,file_sha(value))
    if blocked:
        for item in blocked:
            print("BLOCKED",*item)
        raise SystemExit(2)
    for path,action in actions:
        if action=="owner_preserved":
            print("OWNER_PRESERVED",path)
    for path in conflicts:
        print("REVIEW_REQUIRED",path)
    print("Preflight",len(actions),"non-conflicting changes", len(conflicts),"reviewed documents required")
    if opts.apply:
        if opts.resolutions is None or opts.out is None:
            parser.error("--apply requires --resolutions and --out")
        stage(owner,merged,opts.out,opts.resolutions,conflicts)
        print("Created reviewed staging tree",opts.out)
    elif conflicts:
        raise SystemExit(3)


if __name__=="__main__":
    main()
