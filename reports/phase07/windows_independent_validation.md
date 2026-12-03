# Phase 07 - Independent Windows validation

## 1. Scope and environment

Independent owner validation of M10 Financial Analytics
and M11 Advanced Statistical Analysis.

- Platform: Windows, Git Bash, Docker Desktop and WSL 2.
- Python: 3.12.10.
- PostgreSQL: 17.12.
- PostgreSQL host port: 15432.
- NumPy: 2.3.5.
- SciPy: 1.17.0.
- Threadpoolctl: 3.6.0.
- Analytical access through the existing read-only role.
- Database rule version: 03.1.

## 2. Baseline and integration

Owner baseline: v0.6_VALIDATED.

Baseline commit:
294b8e3b65a3243efd4d5efc3418e05541666358

Baseline archive SHA-256:
7c8088c61033899f1629fb728f265a7140c24c4f25e6e55b4ac609766f0259c0

Phase 07 candidate archive SHA-256:
8a203f6b81a949429f78b3ff82d1a45a690ed83d58e28767d459fa8939d51d3e

- Candidate files: 465.
- Candidate manifest hashes: 464.
- Integration delta: 69 new, 15 modified, 0 deleted.
- Integration and security checks: 23 passed.
- Exact baseline preflight: PASS.
- Integration into independent Git branch: PASS.
- Three-way reconciliation not required.
- Original historical evidence preserved.

## 3. Source integrity

Source archive: Proyecto1.zip.

SHA-256:
3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057

- Source tables: 11.
- Original columns: 70.
- Original records: 1559764.
- CRC: validated.
- Historical quality controls: 479 evaluated.

## 4. Analytical execution

- M10 Financial Analytics: executed successfully.
- M11 Advanced Statistical Analysis: executed successfully.
- Aggregate tables: 19.
- Figures: 6.
- Analytical JSON outputs: 2.
- Total analytical outputs: 27.
- First execution: 82.719 seconds.
- Second execution: 80.096 seconds.
- Phase 07 analytical controls: 24/24 PASS.
- Independent financial CSV crosscheck: PASS.
- Alternative statistical verification: PASS.
- Monetary reconciliation tolerance: zero cents.

## 5. Reproducibility

| Comparison | Bytes identical | Pixels identical | D59 |
|---|---:|---:|---:|
| Phase 07 Windows/Windows | 27 | 0 | 0 |
| Phase 07 Windows/Linux | 21 | 6 | 0 |
| Phase 04 regression | 29 | 14 | 0 |
| Phase 05 regression | 19 | 7 | 0 |
| Phase 06 regression | 13 | 8 | 1 |

All 27 Phase 07 outputs passed both comparisons.

No new numerical reproducibility exception was required.

The published statistical tables and JSON outputs are
byte-identical across the tested platforms.

## 6. M10-Q03 scenario approval clarification

The statistical plan records its original pre-approval state.

The subsequently approved assumptions are recorded in
config/phase07_scenarios.json under I42 and D61.

Owner approval date: 2026-12-02.

Approved freight multipliers:

- Conservative: 0.98.
- Central: 0.95.
- Favorable: 0.90.

Reference multiplier: 1.00.

The additional 1.05 multiplier is illustrative sensitivity,
not an owner-approved business scenario.

The initial plan and general configuration retain their
historical pre-approval wording. The separate scenario
configuration records the subsequent owner decision.

The original plan SHA-256 matches run_context.json.

The plan, configuration and original analytical outputs
have not been modified during independent validation.

These scenarios do not estimate actual operating savings,
profits or achievable freight reductions.

## 7. Historical regression

- Phase 04 controls: 26/26 PASS.
- Phase 05 controls: 26/26 PASS.
- Phase 06 controls: 22/22 PASS.
- Historical analytical controls: 74/74 PASS.
- Historical analytical outputs: 91/91 accepted.
- Historical unit tests: 21/21 PASS.
- Dependency consistency: PASS.
- Phase 02 design validation: PASS.
- Phase 01 audit and independent CSV/Decimal check: PASS.
- Historical non-graphical evidence: 19/19 byte-identical.

The original Phase 06 strict comparison remains FAIL.

D59 was reproduced with the same 19 differing cells,
the same source and destination hashes and maximum
absolute difference of 3e-13 km.

The approved D59 tolerance remains 1e-10 km exclusively
for the four authorized columns of geo_sensitivity.csv.

D59 has not been extended to Phase 07.

## 8. PostgreSQL invariance

- PostgreSQL logical fingerprints: 37/37 identical.
- Monetary reconciliation: unchanged.
- Historical release and rule version: unchanged.
- Before/after verification including run_id: PASS.
- Historical equivalence except installation run_id
  and build suffix: PASS.

## 9. Accumulated analytical coverage

- Analytical modules developed: 11/12.
- KPIs covered, including documented unavailable metrics: 48/49.
- Business questions covered: 30/32.
- Analytical controls across Phases 04-07: 98/98.
- Cross-platform analytical outputs: 118.
- Byte-identical outputs: 82.
- Pixel-identical figures: 35.
- Numerically equivalent output under historical D59: 1.

## 10. Remaining limitations

- M05-Q03 and criteria P05-04/P05-07 remain partial.
- Human thematic review, applied Cohen's Kappa and
  dissemination approval remain pending.
- Historical D59 strict FAIL remains preserved.
- Financial metrics without adequate source data remain N/D.
- Observational statistical associations do not demonstrate
  causal effects.
- Local secret ACL verification and Docker security-profile
  limitations remain open.
- Native PostgreSQL installation on Windows and the
  PowerShell-specific workflow were not independently tested.
- Privacy, licensing and public dissemination restrictions remain.

## 11. Conclusion

Independent technical validation on Windows using Git Bash,
Docker Desktop and WSL 2: PASS.

Phase 07 cross-platform reproducibility: PASS.

Historical regression: PASS under the previously approved D59.

New numerical reproducibility exceptions: 0.

Analytical source code corrections required: 0.

Final documentation, Git publication and validated snapshot
export remain pending at the time of this report.

Phase 08 is outside the authorized development scope.

## 12. Supporting evidence

- windows_contract_tests.json
  SHA-256: a2122b4937092d55d6de8b8c7445b366dfd14897395b2dd609dc1e29eb66eead
- windows_crosscheck.json
  SHA-256: c0f124f21b0778fcdf0cf30070195b843839f4035613e67633ff4545a22713cd
- windows_reproducibility.json
  SHA-256: 99f707ec0d4e65a2c0ccdc9772d876c86b9abad021d0ed807f298415a74d1a24
- windows_cross_platform_reproducibility.json
  SHA-256: 533feb6d52b43ee5c313f3c492a0ddd93e4c97b12aae0e76135d5f2787154fb3
- windows_historical_reproduction.json
  SHA-256: 19d85839b61e3a59d3ef6af9684af57ccec90af071e1427831a81f2bc58d2f60
- windows_release_invariance.json
  SHA-256: 996e69efeaeb3a6501113e2eeec3ceadfd14cf841dd5c0799a845de42e92d949
