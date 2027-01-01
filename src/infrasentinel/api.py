"""Local shell and the per-launch, single-browser request boundary."""

from collections.abc import Awaitable, Callable
from pathlib import Path
from secrets import compare_digest, token_urlsafe

from fastapi import FastAPI, Request, Response

HOST = "127.0.0.1"
WEB = Path(__file__).with_name("web")
ASSETS = {
    "/": ("index.html", "text/html"),
    "/dashboard.css": ("dashboard.css", "text/css"),
    "/dashboard.js": ("dashboard.js", "text/javascript"),
}
HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; "
        "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
    ),
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Cross-Origin-Opener-Policy": "same-origin",
}


def matches(request: Request, header: str, expected: str | None) -> bool:
    values = request.headers.getlist(header)
    return (
        expected is not None and len(values) == 1 and values[0].isascii()
        and compare_digest(values[0], expected)
    )


def create_app(port: int, launch_secret: str, stop: Callable[[], None]) -> FastAPI:
    """Create one isolated session. Only the launcher owns the server."""
    app = FastAPI(debug=False, openapi_url=None, docs_url=None, redoc_url=None,
                  redirect_slashes=False)
    authority = f"{HOST}:{port}"
    session: str | None = None
    assets = {path: ((WEB / name).read_bytes(), mime)
              for path, (name, mime) in ASSETS.items()}

    def reject(request: Request) -> int | None:
        headers = request.headers
        path = request.scope["path"]
        if headers.getlist("host") != [authority] or request.scope["query_string"]:
            return 400
        if "origin" in headers or request.method != "GET":
            if headers.getlist("origin") != [f"http://{authority}"]:
                return 403
        if "sec-fetch-site" in headers:
            if headers.getlist("sec-fetch-site") not in (["same-origin"], ["none"]):
                return 403
        # No shell operation accepts a body, including session exchange.
        if "transfer-encoding" in headers or headers.getlist("content-length") not in ([], ["0"]):
            return 413
        if path not in assets and path not in ("/ready", "/api/session"):
            if not matches(request, "x-session", session):
                return 403
        return None

    @app.middleware("http")
    async def boundary(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        status = reject(request)
        response = Response(status_code=status) if status else await call_next(request)
        response.headers.update(HEADERS)
        return response

    async def asset(request: Request) -> Response:
        content, mime = assets[request.scope["path"]]
        return Response(content, media_type=mime)

    for path in assets:
        app.add_api_route(path, asset, methods=["GET"])

    @app.get("/ready")
    async def ready() -> Response:
        return Response(status_code=204)

    @app.post("/api/session", response_model=None)
    async def exchange(request: Request) -> Response | dict[str, str]:
        nonlocal launch_secret, session
        # No await between checking and consuming on the single event loop.
        if session is not None or not launch_secret or not matches(request, "x-launch", launch_secret):
            return Response(status_code=403)
        launch_secret = ""
        session = token_urlsafe(32)
        return {"session": session}

    @app.get("/api/overview")
    async def overview() -> dict[str, None]:
        return {"assessment": None}

    @app.post("/api/shutdown")
    async def shutdown() -> Response:
        nonlocal session
        session = None
        stop()
        return Response(status_code=204)

    return app
