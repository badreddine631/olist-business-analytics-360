# Phase 06 - Independent Windows validation

## 1. Scope and environment

Independent owner validation of Phase 06 of the
Olist Business Analytics 360 project.

- Platform: Windows, Git Bash, Docker Desktop and WSL 2.
- Python: 3.12.10.
- PostgreSQL: 17.12.
- PostgreSQL host port: 15432.
- Analytical access through the existing read-only role.
- Database rule version: 03.1.
- Owner baseline: v0.5_VALIDATED.
- Baseline commit: 575b78889679b670c9b28118a13b54b52e23fd74.

## 2. Source data integrity

- Original ZIP SHA-256:
  3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057
- Source tables: 11.
- Original columns: 70.
- Source records: 1559764.
- ZIP CRC: validated.

## 3. Three-way reconciliation

The frozen Phase 05 candidate, the independently validated
owner baseline and the Phase 06 candidate were reconciled.

- Non-conflicting changes: 75.
- Reviewed continuity documents: 8.
- Blocking conflicts: 0.
- Owner Phase 05 validation report: preserved byte for byte.
- Reconciled tree: 392 files and 391 manifest hashes.
- Integration delta: 69 new, 15 modified, 0 deleted.
- Integration branch: phase-06-commercial-analytics.

## 4. Analytical execution

- M07 Marketing Analytics: executed.
- M08 Sales Intelligence: executed.
- M09 Geospatial Analytics: executed.
- Aggregate tables: 12.
- Figures: 8.
- Analytical outputs: 22.
- First execution: 56.137 seconds.
- Second execution: 52.568 seconds.
- Contractual checks: 14 passed.
- Additional checks: 8 passed.
- Independent CSV/PostgreSQL crosscheck: PASS.
- Independent crosscheck duration: 15.653 seconds.

## 5. Reproducibility

| Comparison | Bytes identical | Pixels identical | Different |
|---|---:|---:|---:|
| Phase 06 Windows/Windows | 22 | 0 | 0 |
| Phase 06 Windows/Linux | 13 | 8 | 1 |
| Phase 04 regression | 29 | 14 | 0 |
| Phase 05 regression | 19 | 7 | 0 |

Windows/Windows reproduction passed for all 22 outputs.

The original cross-platform comparator returned FAIL.
The only differing file was tables/geo_sensitivity.csv.

## 6. Approved numerical exception - I40 / D59

The affected table contains 404 rows and 28 columns.

- Total compared cells: 11312.
- Identical cells: 11293.
- Numerical differences: 19.
- Non-numerical differences: 0.
- Maximum absolute difference: 3e-13 km.
- Approved absolute tolerance: 1e-10 km.

The exception applies exclusively to:

- common_delta_p50
- common_delta_p90
- distance_p50
- distance_p90

All other fields must remain exactly identical.

The observed differences are consistent with residual
floating-point precision differences across platforms.
The precise mathematical operation responsible has
not been independently isolated.

The project owner explicitly approved this limited exception.
The original strict binary FAIL remains recorded.

The original analytical evidence, source code and
comparison implementation were not modified to obtain acceptance.

## 7. Historical regression

- Phase 04 analytical outputs: 43/43 reproduced.
- Phase 05 analytical outputs: 26/26 reproduced.
- PostgreSQL logical fingerprints: 37/37 identical.
- Release key and monetary reconciliation: unchanged.
- Historical unit tests: 21/21 passed.
- Dependency consistency: PASS.
- Phase 02 design validation: PASS.
- Phase 01 quality controls: 479 evaluated.
- Historical evidence: 19 files reproduced byte for byte.
- Independent Phase 01 CSV/Decimal validation: PASS.

## 8. Accumulated analytical coverage

- Analytical modules developed: 9/12.
- KPIs covered, including documented unavailable metrics: 40/49.
- Business questions covered: 24/32.
- Analytical controls across Phases 04-06: 74/74.
- Analytical outputs compared across Phases 04-06: 91.
- Byte-identical outputs: 61.
- Pixel-identical figures: 29.
- Numerically equivalent output under approved exception: 1.

## 9. Remaining limitations

- The Phase 05 M05-Q03 exception remains open.
- P05-04 and P05-07 remain partial.
- Real comment thematic analysis, human review,
  applied Cohen's Kappa and dissemination approval remain pending.
- CAC, ROAS and market share remain unavailable.
- Local secret ACL verification and Docker security-profile
  limitations remain documented.
- Privacy, licensing and public dissemination restrictions remain.
- Strict binary cross-platform reproducibility is not achieved
  for geo_sensitivity.csv.
- The numerical exception is specific to Phase 06 and must
  not be automatically extended to other outputs.

## 10. Conclusion

Independent technical validation: PASS WITH APPROVED EXCEPTION.

Original strict cross-platform comparison: FAIL.

Numerical equivalence: PASS, explicitly approved by the owner.

Source code corrections required during this audit: 0.

Git publication, final manifest generation and validated
snapshot export remain pending at the time of this report.

Phase 07 is outside the scope of this validation.

## 11. Approval and supporting evidence

- Approval recorded: 2026-12-02T01:17:44.366213+01:00
- Evidence files:
  - windows_cross_platform_reproducibility.json
    SHA-256: 895bef1a095b3838541a0a21a62764752ed4e08ccf0962d0aa04ee9f8e8a3c0f
  - windows_numerical_equivalence.json
    SHA-256: 4ed1c886a4936496802b5a3e8e09a9d492ca6518da214fc6d0bbe857cf722117
  - windows_owner_exception_approval.json
    SHA-256: 2b78786c65cdef51659e607602c834feea4a8f7e7c24e802a4e60525fc2b1351
