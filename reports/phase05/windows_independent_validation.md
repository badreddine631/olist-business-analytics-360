# Independent Windows validation - Phase 05

Date: 2026-12-01
Environment: Windows, Docker Desktop and WSL 2
Python: 3.12.10
PostgreSQL: 17.12
Host port: 15432
Analytical user: olist_phase04

## Integrity and continuity

- Candidate ZIP integrity: PASS.
- Candidate files: 322.
- Manifest hashes: 321.
- Integrated changes: 82.
- New files: 67.
- Modified files: 15.
- Deleted files: 0.
- Approved v0.4 baseline preserved.
- No implementation changes required.

## Analytical validation

- M04 Logistics Analytics: PASS.
- M05 Customer Experience: quantitative analysis PASS.
- M05-Q03 real thematic analysis: NOT_RUN.
- M06 Seller Performance: PASS.
- New contractual KPI controls: 13.
- Reused contractual controls: 5.
- Additional assertions: 8.
- Total analytical controls: 26/26 PASS.
- Independent PostgreSQL/CSV comparison: PASS.
- Aggregate tables: 17.
- Figures: 7.

## Reproducibility

- Windows repeated execution: 26/26 byte-identical.
- Windows versus Linux: 19/26 byte-identical.
- Windows versus Linux: 7/7 figures pixel-identical.
- Phase 04 regression: PASS 43/43.
- Phase 04 regression: 29 byte-identical outputs.
- Phase 04 regression: 14 pixel-identical figures.
- Total analytical outputs reproduced: 69.
- No analytical differences detected.

## Database integrity

- Release key: identical.
- Monetary reconciliation: identical.
- Logical fingerprints: 37/37 identical.
- No detected changes to verified database content.

## Historical regression

- Python dependencies: PASS.
- Historical unit tests: 21/21 PASS.
- Phase 02 design validator: PASS.
- Original source rows: 1559764.
- Quality checks executed: 479.
- Historical audit invariants: PASS.
- Non-graphical historical evidence: 19/19 byte-identical.
- Independent historical financial crosscheck: PASS.

## Performance

- First analytical execution: 28.315 seconds.
- Second analytical execution: 25.512 seconds.
- Independent CSV comparison: 12.072 seconds.
- Measurements are environment-specific.

## Acceptance criteria

- P05-01: PASS.
- P05-02: PASS.
- P05-03: PASS.
- P05-04: PARCIAL.
- P05-05: PASS.
- P05-06: PASS.
- P05-07: PARCIAL.
- P05-08: PASS.

P05-04 and P05-07 remain partial because of M05-Q03.

## Approved protocol exception

- Real thematic analysis of comments: NOT_RUN.
- Review by two human reviewers: BLOCKED.
- Applied Cohen's Kappa: BLOCKED.
- Publication approval: BLOCKED.
- No unvalidated thematic results approved for publication.

The exception does not block Phase 06 under the
approved joint execution protocol.

## Decisions and limitations

- Apply existing D47 for cross-platform PNG equivalence.
- Preserve all original analytical evidence.
- Preserve the frozen Phase 05 candidate ZIP.
- Reconcile Phase 06 through the three-way procedure.
- Native Windows PostgreSQL: NOT_RUN.
- PowerShell execution route: NOT_RUN.
- Local secret ACL review remains pending.
- Docker security-profile warning remains open.
- Public distribution, licensing and privacy review remain open.

Technical validation completed on the primary Windows
Docker route, subject to the approved M05-Q03 exception.

Git publication and export of v0.5_VALIDATED remain pending.
