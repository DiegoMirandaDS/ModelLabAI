"""Interfaz web de ModelLab AI (contenedor independiente, consume API_URL)."""

from __future__ import annotations

import os
from typing import Annotated, Any

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
import httpx2

app = FastAPI(title="ModelLab AI · Interfaz web", version="0.3.0")


def _api_url() -> str:
    return os.environ.get("API_URL", "http://api:8000").rstrip("/")


def _error_api_no_disponible() -> JSONResponse:
    return JSONResponse(
        {
            "codigo": "api_no_disponible",
            "mensaje": "No se pudo contactar a la API.",
        },
        status_code=502,
    )


def _responder_httpx(resp: httpx2.Response) -> JSONResponse:
    try:
        datos = resp.json()
    except ValueError:
        datos = {"codigo": "respuesta_no_json", "mensaje": resp.text[:300]}
    return JSONResponse(datos, status_code=resp.status_code)


PAGINA_HTML = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>ModelLab AI</title>
  <style>
    :root {
      --bg: #f5f5f4;
      --surface: #ffffff;
      --border: #e7e5e4;
      --border-strong: #d6d3d1;
      --text: #1c1917;
      --muted: #57534e;
      --primary: #0f766e;
      --primary-hover: #115e59;
      --danger: #b91c1c;
      --danger-bg: #fef2f2;
      --warn: #92400e;
      --warn-bg: #fffbeb;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif;
      font-size: 14px;
      line-height: 1.5;
    }
    header.topbar {
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      padding: 12px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }
    .topbar h1 {
      margin: 0;
      font-size: 17px;
      font-weight: 600;
      letter-spacing: -0.01em;
    }
    .topbar-meta {
      display: flex;
      align-items: center;
      gap: 16px;
      font-size: 13px;
      color: var(--muted);
    }
    .topbar-meta a {
      color: var(--primary);
      text-decoration: none;
    }
    .topbar-meta a:hover { text-decoration: underline; }
    main.container {
      max-width: 1120px;
      margin: 24px auto 48px;
      padding: 0 20px;
      display: grid;
      gap: 20px;
    }
    section.panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 20px 24px;
    }
    section.panel h2 {
      margin: 0 0 12px;
      font-size: 16px;
      font-weight: 600;
    }
    section.panel h3 {
      margin: 16px 0 8px;
      font-size: 14px;
      font-weight: 600;
    }
    .form-row {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: flex-end;
    }
    .field {
      display: flex;
      flex-direction: column;
      gap: 4px;
      min-width: 220px;
      flex: 1 1 240px;
    }
    .field label {
      font-size: 13px;
      font-weight: 500;
      color: var(--text);
    }
    input[type="text"],
    input[type="file"],
    textarea {
      font: inherit;
      padding: 8px 10px;
      border: 1px solid var(--border-strong);
      border-radius: 6px;
      background: var(--surface);
      color: var(--text);
      width: 100%;
    }
    input:focus, textarea:focus {
      outline: 2px solid var(--primary);
      outline-offset: 1px;
      border-color: var(--primary);
    }
    .actions {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    button {
      font: inherit;
      font-weight: 500;
      padding: 8px 14px;
      border-radius: 6px;
      cursor: pointer;
      border: 1px solid transparent;
      transition: background-color 120ms ease, border-color 120ms ease;
    }
    button.primary {
      background: var(--primary);
      color: #ffffff;
    }
    button.primary:hover { background: var(--primary-hover); }
    button.secondary {
      background: var(--surface);
      color: var(--text);
      border-color: var(--border-strong);
    }
    button.secondary:hover { background: var(--bg); }
    button:disabled {
      opacity: 0.55;
      cursor: not-allowed;
    }
    .summary-strip {
      display: flex;
      flex-wrap: wrap;
      gap: 16px 24px;
      padding: 10px 14px;
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 6px;
      margin-bottom: 14px;
      font-size: 13px;
    }
    .summary-strip span strong { font-weight: 600; }
    .table-wrap {
      overflow-x: auto;
      border: 1px solid var(--border);
      border-radius: 6px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      text-align: left;
    }
    th, td {
      padding: 8px 10px;
      border-bottom: 1px solid var(--border);
      vertical-align: top;
    }
    th {
      background: var(--bg);
      font-weight: 600;
      color: var(--muted);
    }
    tr:last-child td { border-bottom: 0; }
    tbody tr:hover { background: #fafaf9; }
    .mono {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12.5px;
    }
    .alert {
      padding: 10px 12px;
      border-radius: 6px;
      margin-top: 12px;
      font-size: 13px;
      border: 1px solid var(--border);
    }
    .alert.error {
      background: var(--danger-bg);
      border-color: #fecaca;
      color: var(--danger);
    }
    .alert.warn {
      background: var(--warn-bg);
      border-color: #fde68a;
      color: var(--warn);
    }
    ul.clean-list {
      margin: 6px 0 12px;
      padding-left: 20px;
    }
    ul.clean-list li { margin-bottom: 4px; }
    .strategy-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 16px;
      margin-top: 12px;
    }
    .strategy-box {
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 12px 14px;
      background: #fafaf9;
    }
    .strategy-box h3 { margin-top: 0; }
    .meta-footer {
      margin-top: 12px;
      font-size: 12.5px;
      color: var(--muted);
      display: flex;
      flex-wrap: wrap;
      gap: 12px 20px;
    }
    .hidden { display: none; }
  </style>
</head>
<body>
  <header class="topbar">
    <h1>ModelLab AI</h1>
    <div class="topbar-meta">
      <span id="estado-api">Comprobando API...</span>
      <a href="/salud" target="_blank" rel="noopener">Salud interfaz</a>
    </div>
  </header>

  <main class="container">
    <section class="panel">
      <h2>1. Cargar CSV o usar dataset de demostración</h2>
      <div class="form-row">
        <div class="field">
          <label for="archivo-csv">Archivo CSV (.csv, máximo 5 MB)</label>
          <input id="archivo-csv" type="file" accept=".csv,text/csv" />
        </div>
        <div class="field">
          <label for="columna-objetivo">Columna objetivo (opcional)</label>
          <input id="columna-objetivo" type="text" placeholder="Ej. Churn (vacío = sugerida)" />
        </div>
        <div class="actions">
          <button type="button" class="primary" id="btn-perfilar">Perfilar CSV</button>
          <button type="button" class="secondary" id="btn-ejemplo">Cargar Iranian Churn</button>
        </div>
      </div>
      <div id="error-carga" class="alert error hidden"></div>
    </section>

    <section class="panel hidden" id="panel-perfil">
      <h2>2. Perfil estadístico determinista (Python)</h2>
      <div id="resumen-perfil" class="summary-strip"></div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Columna</th>
              <th>Tipo físico</th>
              <th>Tipo lógico</th>
              <th>Nulos</th>
              <th>Distintos</th>
              <th>Mín / Mediana / Máx</th>
              <th>Fuera de dominio</th>
            </tr>
          </thead>
          <tbody id="tabla-perfil"></tbody>
        </table>
      </div>
      <div class="form-row" style="margin-top: 16px;">
        <div class="field">
          <label for="enfoque-rec">Enfoque de recomendación (opcional)</label>
          <input id="enfoque-rec" type="text" value="Propón un plan de ETL por columna y una estrategia de modelado." />
        </div>
        <div class="actions">
          <button type="button" class="primary" id="btn-recomendar">Generar recomendación ETL y modelado</button>
        </div>
      </div>
      <div id="error-rec" class="alert error hidden"></div>
    </section>

    <section class="panel hidden" id="panel-recomendacion">
      <h2>3. Plan de ETL y estrategia de modelado</h2>
      <h3>Diagnóstico</h3>
      <ul id="lista-diagnostico" class="clean-list"></ul>

      <h3>Plan ETL por columna</h3>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Columna</th>
              <th>Operación recomendada</th>
              <th>Motivo basado en evidencia</th>
            </tr>
          </thead>
          <tbody id="tabla-etl"></tbody>
        </table>
      </div>

      <div class="strategy-grid">
        <div class="strategy-box">
          <h3>Partición y modelos candidatos</h3>
          <p id="texto-particion"></p>
          <ul id="lista-modelos" class="clean-list"></ul>
        </div>
        <div class="strategy-box">
          <h3>Métricas prioritarias y advertencias</h3>
          <ul id="lista-metricas" class="clean-list"></ul>
          <ul id="lista-advertencias" class="clean-list"></ul>
        </div>
      </div>
      <div id="meta-rec" class="meta-footer"></div>
    </section>

    <section class="panel">
      <h2>4. Consulta al corpus técnico (RAG)</h2>
      <div class="form-row">
        <div class="field">
          <label for="pregunta-rag">Pregunta sobre preparación de datos, ETL o evaluación</label>
          <input id="pregunta-rag" type="text" placeholder="Ej. ¿Por qué se conserva el valor 10 de Charge Amount?" />
        </div>
        <div class="actions">
          <button type="button" class="primary" id="btn-preguntar">Preguntar</button>
        </div>
      </div>
      <div id="error-rag" class="alert error hidden"></div>
      <div id="respuesta-rag" class="hidden" style="margin-top: 14px;">
        <p id="texto-rag" style="margin: 0 0 8px;"></p>
        <div id="meta-rag" class="meta-footer"></div>
      </div>
    </section>
  </main>

  <script>
    let perfilActual = null;

    function esc(texto) {
      const div = document.createElement("div");
      div.textContent = texto == null ? "" : String(texto);
      return div.innerHTML;
    }

    function mostrarError(id, msg) {
      const el = document.getElementById(id);
      if (!msg) {
        el.classList.add("hidden");
        el.textContent = "";
      } else {
        el.textContent = msg;
        el.classList.remove("hidden");
      }
    }

    function formatoErrorApi(datos, status) {
      if (!datos) return "Error HTTP " + status;
      if (Array.isArray(datos.campos) && datos.campos.length) {
        const det = datos.campos.map(c => c.campo + ": " + c.problema).join("; ");
        return (datos.mensaje || "Entrada inválida") + " (" + det + ")";
      }
      return datos.mensaje || datos.detail || ("Error HTTP " + status);
    }

    async function comprobarSalud() {
      const badge = document.getElementById("estado-api");
      try {
        const r = await fetch("/api/salud");
        const datos = await r.json();
        if (r.ok) {
          badge.textContent = "API operativa · modo " + datos.modelo + " · " + (datos.entorno || "desarrollo");
        } else {
          badge.textContent = "API no disponible (" + r.status + ")";
        }
      } catch {
        badge.textContent = "API no disponible";
      }
    }

    function renderPerfil(perfil) {
      perfilActual = perfil;
      const obj = perfil.objetivo;
      const balance = obj.porcentajes
        ? Object.entries(obj.porcentajes).map(([k, v]) => k + ": " + v + "%").join(" / ")
        : "numérico";
      document.getElementById("resumen-perfil").innerHTML =
        "<span><strong>Dataset:</strong> " + esc(perfil.dataset_id) + "</span>" +
        "<span><strong>Filas:</strong> " + esc(perfil.filas) + "</span>" +
        "<span><strong>Columnas:</strong> " + esc(perfil.columnas_total) + "</span>" +
        "<span><strong>Duplicados exactos:</strong> " + esc(perfil.duplicados_exactos) + "</span>" +
        "<span><strong>Objetivo:</strong> " + esc(obj.columna) + " (" + esc(obj.tipo_tarea) + ")</span>" +
        "<span><strong>Distribución:</strong> " + esc(balance) + "</span>";

      const filasHtml = perfil.columnas.map(c => {
        const rango = c.minimo != null
          ? esc(c.minimo) + " / " + esc(c.mediana) + " / " + esc(c.maximo)
          : "—";
        const dom = c.valores_fuera_de_dominio != null ? esc(c.valores_fuera_de_dominio) : "—";
        return "<tr>" +
          "<td class='mono'>" + esc(c.nombre) + "</td>" +
          "<td class='mono'>" + esc(c.tipo_observado) + "</td>" +
          "<td>" + esc(c.tipo_logico) + "</td>" +
          "<td>" + esc(c.nulos) + " (" + esc(c.nulos_pct) + "%)</td>" +
          "<td>" + esc(c.distintos) + "</td>" +
          "<td class='mono'>" + rango + "</td>" +
          "<td>" + dom + "</td>" +
          "</tr>";
      }).join("");
      document.getElementById("tabla-perfil").innerHTML = filasHtml;
      document.getElementById("panel-perfil").classList.remove("hidden");
      document.getElementById("panel-recomendacion").classList.add("hidden");
    }

    async function enviarPerfil(usarEjemplo) {
      mostrarError("error-carga", "");
      mostrarError("error-rec", "");
      const form = new FormData();
      const objetivo = document.getElementById("columna-objetivo").value.trim();
      if (usarEjemplo) {
        form.append("dataset_id", "iranian_churn");
        if (objetivo) form.append("objetivo", objetivo);
      } else {
        const input = document.getElementById("archivo-csv");
        if (!input.files || !input.files.length) {
          mostrarError("error-carga", "Selecciona un archivo .csv o pulsa Cargar Iranian Churn.");
          return;
        }
        form.append("archivo", input.files[0]);
        if (objetivo) form.append("objetivo", objetivo);
      }

      try {
        const r = await fetch("/api/perfilar", { method: "POST", body: form });
        const datos = await r.json();
        if (!r.ok) {
          mostrarError("error-carga", formatoErrorApi(datos, r.status));
          return;
        }
        renderPerfil(datos);
      } catch {
        mostrarError("error-carga", "No se pudo contactar a la interfaz o a la API.");
      }
    }

    async function generarRecomendacion() {
      if (!perfilActual) return;
      mostrarError("error-rec", "");
      const mensaje = document.getElementById("enfoque-rec").value.trim() ||
        "Propón un plan de ETL por columna y una estrategia de modelado.";
      try {
        const r = await fetch("/api/recomendar", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ perfil: perfilActual, mensaje })
        });
        const datos = await r.json();
        if (!r.ok) {
          mostrarError("error-rec", formatoErrorApi(datos, r.status));
          return;
        }
        document.getElementById("lista-diagnostico").innerHTML =
          datos.diagnostico.map(d => "<li>" + esc(d) + "</li>").join("");
        document.getElementById("tabla-etl").innerHTML = datos.plan_etl.map(item =>
          "<tr><td class='mono'>" + esc(item.columna) + "</td>" +
          "<td class='mono'>" + esc(item.operacion) + "</td>" +
          "<td>" + esc(item.motivo) + "</td></tr>"
        ).join("");
        const est = datos.estrategia_modelado;
        document.getElementById("texto-particion").textContent = est.particion;
        document.getElementById("lista-modelos").innerHTML =
          est.modelos_candidatos.map(m => "<li>" + esc(m) + "</li>").join("");
        document.getElementById("lista-metricas").innerHTML =
          est.metricas_primarias.map(m => "<li>" + esc(m) + "</li>").join("");
        document.getElementById("lista-advertencias").innerHTML =
          est.advertencias.map(a => "<li>" + esc(a) + "</li>").join("");
        document.getElementById("meta-rec").innerHTML =
          "<span><strong>Fuentes:</strong> <span class='mono'>" + esc(datos.fuentes.join(", ")) + "</span></span>" +
          "<span><strong>Motor:</strong> " + esc(datos.modelo_usado) + "</span>" +
          "<span><strong>trace_id:</strong> <span class='mono'>" + esc(datos.trace_id) + "</span></span>";
        document.getElementById("panel-recomendacion").classList.remove("hidden");
      } catch {
        mostrarError("error-rec", "No se pudo obtener la recomendación desde la API.");
      }
    }

    async function consultarRag() {
      mostrarError("error-rag", "");
      const texto = document.getElementById("pregunta-rag").value.trim();
      if (!texto) {
        mostrarError("error-rag", "Escribe una pregunta de al menos 3 caracteres.");
        return;
      }
      try {
        const r = await fetch("/preguntar?texto=" + encodeURIComponent(texto));
        const datos = await r.json();
        if (!r.ok) {
          mostrarError("error-rag", formatoErrorApi(datos, r.status));
          document.getElementById("respuesta-rag").classList.add("hidden");
          return;
        }
        document.getElementById("texto-rag").textContent = datos.respuesta;
        const fuentesTxt = datos.fuentes && datos.fuentes.length
          ? datos.fuentes.join(", ")
          : "sin fuentes en el corpus";
        document.getElementById("meta-rag").innerHTML =
          "<span><strong>Fuentes:</strong> <span class='mono'>" + esc(fuentesTxt) + "</span></span>" +
          "<span><strong>Motor:</strong> " + esc(datos.modelo_usado) + "</span>" +
          "<span><strong>trace_id:</strong> <span class='mono'>" + esc(datos.trace_id) + "</span></span>";
        document.getElementById("respuesta-rag").classList.remove("hidden");
      } catch {
        mostrarError("error-rag", "No se pudo contactar a la API.");
      }
    }

    document.getElementById("btn-perfilar").addEventListener("click", () => enviarPerfil(false));
    document.getElementById("btn-ejemplo").addEventListener("click", () => enviarPerfil(true));
    document.getElementById("btn-recomendar").addEventListener("click", generarRecomendacion);
    document.getElementById("btn-preguntar").addEventListener("click", consultarRag);
    document.getElementById("pregunta-rag").addEventListener("keydown", (e) => {
      if (e.key === "Enter") consultarRag();
    });

    comprobarSalud();
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def inicio() -> str:
    return PAGINA_HTML


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok", "api": _api_url()}


@app.get("/api/salud")
def proxy_salud() -> JSONResponse:
    try:
        with httpx2.Client(timeout=5) as cliente:
            r = cliente.get(f"{_api_url()}/salud")
        return _responder_httpx(r)
    except httpx2.HTTPError:
        return _error_api_no_disponible()


@app.post("/api/perfilar")
async def proxy_perfilar(
    archivo: Annotated[UploadFile | None, File()] = None,
    dataset_id: Annotated[str | None, Form()] = None,
    objetivo: Annotated[str | None, Form()] = None,
) -> JSONResponse:
    datos_form: dict[str, str] = {}
    if dataset_id:
        datos_form["dataset_id"] = dataset_id
    if objetivo:
        datos_form["objetivo"] = objetivo
    archivos = None
    if archivo is not None:
        contenido = await archivo.read()
        archivos = {
            "archivo": (
                archivo.filename or "dataset.csv",
                contenido,
                archivo.content_type or "text/csv",
            )
        }
    try:
        with httpx2.Client(timeout=15) as cliente:
            r = cliente.post(
                f"{_api_url()}/datasets/perfilar",
                data=datos_form or None,
                files=archivos,
            )
        return _responder_httpx(r)
    except httpx2.HTTPError:
        return _error_api_no_disponible()


@app.post("/api/recomendar")
async def proxy_recomendar(request: Request) -> JSONResponse:
    cuerpo: Any = await request.body()
    try:
        with httpx2.Client(timeout=30) as cliente:
            r = cliente.post(
                f"{_api_url()}/recomendar",
                content=cuerpo,
                headers={"Content-Type": "application/json"},
            )
        return _responder_httpx(r)
    except httpx2.HTTPError:
        return _error_api_no_disponible()


@app.get("/preguntar")
def preguntar(texto: str) -> JSONResponse:
    try:
        with httpx2.Client(timeout=15) as cliente:
            r = cliente.post(
                f"{_api_url()}/consultas",
                json={"pregunta": texto},
            )
        return _responder_httpx(r)
    except httpx2.HTTPError:
        return _error_api_no_disponible()
