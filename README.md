# Olist Business Analytics 360°

An independent portfolio project on historical Brazilian e-commerce and B2B lead data published by Olist. Snapshot **v0.2** adds functional and technical design to the preserved Phase 01 audit and business research. [PROJECT_MASTER.md](PROJECT_MASTER.md) is the original specification. [PROJECT_STATUS.md](PROJECT_STATUS.md) records phase acceptance.

## Run Phase 01 on Windows

Use Python 3.12 (the audit was run with 3.12.14). Allow enough local space for roughly 129 MB of temporarily extracted files, the input archive and the Python environment. The auditor uses in-memory data frames. An installation with 4 GB of available RAM is a reasonable starting point.

Open PowerShell in the extracted `olist-business-analytics-360` directory. Put the original `Proyecto1.zip` next to that directory. If your download is named `Proyecto1(1).zip`, use its name in the path or rename it before running.

```powershell
$olistZip = (Resolve-Path ..\Proyecto1.zip).Path
$olistExpected = '3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057'
if ((Get-FileHash $olistZip -Algorithm SHA256).Hash.ToLowerInvariant() -ne $olistExpected) {
    throw "The input ZIP differs from the audited snapshot."
}
py -3.12 -m venv .venv
$olistPython = '.\.venv\Scripts\python.exe'
& $olistPython -m pip install -r requirements-audit.txt
& $olistPython -m unittest discover -s tests -v
& $olistPython scripts/phase01/audit.py --zip $olistZip --out .audit/run01
& $olistPython scripts/phase01/verify_evidence.py .audit/run01 --compare reports/phase01
```

An additional standard-library cross-check recomputes reconciliation, fan-out and purchase coverage directly from the ZIP.

```powershell
& $olistPython scripts/phase01/independent_crosscheck.py --zip $olistZip --evidence .audit/run01
```

PowerShell verification compares data artifacts byte for byte, with chart comparison available separately via `--check-chart` on a matching graphics environment. When Git is installed, use `git config core.autocrlf false` for a local checkout that must preserve exact bytes from the ZIP.

## Linux or macOS

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-audit.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/phase01/audit.py --zip ../Proyecto1.zip --out .audit/run01
.venv/bin/python scripts/phase01/verify_evidence.py .audit/run01 --compare reports/phase01
```

The input archive is read in place. A new temporary directory holds byte-exact extracted files and is removed automatically. Use `--work-dir` to choose an existing parent for that temporary directory. Select a fresh `--out` directory per run. Audit evidence is UTF-8 CSV with BOM and JSON, plus a coverage chart. Exit status `2` denotes a missing/invalid input requirement or a count mismatch. A detected business-quality condition does not itself change the audit exit status.

## Evidence

- [Business research](reports/phase01/business_research.md) and [source register](docs/phase01/SOURCES.md)
- [Technical audit](reports/phase01/technical_audit.md), [tests](reports/phase01/test_report.md) and [auditor output](reports/phase01/)
- [Observed relationships](docs/phase01/OBSERVED_SCHEMA.md), [dictionary](DATA_DICTIONARY.md) and [Phase 01 learning guide](reports/phase01/learning_guide.md)
- [Third-party notices](THIRD_PARTY_NOTICES.md) and [handoff](HANDOFF.md)

Olist's data and documentation remain subject to their applicable terms. This project is independent and was produced with AI assistance. Publication and licensing of the independent project code remain open decisions.

## Phase 02 · Design snapshot v0.2

The owner approved the Phase 01 baseline with documented reservations. This snapshot specifies the architecture, grains, metrics, acceptance tests and future application interactions. PostgreSQL loading and interactive analysis are planned for later phases. The Phase 01 audit commands above remain valid. See the [technical design](reports/phase02/technical_design.md), [architecture](docs/phase02/ARCHITECTURE.md), [acceptance matrix](PROJECT_STATUS.md) and [private checkout integration](docs/phase02/INTEGRATION.md).

From the extracted repository in PowerShell, with the ZIPs next to the directory:

```powershell
py -3.12 scripts/phase02/verify_snapshot.py ..\Olist_Business_Analytics_360_v0.2.zip
py -3.12 scripts/phase02/verify_baseline.py --snapshot ..\Olist_Business_Analytics_360_v0.1.zip --raw ..\Proyecto1.zip --master PROJECT_MASTER.md
py -3.12 scripts/phase02/validate_design.py
```

On Linux or macOS use `python3.12` and slash paths. Add `--render-check` for a byte-for-byte comparison of the SVGs when Graphviz 2.42.4 is available. The design validator uses the standard library and can run without PostgreSQL. [Phase 03 gates](docs/phase02/PHASE03_ACCEPTANCE.md) cover future implementation.
