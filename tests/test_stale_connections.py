"""A failed read must not blank the page, and must never be cached.

On 2026-12-22 the S&OP tab showed no data. The app had been suspended while
idle, the server had dropped its pooled connections, the first query failed,
and the empty result was cached for an hour.
"""

import inspect
import re
from contextlib import contextmanager

import pandas as pd
import psycopg2
import pytest
from flask import Flask

import app.data as data
import app.db as db


class FakeConn:
    def __init__(self, dead=False):
        self.dead = dead
        self.autocommit = False

    @contextmanager
    def cursor(self):
        yield self

    def execute(self, sql, params=None):
        if self.dead:
            raise psycopg2.OperationalError("server closed the connection unexpectedly")

    def fetchone(self):
        return (1,)


class FakePool:
    """Hands out idle connections first, then opens live ones, like psycopg2's."""

    def __init__(self, idle, maxconn=10):
        self.idle, self.maxconn, self.closed = list(idle), maxconn, []

    def getconn(self):
        return self.idle.pop() if self.idle else FakeConn()

    def putconn(self, conn, close=False):
        (self.closed if close else self.idle).append(conn)


def test_get_conn_discards_dead_connections_when_the_whole_pool_is_stale(monkeypatch):
    dead = [FakeConn(dead=True) for _ in range(10)]
    pool = FakePool(dead)
    monkeypatch.setattr(db, "get_pool", lambda: pool)
    with db.get_conn() as conn:
        conn.execute("SELECT 1")  # raises if a dead connection got through
    assert len(pool.closed) == 10
    assert pool.idle == [conn]


def test_get_conn_raises_when_every_new_connection_is_dead(monkeypatch):
    pool = FakePool([FakeConn(dead=True) for _ in range(50)])
    monkeypatch.setattr(db, "get_pool", lambda: pool)
    with pytest.raises(psycopg2.OperationalError):
        with db.get_conn():
            pytest.fail("yielded a dead connection")


@pytest.fixture
def cached_app():
    app = Flask(__name__)
    data.cache.init_app(app, config={"CACHE_TYPE": "SimpleCache"})
    with app.app_context():
        data.cache.clear()
        yield
        data.cache.clear()


def test_failed_read_is_retried_and_good_read_is_cached(cached_app, monkeypatch):
    good = pd.DataFrame({"sku": ["CHP-AS-001"] * 50})
    results = [psycopg2.OperationalError("gone"), good]
    calls = []

    @contextmanager
    def conn():
        yield None

    def read_sql(*args, **kwargs):
        calls.append(1)
        result = results.pop(0)
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(db, "get_conn", conn)
    monkeypatch.setattr(pd, "read_sql", read_sql)
    assert data.get_product_master().empty
    assert len(data.get_product_master()) == 50
    assert len(data.get_product_master()) == 50  # served from the cache
    assert len(calls) == 2


def test_every_cached_function_refuses_to_cache_a_failed_read():
    decorators = re.findall(r"^@cache\.memoize\(.*\)$", inspect.getsource(data), re.M)
    assert decorators
    assert [d for d in decorators if "response_filter=_has_data" not in d] == []
