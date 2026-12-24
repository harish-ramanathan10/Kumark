"""Other computers on the same Wi-Fi: off by default, private networks only, no new accounts from them."""
import json
import socket
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest
from station import config, server
from test_api import http  # noqa: F401  (fixture)


def test_address_rules():
    assert server.is_local("127.0.0.1") and server.is_local("::1") and server.is_local("::ffff:127.0.0.1")
    for a in ("192.168.1.20", "10.0.0.7", "172.16.4.2", "::ffff:192.168.0.9", "fe80::1", "fd00::5"):
        assert server.is_private(a), a
    for a in ("8.8.8.8", "1.1.1.1", "127.0.0.1", "0.0.0.0", "nonsense"):
        assert not server.is_private(a), a


@pytest.fixture()
def remote(http, tmp_path):
    """The same server reached through this computer's network address, as another laptop would."""
    ip = server.lan_address()
    if not ip:
        pytest.skip("no network address here")
    s = socket.socket(); s.bind(("0.0.0.0", 0)); port = s.getsockname()[1]; s.close()
    httpd = ThreadingHTTPServer(("0.0.0.0", port), server.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    def call(path, body=None, host=None, cookie=None):
        h = {"Content-Type": "application/json"} if body is not None else {}
        if host:
            h["Host"] = host
        if cookie:
            h["Cookie"] = cookie
        req = urllib.request.Request(f"http://{ip}:{port}{path}", data=json.dumps(body).encode() if body is not None else None,
                                     method="POST" if body is not None else "GET", headers=h)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.read(), r.headers
        except urllib.error.HTTPError as e:
            return e.code, e.read(), e.headers
    yield call
    httpd.shutdown()


def test_other_computers_only_when_allowed(http, remote):
    http("/api/auth/signup", {"name": "Richa Arora", "email": "richa@example.com", "password": "correct horse", "centre_name": "Clarkson"})
    assert remote("/api/auth/status")[0] == 403  # off by default
    assert remote("/")[0] == 403
    s = http("/api/settings")
    assert s["is_main"] is True and s["lan_access"] is False and s["lan_url"].startswith("http://")
    http("/api/settings", {"lan_access": True})
    st, body, _ = remote("/api/auth/status")
    assert st == 200 and json.loads(body)["can_create"] is False
    assert remote("/")[0] == 200
    assert remote("/api/auth/status", host="evil.example.com")[0] == 403  # DNS rebinding
    # no new accounts from another computer, but sign-in works
    st, body, _ = remote("/api/auth/signup", {"name": "X", "email": "x@example.com", "password": "12345678"})
    assert st == 403
    st, body, h = remote("/api/auth/signin", {"email": "richa@example.com", "password": "correct horse"})
    assert st == 200
    cookie = h["Set-Cookie"].split(";")[0]
    st, body, _ = remote("/api/settings", cookie=cookie)
    assert st == 200 and json.loads(body)["is_main"] is False
    st, _, _ = remote("/api/settings", {"lan_access": False}, cookie=cookie)
    assert st == 403  # only the main laptop turns it on or off
    # repeated wrong passwords from one computer are locked out
    codes = [remote("/api/auth/signin", {"email": "richa@example.com", "password": "wrong pass"})[0] for _ in range(9)]
    assert codes[:8] == [400] * 8 and codes[8] == 429
    http("/api/settings", {"lan_access": False})
    assert remote("/api/auth/status")[0] == 403
    server._FAILS.clear()
