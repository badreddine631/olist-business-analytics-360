"""Command-line interface for the local Phase 03 PostgreSQL installation."""

import argparse
from datetime import datetime, timezone
import json
import secrets
import sys

import psycopg

from .checks import logical_fingerprint, verify_catalog, verify_release
from .db import IntegrityError, Settings, SettingsError, WriterBusy, migrate, verify_schema
from .pipeline import run
from .source import SourceError, prepare_source
from pathlib import Path
from tempfile import TemporaryDirectory


def verify(settings, with_fingerprints=False, accept_document_change=False):
    settings.work.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="olist-verify-", dir=settings.work) as directory:
        tables, source = prepare_source(settings.raw, Path(directory), accept_document_change)
    with settings.connect() as conn, conn.transaction():
        conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        verify_schema(conn)
        active = conn.execute("SELECT run_id,release_key,rule_version FROM ops.active_release "
                              "JOIN ops.load_run USING(run_id)").fetchone()
        if not active:
            raise IntegrityError("No active release")
        report = {**source, **verify_release(conn, tables), "objects": verify_catalog(conn),
                  "run_id": active[0], "release_key": active[1], "rule_version": active[2],
                  "version": conn.execute("SHOW server_version").fetchone()[0], "state": "verified"}
        if with_fingerprints:
            report["fingerprint"] = logical_fingerprint(conn)
    return report


def output(settings, label, report):
    payload = json.dumps(report, default=str, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    settings.logs.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    name = f"{label}-{stamp}-{secrets.token_hex(4)}.json"
    with (settings.logs / name).open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(payload)
    print(payload, end="")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("migrate", help="Apply only new migrations using a privileged migration login")
    load = commands.add_parser("load", help="Prepare or load the contract-validated source")
    load.add_argument("--dry-run", action="store_true")
    load.add_argument("--accept-document-change", action="store_true")
    verify_arg = commands.add_parser("verify", help="Check invariants and the active release")
    verify_arg.add_argument("--fingerprint", action="store_true")
    verify_arg.add_argument("--accept-document-change", action="store_true")
    args = parser.parse_args()
    try:
        settings = Settings.from_environment()
        if args.command == "migrate":
            with settings.connect() as conn:
                result = {"migrations_applied": migrate(conn), "postgresql_version": conn.info.server_version}
        elif args.command == "load":
            result = run(settings, args.accept_document_change, args.dry_run)
        else:
            result = verify(settings, args.fingerprint, args.accept_document_change)
        output(settings, args.command, result)
        return 0
    except (SettingsError, SourceError) as error:
        print(str(error), file=sys.stderr)
        return 2
    except (IntegrityError, psycopg.IntegrityError) as error:
        print(f"Integrity prevented publication: {error if isinstance(error, IntegrityError) else error.sqlstate}",
              file=sys.stderr)
        return 3
    except (WriterBusy, OSError, psycopg.Error) as error:
        # PostgreSQL diagnostics may embed raw tokens, IDs or endpoints. Emit only a safe category.
        print(f"Operation failed ({type(error).__name__}, SQLSTATE={getattr(error, 'sqlstate', None)})",
              file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main())
