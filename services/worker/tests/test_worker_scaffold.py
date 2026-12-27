"""Scaffold check only. No server is started."""

import tomllib
from pathlib import Path


def test_worker_and_core_share_one_python_pin() -> None:
    root = Path(__file__).resolve().parents[3]
    version = (root / ".python-version").read_text(encoding="utf-8").strip()
    for member in ("services/worker", "packages/boardclear_core"):
        config = tomllib.loads((root / member / "pyproject.toml").read_text(encoding="utf-8"))
        assert config["project"]["requires-python"] == f"=={version}"
