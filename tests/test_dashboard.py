"""Run the shipped dashboard in a fresh Chromium profile with synthetic requests."""

import asyncio
import os
import shutil
import socket
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

import pytest

from infrasentinel import api, launcher


def find_browser() -> str | None:
    for name in ("chrome", "chromium", "msedge"):
        if path := shutil.which(name):
            return path
    for folder in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        if folder in os.environ:
            for name in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
                path = Path(os.environ[folder]) / name
                if path.is_file():
                    return str(path)
    return None


async def exercise(browser: str, profile: Path, scenario: str) -> None:
    with socket.socket() as listener:
        listener.bind((api.HOST, 0))
        port = listener.getsockname()[1]
        server = launcher.LocalServer(port, open_browser=False)
        task = asyncio.create_task(server.serve(sockets=[listener]))
        try:
            while not server.started and not task.done():
                await asyncio.sleep(0.02)
            result = await asyncio.to_thread(subprocess.run, [
                browser, "--headless", "--disable-background-networking", "--no-first-run",
                "--no-default-browser-check", "--disable-extensions", "--disable-sync",
                f"--user-data-dir={profile}", "--dump-dom", "--virtual-time-budget=2000",
                f"http://{api.HOST}:{port}/#synthetic-launch",
            ], capture_output=True, timeout=20, check=True)
            title = result.stdout.partition(b"<title>")[2].split(b"</title>")[0]
            assert title == b"PASS"
            if scenario == "loopback":
                assert server.should_exit
        finally:
            server.stop()
            await task
        assert listener.fileno() == -1


@pytest.mark.parametrize("scenario", ["recover", "reject", "exit", "exchange", "loopback"])
def test_dashboard(monkeypatch: pytest.MonkeyPatch, scenario: str) -> None:
    browser = find_browser()
    if not browser:
        pytest.skip("Local Chrome, Chromium or Edge required for dashboard interaction tests")
    with TemporaryDirectory() as folder:
        web = shutil.copytree(api.WEB, Path(folder) / "web")
        index = web / "index.html"
        script = f'<script data-scenario="{scenario}" src="/scenario.js"></script>'
        index.write_text(index.read_text(encoding="utf-8").replace("<head>", "<head>" + script),
                         encoding="utf-8")
        shutil.copyfile(Path(__file__).with_name("dashboard_scenarios.js"), web / "scenario.js")
        monkeypatch.setattr(api, "WEB", web)
        monkeypatch.setitem(api.ASSETS, "/scenario.js", ("scenario.js", "text/javascript"))
        monkeypatch.setattr(launcher, "secrets", Mock(token_urlsafe=lambda size: "synthetic-launch"))
        asyncio.run(exercise(browser, Path(folder) / "profile", scenario))
