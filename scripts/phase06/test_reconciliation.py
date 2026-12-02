"""Exercise three-way integration on temporary ZIPs. Owner changes here are fixtures."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from .reconcile_owner import snapshot
from .verify_snapshot import MANIFEST, PREFIX, inspect_snapshot as inspect_v06
from scripts.phase05.verify_snapshot import inspect_snapshot as inspect_v05


def make_zip(tree,path):
    manifest="".join(f"{sha256(data).hexdigest()}  {name}\n" for name,data in sorted(tree.items()) if name!=MANIFEST)
    with ZipFile(path,"w",compression=ZIP_DEFLATED) as out:
        for name,data in sorted({**tree,MANIFEST:manifest.encode()}.items()):
            out.writestr(PREFIX+name,data)


def run(base_path,next_path):
    frozen=snapshot(base_path,inspect_v05)
    following=snapshot(next_path,inspect_v06)
    with TemporaryDirectory(prefix="olist-reconciliation-test-") as path:
        directory=Path(path)
        owner_path=directory/"owner-fixture.zip"
        audit="reports/phase05/owner_addition_fixture.md"
        code="src/analytics/phase05.py"
        change=b"\n# Fixture to verify preservation of a non-overlapping owner correction.\n"
        owner={**frozen,"README.md":frozen["README.md"]+b"\nOwner documentation fixture.\n",
               audit:b"# Synthetic audit fixture only\n",code:frozen[code]+change}
        make_zip(owner,owner_path)
        checked=[sys.executable,"-m","scripts.phase06.reconcile_owner",str(base_path),str(owner_path),str(next_path)]
        def invoke(cmd):
            return subprocess.run(cmd,capture_output=True,text=True,check=False)
        preflight=invoke(checked)
        assert preflight.returncode==3 and "REVIEW_REQUIRED README.md" in preflight.stdout
        assert {p.name for p in directory.iterdir()}=={"owner-fixture.zip"}
        resolutions=directory/"explicit-resolutions"
        resolutions.mkdir()
        reviewed=following["README.md"]+b"\nOwner documentation fixture.\n"
        (resolutions/"README.md").write_bytes(reviewed)
        stage=directory/"stage"
        action=invoke(checked+["--apply","--out",str(stage),"--resolutions",str(resolutions)])
        assert action.returncode==0,(action.stdout,action.stderr)
        assert (stage/"README.md").read_bytes()==reviewed
        assert (stage/audit).read_bytes()==owner[audit] and (stage/code).read_bytes()==owner[code]
        for line in (stage/MANIFEST).read_text(encoding="utf-8").splitlines():
            hash_,name=line.split("  ",1)
            assert sha256((stage/name).read_bytes()).hexdigest()==hash_
        conflict_path=directory/"phase06-conflict-fixture.zip"
        make_zip({**following,code:frozen[code]+b"\n# Conflict fixture\n"},conflict_path)
        blocked=invoke(checked[:-1]+[str(conflict_path)])
        assert blocked.returncode==2 and "BLOCKED "+code in blocked.stdout
        evidence_path=directory/"owner-evidence-conflict-fixture.zip"
        changed_table="reports/phase05/tables/logistics.csv"
        make_zip({**owner,changed_table:owner[changed_table]+b"\n"},evidence_path)
        divergence=invoke(checked[:4]+[str(evidence_path),str(next_path)])
        assert divergence.returncode==2 and "BLOCKED "+changed_table in divergence.stdout
        print("PASS three-way fixture: read-only preflight, reviewed continuity, owner audit and code retained,")
        print("     regenerated hashes, overlapping code and divergent evidence blocked before staging")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frozen",type=Path)
    parser.add_argument("candidate",type=Path)
    args=parser.parse_args()
    run(args.frozen.resolve(),args.candidate.resolve())
