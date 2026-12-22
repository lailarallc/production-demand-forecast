"""Every stylesheet and script the page loads must be allowed by its own CSP.

From 2026-06-01 to 2026-12-21 the policy blocked the Bootstrap stylesheet the
app loaded from cdn.jsdelivr.net, and nothing failed.
"""

import base64
import hashlib
import re
import sys
import threading

import dotenv
import pytest

# Published SRI hash for bootstrap@5.3.3/dist/css/bootstrap.min.css
BOOTSTRAP_SHA384 = "QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(dotenv, "load_dotenv", lambda *a, **kw: False)  # keep .env out
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delitem(sys.modules, "app.run", raising=False)
    with monkeypatch.context() as m:
        m.setattr(threading.Thread, "start", lambda self: None)  # no cache pre-warm
        from app.run import server
    return server.test_client()


def test_page_assets_are_same_origin_when_csp_is_self_only(client):
    response = client.get("/")
    policy = response.headers["Content-Security-Policy"]
    assert "style-src 'self' 'unsafe-inline';" in policy
    assert "script-src 'self' 'unsafe-inline';" in policy
    html = response.get_data(as_text=True)
    urls = re.findall(r'<link rel="stylesheet" href="([^"]+)"', html)
    urls += re.findall(r'<script src="([^"]+)"', html)
    assert urls
    assert [u for u in urls if not re.match(r"/(?!/)", u)] == []


def test_bootstrap_loads_first_and_is_pinned(client):
    html = client.get("/").get_data(as_text=True)
    sheets = re.findall(r'<link rel="stylesheet" href="([^"?]+)', html)
    assert sheets[0] == "/assets/bootstrap.min.css"  # our own CSS must win over it
    css = client.get(sheets[0]).data.replace(b"\r\n", b"\n")
    assert base64.b64encode(hashlib.sha384(css).digest()).decode() == BOOTSTRAP_SHA384
