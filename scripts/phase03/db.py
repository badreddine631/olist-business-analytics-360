"""Connection settings, immutable SQL migrations and PostgreSQL utility functions."""

from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import json
import math
import os
from pathlib import Path

import psycopg
from psycopg import sql
from psycopg.rows import dict_row

from .source import ROOT, file_sha

MIGRATIONS = ROOT / "database/migrations"
SQL_DIR = ROOT / "database/phase03"
WRITER_LOCK = 3097221631057
ROLES = ("olist_owner", "olist_loader", "olist_analyst", "olist_consumer")


class SettingsError(ValueError):
    """Invalid local settings."""


class IntegrityError(ValueError):
    """A release cannot be published without preserving its invariants."""


class WriterBusy(RuntimeError):
    """A concurrent writer already holds the session lock."""


@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    database: str
    user: str
    password_file: Path | None
    raw: Path
    work: Path
    logs: Path
    config: Path

    @classmethod
    def from_environment(cls):
        try:
            port = int(os.getenv("OLIST_PG_PORT", "5432"))
        except ValueError as error:
            raise SettingsError("OLIST_PG_PORT must be numeric") from error
        if not 1 <= port <= 65535:
            raise SettingsError("OLIST_PG_PORT outside 1..65535")
        host = os.getenv("OLIST_PG_HOST", "127.0.0.1")
        database = os.getenv("OLIST_PG_DATABASE", "olist")
        user = os.getenv("OLIST_PG_USER", "olist_ingest")
        if host not in {"127.0.0.1", "localhost", "::1", "db"} and not (
            os.name != "nt" and Path(host).is_absolute()
        ):
            raise SettingsError("Use a loopback address, a local Unix socket directory, or Compose service db")
        if not database or database in {"postgres", "template0", "template1"} or not user:
            raise SettingsError("Choose a dedicated database and a PostgreSQL user")
        secret = os.getenv("OLIST_PG_PASSWORD_FILE")
        return cls(host, port, database, user, Path(secret) if secret else None,
                   Path(os.getenv("OLIST_RAW_ZIP", str(ROOT / "data/raw/Proyecto1.zip"))),
                   Path(os.getenv("OLIST_WORK_DIR", str(ROOT / ".audit/phase03/work"))),
                   Path(os.getenv("OLIST_LOG_DIR", str(ROOT / ".audit/phase03/logs"))),
                   Path(os.getenv("OLIST_RULE_CONFIG", str(ROOT / "config/phase03.json"))))

    def connect(self):
        options = {}
        if self.password_file is not None:
            value = self.password_file.read_text(encoding="utf-8").rstrip("\r\n")
            if not value or "\n" in value or "\r" in value or "\0" in value:
                raise SettingsError("Password file must contain exactly one nonempty line")
            options["password"] = value
        conn = psycopg.connect(host=self.host, port=self.port, dbname=self.database, user=self.user,
                               connect_timeout=8, autocommit=True, application_name="olist_phase03",
                               options="-c search_path=pg_catalog -c timezone=UTC -c datestyle=ISO,YMD",
                               **options)
        if conn.info.server_version // 10000 != 17:
            conn.close()
            raise SettingsError("PostgreSQL 17.x is required")
        return conn


def read_rules(path):
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
        required = json.loads((ROOT / "config/phase03.json").read_text(encoding="utf-8"))
        if set(config) != set(required):
            raise ValueError("wrong rule keys")
        days = {name: date.fromisoformat(value) for name, value in config.items()
                if name.endswith(("_start", "_end"))}
        if not (days["purchase_start"] < days["purchase_prudent_end"] < days["purchase_end"]
                and days["contact_start"] <= days["contact_comparable_start"] < days["contact_end"]
                <= days["deal_observation_end"]):
            raise ValueError("invalid window")
        if not all(days[name].day == 1 for name in days):
            raise ValueError("operating boundaries must start a civil month")
        if config["horizons"] != [30, 60, 90] or config["reconciliation_band_brl"] != "0.01":
            raise ValueError("protected historical horizon or cent band")
        if type(config["consumer_min_orders"]) is not int or config["consumer_min_orders"] < 10:
            raise ValueError("unsafe consumer minimum")
        lat_a, lat_b, lon_a, lon_b = config["geo_rect"]
        if not -90 <= lat_a < lat_b <= 90 or not -180 <= lon_a < lon_b <= 180:
            raise ValueError("invalid rectangle")
        if not all(math.isfinite(config[k]) and config[k] > 0 for k in ("geo_radius_km", "geo_dispersion_km")):
            raise ValueError("invalid geo parameters")
        if not isinstance(config["rule_version"], str) or not config["rule_version"].strip():
            raise ValueError("missing rule version")
    except (TypeError, ValueError, KeyError) as error:
        raise SettingsError("Invalid rule configuration") from error
    if os.getenv("OLIST_RULE_VERSION", config["rule_version"]) != config["rule_version"]:
        raise SettingsError("OLIST_RULE_VERSION conflicts with the rules document")
    return config


def relation(name):
    return sql.Identifier(*name.split("."))


def sql_text(name):
    return (SQL_DIR / name).read_text(encoding="utf-8")


def query_rows(conn, statement, binds=None):
    with conn.cursor(row_factory=dict_row) as cursor:
        cursor.execute(statement, binds)
        return cursor.fetchall()


def migration_files():
    return [(path, file_sha(path)) for path in sorted(MIGRATIONS.glob("*.sql"))]


def release_key(tables, rules):
    """Include SQL behavior plus source contract and parser bytes in the rule identity."""
    rule_files = sorted([*(SQL_DIR / name for name in ("promote.sql", "geo_reference.sql",
                                                           "derived_issues.sql", "reconciliation.sql")),
                        ROOT / "docs/phase02/contracts/source_columns.csv",
                        ROOT / "scripts/phase03/typing_rules.py", ROOT / "scripts/phase03/pipeline.py"])
    details = {"schemas": {path.name: digest for path, digest in migration_files()},
               "csv_members": {entry.name: entry.sha256 for entry in tables},
               "rule_assets": {path.relative_to(ROOT).as_posix(): file_sha(path) for path in rule_files},
               "parameters": rules}
    canonical = json.dumps(details, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return sha256(canonical.encode("utf-8")).hexdigest()


def acquire_writer(conn):
    if not conn.execute("SELECT pg_try_advisory_lock(%s)", (WRITER_LOCK,)).fetchone()[0]:
        raise WriterBusy("Another writer holds the Olist advisory lock")


def verify_schema(conn):
    expected = {path.name: digest for path, digest in migration_files()}
    actual = dict(conn.execute("SELECT name,sha256 FROM ops.schema_migration").fetchall())
    if expected != actual:
        raise IntegrityError("Migration state differs from the shipped schema")


def migrate(conn):
    acquire_writer(conn)
    try:
        with conn.transaction():
            admin, database = conn.execute("SELECT current_user,current_database()").fetchone()
            for role in ROLES:
                found = conn.execute(
                    "SELECT rolcanlogin,rolsuper,rolcreaterole,rolcreatedb,rolreplication,rolbypassrls "
                    "FROM pg_roles WHERE rolname=%s", (role,)).fetchone()
                if found is None:
                    conn.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(sql.Identifier(role)))
                elif any(found):
                    raise SettingsError("An Olist group role is pre-existing with unsafe attributes")
            conn.execute(sql.SQL("GRANT olist_owner TO {}").format(sql.Identifier(admin)))
            conn.execute(sql.SQL("GRANT CREATE ON DATABASE {} TO olist_owner").format(sql.Identifier(database)))
            conn.execute(sql.SQL("REVOKE CREATE, TEMPORARY ON DATABASE {} FROM PUBLIC").format(sql.Identifier(database)))
            conn.execute(sql.SQL("GRANT TEMPORARY ON DATABASE {} TO olist_loader").format(sql.Identifier(database)))
            conn.execute("REVOKE ALL ON SCHEMA public FROM PUBLIC")
            conn.execute("SET LOCAL ROLE olist_owner")
            conn.execute("ALTER DEFAULT PRIVILEGES REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC")
            if conn.execute("SELECT to_regclass('ops.schema_migration')").fetchone()[0] is None:
                conn.execute("CREATE SCHEMA ops")
                conn.execute("CREATE TABLE ops.schema_migration (name text PRIMARY KEY, sha256 text NOT NULL, "
                             "applied_at timestamp with time zone NOT NULL DEFAULT clock_timestamp())")
                conn.execute("REVOKE ALL ON SCHEMA ops FROM PUBLIC")
            existing = dict(conn.execute("SELECT name,sha256 FROM ops.schema_migration").fetchall())
            applied = []
            migrations = migration_files()
            expected = {path.name: digest for path, digest in migrations}
            if any(expected.get(name) != digest for name, digest in existing.items()):
                raise IntegrityError("A previously applied migration was changed or removed")
            if list(sorted(existing)) != [path.name for path, _ in migrations[:len(existing)]]:
                raise IntegrityError("Previously applied migrations are not a consecutive prefix")
            for path, digest in migrations:
                if path.name not in existing:
                    conn.execute(path.read_text(encoding="utf-8"), prepare=False)
                    conn.execute("INSERT INTO ops.schema_migration(name,sha256) VALUES (%s,%s)",
                                 (path.name, digest))
                    applied.append(path.name)
            conn.execute("GRANT SELECT ON ops.schema_migration TO olist_loader")
            return applied
    finally:
        conn.execute("SELECT pg_advisory_unlock(%s)", (WRITER_LOCK,))
