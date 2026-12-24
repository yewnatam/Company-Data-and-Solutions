"""Disposable, isolated PostgreSQL build schemas."""
import os
import uuid
import psycopg
from psycopg import sql


def connect():
    url = os.environ.get("CDS_DATABASE_URL")
    if not url:
        raise ValueError("Set CDS_DATABASE_URL to a PostgreSQL database")
    conn = psycopg.connect(url, row_factory=record_factory)
    try:
        name = sql.Identifier("cds_" + uuid.uuid4().hex)
        conn.execute(sql.SQL("CREATE SCHEMA {}").format(name))
        conn.execute(sql.SQL("SET LOCAL search_path TO {}, pg_catalog").format(name))
        return Postgres(conn)
    except Exception:
        conn.close()
        raise


def record_factory(cursor):
    """Support column names and positional access to query results."""
    columns = tuple(c.name for c in cursor.description or ())
    indices = {key: i for i, key in enumerate(columns)}

    class Record(tuple):
        def keys(self):
            return columns

        def __getitem__(self, index):
            return super().__getitem__(indices[index] if isinstance(index, str) else index)

    return Record


class Postgres:
    def __init__(self, conn):
        self.conn = conn

    def executescript(self, sql):
        self.conn.execute(sql)

    def execute(self, sql, params=()):
        return self.conn.execute(sql, params or None)

    def executemany(self, sql, params):
        with self.conn.cursor() as cursor:
            cursor.executemany(sql, params)

    def __enter__(self):
        return self

    def __exit__(self, kind, error, tb):
        if error is not None:
            self.close()

    def close(self):
        # Never commit a build schema. The saved inputs are the durable store.
        if not self.conn.closed:
            self.conn.rollback()
            self.conn.close()
