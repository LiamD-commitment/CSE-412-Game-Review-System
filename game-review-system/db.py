import psycopg2
import psycopg2.extras
from flask import g

import config


def get_db():
    """Open one connection per request and reuse it."""
    if "db" not in g:
        g.db = psycopg2.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            dbname=config.DB_NAME,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
        )
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, params=None, one=False):
    """Run a SELECT and return rows as dicts."""
    with get_db().cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute(sql, params or ())
        rows = cur.fetchall()
    return (rows[0] if rows else None) if one else rows


def execute(sql, params=None, returning=False):
    """Run an INSERT / UPDATE / DELETE and commit it."""
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            result = cur.fetchone()[0] if returning else cur.rowcount
        conn.commit()
        return result
    except Exception:
        conn.rollback()
        raise
