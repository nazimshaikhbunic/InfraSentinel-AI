"""Synthetic T12-1 checks, without network access."""

import asyncio
import re
from collections.abc import AsyncIterator
from unittest.mock import Mock

import httpx
import pytest

from infrasentinel.api import create_app

pytestmark = pytest.mark.anyio
BASE = "http://127.0.0.1:41413"
LAUNCH = {"Origin": BASE, "X-Launch": "synthetic-launch"}


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def stop() -> Mock:
    return Mock()


@pytest.fixture
async def client(stop: Mock) -> AsyncIterator[httpx.AsyncClient]:
    app = create_app(41413, LAUNCH["X-Launch"], stop)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url=BASE, trust_env=False,
    ) as browser:
        yield browser


async def authorize(client: httpx.AsyncClient) -> dict[str, str]:
    response = await client.post("/api/session", headers=LAUNCH)
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    return {"X-Session": response.json()["session"], "Origin": BASE}


async def test_shell(client: httpx.AsyncClient) -> None:
    assert (await client.get("/ready")).status_code == 204
    page = await client.get("/")
    assert page.status_code == 200
    assert "frame-ancestors 'none'" in page.headers["content-security-policy"]
    assert "default-src 'none'" in page.headers["content-security-policy"]
    assert page.headers["x-frame-options"] == "DENY"
    assert page.text.count("Not assessed") == 10
    for name in ("Demo Mode", "Offline Import", "Live Assessment", "No active assessment"):
        assert name in page.text
    assert page.text.count("Planned") == 3
    assert set(re.findall(r'(?:href|src)="([^"]+)"', page.text)) == {
        "/dashboard.js", "/dashboard.css"
    }
    for path, mime in [("/dashboard.js", "text/javascript"), ("/dashboard.css", "text/css")]:
        response = await client.get(path)
        assert response.status_code == 200
        assert response.headers["content-type"].startswith(mime)
        for forbidden in ("http:", "https:", "//", "localStorage", "sessionStorage", "document.cookie"):
            assert forbidden not in response.text
    assert LAUNCH["X-Launch"] not in page.text


@pytest.mark.parametrize("host", ["localhost:41413", "127.0.0.1", "127.0.0.1:41414", "example.invalid"])
async def test_host(client: httpx.AsyncClient, host: str) -> None:
    assert (await client.get("/", headers={"Host": host})).status_code == 400


@pytest.mark.parametrize("override", [
    {"Origin": "null"}, {"Origin": "https://example.invalid"},
    {"Origin": "http://127.0.0.1:41414"}, {"Sec-Fetch-Site": "cross-site"},
    {"Sec-Fetch-Site": "same-site"}, {"X-Launch": "invalid"},
])
async def test_invalid_exchange(client: httpx.AsyncClient, override: dict[str, str]) -> None:
    response = await client.post("/api/session", headers=LAUNCH | override)
    assert response.status_code == 403
    assert "access-control-allow-origin" not in response.headers
    await authorize(client)


async def test_no_implicit_exchange(client: httpx.AsyncClient) -> None:
    for headers in ({"Origin": BASE}, {"X-Launch": "synthetic-launch"}):
        assert (await client.post("/api/session", headers=headers)).status_code == 403
    assert (await client.get("/api/session", headers=LAUNCH)).status_code == 405
    assert (await client.post("/api/session?key=x", headers=LAUNCH)).status_code == 400
    assert (await client.post("/api/session", headers=LAUNCH, content=b"x")).status_code == 413
    await authorize(client)


async def test_exchange_race(client: httpx.AsyncClient) -> None:
    results = await asyncio.gather(*(client.post("/api/session", headers=LAUNCH) for _ in range(2)))
    assert sorted(r.status_code for r in results) == [200, 403]


async def test_separate_launches(client: httpx.AsyncClient) -> None:
    auth = await authorize(client)
    other = create_app(41413, "another-synthetic-launch", Mock())
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=other), base_url=BASE, trust_env=False,
    ) as second:
        assert (await second.post("/api/session", headers=LAUNCH)).status_code == 403
        assert (await second.get("/api/overview", headers=auth)).status_code == 403


async def test_rejected_requests_do_not_expose_session(client: httpx.AsyncClient, stop: Mock) -> None:
    auth = await authorize(client)
    for headers in [
        auth | {"Host": "127.0.0.1:41414"},
        [*auth.items(), ("Host", "bad.invalid"), ("Host", "127.0.0.1:41413")],
    ]:
        response = await client.post("/api/shutdown", headers=headers)
        assert response.status_code == 400
        assert not response.content
    stop.assert_not_called()


async def test_protected_operations(client: httpx.AsyncClient, stop: Mock) -> None:
    auth = await authorize(client)
    assert (await client.post("/api/session", headers=LAUNCH)).status_code == 403
    for headers in [
        {"Origin": BASE}, {"Origin": BASE, "X-Session": "invalid"},
        auth | {"Origin": "https://example.invalid"},
        [*auth.items(), ("X-Session", "duplicate")],
    ]:
        assert (await client.get("/api/overview", headers=headers)).status_code == 403
        assert (await client.post("/api/shutdown", headers=headers)).status_code == 403
    read = {"X-Session": auth["X-Session"]}
    assert (await client.post("/api/shutdown", headers=read)).status_code == 403
    assert (await client.get("/api/overview", headers=read)).json() == {"assessment": None}
    assert (await client.get("/api/shutdown", headers=auth)).status_code == 405
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert (await client.get(path, headers=auth)).status_code == 404
    stop.assert_not_called()
    assert (await client.post("/api/shutdown", headers=auth)).status_code == 204
    stop.assert_called_once_with()
    assert (await client.post("/api/shutdown", headers=auth)).status_code == 403
    assert (await client.post("/api/session", headers=LAUNCH)).status_code == 403
