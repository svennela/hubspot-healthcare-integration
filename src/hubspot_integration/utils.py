"""Shared utilities without external HTTP dependencies."""

from __future__ import annotations

import json
from pathlib import Path


def repo_root() -> Path:
  return Path(__file__).resolve().parents[2]


def load_example(name: str) -> dict:
  path = repo_root() / "examples" / name
  return json.loads(path.read_text(encoding="utf-8"))
