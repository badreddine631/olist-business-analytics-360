# Independent Windows validation - Phase 03

Date: 2026-11-29
Environment: Windows, WSL 2, Docker Engine 28.0.1
Docker Compose: 2.33.1
Python: 3.12.10
PostgreSQL: 17.12
Host port: 15432

## Validation results

- Source integrity: PASS.
- Source tables: 11.
- Source columns: 70.
- Source rows: 1559764.
- Contractual database objects: 41.
- SQL migrations: 6/6.
- Quarantined rows: 0.
- Unit tests: 21/21 PASS.
- Operational tests: 15/15 PASS for the primary Docker route.
- Logical fingerprints: 37/37 identical to Work.
- Historical evidence: 19/19 byte-for-byte identical.
- Historical quality checks: 479 PASS.
- Independent financial crosscheck: PASS.
- Reconciliation partitions: 110.
- Comparable orders: 98665.
- Items and freight: 15843409.78 BRL.
- Payments: 15846280.17 BRL.

## Performance

- Initial load: 84.699 seconds.
- Repeated load: 5.609 seconds, unchanged.
- Concurrency and rollback: 83.896 seconds.
- Atomic publication: 97.451 seconds.

## Recovery and security

- Backup: approximately 82 MiB.
- Restore into separate test database: PASS.
- Restored orders: 99441.
- Restored logical fingerprints: 37/37.
- Unauthorized operations rejected: 11/11.
- PUBLIC object grants: 0.
- Concurrent writer rejection: PASS.
- Reader snapshot stability: PASS.
- Rollback: PASS.
- Atomic publication: PASS.
- Container restart persistence: PASS.
- Paths with spaces and Unicode: PASS.

## Incidents and decisions

I24: Windows rejected ports 5432 and 5433.
Resolved by using local port 15432 without source changes.

I25: Initial rollback test invocation compared JSON strings
with Decimal values. Corrected invocation and verified that
all 37 fingerprints remained unchanged. Retest passed.

I26: Historical PNG binary hashes differ across platforms.
Dimensions, compared metadata and RGB pixels are identical.
Exact encoding difference not established.

## Remaining limitations

- Native PostgreSQL installation on Windows: NOT_RUN.
- PowerShell installation route: NOT_RUN.
- Windows Docker route using Git Bash: PASS.
- Docker security-profile warning and local secret ACLs
  remain to be reviewed.
- Historical PNG binary identity is not achieved on Windows.
- Publication, licensing and analytical assumptions remain open.

No changes to Work's implementation were required.
Git publication and Phase 04 authorization remain pending.
