"""Read-only PostgreSQL snapshot and parameterized SQL readers."""

from contextlib import contextmanager
from time import perf_counter

from scripts.phase03.db import Settings, query_rows

from .contracts import ROOT, Filters

SQL_DIR=ROOT/"sql/phase04"
QUERIES=frozenset(p.stem for p in SQL_DIR.glob("*.sql"))-{"grains"}


class Store:
    def __init__(self,connection,release,server):
        self.connection=connection
        self.release=release
        self.server=server
        self.timings=[]
        self.cache={}

    @staticmethod
    def params(window,filters=Filters(),**extra):
        return {
            "start": window.start,"end":window.end,
            "item_filter":filters.item_scoped(),"uf":filters.uf,"status":filters.status,
            "seller":filters.seller,"product":filters.product,"category":filters.category,
            **extra,
        }

    def query(self,name,window,filters=Filters(),*,explain=False,**extra):
        if name not in QUERIES:
            raise ValueError("Unknown analytic query")
        params=self.params(window,filters,**extra)
        if not explain:
            key=(name,tuple(sorted(
                (param,tuple(value) if isinstance(value,list) else value) for param,value in params.items())))
            if key in self.cache:
                return self.cache[key]
        statement=(SQL_DIR/"grains.sql").read_text(encoding="utf-8")+"\n"+(SQL_DIR/f"{name}.sql").read_text(encoding="utf-8")
        if explain:
            # No literal identifiers from private user filters in versioned performance evidence.
            if filters.present():
                raise ValueError("Use unfiltered input for distributable plans")
            return self.connection.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) "+statement,params).fetchone()[0]
        started=perf_counter()
        rows=query_rows(self.connection,statement,params)
        self.timings.append({"query":name,"elapsed_s":round(perf_counter()-started,6),"rows":len(rows)})
        self.cache[key]=rows
        return rows

    def coverage(self):
        return query_rows(self.connection,"""
            SELECT month_start AS month,records,observed_days,calendar_days,coverage_status,comparison_ready
            FROM mart.coverage_month WHERE series='purchase' ORDER BY month_start
        """)


@contextmanager
def open_store(settings=None,expected_release=None):
    config=settings or Settings.from_environment()
    with config.connect() as connection,connection.transaction():
        connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        connection.execute("SET LOCAL statement_timeout TO '3min'")
        connection.execute("SET LOCAL application_name TO 'olist_phase04_analysis'")
        role=connection.execute("""
          SELECT rolsuper OR rolcreaterole OR rolcreatedb OR rolbypassrls,
                 pg_has_role(current_user,'olist_analyst','member'),
                 pg_has_role(current_user,'olist_loader','member'),
                 pg_has_role(current_user,'olist_owner','member')
          FROM pg_roles WHERE rolname=current_user
        """).fetchone()
        if role!=(False,True,False,False):
            raise PermissionError("Use a dedicated read-only analytics login, without loader or ownership")
        active=connection.execute("SELECT release_key FROM consume.release_status").fetchall()
        if len(active)!=1:
            raise RuntimeError("One visible active release is required")
        release=active[0][0]
        if expected_release and release!=expected_release:
            raise RuntimeError("Active release differs from the approved baseline")
        yield Store(connection,release,connection.info.server_version)
