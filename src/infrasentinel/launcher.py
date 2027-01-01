"""Run a single server on a port reserved for the lifetime of this launch."""

import argparse
import multiprocessing
import secrets
import socket
import sys
import time
import webbrowser
from multiprocessing.process import BaseProcess

import uvicorn

from .api import HOST, create_app

BROWSER_TIMEOUT = 10.0
BROWSER_FAILURE = "Unable to open the dashboard. Check the default browser and relaunch."
BROWSER_STALLED = "Browser launch timed out. Close any late tab, check the default browser and relaunch."


def _open_browser(url: str) -> None:
    """Report only an exit code. Browser errors may contain the launch URL."""
    try:
        opened = webbrowser.open(url)
    except (Exception, KeyboardInterrupt):
        opened = False
    if not opened:
        raise SystemExit(1)


class LocalServer(uvicorn.Server):
    def __init__(self, port: int, open_browser: bool) -> None:
        secret = secrets.token_urlsafe(32)
        self.browser_error: str | None = None
        self.browser_worker: BaseProcess | None = None
        self.browser_deadline = 0.0
        self.launch_url = f"http://{HOST}:{port}/#{secret}" if open_browser else None
        app = create_app(port, secret, self.stop)
        super().__init__(uvicorn.Config(
            app, host=HOST, port=port, workers=1, proxy_headers=False,
            access_log=False, log_level="critical", server_header=False,
            ws="none", http="h11", limit_concurrency=32,
            timeout_keep_alive=5, timeout_graceful_shutdown=5,
        ))

    def stop(self) -> None:
        self.should_exit = True

    def _close_browser_worker(self) -> None:
        worker = self.browser_worker
        if worker is None:
            return
        if worker.is_alive():
            worker.kill()
        worker.join(timeout=1)
        if worker.is_alive():
            raise RuntimeError("Browser helper did not exit")
        worker.close()
        self.browser_worker = None

    async def on_tick(self, counter: int) -> bool:
        if await super().on_tick(counter):
            return True
        if self.browser_worker is None:
            return False
        result = self.browser_worker.exitcode
        if result is not None:
            self._close_browser_worker()
            if result != 0:
                self.browser_error = BROWSER_FAILURE
        elif time.monotonic() >= self.browser_deadline:
            self.browser_error = BROWSER_STALLED
        return self.browser_error is not None

    async def main_loop(self) -> None:
        # Uvicorn enters this hook only after startup and socket registration.
        print("Local console ready. Press Ctrl+C here to stop.", flush=True)
        if self.launch_url:
            # Spawn passes the fragment via a private pipe, outside the command line.
            worker = multiprocessing.get_context("spawn").Process(
                target=_open_browser, args=(self.launch_url,),
            )
            self.launch_url = None
            self.browser_deadline = time.monotonic() + BROWSER_TIMEOUT
            try:
                worker.start()
            except (OSError, RuntimeError):
                worker.close()
                self.browser_error = BROWSER_FAILURE
                return
            self.browser_worker = worker
        try:
            await super().main_loop()
        finally:
            self._close_browser_worker()


def run(open_browser: bool = True) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        listener.bind((HOST, 0))
        port = listener.getsockname()[1]
        server = LocalServer(port, open_browser)
        server.run(sockets=[listener])
        if server.browser_error:
            raise webbrowser.Error(server.browser_error)


def main() -> int:
    parser = argparse.ArgumentParser(description="Open the InfraSentinel AI console.")
    parser.add_argument("--no-browser", action="store_true", help="Start without opening a tab.")
    args = parser.parse_args()
    try:
        run(not args.no_browser)
    except KeyboardInterrupt:
        return 0
    except FileNotFoundError:
        print("Dashboard files are missing. Restore the web folder and try again.", file=sys.stderr)
    except webbrowser.Error as error:
        print(error, file=sys.stderr)
    except (OSError, RuntimeError, SystemExit):
        print("Unable to run the local console. Check local app permissions and retry.", file=sys.stderr)
    else:
        return 0
    return 1
