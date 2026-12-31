"""Run a single server on a port reserved for the lifetime of this launch."""

import argparse
import asyncio
import secrets
import socket
import sys
import webbrowser

import uvicorn

from .api import HOST, create_app


class LocalServer(uvicorn.Server):
    def __init__(self, port: int, open_browser: bool) -> None:
        secret = secrets.token_urlsafe(32)
        self.browser_failed = False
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

    async def main_loop(self) -> None:
        # Uvicorn enters this hook only after startup and socket registration.
        print("Local console ready. Press Ctrl+C here to stop.", flush=True)
        if self.launch_url:
            url, self.launch_url = self.launch_url, None
            try:
                self.browser_failed = not await asyncio.to_thread(webbrowser.open, url)
            except (OSError, webbrowser.Error):
                self.browser_failed = True
            if self.browser_failed:
                self.stop()
        await super().main_loop()


def run(open_browser: bool = True) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        listener.bind((HOST, 0))
        port = listener.getsockname()[1]
        server = LocalServer(port, open_browser)
        server.run(sockets=[listener])
        if server.browser_failed:
            raise webbrowser.Error()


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
    except webbrowser.Error:
        print("Unable to open the dashboard. Check the default browser and relaunch.", file=sys.stderr)
    except (OSError, RuntimeError, SystemExit):
        print("Unable to run the local console. Check local app permissions and retry.", file=sys.stderr)
    else:
        return 0
    return 1
