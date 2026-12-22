"""Database connection pool for the Dash app.

Copied from competitive-shelf-intelligence/app/db.py; get_conn() differs.
ThreadedConnectionPool keyed by PID, DEC2FLOAT adapter, 30s statement
timeout, get_conn() context manager.
"""

from __future__ import annotations

import logging
import os
from contextlib import contextmanager

import psycopg2
import psycopg2.extensions
import psycopg2.pool

logger = logging.getLogger(__name__)

DEC2FLOAT = psycopg2.extensions.new_type(
    psycopg2.extensions.DECIMAL.values,
    "DEC2FLOAT",
    lambda value, curs: float(value) if value is not None else None,
)


def _register_dec2float() -> None:
    psycopg2.extensions.register_type(DEC2FLOAT)


_pools: dict[int, psycopg2.pool.ThreadedConnectionPool] = {}

# Largest number of pooled connections; also bounds the dead-connection retry.
_POOL_MAXCONN = 10


def get_pool() -> psycopg2.pool.ThreadedConnectionPool:
    pid = os.getpid()
    pool = _pools.get(pid)
    if pool is None:
        _register_dec2float()
        url = os.environ.get("DATABASE_URL")
        if not url:
            raise RuntimeError("DATABASE_URL is not set.")
        pool = psycopg2.pool.ThreadedConnectionPool(
            minconn=1,
            maxconn=_POOL_MAXCONN,
            dsn=url,
            # production_demand_forecast first: the snapshot tables are read
            # unqualified, so they resolve in this repo's schema after the U19a
            # move and in copack before it (the code may deploy before or after
            # the owner runs the move).
            options=("-c statement_timeout=90000 "
                     "-c search_path=production_demand_forecast,copack,raw,public"),
            connect_timeout=5,
            # Give up on a silent dead peer in 5s, not minutes (Linux only).
            tcp_user_timeout=5000,
        )
        _pools[pid] = pool
    return pool


def _checkout(pool):
    """Return a pooled connection that answers SELECT 1.

    Fly suspends the machine when idle and the server drops its connections,
    so after a resume every pooled one can be dead. Dead ones are closed; once
    the idle ones are gone the pool opens a new one. If the database itself is
    down, getconn() raises and the caller handles it.
    """
    for attempt in range(_POOL_MAXCONN + 1):
        conn = pool.getconn()
        try:
            conn.autocommit = True
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
            return conn
        except (psycopg2.OperationalError, psycopg2.InterfaceError):
            pool.putconn(conn, close=True)
            if attempt == _POOL_MAXCONN:
                raise
            logger.warning("Discarded a dead pooled connection")


@contextmanager
def get_conn():
    pool = get_pool()
    conn = _checkout(pool)
    try:
        yield conn
    finally:
        pool.putconn(conn)
