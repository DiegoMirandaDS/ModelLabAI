"""Aislamiento de artefactos de observabilidad durante la ejecución de pytest."""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def _aislar_observabilidad_api(tmp_path, monkeypatch):
    monkeypatch.setenv("API_OBSERVABILIDAD_PATH", str(tmp_path / "consultas.jsonl"))
