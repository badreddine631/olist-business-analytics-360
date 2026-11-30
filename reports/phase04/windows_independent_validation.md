# Independent Windows validation - Phase 04

Date: 2026-11-30
Environment: Windows, Docker Desktop and WSL 2
Python: 3.12.10
PostgreSQL: 17.12
Host port: 15432
Analytical user: olist_phase04

## Integrity and continuity

- Candidate ZIP integrity: PASS.
- Candidate files: 254.
- Manifest hashes: 253.
- Integrated changes: 109.
- New files: 94.
- Modified files: 15.
- Deleted files: 0.
- Approved v0.3 baseline preserved.
- No implementation changes required.

## Analytical validation

- M01 Sales Analytics: PASS.
- M02 Customer Analytics: PASS.
- M03 Product Analytics: PASS.
- Implemented KPIs: 19.
- Business questions: 9.
- Aggregate tables: 27.
- Figures: 14.
- Contractual tests: 20/20 PASS.
- Additional assertions: 6/6 PASS.
- Independent PostgreSQL/CSV comparison: PASS.
- Read-only permissions and privacy controls: PASS.

## Reproducibility

- Windows repeated execution: 43/43 byte-identical.
- Windows versus Linux: 29/43 byte-identical.
- Windows versus Linux: 14/14 figures pixel-identical.
- No analytical output mismatches.
- Original historical evidence preserved.

## Database integrity

- Release key: identical.
- Monetary reconciliation: identical.
- Logical fingerprints: 37/37 identical.
- No detected changes to verified database content.
- Original source rows: 1559764.

## Historical regression

- Python dependencies: PASS.
- Historical unit tests: 21/21 PASS.
- Phase 02 design validator: PASS.
- Historical audit invariants: PASS.
- Quality checks executed: 479.
- Non-graphical historical evidence: 19/19 byte-identical.
- Independent historical financial crosscheck: PASS.

## Performance

- First analytical execution: 21.232 seconds.
- Second analytical execution: 16.757 seconds.
- Independent CSV comparison: 18.547 seconds.
- Measurements are environment-specific and not SLA guarantees.

## Incidents and decisions

I31: Phase 04 PNG binary hashes differ between Linux
and Windows. All 14 figures have identical RGBA pixels.
No analytical differences were detected. Exact encoding
cause remains unverified. Related to historical I26.

D47: Accept exact pixel equivalence for graphical
cross-platform reproducibility while retaining original
historical artifacts and strict binary checks for
non-graphical outputs.

## Remaining limitations

- Windows native PostgreSQL route: NOT_RUN.
- PowerShell execution route: NOT_RUN.
- Local secret ACL review remains pending.
- Docker security-profile warning remains open.
- Public distribution, licensing and privacy review remain open.
- Analytical limitations from Work remain applicable.

Technical validation completed on the primary Windows
Docker route. Git publication and explicit Phase 05
authorization remain pending.
