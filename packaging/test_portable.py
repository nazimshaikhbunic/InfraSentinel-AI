"""Explicit post-build tests. Run with .venv Python and pytest on Windows."""

import ctypes
import os
import shutil
import socket
import subprocess
import sys
import time
from collections.abc import Iterator
from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "dist" / "InfraSentinel-AI"
WEB = ROOT / "src" / "infrasentinel" / "web"


@pytest.fixture
def portable() -> Iterator[Path]:
    with TemporaryDirectory() as folder:
        copy = shutil.copytree(BUNDLE, Path(folder) / "Portable shell")
        yield copy / "InfraSentinel-AI.exe"


def test_missing_asset(portable: Path) -> None:
    (portable.parent / "_internal/infrasentinel/web/dashboard.js").unlink()
    result = subprocess.run([portable, "--no-browser"], cwd=portable.parents[1],
                            capture_output=True, timeout=15)
    assert result.returncode == 1
    assert b"Dashboard files are missing" in result.stderr
    assert b"Traceback" not in result.stderr
    assert b"ready" not in result.stdout


def listener_port(pid: int) -> int:
    # Numeric output only. Inspect just this process before sending any requests.
    netstat = Path(os.environ["SystemRoot"]) / "System32" / "netstat.exe"
    rows = subprocess.check_output([netstat, "-ano", "-p", "tcp"], timeout=4).splitlines()
    addresses = [fields[1] for row in rows if len(fields := row.split()) == 5
                 and fields[-1] == str(pid).encode() and fields[2] == b"0.0.0.0:0"]
    assert len(addresses) == 1
    host, port = addresses[0].split(b":")
    assert host == b"127.0.0.1"
    return int(port)


def check_service(port: int) -> None:
    with closing(HTTPConnection("127.0.0.1", port, timeout=3)) as client:
        client.request("GET", "/ready")
        ready = client.getresponse()
        assert ready.status == 204
        ready.read()
        for name in ("index.html", "dashboard.css", "dashboard.js"):
            client.request("GET", "/" if name == "index.html" else "/" + name)
            response = client.getresponse()
            assert response.status == 200
            assert response.read() == (WEB / name).read_bytes()
        client.request("GET", "/api/overview")
        assert client.getresponse().status == 403


def send_interrupt(pid: int) -> None:
    # Run in a dedicated subprocess. Never signal the invoking console.
    kernel = ctypes.windll.kernel32
    kernel.FreeConsole()
    if not kernel.AttachConsole(pid):
        raise ctypes.WinError()
    members = (ctypes.c_ulong * 2)()
    if kernel.GetConsoleProcessList(members, 2) != 2 or set(members) != {os.getpid(), pid}:
        raise RuntimeError("Expected only the test app and signal sender")
    if not kernel.SetConsoleCtrlHandler(None, True):
        raise ctypes.WinError()
    if not kernel.GenerateConsoleCtrlEvent(0, 0):
        raise ctypes.WinError()
    time.sleep(0.25)


def test_service(portable: Path) -> None:
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = subprocess.SW_HIDE
    # Children inherit Ctrl+C suppression from some automated runners.
    if not ctypes.windll.kernel32.SetConsoleCtrlHandler(None, False):
        raise ctypes.WinError()
    started = time.perf_counter()
    with subprocess.Popen(
        [portable, "--no-browser"], cwd=portable.parents[1], stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NEW_CONSOLE,
        startupinfo=startup,
    ) as app:
        try:
            os.set_blocking(app.stdout.fileno(), False)
            output = b""
            while b"\n" not in output and time.perf_counter() - started < 15:
                output += app.stdout.read() or b""
                if app.poll() is not None:
                    break
                time.sleep(0.02)
            assert output.strip() == b"Local console ready. Press Ctrl+C here to stop."
            print(f"Process start to console readiness: {time.perf_counter() - started:.3f} s")
            port = listener_port(app.pid)
            check_service(port)
            sender = subprocess.run([sys.executable, __file__, str(app.pid)], timeout=5,
                                    capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
            assert sender.returncode == 0, sender.stderr
            assert app.wait(timeout=6) == 0
            assert not app.stdout.read()
            with socket.socket() as probe:
                probe.settimeout(5)
                assert probe.connect_ex(("127.0.0.1", port)) == 10061
        finally:
            if app.poll() is None:
                app.kill()


if __name__ == "__main__":
    send_interrupt(int(sys.argv[1]))
