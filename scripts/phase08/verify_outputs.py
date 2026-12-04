"""Compare complete M12 analytical inventories, allowing RGBA equality only for figures."""

import argparse
from hashlib import sha256
from pathlib import Path

from scripts.phase04.reproduce import compare
from .__main__ import write_json


def review(first, second):
    result = compare(first, second)
    relative = "strategy_payload.json"
    hashes = [sha256((root / relative).read_bytes()).hexdigest() for root in (first, second)]
    result["files"].append(dict(path=relative, first_sha256=hashes[0], second_sha256=hashes[1],
                                result="bytes_identical" if hashes[0] == hashes[1] else "different"))
    result["status"] = "PASS" if (len(result["files"]) == 16 and
                                all(row["result"] != "different" for row in result["files"])) else "FAIL"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    evidence = review(args.first, args.second)
    write_json(args.out, evidence)
    print(evidence["status"], len(evidence["files"]))
    raise SystemExit(evidence["status"] != "PASS")


if __name__ == "__main__":
    main()
