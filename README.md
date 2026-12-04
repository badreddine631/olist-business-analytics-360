# Olist Business Analytics 360°

An independent portfolio project on historical Brazilian e-commerce and B2B lead data published by Olist. Candidate **v0.4** adds sales, customer and product analytics on the owner-validated v0.3 PostgreSQL snapshot. The historical phase instructions and Windows Docker verification remain part of the repository. [PROJECT_MASTER.md](PROJECT_MASTER.md) is the original specification. [PROJECT_STATUS.md](PROJECT_STATUS.md) records phase acceptance.

## Phase 06 analytics

Candidate **v0.6** extends the frozen v0.5 candidate with M07 Marketing, M08 Sales Intelligence and M09 Geospatial Analytics. It implements observed conversion, agreement follow-up with censoring, state aggregates and postal reference sensitivities. The independent Windows audits and release tags remain the owner's responsibility.

- [Executive findings](reports/phase06/executive_report.md) · [Tests](reports/phase06/test_report.md)
- [Local reproduction](docs/phase06/LOCAL_RUN.md) · [Three-way integration](docs/phase06/INTEGRATION.md)
- [Learning guide](reports/phase06/learning_guide.md) · [Map provenance](docs/phase06/CARTOGRAPHY.md)

## Phase 05 analytics

Candidate **v0.5** builds logistics, customer experience and seller performance on the owner-validated v0.4 snapshot. One read-only PostgreSQL release supports separate order, item and review grains. The report includes comparable promise rates, delivery stages, distance coverage, review response and an explainable monovendor scorecard. Comment topic review is pending owner authorization and two human reviewers.

- [Executive findings](reports/phase05/executive_report.md)
- [Local reproduction](docs/phase05/LOCAL_RUN.md) · [Integration](docs/phase05/INTEGRATION.md)
- [Tests and gate evidence](reports/phase05/test_report.md) · [Learning guide](reports/phase05/learning_guide.md)

## Phase 04 analytics

The three implemented modules share one read-only PostgreSQL snapshot. The fixed report produces comparable monthly sales, an exact volume–mix–price bridge, recurring customer and RFM analysis with censored cohorts, and product ABC, price and basket evidence. Results describe the 2017–2018 sample.

- [Set up the read-only login and reproduce locally](docs/phase04/LOCAL_RUN.md)
- [Integrate the candidate over v0.3_VALIDATED](docs/phase04/INTEGRATION.md)
- [Read the executive findings and evidence](reports/phase04/executive_report.md)
- [Review methodology and validation](docs/phase04/METHODOLOGY.md) · [Test report](reports/phase04/test_report.md)
- [Work through the learning guide](reports/phase04/learning_guide.md)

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

## Phase 03 · PostgreSQL preparation

This release ships a working COPY-based ingestion pipeline, checksum-managed migrations, transactional publication, exact line-to-order reconciliation, restricted consumption, and recovery checks. The 41 contracted objects were verified on native PostgreSQL **17.12** with Python 3.12.14 on Linux. The previously validated Windows v0.2 audit is preserved. The Windows and Docker execution paths for v0.3 still need a local run.

1. Read the [installation and recovery manual](docs/phase03/INSTALLATION.md). Keep the original ZIP and database secrets outside tracked files.
2. Apply migrations with an administrative login on a dedicated database. Load and verify with the separate loader login.
3. Review [test results](reports/phase03/test_report.md), [implementation](reports/phase03/technical_implementation.md) and [private checkout integration](docs/phase03/INTEGRATION.md).

The CLI reads process environment variables OLIST_RAW_ZIP, OLIST_PG_HOST, OLIST_PG_PORT, OLIST_PG_DATABASE, OLIST_PG_USER and OLIST_PG_PASSWORD_FILE. The manual also covers work and log directories, rule versions, Compose, native PowerShell and Git Bash.

```bash
python -m pip install -r requirements-phase03.txt
python -m scripts.phase03 migrate
# Configure the loader login and set its password file before the commands below.
python -m scripts.phase03 load --dry-run
python -m scripts.phase03 load
python -m scripts.phase03 verify --fingerprint
python -m scripts.phase03.verify_snapshot ../Olist_Business_Analytics_360_v0.3.zip
```

Use the matching PostgreSQL client for dump and restore. Reuse a separate local database for verification before switching any configured connection. Data and backup files stay local. Analysis modules, Streamlit and Power BI follow the phase plan.

## Phase 07 candidate

M10 reconciles merchandise, freight and observed payments, describes methods and installments,
and applies the owner-approved freight scenarios. M11 estimates the association between
late delivery and review scores, including clustered intervals, an adjusted single-seller
model and sensitivity checks. Both modules read the historical PostgreSQL 17.12 release
under the analytical role.

```bash
python -m pip install -r requirements-phase07.txt
python -m scripts.phase07 --out .audit/p07 --performance
python -m scripts.phase07.test_contracts --evidence .audit/p07 --out .audit/p07_contract_tests.json
```

See the [local run guide](docs/phase07/LOCAL_RUN.md), [integration guide](docs/phase07/INTEGRATION.md),
[coverage](docs/phase07/TRACEABILITY.md) and [executive report](reports/phase07/executive_report.md).
The candidate awaits the owner's independent Windows audit.

## Phase 08 candidate

M12 turns the audited M01–M11 outputs into a traceable proposal portfolio, an impact–effort
matrix, a 30/90/180-day roadmap, and fixed-cohort strategy sensitivities.
It uses versioned evidence rather than a new database pipeline. KPI-37 is implemented
and returns unavailable until an approved reviewable portfolio exists.

```bash
python -m pip install -r requirements-phase07.txt
python -m scripts.phase08 --out .audit/p08
python -m scripts.phase08.test_contracts --evidence .audit/p08 --out .audit/p08_contracts.json
python -m scripts.phase08.crosscheck --evidence .audit/p08 --out .audit/p08_crosscheck.json
```

See the [executive report](reports/phase08/executive_report.md), [local run guide](docs/phase08/LOCAL_RUN.md),
and [integration guide](docs/phase08/INTEGRATION.md). Independent Windows audit is pending.
