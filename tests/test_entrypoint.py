"""Exercise early startup before Uvicorn owns signal handling."""

import builtins
import runpy
from pathlib import Path
from unittest.mock import Mock

import pytest


@pytest.mark.parametrize("failure", [KeyboardInterrupt, ImportError])
def test_startup_import(monkeypatch: pytest.MonkeyPatch, failure: type[BaseException]) -> None:
    original = builtins.__import__
    freeze = Mock()
    monkeypatch.setattr("multiprocessing.freeze_support", freeze)

    def interrupt(name: str, *args, **kwargs):
        if name == "infrasentinel.launcher":
            freeze.assert_called_once_with()
            raise failure
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", interrupt)
    entry = Path(__file__).resolve().parents[1] / "src" / "__main__.py"
    with pytest.raises(SystemExit if failure is KeyboardInterrupt else ImportError) as caught:
        runpy.run_path(str(entry), run_name="__main__")
    if isinstance(caught.value, SystemExit):
        assert caught.value.code == 0
