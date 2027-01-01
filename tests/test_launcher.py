"""Bounded loopback checks for the Python launcher."""

import asyncio
import multiprocessing
import signal
import socket
import time
from functools import partial
from multiprocessing.synchronize import Event
from pathlib import Path
from unittest.mock import Mock, patch

import httpx
import pytest

from infrasentinel import api, launcher


def ready_browser(url: str) -> None:
    def open_tab(link: str) -> bool:
        root, secret = link.split("#")
        assert secret and root.startswith("http://127.0.0.1:")
        return httpx.get(root + "ready", timeout=3, trust_env=False).status_code == 204

    with patch.object(launcher.webbrowser, "open", open_tab):
        launcher._open_browser(url)


def failed_browser(url: str) -> None:
    with patch.object(launcher.webbrowser, "open", return_value=False):
        launcher._open_browser(url)


def stalled_browser(started: Event, url: str) -> None:
    def stall(link: str) -> bool:
        started.set()
        time.sleep(60)
        return True

    with patch.object(launcher.webbrowser, "open", stall):
        launcher._open_browser(url)


def test_missing_assets(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    monkeypatch.setattr(api, "WEB", Path(__file__).parent / "missing-web")
    monkeypatch.setattr("sys.argv", ["src"])
    assert launcher.main() == 1
    assert "Dashboard files are missing" in capsys.readouterr().err


@pytest.mark.parametrize("handoff", ["success", "shutdown", "timeout", "interrupt"])
def test_launch(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture, handoff: str) -> None:
    monkeypatch.chdir(Path(__file__).parent)
    secrets = []
    started = multiprocessing.get_context("spawn").Event()
    opener = ready_browser if handoff == "success" else partial(stalled_browser, started)
    monkeypatch.setattr(launcher, "_open_browser", opener)
    replay = Mock()
    monkeypatch.setattr(signal, "raise_signal", replay)

    async def visit(url: str) -> None:
        root, secret = url.split("#")
        assert root.startswith("http://127.0.0.1:")
        secrets.append(secret)
        origin = root.rstrip("/")
        async with httpx.AsyncClient(base_url=root, trust_env=False, timeout=3) as client:
            assert (await client.get("/ready")).status_code == 204
            for path in api.ASSETS:
                assert (await client.get(path)).status_code == 200
            exchange = await client.post("/api/session", headers={"Origin": origin, "X-Launch": secret})
            token = exchange.json()["session"]
            secrets.append(token)
            auth = {"Origin": origin, "X-Session": token}
            assert (await client.get("/api/overview", headers=auth)).json() == {"assessment": None}
            assert (await client.post("/api/shutdown", headers=auth)).status_code == 204

    async def exercise() -> None:
        with socket.socket() as listener:
            listener.bind((api.HOST, 0))
            server = launcher.LocalServer(listener.getsockname()[1], True)
            url = server.launch_url
            assert url
            task = asyncio.create_task(server.serve(sockets=[listener]))
            try:
                while not server.started and not task.done():
                    await asyncio.sleep(0.02)
                worker = server.browser_worker
                assert worker is not None
                if handoff == "success":
                    while server.browser_worker and not task.done():
                        await asyncio.sleep(0.02)
                    assert not task.done() and not server.browser_error
                else:
                    while not started.is_set() and not task.done():
                        await asyncio.sleep(0.02)
                    assert worker.is_alive()

                if handoff == "timeout":
                    server.browser_deadline = time.monotonic()
                elif handoff == "interrupt":
                    server.handle_exit(signal.SIGINT, None)
                else:
                    await visit(url)
                await asyncio.wait_for(task, 3)
            finally:
                server.stop()
                await task
            assert listener.fileno() == -1
            assert server.browser_worker is None
            with pytest.raises(ValueError, match="closed"):
                worker.is_alive()
            if handoff == "timeout":
                assert server.browser_error == launcher.BROWSER_STALLED
            else:
                assert server.browser_error is None

    asyncio.run(asyncio.wait_for(exercise(), 15))
    if handoff == "interrupt":
        replay.assert_called_once_with(signal.SIGINT)
    if handoff in ("success", "shutdown"):
        assert len(secrets) == 2
    output = "".join(capsys.readouterr())
    assert all(value not in output for value in secrets)
    assert "Traceback" not in output


def test_browser_failure(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    monkeypatch.setattr("sys.argv", ["src"])
    monkeypatch.setattr(launcher, "_open_browser", failed_browser)
    assert launcher.main() == 1
    assert "default browser" in capsys.readouterr().err


def test_browser_start_failure(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    worker = Mock()
    worker.start.side_effect = OSError("synthetic-private-detail")
    context = Mock()
    context.Process.return_value = worker
    monkeypatch.setattr(launcher.multiprocessing, "get_context", lambda method: context)
    monkeypatch.setattr("sys.argv", ["src"])
    assert launcher.main() == 1
    worker.close.assert_called_once_with()
    assert capsys.readouterr().err.strip() == launcher.BROWSER_FAILURE


def test_browser_exception_is_private(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    error = launcher.webbrowser.Error("synthetic-private-detail")
    monkeypatch.setattr(launcher.webbrowser, "open", Mock(side_effect=error))
    with pytest.raises(SystemExit) as failure:
        launcher._open_browser("synthetic-launch")
    assert failure.value.code == 1
    assert not any(capsys.readouterr())


def test_no_browser(monkeypatch: pytest.MonkeyPatch) -> None:
    browser = Mock()
    context = Mock()
    monkeypatch.setattr(launcher.webbrowser, "open", browser)
    monkeypatch.setattr(launcher.multiprocessing, "get_context", context)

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
    context.assert_not_called()
