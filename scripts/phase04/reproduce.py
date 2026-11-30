"""Compare two analytic runs. Timings and unrelated report files are outside the evidence set."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image, ImageChops


def inventory(directory):
    return {path.relative_to(directory).as_posix():path
            for path in [*directory.glob("tables/*.csv"), *directory.glob("figures/*.png"),
                         directory/"metrics.json", directory/"run_context.json"]}


def compare(first, second):
    left, right = inventory(first), inventory(second)
    if left.keys() != right.keys() or not any(n.startswith("figures/") for n in left):
        raise ValueError("Different or incomplete evidence inventory")
    result=[]
    for name in sorted(left):
        a,b=(sha256(p.read_bytes()).hexdigest() for p in (left[name],right[name]))
        state="bytes_identical" if a==b else "different"
        if state=="different" and name.endswith(".png"):
            with Image.open(left[name]) as image_a, Image.open(right[name]) as image_b:
                pixels_a=image_a.convert("RGBA")
                pixels_b=image_b.convert("RGBA")
                if pixels_a.size==pixels_b.size and ImageChops.difference(pixels_a,pixels_b).getbbox(alpha_only=False) is None:
                    state="pixels_identical"
        result.append(dict(path=name,first_sha256=a,second_sha256=b,result=state))
    return {"status":"PASS" if all(r["result"]!="different" for r in result) else "FAIL","files":result}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first",type=Path)
    parser.add_argument("second",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    evidence=compare(args.first,args.second)
    args.out.write_text(json.dumps(evidence,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(evidence["status"],len(evidence["files"]))
    raise SystemExit(evidence["status"]!="PASS")
