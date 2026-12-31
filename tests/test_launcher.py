"""Bounded loopback checks for the Python launcher."""

import asyncio
import socket
from pathlib import Path
from unittest.mock import Mock

import httpx
import pytest

from infrasentinel import api, launcher


def test_missing_assets(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    monkeypatch.setattr(api, "WEB", Path(__file__).parent / "missing-web")
    monkeypatch.setattr("sys.argv", ["src"])
    assert launcher.main() == 1
    assert "Dashboard files are missing" in capsys.readouterr().err


def test_launch(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    monkeypatch.chdir(Path(__file__).parent)
    secrets = []

    def browser(url: str) -> bool:
        root, secret = url.split("#")
        assert root.startswith("http://127.0.0.1:")
        secrets.append(secret)
        origin = root.rstrip("/")
        with httpx.Client(base_url=root, trust_env=False, timeout=3) as client:
            assert client.get("/ready").status_code == 204
            for path in api.ASSETS:
                assert client.get(path).status_code == 200
            exchange = client.post("/api/session", headers={"Origin": origin, "X-Launch": secret})
            token = exchange.json()["session"]
            secrets.append(token)
            auth = {"Origin": origin, "X-Session": token}
            assert client.get("/api/overview", headers=auth).json() == {"assessment": None}
            assert client.post("/api/shutdown", headers=auth).status_code == 204
        return True

    monkeypatch.setattr(launcher.webbrowser, "open", browser)
    launcher.run()
    assert len(secrets) == 2
    output = "".join(capsys.readouterr())
    assert all(value not in output for value in secrets)
    assert "Traceback" not in output


def test_browser_failure(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    monkeypatch.setattr("sys.argv", ["src"])
    monkeypatch.setattr(launcher.webbrowser, "open", lambda url: False)
    assert launcher.main() == 1
    assert "default browser" in capsys.readouterr().err


def test_no_browser(monkeypatch: pytest.MonkeyPatch) -> None:
    browser = Mock()
    monkeypatch.setattr(launcher.webbrowser, "open", browser)

    async def exercise() -> None:
        with socket.socket() as listener:
            listener.bind((api.HOST, 0))
            server = launcher.LocalServer(listener.getsockname()[1], False)
            task = asyncio.create_task(server.serve(sockets=[listener]))
            try:
                while not server.started:
                    await asyncio.sleep(0.02)
                assert listener.getsockname()[0] == "127.0.0.1"
            finally:
                server.stop()
                await task
            assert listener.fileno() == -1

    asyncio.run(asyncio.wait_for(exercise(), 8))
    browser.assert_not_called()
