"""Pruebas de la interfaz web (interfaz/main.py) y su integracion con la API FastAPI."""

from __future__ import annotations

import httpx2
from fastapi.testclient import TestClient

from casos import CSV_VALIDO
from interfaz import main as interfaz_main
from servicio.main import app as api_app

cliente_ui = TestClient(interfaz_main.app, raise_server_exceptions=False)


class _PuenteHttpx:
    """Redirige llamadas httpx2 de interfaz/ hacia la app FastAPI en memoria."""

    def __init__(self, **_kwargs):
        self._api = TestClient(api_app, raise_server_exceptions=False)

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def get(self, url: str, **_kwargs):
        ruta = "/" + url.split("://", 1)[1].split("/", 1)[1]
        return self._api.get(ruta)

    def post(self, url: str, **kwargs):
        ruta = "/" + url.split("://", 1)[1].split("/", 1)[1]
        return self._api.post(ruta, **kwargs)


class _PuenteCaido:
    def __init__(self, **_kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def get(self, *_args, **_kwargs):
        raise httpx2.ConnectError("API apagada")

    def post(self, *_args, **_kwargs):
        raise httpx2.ConnectError("API apagada")


def test_pagina_inicio_y_salud():
    r_home = cliente_ui.get("/")
    assert r_home.status_code == 200
    assert "ModelLab AI" in r_home.text
    assert "/api/perfilar" in r_home.text

    r_salud = cliente_ui.get("/salud")
    assert r_salud.status_code == 200
    assert r_salud.json()["estado"] == "ok"


def test_interfaz_flujo_completo_con_api(monkeypatch, tmp_path):
    monkeypatch.setenv("API_TRAZAS_PATH", str(tmp_path / "trazas_ui.jsonl"))
    monkeypatch.setenv("MODELO", "simulado")
    monkeypatch.setattr(interfaz_main.httpx2, "Client", _PuenteHttpx)

    r_salud = cliente_ui.get("/api/salud")
    assert r_salud.status_code == 200
    assert r_salud.json()["estado"] == "ok"

    r_perfil = cliente_ui.post(
        "/api/perfilar",
        files={"archivo": ("clientes_ui.csv", CSV_VALIDO.encode("utf-8"), "text/csv")},
        data={"objetivo": "abandono"},
    )
    assert r_perfil.status_code == 200
    perfil = r_perfil.json()
    assert perfil["filas"] == 4

    r_rec = cliente_ui.post(
        "/api/recomendar",
        json={"perfil": perfil, "mensaje": "Propón ETL y estrategia de modelado"},
    )
    assert r_rec.status_code == 200
    assert len(r_rec.json()["plan_etl"]) == 5

    r_rag = cliente_ui.get(
        "/preguntar",
        params={"texto": "¿Por qué se conserva el valor 10 de Charge Amount?"},
    )
    assert r_rag.status_code == 200
    assert any("iranian-churn.md" in f for f in r_rag.json()["fuentes"])

    import json

    plan_json = json.dumps(
        {
            "objetivo": "abandono",
            "operaciones": [
                {"columna": p["columna"], "operacion": p["operacion"]}
                for p in r_rec.json()["plan_etl"]
            ],
            "eliminar_duplicados_exactos": False,
            "eliminar_objetivo_nulo": True,
            "aprobacion_explicita": True,
        }
    )
    r_prev = cliente_ui.post(
        "/api/etl/previsualizar",
        files={"archivo": ("clientes_ui.csv", CSV_VALIDO.encode("utf-8"), "text/csv")},
        data={"plan_json": plan_json},
    )
    assert r_prev.status_code == 200
    assert r_prev.json()["nulos_despues"] == 0

    r_exec = cliente_ui.post(
        "/api/etl/ejecutar",
        files={"archivo": ("clientes_ui.csv", CSV_VALIDO.encode("utf-8"), "text/csv")},
        data={"plan_json": plan_json},
    )
    assert r_exec.status_code == 200
    assert "csv_limpio" in r_exec.json()
    assert "script_python" in r_exec.json()


def test_interfaz_responde_502_si_api_no_disponible(monkeypatch):
    monkeypatch.setattr(interfaz_main.httpx2, "Client", _PuenteCaido)
    r = cliente_ui.get("/preguntar", params={"texto": "¿Cómo imputar nulos?"})
    assert r.status_code == 502
    assert r.json()["codigo"] == "api_no_disponible"
