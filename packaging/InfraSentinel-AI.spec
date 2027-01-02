"""Windows console bundle. Run PyInstaller from the repository root."""

from pathlib import Path

app_name = "InfraSentinel-AI"
source = Path(SPECPATH).parent / "src"
web = Path("infrasentinel") / "web"
assets = ["index.html", "dashboard.css", "dashboard.js"]

analysis = Analysis(
    [str(source / "__main__.py")],
    datas=[(str(source / web / filename), str(web)) for filename in assets],
    # The pinned Uvicorn and AnyIO hooks collect their dynamic backends.
    excludes=[
        "pytest", "_pytest", "httpx", "httpcore", "pip", "PyInstaller",
        "setuptools", "tomli", "pydantic.mypy", "pydantic.v1.mypy",
        "pydantic.v1._hypothesis_plugin",
    ],
)
archive = PYZ(analysis.pure)
executable = EXE(
    archive,
    analysis.scripts,
    exclude_binaries=True,
    name=app_name,
    console=True,
    upx=False,
)
bundle = COLLECT(
    executable,
    analysis.binaries,
    analysis.datas,
    name=app_name,
    upx=False,
)
