"""Interfaz web de ModelLab AI (contenedor independiente, consume API_URL)."""

from __future__ import annotations

import os
from typing import Annotated, Any

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
import httpx2

app = FastAPI(title="ModelLab AI · Interfaz web", version="0.4.1")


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


PAGINA_HTML = r"""<!doctype html>
<html lang="es" data-theme="light">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>ModelLab AI</title>
  <script>
    (function () {
      try {
        const saved = localStorage.getItem("modellab_theme");
        const pref = saved || (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
        document.documentElement.setAttribute("data-theme", pref);
      } catch {}
    })();
  </script>
  <style>
    :root {
      --bg: #f6f6f4;
      --surface: #ffffff;
      --surface-subtle: #fafaf8;
      --surface-hover: #f3f3ef;
      --topbar-bg: rgba(255, 255, 255, 0.88);
      --border: #e5e5e0;
      --border-strong: #d1d0c9;
      --text: #18181b;
      --text-secondary: #52525b;
      --muted: #71717a;
      --primary: #0f766e;
      --primary-hover: #115e59;
      --primary-soft: #f0fdfa;
      --primary-border: #99f6e4;
      --ok: #15803d;
      --ok-bg: #f0fdf4;
      --ok-border: #bbf7d0;
      --warn: #a16207;
      --warn-bg: #fefce8;
      --warn-border: #fde68a;
      --danger: #b91c1c;
      --danger-bg: #fef2f2;
      --danger-border: #fecaca;
      --code-bg: #18181b;
      --code-text: #f4f4f5;
      --backdrop: rgba(15, 23, 42, 0.32);
      --radius: 10px;
      --radius-sm: 7px;
      --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.04);
      --shadow-md: 0 12px 32px rgba(0, 0, 0, 0.12);
      --ease: cubic-bezier(0.16, 1, 0.3, 1);

      /* Colores semánticos de familias de modelos */
      --m-indigo: #4f46e5;
      --m-indigo-bg: rgba(79, 70, 229, 0.08);
      --m-indigo-bd: rgba(79, 70, 229, 0.22);
      --m-emerald: #059669;
      --m-emerald-bg: rgba(5, 150, 105, 0.08);
      --m-emerald-bd: rgba(5, 150, 105, 0.22);
      --m-amber: #d97706;
      --m-amber-bg: rgba(217, 119, 6, 0.09);
      --m-amber-bd: rgba(217, 119, 6, 0.24);
      --m-sky: #0284c7;
      --m-sky-bg: rgba(2, 132, 199, 0.08);
      --m-sky-bd: rgba(2, 132, 199, 0.22);
    }

    html[data-theme="dark"] {
      --bg: #0c0d10;
      --surface: #13151a;
      --surface-subtle: #191c23;
      --surface-hover: #21252f;
      --topbar-bg: rgba(19, 21, 26, 0.86);
      --border: #252932;
      --border-strong: #353b48;
      --text: #f4f4f6;
      --text-secondary: #b4bac6;
      --muted: #848c9c;
      --primary: #14b8a6;
      --primary-hover: #2dd4bf;
      --primary-soft: rgba(20, 184, 166, 0.12);
      --primary-border: rgba(20, 184, 166, 0.34);
      --ok: #4ade80;
      --ok-bg: rgba(34, 197, 94, 0.10);
      --ok-border: rgba(34, 197, 94, 0.28);
      --warn: #fbbf24;
      --warn-bg: rgba(245, 158, 11, 0.10);
      --warn-border: rgba(245, 158, 11, 0.28);
      --danger: #f87171;
      --danger-bg: rgba(239, 68, 68, 0.10);
      --danger-border: rgba(239, 68, 68, 0.28);
      --code-bg: #090a0d;
      --code-text: #e4e4e7;
      --backdrop: rgba(0, 0, 0, 0.58);
      --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.35);
      --shadow-md: 0 18px 44px rgba(0, 0, 0, 0.55);

      --m-indigo: #818cf8;
      --m-indigo-bg: rgba(129, 140, 248, 0.12);
      --m-indigo-bd: rgba(129, 140, 248, 0.28);
      --m-emerald: #34d399;
      --m-emerald-bg: rgba(52, 211, 153, 0.12);
      --m-emerald-bd: rgba(52, 211, 153, 0.28);
      --m-amber: #fbbf24;
      --m-amber-bg: rgba(251, 191, 36, 0.12);
      --m-amber-bd: rgba(251, 191, 36, 0.28);
      --m-sky: #38bdf8;
      --m-sky-bg: rgba(56, 189, 248, 0.12);
      --m-sky-bd: rgba(56, 189, 248, 0.28);
    }

    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }

    body {
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 13.5px;
      line-height: 1.48;
      -webkit-font-smoothing: antialiased;
      transition: background-color 240ms var(--ease), color 240ms var(--ease);
    }

    .mono {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12px;
    }

    .num { font-variant-numeric: tabular-nums; }
    .hidden { display: none !important; }

    @keyframes fadeSlideUp {
      from { opacity: 0; transform: translateY(10px); }
      to { opacity: 1; transform: translateY(0); }
    }

    @keyframes fadeIn {
      from { opacity: 0; }
      to { opacity: 1; }
    }

    .reveal {
      animation: fadeSlideUp 320ms var(--ease) both;
    }

    .tab-fade {
      animation: fadeIn 200ms var(--ease) both;
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
      }
    }

    /* Topbar */
    header.topbar {
      position: sticky;
      top: 0;
      z-index: 30;
      background: var(--topbar-bg);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
      padding: 0 22px;
      height: 54px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      transition: background-color 240ms var(--ease), border-color 240ms var(--ease);
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 9px;
      min-width: 150px;
    }

    .brand-mark {
      width: 26px;
      height: 26px;
      border-radius: 7px;
      background: var(--primary);
      color: #fff;
      display: grid;
      place-items: center;
      font-weight: 700;
      font-size: 12px;
      letter-spacing: -0.02em;
    }

    html[data-theme="dark"] .brand-mark { color: #052e2b; }

    .brand h1 {
      margin: 0;
      font-size: 14.5px;
      font-weight: 650;
      letter-spacing: -0.02em;
    }

    /* Stepper */
    nav.stepper {
      display: flex;
      align-items: center;
      gap: 4px;
      overflow-x: auto;
    }

    .step-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 10px;
      border-radius: 999px;
      border: 1px solid transparent;
      background: transparent;
      color: var(--muted);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      white-space: nowrap;
      transition: all 180ms var(--ease);
    }

    .step-pill .step-idx {
      width: 17px;
      height: 17px;
      border-radius: 999px;
      border: 1px solid var(--border-strong);
      display: inline-grid;
      place-items: center;
      font-size: 10.5px;
      font-weight: 650;
      transition: all 180ms var(--ease);
    }

    .step-pill:hover:not(:disabled) {
      color: var(--text);
      background: var(--surface-hover);
    }

    .step-pill.active {
      background: var(--primary-soft);
      border-color: var(--primary-border);
      color: var(--primary);
    }

    .step-pill.active .step-idx {
      background: var(--primary);
      border-color: var(--primary);
      color: #fff;
    }

    html[data-theme="dark"] .step-pill.active .step-idx { color: #052e2b; }

    .step-pill.done { color: var(--text-secondary); }
    .step-pill.done .step-idx {
      background: var(--ok-bg);
      border-color: var(--ok-border);
      color: var(--ok);
    }

    .step-pill:disabled { opacity: 0.38; cursor: not-allowed; }

    .topbar-right {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .status-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      font-size: 11.5px;
      color: var(--text-secondary);
      white-space: nowrap;
    }

    .status-dot {
      width: 7px;
      height: 7px;
      border-radius: 999px;
      background: var(--muted);
      transition: background-color 200ms ease;
    }
    .status-dot.ok { background: #16a34a; }
    .status-dot.err { background: var(--danger); }

    .icon-btn {
      width: 32px;
      height: 32px;
      padding: 0;
      border-radius: var(--radius-sm);
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      color: var(--text-secondary);
      display: inline-grid;
      place-items: center;
    }

    .icon-btn:hover {
      background: var(--surface-hover);
      color: var(--text);
      border-color: var(--border-strong);
    }

    /* Main workspace */
    main.workspace {
      max-width: 1140px;
      margin: 22px auto 64px;
      padding: 0 20px;
      display: grid;
      gap: 18px;
    }

    section.card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow-sm);
      overflow: hidden;
      transition: background-color 240ms var(--ease), border-color 240ms var(--ease);
    }

    .card-header {
      padding: 14px 20px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }

    .card-title-group {
      display: flex;
      align-items: center;
      gap: 9px;
    }

    .step-tag {
      font-size: 11px;
      font-weight: 650;
      padding: 2px 7px;
      border-radius: 999px;
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }

    .card-header h2 {
      margin: 0;
      font-size: 15px;
      font-weight: 600;
      letter-spacing: -0.015em;
    }

    .card-body { padding: 18px 20px; }

    /* Buttons */
    button {
      font: inherit;
      font-weight: 500;
      padding: 8px 14px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      border: 1px solid transparent;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: background-color 160ms var(--ease), border-color 160ms var(--ease), color 160ms var(--ease), transform 140ms var(--ease), opacity 140ms ease;
    }

    button:active:not(:disabled) { transform: translateY(1px); }

    button.primary {
      background: var(--primary);
      color: #ffffff;
    }

    html[data-theme="dark"] button.primary {
      color: #042f2e;
      font-weight: 600;
    }

    button.primary:hover:not(:disabled) { background: var(--primary-hover); }

    button.secondary {
      background: var(--surface);
      color: var(--text);
      border-color: var(--border-strong);
    }

    button.secondary:hover:not(:disabled) { background: var(--surface-hover); }

    button.ghost {
      background: transparent;
      color: var(--text-secondary);
      padding: 6px 10px;
    }

    button.ghost:hover:not(:disabled) {
      background: var(--surface-hover);
      color: var(--text);
    }

    button.sm { padding: 5px 10px; font-size: 12px; }
    button:disabled { opacity: 0.45; cursor: not-allowed; }

    /* Dropzone & Demos */
    .upload-grid {
      display: grid;
      grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr);
      gap: 14px;
      align-items: stretch;
    }

    @media (max-width: 820px) {
      .upload-grid { grid-template-columns: 1fr; }
      nav.stepper { display: none; }
    }

    .dropzone {
      border: 1.5px dashed var(--border-strong);
      border-radius: var(--radius);
      background: var(--surface-subtle);
      padding: 22px 18px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      gap: 6px;
      cursor: pointer;
      min-height: 138px;
      transition: border-color 180ms var(--ease), background-color 180ms var(--ease), transform 180ms var(--ease);
    }

    .dropzone:hover,
    .dropzone.dragover {
      border-color: var(--primary);
      background: var(--primary-soft);
    }

    .dropzone-icon {
      width: 34px;
      height: 34px;
      border-radius: 8px;
      background: var(--surface);
      border: 1px solid var(--border);
      display: grid;
      place-items: center;
      color: var(--primary);
      margin-bottom: 2px;
    }

    .dropzone-title { font-weight: 600; font-size: 13.5px; }
    .dropzone-hint { font-size: 12px; color: var(--muted); }

    .file-selected-badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      margin-top: 4px;
      padding: 3px 10px;
      border-radius: 999px;
      background: var(--surface);
      border: 1px solid var(--primary-border);
      font-size: 11.5px;
      color: var(--primary);
      font-weight: 500;
    }

    .demo-panel {
      display: flex;
      flex-direction: column;
      gap: 8px;
      justify-content: center;
    }

    .demo-label {
      font-size: 11px;
      font-weight: 650;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
    }

    .demo-card {
      text-align: left;
      width: 100%;
      padding: 10px 13px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      gap: 2px;
      transition: border-color 160ms var(--ease), background-color 160ms var(--ease), transform 160ms var(--ease);
    }

    .demo-card:hover {
      border-color: var(--primary);
      background: var(--primary-soft);
      transform: translateY(-1px);
    }

    .demo-card strong { font-size: 13px; color: var(--text); }
    .demo-card span { font-size: 11.5px; color: var(--muted); font-weight: 400; }

    /* KPIs */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
      gap: 10px;
      margin-bottom: 16px;
    }

    .kpi-card {
      padding: 11px 13px;
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      background: var(--surface-subtle);
      transition: border-color 180ms var(--ease), background-color 180ms var(--ease);
    }

    .kpi-card.warn { background: var(--warn-bg); border-color: var(--warn-border); }
    .kpi-card.ok { background: var(--ok-bg); border-color: var(--ok-border); }

    .kpi-label {
      font-size: 11px;
      color: var(--muted);
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.03em;
    }

    .kpi-value {
      font-size: 19px;
      font-weight: 650;
      letter-spacing: -0.02em;
      margin-top: 2px;
      color: var(--text);
    }

    .kpi-note { font-size: 11.5px; color: var(--text-secondary); }

    /* Sub-tabs */
    .tabs-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 12px;
      flex-wrap: wrap;
    }

    .tabs-group { display: flex; gap: 4px; }

    .tab-btn {
      background: transparent;
      border: 0;
      border-bottom: 2px solid transparent;
      border-radius: 0;
      padding: 7px 11px;
      font-size: 12.5px;
      color: var(--muted);
    }

    .tab-btn:hover { color: var(--text); }
    .tab-btn.active {
      color: var(--primary);
      border-bottom-color: var(--primary);
      font-weight: 600;
    }

    .search-input {
      padding: 5px 10px;
      border: 1px solid var(--border-strong);
      border-radius: var(--radius-sm);
      font: inherit;
      font-size: 12px;
      width: 200px;
      background: var(--surface);
      color: var(--text);
    }

    /* Tables */
    .table-wrap {
      overflow-x: auto;
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
    }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 12.5px;
      text-align: left;
    }

    th, td {
      padding: 7px 10px;
      border-bottom: 1px solid var(--border);
      vertical-align: middle;
    }

    th {
      background: var(--surface-subtle);
      font-size: 11.5px;
      font-weight: 600;
      color: var(--muted);
      white-space: nowrap;
    }

    tr:last-child td { border-bottom: 0; }
    tbody tr { transition: background-color 120ms ease; }
    tbody tr:hover { background: var(--surface-hover); }

    .null-cell {
      color: var(--muted);
      font-style: italic;
      opacity: 0.7;
    }

    /* Badges & meters */
    .badge {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 2px 7px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 500;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      color: var(--text-secondary);
      white-space: nowrap;
    }

    .badge.primary { background: var(--primary-soft); border-color: var(--primary-border); color: var(--primary); }
    .badge.warn { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }
    .badge.ok { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); }
    .badge.danger { background: var(--danger-bg); border-color: var(--danger-border); color: var(--danger); }

    .null-meter { display: flex; align-items: center; gap: 8px; min-width: 105px; }

    .meter-track {
      flex: 1;
      height: 5px;
      background: var(--border);
      border-radius: 999px;
      overflow: hidden;
    }

    .meter-fill {
      height: 100%;
      background: var(--primary);
      border-radius: 999px;
      transition: width 360ms var(--ease);
    }
    .meter-fill.warn { background: #d97706; }

    /* Step 2: Config */
    .config-grid {
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr);
      gap: 16px;
    }

    @media (max-width: 860px) {
      .config-grid { grid-template-columns: 1fr; }
    }

    .subpanel {
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 15px;
      background: var(--surface-subtle);
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .subpanel h3 {
      margin: 0;
      font-size: 13px;
      font-weight: 600;
      color: var(--text);
    }

    .field { display: flex; flex-direction: column; gap: 5px; }
    .field label { font-size: 12px; font-weight: 500; color: var(--muted); }

    select, input[type="text"], textarea {
      font: inherit;
      font-size: 13px;
      padding: 7px 10px;
      border: 1px solid var(--border-strong);
      border-radius: var(--radius-sm);
      background: var(--surface);
      color: var(--text);
      width: 100%;
      transition: border-color 160ms var(--ease), box-shadow 160ms var(--ease);
    }

    select:focus, input[type="text"]:focus, textarea:focus {
      outline: none;
      border-color: var(--primary);
      box-shadow: 0 0 0 3px var(--primary-soft);
    }

    .balance-bar {
      display: flex;
      height: 9px;
      border-radius: 999px;
      overflow: hidden;
      background: var(--border);
      gap: 2px;
    }

    .balance-seg {
      height: 100%;
      min-width: 3px;
      transition: width 380ms var(--ease);
    }

    .balance-legend {
      display: flex;
      flex-wrap: wrap;
      gap: 6px 12px;
      font-size: 12px;
      color: var(--text-secondary);
    }

    .legend-dot {
      display: inline-block;
      width: 8px;
      height: 8px;
      border-radius: 2px;
      margin-right: 5px;
    }

    .priority-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 7px;
    }

    .priority-opt {
      text-align: left;
      padding: 8px 10px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--border);
      background: var(--surface);
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      gap: 1px;
    }

    .priority-opt:hover { border-color: var(--border-strong); background: var(--surface-hover); }
    .priority-opt strong { font-size: 12.5px; color: var(--text); }
    .priority-opt span { font-size: 11px; color: var(--muted); font-weight: 400; }

    .priority-opt.selected {
      border-color: var(--primary);
      background: var(--primary-soft);
      box-shadow: inset 0 0 0 1px var(--primary);
    }

    .chip-pool {
      display: flex;
      flex-wrap: wrap;
      gap: 5px;
      max-height: 108px;
      overflow-y: auto;
      padding: 2px 0;
    }

    .col-chip {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 3px 9px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
      font-size: 11.5px;
      color: var(--text-secondary);
      cursor: pointer;
    }

    .col-chip:hover { border-color: var(--border-strong); color: var(--text); }
    .col-chip.excluded {
      background: var(--danger-bg);
      border-color: var(--danger-border);
      color: var(--danger);
      text-decoration: line-through;
    }

    .col-chip .id-hint {
      font-size: 9.5px;
      font-weight: 700;
      padding: 0 4px;
      border-radius: 4px;
      background: var(--warn-bg);
      color: var(--warn);
      text-decoration: none;
    }

    .toggles-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 6px 12px;
    }

    @media (max-width: 600px) {
      .toggles-grid { grid-template-columns: 1fr; }
    }

    .check-item {
      display: flex;
      align-items: center;
      gap: 7px;
      font-size: 12px;
      color: var(--text-secondary);
      cursor: pointer;
    }

    .check-item input[type="checkbox"] { accent-color: var(--primary); margin: 0; }

    .action-footer {
      margin-top: 16px;
      padding-top: 14px;
      border-top: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }

    /* Step 3: Compact Summary + Model Cards */
    .summary-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 7px;
      margin-bottom: 16px;
    }

    .op-select {
      padding: 4px 8px;
      font-size: 12px;
      min-width: 155px;
    }

    .op-select.modified {
      border-color: var(--primary);
      background: var(--primary-soft);
      font-weight: 600;
    }

    .motivo-cell {
      font-size: 12px;
      color: var(--muted);
      max-width: 360px;
    }

    /* Model candidate cards with icons & colors */
    .section-kicker {
      font-size: 11px;
      font-weight: 650;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      margin: 18px 0 10px;
    }

    .models-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 11px;
    }

    .model-card {
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 13px 14px;
      background: var(--surface-subtle);
      display: flex;
      flex-direction: column;
      gap: 8px;
      transition: transform 180ms var(--ease), border-color 180ms var(--ease);
    }

    .model-card:hover { transform: translateY(-2px); }

    .model-card[data-tone="indigo"] { border-color: var(--m-indigo-bd); }
    .model-card[data-tone="emerald"] { border-color: var(--m-emerald-bd); }
    .model-card[data-tone="amber"] { border-color: var(--m-amber-bd); }
    .model-card[data-tone="sky"] { border-color: var(--m-sky-bd); }

    .model-card-head {
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .model-icon {
      width: 32px;
      height: 32px;
      border-radius: 8px;
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }

    .model-card[data-tone="indigo"] .model-icon { background: var(--m-indigo-bg); color: var(--m-indigo); }
    .model-card[data-tone="emerald"] .model-icon { background: var(--m-emerald-bg); color: var(--m-emerald); }
    .model-card[data-tone="amber"] .model-icon { background: var(--m-amber-bg); color: var(--m-amber); }
    .model-card[data-tone="sky"] .model-icon { background: var(--m-sky-bg); color: var(--m-sky); }

    .model-title-wrap { min-width: 0; flex: 1; }

    .model-name {
      font-size: 13px;
      font-weight: 600;
      color: var(--text);
      line-height: 1.25;
    }

    .model-tag {
      display: inline-block;
      margin-top: 2px;
      font-size: 10.5px;
      font-weight: 600;
      letter-spacing: 0.02em;
    }

    .model-card[data-tone="indigo"] .model-tag { color: var(--m-indigo); }
    .model-card[data-tone="emerald"] .model-tag { color: var(--m-emerald); }
    .model-card[data-tone="amber"] .model-tag { color: var(--m-amber); }
    .model-card[data-tone="sky"] .model-tag { color: var(--m-sky); }

    /* Explicación sutil (resalta menos que el modelo) */
    .model-why {
      margin: 0;
      font-size: 11.5px;
      line-height: 1.45;
      color: var(--muted);
      padding-top: 7px;
      border-top: 1px dashed var(--border);
    }

    .meta-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 11px;
      margin-top: 12px;
    }

    .meta-box {
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 12px 14px;
      background: var(--surface-subtle);
    }

    .meta-box h4 {
      margin: 0 0 7px;
      font-size: 11.5px;
      font-weight: 650;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
    }

    .meta-box p {
      margin: 0;
      font-size: 12.5px;
      color: var(--text-secondary);
    }

    .meta-box ul {
      margin: 0;
      padding-left: 16px;
      font-size: 12px;
      color: var(--text-secondary);
    }

    .meta-box li { margin-bottom: 3px; }

    .sources-strip {
      margin-top: 14px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 7px;
      font-size: 11.5px;
      color: var(--muted);
    }

    /* Step 4: ETL diff & Approval */
    .diff-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
      gap: 10px;
      margin-bottom: 14px;
    }

    .approval-box {
      margin-top: 16px;
      padding: 14px 16px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--primary-border);
      background: var(--primary-soft);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      flex-wrap: wrap;
    }

    .export-bar {
      margin-top: 14px;
      padding: 13px 15px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--ok-border);
      background: var(--ok-bg);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }

    pre.code-preview {
      margin: 10px 0 0;
      padding: 13px;
      border-radius: var(--radius-sm);
      background: var(--code-bg);
      color: var(--code-text);
      font-size: 11.5px;
      line-height: 1.5;
      overflow-x: auto;
      max-height: 290px;
      border: 1px solid var(--border);
    }

    /* Alerts */
    .alert {
      padding: 9px 12px;
      border-radius: var(--radius-sm);
      margin-top: 10px;
      font-size: 12.5px;
      border: 1px solid var(--border);
    }

    .alert.error { background: var(--danger-bg); border-color: var(--danger-border); color: var(--danger); }
    .alert.warn { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }

    /* Smooth Slide-over RAG Drawer */
    .drawer-backdrop {
      position: fixed;
      inset: 0;
      background: var(--backdrop);
      z-index: 40;
      opacity: 0;
      pointer-events: none;
      transition: opacity 240ms var(--ease);
    }

    .drawer-backdrop.open {
      opacity: 1;
      pointer-events: auto;
    }

    aside.drawer {
      position: fixed;
      top: 0;
      right: 0;
      bottom: 0;
      width: min(440px, 100vw);
      background: var(--surface);
      border-left: 1px solid var(--border);
      box-shadow: var(--shadow-md);
      z-index: 50;
      display: flex;
      flex-direction: column;
      transform: translateX(100%);
      transition: transform 280ms var(--ease), background-color 240ms var(--ease);
    }

    aside.drawer.open { transform: translateX(0); }

    .drawer-header {
      padding: 14px 18px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
    }

    .drawer-header h2 { margin: 0; font-size: 14.5px; font-weight: 600; }

    .drawer-body {
      padding: 16px 18px;
      overflow-y: auto;
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .quick-prompts { display: flex; flex-wrap: wrap; gap: 6px; }

    .prompt-chip {
      font-size: 11.5px;
      padding: 4px 9px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      color: var(--text-secondary);
      cursor: pointer;
    }

    .prompt-chip:hover {
      border-color: var(--primary);
      color: var(--primary);
      background: var(--primary-soft);
    }

    .rag-answer-card {
      padding: 13px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      display: flex;
      flex-direction: column;
      gap: 9px;
      animation: fadeSlideUp 220ms var(--ease) both;
    }

    .rag-answer-card p { margin: 0; white-space: pre-wrap; font-size: 13px; }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <div class="brand-mark">ML</div>
      <h1>ModelLab AI</h1>
    </div>

    <nav class="stepper" aria-label="Pasos">
      <button type="button" class="step-pill active" id="nav-step-1" data-target="sec-paso-1">
        <span class="step-idx">1</span> Datos
      </button>
      <button type="button" class="step-pill" id="nav-step-2" data-target="sec-paso-2" disabled>
        <span class="step-idx">2</span> Objetivo
      </button>
      <button type="button" class="step-pill" id="nav-step-3" data-target="sec-paso-3" disabled>
        <span class="step-idx">3</span> Plan y Modelos
      </button>
      <button type="button" class="step-pill" id="nav-step-4" data-target="sec-paso-4" disabled>
        <span class="step-idx">4</span> Ejecutar ETL
      </button>
    </nav>

    <div class="topbar-right">
      <div class="status-pill" id="estado-api-pill">
        <span class="status-dot" id="estado-api-dot"></span>
        <span id="estado-api">Conectando...</span>
      </div>
      <button type="button" class="secondary sm" id="btn-abrir-rag">Asistente RAG</button>
      <button type="button" class="icon-btn" id="btn-tema" title="Cambiar tema claro/oscuro" aria-label="Cambiar tema">
        <span id="icono-tema"></span>
      </button>
    </div>
  </header>

  <main class="workspace">
    <!-- PASO 1 -->
    <section class="card" id="sec-paso-1">
      <div class="card-header">
        <div class="card-title-group">
          <span class="step-tag">Paso 1</span>
          <h2>Datos y perfilado</h2>
          <span class="badge">Python · sin IA</span>
        </div>
        <div id="badge-dataset-activo" class="badge hidden"></div>
      </div>

      <div class="card-body">
        <div class="upload-grid">
          <div class="dropzone" id="dropzone" role="button" tabindex="0" aria-label="Subir archivo CSV">
            <input id="archivo-csv" type="file" accept=".csv,text/csv" class="hidden" />
            <div class="dropzone-icon">
              <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
            </div>
            <div class="dropzone-title">Arrastra un CSV o haz clic para subir</div>
            <div class="dropzone-hint">Máx. 5 MB · perfilado estadístico instantáneo</div>
            <div id="archivo-seleccionado" class="file-selected-badge hidden"></div>
          </div>

          <div class="demo-panel">
            <div class="demo-label">Datasets de prueba</div>
            <button type="button" class="demo-card" id="btn-demo-iranian">
              <strong>Iranian Churn (UCI)</strong>
              <span>3.150 × 14 · Binaria desbalanceada</span>
            </button>
            <button type="button" class="demo-card" id="btn-demo-saas">
              <strong>SaaS Churn Sucio</strong>
              <span>448 × 11 · Nulos, IDs y duplicados</span>
            </button>
          </div>
        </div>

        <div id="error-carga" class="alert error hidden"></div>

        <div id="bloque-perfil" class="hidden" style="margin-top: 18px;">
          <div class="kpi-grid" id="kpi-perfil"></div>

          <div class="tabs-bar">
            <div class="tabs-group">
              <button type="button" class="tab-btn active" data-tab="tab-columnas">Columnas</button>
              <button type="button" class="tab-btn" data-tab="tab-muestra">Primeras filas</button>
            </div>
            <input type="text" id="filtro-columnas" class="search-input" placeholder="Buscar columna..." />
          </div>

          <div id="tab-columnas" class="tab-fade">
            <div class="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Columna</th>
                    <th>Tipo</th>
                    <th>Nulos</th>
                    <th class="num">Únicos</th>
                    <th class="num">Min · Med · Max</th>
                    <th>Señales</th>
                  </tr>
                </thead>
                <tbody id="tabla-columnas"></tbody>
              </table>
            </div>
          </div>

          <div id="tab-muestra" class="hidden tab-fade">
            <div class="table-wrap">
              <table>
                <thead id="thead-muestra"></thead>
                <tbody id="tbody-muestra"></tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- PASO 2 -->
    <section class="card hidden" id="sec-paso-2">
      <div class="card-header">
        <div class="card-title-group">
          <span class="step-tag">Paso 2</span>
          <h2>Objetivo y criterios</h2>
        </div>
      </div>

      <div class="card-body">
        <div class="config-grid">
          <div class="subpanel">
            <h3>Columna objetivo</h3>
            <div class="field">
              <label for="select-objetivo">Variable a predecir (editable)</label>
              <select id="select-objetivo"></select>
            </div>

            <div id="estado-tarea-objetivo"></div>

            <div>
              <div class="balance-bar" id="barra-balance"></div>
              <div class="balance-legend" id="leyenda-balance" style="margin-top: 7px;"></div>
            </div>

            <div id="alerta-objetivo" class="alert warn hidden" style="margin-top: 0;"></div>
          </div>

          <div class="subpanel">
            <h3>Preferencias</h3>

            <div class="field">
              <label>Prioridad de negocio</label>
              <div class="priority-grid" id="selector-prioridad">
                <button type="button" class="priority-opt selected" data-prio="ranking_prauc">
                  <strong>PR-AUC</strong>
                  <span>Desbalance y ranking</span>
                </button>
                <button type="button" class="priority-opt" data-prio="recall">
                  <strong>Recall</strong>
                  <span>Minimizar FN</span>
                </button>
                <button type="button" class="priority-opt" data-prio="equilibrio_f1">
                  <strong>Equilibrio F1</strong>
                  <span>Precision / Recall</span>
                </button>
                <button type="button" class="priority-opt" data-prio="interpretabilidad">
                  <strong>Interpretable</strong>
                  <span>Modelos explicables</span>
                </button>
              </div>
            </div>

            <div class="field">
              <label>Excluir predictores (clic para tachar)</label>
              <div class="chip-pool" id="chips-excluir"></div>
            </div>

            <div class="toggles-grid">
              <label class="check-item">
                <input type="checkbox" id="chk-excluir-ids" checked />
                <span>Excluir IDs únicos</span>
              </label>
              <label class="check-item">
                <input type="checkbox" id="chk-conservar-dups" checked />
                <span>Conservar duplicados</span>
              </label>
              <label class="check-item">
                <input type="checkbox" id="chk-proteger-fuga" checked />
                <span>Ajustar solo en train</span>
              </label>
              <label class="check-item">
                <input type="checkbox" id="chk-alta-card" checked />
                <span>Frecuencia si &gt;12 cat.</span>
              </label>
            </div>

            <div class="field">
              <input id="contexto-adicional" type="text" maxlength="400" placeholder="Nota opcional de negocio (ej. FN cuesta 5x más que FP)" />
            </div>
          </div>
        </div>

        <div id="error-recomendar" class="alert error hidden"></div>

        <div class="action-footer">
          <span style="font-size: 12px; color: var(--muted);">Genera plan ETL editable, modelos ideales y citas del corpus.</span>
          <button type="button" class="primary" id="btn-recomendar">Generar sugerencia</button>
        </div>
      </div>
    </section>

    <!-- PASO 3 -->
    <section class="card hidden" id="sec-paso-3">
      <div class="card-header">
        <div class="card-title-group">
          <span class="step-tag">Paso 3</span>
          <h2>Plan ETL y estrategia</h2>
        </div>
        <button type="button" class="secondary sm" id="btn-restaurar-plan">Restaurar sugerencia</button>
      </div>

      <div class="card-body">
        <div class="summary-pills" id="lista-diagnostico"></div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Columna</th>
                <th>Perfil</th>
                <th>Operación (editable)</th>
                <th>Motivo</th>
              </tr>
            </thead>
            <tbody id="tabla-plan-etl"></tbody>
          </table>
        </div>

        <div class="section-kicker">Modelos sugeridos</div>
        <div class="models-grid" id="grid-modelos"></div>

        <div class="meta-grid" id="grid-estrategia"></div>

        <div class="sources-strip" id="strip-fuentes"></div>

        <div class="action-footer">
          <div style="display: flex; flex-wrap: wrap; gap: 14px; align-items: center;">
            <label class="check-item">
              <input type="checkbox" id="chk-etl-obj-nulo" checked />
              <span>Quitar objetivo nulo</span>
            </label>
            <label class="check-item">
              <input type="checkbox" id="chk-etl-dedup" />
              <span>Eliminar duplicados exactos</span>
            </label>
          </div>
          <button type="button" class="primary" id="btn-previsualizar-etl">Previsualizar ETL</button>
        </div>

        <div id="error-etl-preview" class="alert error hidden"></div>
      </div>
    </section>

    <!-- PASO 4 -->
    <section class="card hidden" id="sec-paso-4">
      <div class="card-header">
        <div class="card-title-group">
          <span class="step-tag">Paso 4</span>
          <h2>Vista previa y descarga</h2>
        </div>
        <span class="badge ok">Original intacto</span>
      </div>

      <div class="card-body">
        <div class="diff-grid" id="diff-etl"></div>
        <div id="alertas-etl"></div>

        <div class="tabs-bar" style="margin-top: 12px;">
          <div class="tabs-group">
            <button type="button" class="tab-btn active" data-etltab="etl-tab-muestra">Muestra limpia (10)</button>
            <button type="button" class="tab-btn" data-etltab="etl-tab-ops">Operaciones</button>
          </div>
          <span class="mono" style="font-size: 11px; color: var(--muted);" id="etl-sha"></span>
        </div>

        <div id="etl-tab-muestra" class="tab-fade">
          <div class="table-wrap">
            <table>
              <thead id="thead-etl-muestra"></thead>
              <tbody id="tbody-etl-muestra"></tbody>
            </table>
          </div>
        </div>

        <div id="etl-tab-ops" class="hidden tab-fade">
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Columna</th>
                  <th>Operación</th>
                  <th class="num">Nulos</th>
                  <th>Detalle</th>
                </tr>
              </thead>
              <tbody id="tbody-etl-ops"></tbody>
            </table>
          </div>
        </div>

        <div class="approval-box">
          <label class="check-item" style="color: var(--text); font-weight: 500;">
            <input type="checkbox" id="chk-aprobar-etl" />
            <span>Apruebo generar la copia procesada y el script Python</span>
          </label>
          <button type="button" class="primary" id="btn-ejecutar-etl" disabled>Ejecutar y descargar</button>
        </div>

        <div id="error-etl-exec" class="alert error hidden"></div>

        <div id="bloque-descargas" class="hidden reveal">
          <div class="export-bar">
            <div>
              <strong style="color: var(--ok);">Listo para descargar</strong>
              <div style="font-size: 12px; color: var(--text-secondary);" id="resumen-descarga"></div>
            </div>
            <div style="display: flex; gap: 8px; flex-wrap: wrap;">
              <button type="button" class="primary sm" id="btn-descargar-csv">CSV limpio</button>
              <button type="button" class="secondary sm" id="btn-descargar-py">Script .py</button>
              <button type="button" class="ghost sm" id="btn-copiar-py">Copiar</button>
            </div>
          </div>
          <pre class="code-preview mono" id="preview-script"></pre>
        </div>
      </div>
    </section>
  </main>

  <!-- Slide-over RAG -->
  <div id="drawer-backdrop" class="drawer-backdrop"></div>
  <aside id="rag-drawer" class="drawer" aria-label="Asistente RAG">
    <div class="drawer-header">
      <h2>Asistente RAG</h2>
      <button type="button" class="ghost sm" id="btn-cerrar-rag">Cerrar</button>
    </div>
    <div class="drawer-body">
      <div class="quick-prompts">
        <button type="button" class="prompt-chip" data-q="¿Por qué se conserva el valor 10 de Charge Amount?">Charge Amount = 10</button>
        <button type="button" class="prompt-chip" data-q="¿Cómo evitar fuga de datos al imputar valores nulos?">Evitar fuga</button>
        <button type="button" class="prompt-chip" data-q="¿Qué métricas priorizar en clasificación binaria desbalanceada?">Métricas desbalance</button>
      </div>

      <div class="field">
        <textarea id="pregunta-rag" rows="3" placeholder="Pregunta sobre ETL, fuga, partición o métricas..."></textarea>
      </div>

      <button type="button" class="primary" id="btn-preguntar">Consultar</button>

      <div id="error-rag" class="alert error hidden"></div>

      <div id="respuesta-rag" class="rag-answer-card hidden">
        <p id="texto-rag"></p>
        <div id="fuentes-rag" class="sources-strip" style="margin-top: 0;"></div>
        <div id="meta-rag" style="font-size: 11px; color: var(--muted); display: flex; flex-wrap: wrap; gap: 10px;"></div>
      </div>
    </div>
  </aside>

  <script>
    const OPERACIONES_CATALOGO = [
      { val: "conservar", label: "Conservar" },
      { val: "eliminar", label: "Eliminar" },
      { val: "imputar_mediana", label: "Imputar mediana" },
      { val: "imputar_media", label: "Imputar media" },
      { val: "imputar_moda", label: "Imputar moda" },
      { val: "codificar_indicadores", label: "One-hot (0/1)" },
      { val: "codificar_frecuencia", label: "Frecuencia" },
      { val: "escalar_estandar", label: "Escalar (z-score)" },
      { val: "revisar", label: "Revisar dominio" },
      { val: "revisar_identificador", label: "Auditar ID" },
    ];

    const ICONOS = {
      sun: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>',
      moon: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>',
      linear: '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>',
      boost: '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>',
      forest: '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 5 12h4l-3 6h12l-3-6h4L12 3Z"/><path d="M12 18v3"/></svg>',
      tree: '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="5" r="2"/><circle cx="6" cy="18" r="2"/><circle cx="18" cy="18" r="2"/><path d="M12 7v4"/><path d="M12 11 6 16"/><path d="m12 11 6 5"/></svg>',
    };

    const COLORES_CLASE = ["#0f766e", "#d97706", "#2563eb", "#7c3aed", "#dc2626", "#059669"];

    const state = {
      fuenteTipo: null,
      archivoFile: null,
      datasetIdCatalogo: null,
      perfil: null,
      prioridad: "ranking_prauc",
      excluidas: new Set(),
      planSugerido: [],
      planEditable: [],
      recomendacion: null,
      etlPreview: null,
      etlEjecucion: null,
    };

    const $ = (id) => document.getElementById(id);

    function esc(texto) {
      return String(texto ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function actualizarIconoTema() {
      const dark = document.documentElement.getAttribute("data-theme") === "dark";
      $("icono-tema").innerHTML = dark ? ICONOS.sun : ICONOS.moon;
    }

    function alternarTema() {
      const actual = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
      const siguiente = actual === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", siguiente);
      try { localStorage.setItem("modellab_theme", siguiente); } catch {}
      actualizarIconoTema();
    }

    function mostrarError(id, mensaje) {
      const el = $(id);
      if (!mensaje) {
        el.textContent = "";
        el.classList.add("hidden");
        return;
      }
      el.textContent = mensaje;
      el.classList.remove("hidden");
    }

    function extraerMensajeError(datos, fallback) {
      if (!datos) return fallback;
      if (datos.campos && datos.campos.length) {
        return datos.mensaje + " (" + datos.campos.map(c => c.campo + ": " + c.problema).join("; ") + ")";
      }
      return datos.mensaje || datos.detail || fallback;
    }

    function mostrarSeccion(id) {
      const el = $(id);
      const estabaOculta = el.classList.contains("hidden");
      el.classList.remove("hidden");
      if (estabaOculta) {
        el.classList.remove("reveal");
        void el.offsetWidth;
        el.classList.add("reveal");
      }
    }

    function actualizarStepper(pasoActivo) {
      const unlocked = {
        1: true,
        2: Boolean(state.perfil),
        3: Boolean(state.recomendacion),
        4: Boolean(state.etlPreview),
      };
      for (let i = 1; i <= 4; i++) {
        const btn = $("nav-step-" + i);
        btn.disabled = !unlocked[i];
        btn.classList.remove("active", "done");
        if (i === pasoActivo) btn.classList.add("active");
        else if (unlocked[i] && i < pasoActivo) btn.classList.add("done");
      }
    }

    function describirModelo(texto) {
      const low = texto.toLowerCase();
      if (low.includes("lightgbm") || low.includes("gradient") || low.includes("xgboost")) {
        return {
          nombre: "Gradient Boosting (LightGBM / HistGB)",
          tag: "Alto rendimiento tabular",
          tone: "emerald",
          icon: ICONOS.boost,
          why: "Captura relaciones no lineales e interacciones complejas entre columnas numéricas y categóricas con excelente PR-AUC.",
        };
      }
      if (low.includes("random forest") || low.includes("randomforest")) {
        return {
          nombre: "Random Forest",
          tag: "Ensemble robusto",
          tone: "amber",
          icon: ICONOS.forest,
          why: "Tolera distintas escalas y valores atípicos con baja varianza; útil como contraste sólido frente a boosting.",
        };
      }
      if (low.includes("árbol") || low.includes("arbol")) {
        return {
          nombre: "Árbol de Decisión acotado",
          tag: "Reglas explicables",
          tone: "sky",
          icon: ICONOS.tree,
          why: "Traduce el comportamiento del objetivo en reglas si/entonces fáciles de auditar junto a negocio.",
        };
      }
      if (low.includes("ridge") || low.includes("lasso")) {
        return {
          nombre: "Baseline · Regresión Ridge / Lasso",
          tag: "Referencia lineal",
          tone: "indigo",
          icon: ICONOS.linear,
          why: "Establece un piso rápido, regularizado e interpretable para comprobar si modelos complejos realmente aportan ganancia.",
        };
      }
      return {
        nombre: "Baseline · Regresión Logística",
        tag: "Referencia interpretable",
        tone: "indigo",
        icon: ICONOS.linear,
        why: "Fija un punto de comparación transparente con pesos balanceados y coeficientes directos por variable.",
      };
    }

    async function comprobarSalud() {
      try {
        const r = await fetch("/api/salud");
        const d = await r.json();
        if (r.ok && d.estado === "ok") {
          $("estado-api-dot").className = "status-dot ok";
          $("estado-api").textContent = "API · " + d.modelo;
        } else {
          $("estado-api-dot").className = "status-dot err";
          $("estado-api").textContent = "API error " + r.status;
        }
      } catch {
        $("estado-api-dot").className = "status-dot err";
        $("estado-api").textContent = "Sin conexión";
      }
    }

    function construirFormDataFuente() {
      const fd = new FormData();
      if (state.fuenteTipo === "archivo" && state.archivoFile) {
        fd.append("archivo", state.archivoFile);
      } else if (state.fuenteTipo === "catalogo" && state.datasetIdCatalogo) {
        fd.append("dataset_id", state.datasetIdCatalogo);
      }
      return fd;
    }

    async function cargarYPerfilar({ objetivo = null, mantenerPaso = false } = {}) {
      mostrarError("error-carga", "");
      mostrarError("error-recomendar", "");

      const fd = construirFormDataFuente();
      if (objetivo) fd.append("objetivo", objetivo);

      $("badge-dataset-activo").textContent = "Perfilando...";
      $("badge-dataset-activo").className = "badge primary";

      try {
        const r = await fetch("/api/perfilar", { method: "POST", body: fd });
        const datos = await r.json();
        if (!r.ok) {
          $("badge-dataset-activo").classList.add("hidden");
          mostrarError("error-carga", extraerMensajeError(datos, "No se pudo perfilar el CSV."));
          return;
        }
        state.perfil = datos;
        state.recomendacion = null;
        state.etlPreview = null;
        state.etlEjecucion = null;

        if (!mantenerPaso) {
          state.excluidas = new Set();
          if ($("chk-excluir-ids").checked) {
            datos.columnas.forEach(c => {
              if (c.tipo_logico === "posible_identificador") state.excluidas.add(c.nombre);
            });
          }
        } else {
          state.excluidas.delete(datos.objetivo.columna);
        }

        renderizarPaso1(datos);
        renderizarPaso2(datos);

        mostrarSeccion("bloque-perfil");
        mostrarSeccion("sec-paso-2");
        $("sec-paso-3").classList.add("hidden");
        $("sec-paso-4").classList.add("hidden");
        actualizarStepper(mantenerPaso ? 2 : 1);
      } catch {
        $("badge-dataset-activo").classList.add("hidden");
        mostrarError("error-carga", "No se pudo contactar a la API.");
      }
    }

    function kpiHtml(label, value, note, tone) {
      return "<div class='kpi-card " + tone + "'>" +
        "<div class='kpi-label'>" + esc(label) + "</div>" +
        "<div class='kpi-value num'>" + esc(value) + "</div>" +
        "<div class='kpi-note'>" + esc(note) + "</div>" +
      "</div>";
    }

    function renderizarPaso1(perfil) {
      const totalNulos = perfil.columnas.reduce((acc, c) => acc + Number(c.nulos || 0), 0);
      const totalCeldas = Math.max(perfil.filas * perfil.columnas_total, 1);
      const pctNulos = ((totalNulos / totalCeldas) * 100).toFixed(1);

      $("badge-dataset-activo").textContent = perfil.dataset_id + " · " + perfil.filas + " × " + perfil.columnas_total;
      $("badge-dataset-activo").className = "badge ok";

      $("kpi-perfil").innerHTML = [
        kpiHtml("Filas", perfil.filas.toLocaleString("es-CL"), "registros", ""),
        kpiHtml("Columnas", perfil.columnas_total, "totales", ""),
        kpiHtml("Nulos", totalNulos.toLocaleString("es-CL"), pctNulos + "% celdas", totalNulos > 0 ? "warn" : "ok"),
        kpiHtml("Duplicados", perfil.duplicados_exactos, perfil.duplicados_exactos > 0 ? "revisar" : "ninguno", perfil.duplicados_exactos > 0 ? "warn" : "ok"),
        kpiHtml("Discordantes", perfil.grupos_predictores_discordantes, perfil.grupos_predictores_discordantes > 0 ? "riesgo fuga" : "sin conflicto", perfil.grupos_predictores_discordantes > 0 ? "warn" : "ok"),
      ].join("");

      renderizarTablaColumnas(perfil.columnas, $("filtro-columnas").value);
      renderizarTablaMuestra(perfil.muestra_filas || [], "thead-muestra", "tbody-muestra");
    }

    function renderizarTablaColumnas(columnas, filtroTexto = "") {
      const q = (filtroTexto || "").trim().toLowerCase();
      const filtradas = q
        ? columnas.filter(c => c.nombre.toLowerCase().includes(q) || c.tipo_logico.toLowerCase().includes(q))
        : columnas;

      $("tabla-columnas").innerHTML = filtradas.map(c => {
        const badgeClass =
          c.tipo_logico === "objetivo" ? "primary" :
          c.tipo_logico === "posible_identificador" ? "warn" : "";
        const rango = c.minimo !== null && c.minimo !== undefined
          ? `${c.minimo} · ${c.mediana} · ${c.maximo}`
          : "—";
        const senales = [];
        if (c.tipo_logico === "objetivo") senales.push("<span class='badge primary'>Objetivo</span>");
        if (c.tipo_logico === "posible_identificador") senales.push("<span class='badge warn'>ID</span>");
        if (c.valores_fuera_de_dominio > 0) senales.push("<span class='badge warn'>" + c.valores_fuera_de_dominio + " dominio</span>");
        if (c.distintos > 12 && (c.tipo_logico === "categorica" || c.tipo_logico === "categorica_codificada")) {
          senales.push("<span class='badge'>Alta card.</span>");
        }
        const pct = Math.min(100, Math.max(0, Number(c.nulos_pct || 0)));
        return "<tr>" +
          "<td class='mono'><strong>" + esc(c.nombre) + "</strong></td>" +
          "<td><span class='badge " + badgeClass + "'>" + esc(c.tipo_logico) + "</span></td>" +
          "<td><div class='null-meter'><div class='meter-track'><div class='meter-fill " + (c.nulos > 0 ? "warn" : "") + "' style='width:" + pct + "%'></div></div><span class='num' style='font-size:11.5px;min-width:58px;'>" + c.nulos + " (" + Number(c.nulos_pct).toFixed(1) + "%)</span></div></td>" +
          "<td class='num'>" + c.distintos + "</td>" +
          "<td class='num mono'>" + esc(rango) + "</td>" +
          "<td>" + (senales.length ? senales.join(" ") : "<span style='color:var(--muted);'>—</span>") + "</td>" +
        "</tr>";
      }).join("");
    }

    function renderizarTablaMuestra(filas, theadId, tbodyId) {
      if (!filas.length) {
        $(theadId).innerHTML = "";
        $(tbodyId).innerHTML = "<tr><td style='color:var(--muted);'>Sin filas.</td></tr>";
        return;
      }
      const cols = Object.keys(filas[0]);
      $(theadId).innerHTML = "<tr>" + cols.map(c => "<th class='mono'>" + esc(c) + "</th>").join("") + "</tr>";
      $(tbodyId).innerHTML = filas.map(fila =>
        "<tr>" + cols.map(c => {
          const val = fila[c];
          if (val === null || val === undefined || val === "") {
            return "<td class='null-cell'>null</td>";
          }
          return "<td class='mono'>" + esc(val) + "</td>";
        }).join("") + "</tr>"
      ).join("");
    }

    function renderizarPaso2(perfil) {
      const obj = perfil.objetivo;
      const sel = $("select-objetivo");
      sel.innerHTML = perfil.columnas.map(c => {
        const descTipo = c.nombre === obj.columna ? obj.tipo_tarea : c.tipo_logico;
        const seleccionado = c.nombre === obj.columna ? " selected" : "";
        return "<option value='" + esc(c.nombre) + "'" + seleccionado + ">" +
          esc(c.nombre) + " · " + esc(descTipo) + " (" + c.distintos + ")</option>";
      }).join("");

      const esBinaria = obj.tipo_tarea === "clasificacion_binaria";
      const badgeTipo = esBinaria
        ? "<span class='badge ok'>Clasificación binaria</span>"
        : "<span class='badge warn'>" + esc(obj.tipo_tarea) + "</span>";
      const badgeBalance = obj.desbalanceado
        ? "<span class='badge warn'>Desbalanceada</span>"
        : "<span class='badge'>Balanceada</span>";

      $("estado-tarea-objetivo").innerHTML =
        "<div style='display:flex;gap:6px;flex-wrap:wrap;'>" +
        badgeTipo + badgeBalance +
        "<span class='badge'>" + obj.clases_distintas + " clases · " + obj.nulos + " nulos</span></div>";

      const barra = $("barra-balance");
      const leyenda = $("leyenda-balance");
      if (obj.porcentajes && Object.keys(obj.porcentajes).length) {
        const entries = Object.entries(obj.porcentajes);
        barra.innerHTML = entries.map(([clase, pct], i) =>
          "<div class='balance-seg' style='width:" + pct + "%;background:" + COLORES_CLASE[i % COLORES_CLASE.length] + ";'></div>"
        ).join("");
        leyenda.innerHTML = entries.map(([clase, pct], i) => {
          const conteo = obj.conteos ? obj.conteos[clase] : "";
          return "<span><span class='legend-dot' style='background:" + COLORES_CLASE[i % COLORES_CLASE.length] + ";'></span><strong>" +
            esc(clase) + "</strong> " + conteo + " (" + Number(pct).toFixed(1) + "%)</span>";
        }).join("");
      } else {
        barra.innerHTML = "<div class='balance-seg' style='width:100%;background:var(--primary);'></div>";
        leyenda.innerHTML = "<span>Continua · " + esc(obj.minimo) + " a " + esc(obj.maximo) + " (med. " + esc(obj.mediana) + ")</span>";
      }

      const alertaObj = $("alerta-objetivo");
      if (!esBinaria) {
        alertaObj.textContent = "Columna detectada como '" + obj.tipo_tarea + "' (foco principal: binaria). Puedes cambiarla o continuar.";
        alertaObj.classList.remove("hidden");
      } else if (obj.nulos > 0) {
        alertaObj.textContent = obj.nulos + " nulo(s) en el objetivo; se descartarán en el ETL.";
        alertaObj.classList.remove("hidden");
      } else {
        alertaObj.classList.add("hidden");
      }

      renderizarChipsExclusion();
    }

    function renderizarChipsExclusion() {
      if (!state.perfil) return;
      const objCol = state.perfil.objetivo.columna;
      const pool = $("chips-excluir");
      pool.innerHTML = state.perfil.columnas
        .filter(c => c.nombre !== objCol)
        .map(c => {
          const excl = state.excluidas.has(c.nombre);
          const idTag = c.tipo_logico === "posible_identificador" ? "<span class='id-hint'>ID</span>" : "";
          return "<button type='button' class='col-chip " + (excl ? "excluded" : "") + "' data-col='" + esc(c.nombre) + "'>" +
            esc(c.nombre) + idTag + "</button>";
        }).join("");

      pool.querySelectorAll(".col-chip").forEach(btn => {
        btn.addEventListener("click", () => {
          const col = btn.getAttribute("data-col");
          if (state.excluidas.has(col)) state.excluidas.delete(col);
          else state.excluidas.add(col);
          renderizarChipsExclusion();
        });
      });
    }

    async function generarSugerencia() {
      if (!state.perfil) return;
      mostrarError("error-recomendar", "");
      const btn = $("btn-recomendar");
      btn.disabled = true;
      btn.textContent = "Generando...";

      const contexto = $("contexto-adicional").value.trim();
      const mensaje = contexto.length >= 3
        ? "Plan ETL y modelado considerando: " + contexto
        : "Propón un plan de ETL por columna y una estrategia de modelado.";

      const preferencias = {
        prioridad_negocio: state.prioridad,
        columnas_excluidas: Array.from(state.excluidas),
        conservar_duplicados: $("chk-conservar-dups").checked,
        excluir_identificadores: $("chk-excluir-ids").checked,
        proteger_fuga: $("chk-proteger-fuga").checked,
        agrupar_alta_cardinalidad: $("chk-alta-card").checked,
      };

      try {
        const r = await fetch("/api/recomendar", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            perfil: state.perfil,
            objetivo: state.perfil.objetivo.columna,
            mensaje,
            preferencias,
          }),
        });
        const datos = await r.json();
        if (!r.ok) {
          mostrarError("error-recomendar", extraerMensajeError(datos, "Error al generar plan."));
          return;
        }
        state.recomendacion = datos;
        state.planSugerido = datos.plan_etl.map(x => ({ ...x }));
        state.planEditable = datos.plan_etl.map(x => ({ ...x }));
        state.etlPreview = null;
        state.etlEjecucion = null;

        $("chk-etl-dedup").checked = !$("chk-conservar-dups").checked;

        renderizarPaso3(datos);
        mostrarSeccion("sec-paso-3");
        $("sec-paso-4").classList.add("hidden");
        actualizarStepper(3);
        $("sec-paso-3").scrollIntoView({ behavior: "smooth", block: "start" });
      } catch {
        mostrarError("error-recomendar", "No se pudo contactar a la API.");
      } finally {
        btn.disabled = false;
        btn.textContent = "Generar sugerencia";
      }
    }

    function renderizarPaso3(rec) {
      const est = rec.estrategia_modelado;
      $("lista-diagnostico").innerHTML = [
        "<span class='badge primary'>Objetivo: " + esc(rec.objetivo) + "</span>",
        "<span class='badge'>" + esc(est.tipo_tarea) + "</span>",
        "<span class='badge'>" + rec.plan_etl.filter(p => p.operacion !== "conservar").length + " cols con transformación</span>",
        state.excluidas.size ? "<span class='badge warn'>" + state.excluidas.size + " excluidas</span>" : "",
      ].filter(Boolean).join("");

      renderizarTablaPlanEditable();

      // Tarjetas de modelos con icono, color distinto y explicación sutil
      $("grid-modelos").innerHTML = est.modelos_candidatos.map(raw => {
        const info = describirModelo(raw);
        return "<div class='model-card' data-tone='" + info.tone + "'>" +
          "<div class='model-card-head'>" +
            "<div class='model-icon'>" + info.icon + "</div>" +
            "<div class='model-title-wrap'>" +
              "<div class='model-name'>" + esc(info.nombre) + "</div>" +
              "<div class='model-tag'>" + esc(info.tag) + "</div>" +
            "</div>" +
          "</div>" +
          "<p class='model-why'>" + esc(info.why) + "</p>" +
        "</div>";
      }).join("");

      $("grid-estrategia").innerHTML =
        "<div class='meta-box'><h4>Validación y fuga</h4><p>" + esc(est.particion) + "</p></div>" +
        "<div class='meta-box'><h4>Métricas clave</h4><ul>" + est.metricas_primarias.map(m => "<li>" + esc(m) + "</li>").join("") + "</ul></div>" +
        "<div class='meta-box'><h4>Riesgos detectados</h4><ul>" + est.advertencias.map(a => "<li>" + esc(a) + "</li>").join("") + "</ul></div>";

      $("strip-fuentes").innerHTML =
        "<strong>Fuentes:</strong> " +
        rec.fuentes.map(f => "<span class='badge primary mono'>" + esc(f) + "</span>").join("") +
        "<span style='margin-left:auto;'>" + esc(rec.modelo_usado) + " · <span class='mono'>" + esc(rec.trace_id.slice(0, 8)) + "</span></span>";
    }

    function renderizarTablaPlanEditable() {
      const objCol = state.perfil.objetivo.columna;
      const mapaPerfil = Object.fromEntries(state.perfil.columnas.map(c => [c.nombre, c]));
      const mapaSug = Object.fromEntries(state.planSugerido.map(p => [p.columna, p.operacion]));

      $("tabla-plan-etl").innerHTML = state.planEditable.map((item, idx) => {
        const meta = mapaPerfil[item.columna] || {};
        const esObjetivo = item.columna === objCol;
        const modificado = mapaSug[item.columna] !== item.operacion;

        let controlHtml;
        if (esObjetivo) {
          controlHtml = "<span class='badge primary'>Objetivo</span>";
        } else {
          const opts = OPERACIONES_CATALOGO.map(o =>
            "<option value='" + o.val + "'" + (o.val === item.operacion ? " selected" : "") + ">" + esc(o.label) + "</option>"
          ).join("");
          controlHtml = "<div style='display:flex;align-items:center;gap:6px;'>" +
            "<select class='op-select " + (modificado ? "modified" : "") + "' data-plan-idx='" + idx + "'>" + opts + "</select>" +
            (modificado ? "<span class='badge primary'>Editado</span>" : "") +
          "</div>";
        }

        return "<tr>" +
          "<td class='mono'><strong>" + esc(item.columna) + "</strong></td>" +
          "<td><span class='badge'>" + esc(meta.tipo_logico || "") + "</span> <span style='font-size:11.5px;color:var(--muted);'>" + (meta.nulos || 0) + " nulos</span></td>" +
          "<td>" + controlHtml + "</td>" +
          "<td class='motivo-cell'>" + esc(item.motivo) + "</td>" +
        "</tr>";
      }).join("");

      $("tabla-plan-etl").querySelectorAll("select[data-plan-idx]").forEach(sel => {
        sel.addEventListener("change", () => {
          const idx = Number(sel.getAttribute("data-plan-idx"));
          state.planEditable[idx].operacion = sel.value;
          renderizarTablaPlanEditable();
        });
      });
    }

    function construirPayloadPlanETL(aprobacionExplicita = false) {
      return JSON.stringify({
        objetivo: state.perfil.objetivo.columna,
        operaciones: state.planEditable.map(p => ({ columna: p.columna, operacion: p.operacion })),
        eliminar_duplicados_exactos: $("chk-etl-dedup").checked,
        eliminar_objetivo_nulo: $("chk-etl-obj-nulo").checked,
        aprobacion_explicita: aprobacionExplicita,
      });
    }

    async function previsualizarETL() {
      if (!state.perfil || !state.planEditable.length) return;
      mostrarError("error-etl-preview", "");
      mostrarError("error-etl-exec", "");
      const btn = $("btn-previsualizar-etl");
      btn.disabled = true;
      btn.textContent = "Calculando...";

      const fd = construirFormDataFuente();
      fd.append("plan_json", construirPayloadPlanETL(false));

      try {
        const r = await fetch("/api/etl/previsualizar", { method: "POST", body: fd });
        const datos = await r.json();
        if (!r.ok) {
          mostrarError("error-etl-preview", extraerMensajeError(datos, "Error al previsualizar ETL."));
          return;
        }
        state.etlPreview = datos;
        state.etlEjecucion = null;
        renderizarPaso4(datos);
        mostrarSeccion("sec-paso-4");
        $("bloque-descargas").classList.add("hidden");
        $("chk-aprobar-etl").checked = false;
        $("btn-ejecutar-etl").disabled = true;
        actualizarStepper(4);
        $("sec-paso-4").scrollIntoView({ behavior: "smooth", block: "start" });
      } catch {
        mostrarError("error-etl-preview", "No se pudo contactar a la API.");
      } finally {
        btn.disabled = false;
        btn.textContent = "Previsualizar ETL";
      }
    }

    function renderizarPaso4(prev) {
      $("diff-etl").innerHTML = [
        kpiHtml("Filas", prev.filas_antes + " → " + prev.filas_despues, prev.duplicados_eliminados + " dup · " + prev.filas_objetivo_nulo_eliminadas + " sin obj", ""),
        kpiHtml("Columnas", prev.columnas_antes + " → " + prev.columnas_despues, "transformadas", ""),
        kpiHtml("Nulos", prev.nulos_antes + " → " + prev.nulos_despues, prev.nulos_despues === 0 ? "limpio" : "revisar", prev.nulos_despues === 0 ? "ok" : "warn"),
      ].join("");

      $("alertas-etl").innerHTML = (prev.advertencias || []).map(a =>
        "<div class='alert warn' style='margin-top:6px;'>" + esc(a) + "</div>"
      ).join("");

      $("etl-sha").textContent = "SHA-256 " + prev.sha256_resultado.slice(0, 12);
      renderizarTablaMuestra(prev.muestra_filas || [], "thead-etl-muestra", "tbody-etl-muestra");

      $("tbody-etl-ops").innerHTML = prev.operaciones_aplicadas.map(op =>
        "<tr>" +
          "<td class='mono'><strong>" + esc(op.columna) + "</strong></td>" +
          "<td><span class='badge primary mono'>" + esc(op.operacion) + "</span></td>" +
          "<td class='num'>" + op.nulos_corregidos + "</td>" +
          "<td class='motivo-cell'>" + esc(op.detalle) + "</td>" +
        "</tr>"
      ).join("");
    }

    async function ejecutarETL() {
      if (!$("chk-aprobar-etl").checked) return;
      mostrarError("error-etl-exec", "");
      const btn = $("btn-ejecutar-etl");
      btn.disabled = true;
      btn.textContent = "Generando...";

      const fd = construirFormDataFuente();
      fd.append("plan_json", construirPayloadPlanETL(true));

      try {
        const r = await fetch("/api/etl/ejecutar", { method: "POST", body: fd });
        const datos = await r.json();
        if (!r.ok) {
          mostrarError("error-etl-exec", extraerMensajeError(datos, "Error al ejecutar ETL."));
          return;
        }
        state.etlEjecucion = datos;
        $("resumen-descarga").textContent =
          datos.nombre_archivo_limpio + " (" + datos.filas_despues + " × " + datos.columnas_despues + ")";
        $("preview-script").textContent = datos.script_python;
        mostrarSeccion("bloque-descargas");
      } catch {
        mostrarError("error-etl-exec", "No se pudo contactar a la API.");
      } finally {
        btn.disabled = !$("chk-aprobar-etl").checked;
        btn.textContent = "Ejecutar y descargar";
      }
    }

    function descargarTexto(contenido, nombreArchivo, tipoMime) {
      const blob = new Blob([contenido], { type: tipoMime });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = nombreArchivo;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    }

    function toggleDrawer(abrir) {
      $("drawer-backdrop").classList.toggle("open", abrir);
      $("rag-drawer").classList.toggle("open", abrir);
      if (abrir) setTimeout(() => $("pregunta-rag").focus(), 180);
    }

    async function consultarRag() {
      mostrarError("error-rag", "");
      const pregunta = $("pregunta-rag").value.trim();
      if (pregunta.length < 3) {
        mostrarError("error-rag", "Escribe al menos 3 caracteres.");
        return;
      }
      const btn = $("btn-preguntar");
      btn.disabled = true;
      btn.textContent = "Consultando...";
      try {
        const r = await fetch("/preguntar?texto=" + encodeURIComponent(pregunta));
        const datos = await r.json();
        if (!r.ok) {
          mostrarError("error-rag", extraerMensajeError(datos, "Error al consultar."));
          return;
        }
        $("texto-rag").textContent = datos.respuesta;
        $("fuentes-rag").innerHTML = datos.fuentes.length
          ? datos.fuentes.map(f => "<span class='badge primary mono'>" + esc(f) + "</span>").join("")
          : "<span class='badge warn'>Sin respaldo (abstención)</span>";
        $("meta-rag").innerHTML =
          "<span>" + esc(datos.modelo_usado) + "</span>" +
          "<span class='mono'>" + esc(datos.trace_id.slice(0, 8)) + "</span>";
        $("respuesta-rag").classList.remove("hidden");
      } catch {
        mostrarError("error-rag", "No se pudo contactar a la API.");
      } finally {
        btn.disabled = false;
        btn.textContent = "Consultar";
      }
    }

    // Bindings
    const dropzone = $("dropzone");
    const fileInput = $("archivo-csv");

    function manejarArchivoSeleccionado(file) {
      if (!file) return;
      state.fuenteTipo = "archivo";
      state.archivoFile = file;
      state.datasetIdCatalogo = null;
      const kb = (file.size / 1024).toFixed(1);
      $("archivo-seleccionado").textContent = file.name + " · " + kb + " KB";
      $("archivo-seleccionado").classList.remove("hidden");
      cargarYPerfilar();
    }

    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fileInput.click(); } });
    fileInput.addEventListener("change", () => manejarArchivoSeleccionado(fileInput.files[0]));
    dropzone.addEventListener("dragover", (e) => { e.preventDefault(); dropzone.classList.add("dragover"); });
    dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
      if (e.dataTransfer.files && e.dataTransfer.files[0]) manejarArchivoSeleccionado(e.dataTransfer.files[0]);
    });

    function cargarDemo(idCatalogo, etiqueta) {
      state.fuenteTipo = "catalogo";
      state.archivoFile = null;
      state.datasetIdCatalogo = idCatalogo;
      $("archivo-seleccionado").textContent = etiqueta;
      $("archivo-seleccionado").classList.remove("hidden");
      cargarYPerfilar();
    }

    $("btn-demo-iranian").addEventListener("click", () => cargarDemo("iranian_churn", "Iranian Churn (UCI)"));
    $("btn-demo-saas").addEventListener("click", () => cargarDemo("saas_churn_sucio", "SaaS Churn Sucio"));

    document.querySelectorAll("[data-tab]").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-tab]").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        const target = btn.getAttribute("data-tab");
        $("tab-columnas").classList.toggle("hidden", target !== "tab-columnas");
        $("tab-muestra").classList.toggle("hidden", target !== "tab-muestra");
        $("filtro-columnas").classList.toggle("hidden", target !== "tab-columnas");
      });
    });

    $("filtro-columnas").addEventListener("input", () => {
      if (state.perfil) renderizarTablaColumnas(state.perfil.columnas, $("filtro-columnas").value);
    });

    document.querySelectorAll("[data-etltab]").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-etltab]").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        const target = btn.getAttribute("data-etltab");
        $("etl-tab-muestra").classList.toggle("hidden", target !== "etl-tab-muestra");
        $("etl-tab-ops").classList.toggle("hidden", target !== "etl-tab-ops");
      });
    });

    $("select-objetivo").addEventListener("change", () => {
      cargarYPerfilar({ objetivo: $("select-objetivo").value, mantenerPaso: true });
    });

    document.querySelectorAll("#selector-prioridad .priority-opt").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("#selector-prioridad .priority-opt").forEach(b => b.classList.remove("selected"));
        btn.classList.add("selected");
        state.prioridad = btn.getAttribute("data-prio");
      });
    });

    $("chk-excluir-ids").addEventListener("change", () => {
      if (!state.perfil) return;
      const activo = $("chk-excluir-ids").checked;
      state.perfil.columnas.forEach(c => {
        if (c.tipo_logico === "posible_identificador") {
          if (activo) state.excluidas.add(c.nombre);
          else state.excluidas.delete(c.nombre);
        }
      });
      renderizarChipsExclusion();
    });

    document.querySelectorAll("nav.stepper .step-pill").forEach(btn => {
      btn.addEventListener("click", () => {
        const el = $(btn.getAttribute("data-target"));
        if (el && !el.classList.contains("hidden")) el.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    });

    $("btn-recomendar").addEventListener("click", generarSugerencia);
    $("btn-restaurar-plan").addEventListener("click", () => {
      state.planEditable = state.planSugerido.map(x => ({ ...x }));
      renderizarTablaPlanEditable();
    });
    $("btn-previsualizar-etl").addEventListener("click", previsualizarETL);
    $("chk-aprobar-etl").addEventListener("change", () => {
      $("btn-ejecutar-etl").disabled = !$("chk-aprobar-etl").checked;
    });
    $("btn-ejecutar-etl").addEventListener("click", ejecutarETL);

    $("btn-descargar-csv").addEventListener("click", () => {
      if (state.etlEjecucion) descargarTexto(state.etlEjecucion.csv_limpio, state.etlEjecucion.nombre_archivo_limpio, "text/csv;charset=utf-8");
    });
    $("btn-descargar-py").addEventListener("click", () => {
      if (state.etlEjecucion) descargarTexto(state.etlEjecucion.script_python, state.etlEjecucion.nombre_script, "text/x-python;charset=utf-8");
    });
    $("btn-copiar-py").addEventListener("click", async () => {
      if (!state.etlEjecucion) return;
      try {
        await navigator.clipboard.writeText(state.etlEjecucion.script_python);
        $("btn-copiar-py").textContent = "Copiado";
        setTimeout(() => { $("btn-copiar-py").textContent = "Copiar"; }, 1600);
      } catch {}
    });

    $("btn-tema").addEventListener("click", alternarTema);
    $("btn-abrir-rag").addEventListener("click", () => toggleDrawer(true));
    $("btn-cerrar-rag").addEventListener("click", () => toggleDrawer(false));
    $("drawer-backdrop").addEventListener("click", () => toggleDrawer(false));
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") toggleDrawer(false); });
    $("btn-preguntar").addEventListener("click", consultarRag);
    document.querySelectorAll(".prompt-chip").forEach(btn => {
      btn.addEventListener("click", () => {
        $("pregunta-rag").value = btn.getAttribute("data-q");
        consultarRag();
      });
    });

    actualizarIconoTema();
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


async def _proxy_etl(
    endpoint: str,
    plan_json: str,
    archivo: UploadFile | None,
    dataset_id: str | None,
) -> JSONResponse:
    datos_form: dict[str, str] = {"plan_json": plan_json}
    if dataset_id:
        datos_form["dataset_id"] = dataset_id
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
        with httpx2.Client(timeout=30) as cliente:
            r = cliente.post(
                f"{_api_url()}{endpoint}",
                data=datos_form,
                files=archivos,
            )
        return _responder_httpx(r)
    except httpx2.HTTPError:
        return _error_api_no_disponible()


@app.post("/api/etl/previsualizar")
async def proxy_etl_previsualizar(
    plan_json: Annotated[str, Form()],
    archivo: Annotated[UploadFile | None, File()] = None,
    dataset_id: Annotated[str | None, Form()] = None,
) -> JSONResponse:
    return await _proxy_etl("/etl/previsualizar", plan_json, archivo, dataset_id)


@app.post("/api/etl/ejecutar")
async def proxy_etl_ejecutar(
    plan_json: Annotated[str, Form()],
    archivo: Annotated[UploadFile | None, File()] = None,
    dataset_id: Annotated[str | None, Form()] = None,
) -> JSONResponse:
    return await _proxy_etl("/etl/ejecutar", plan_json, archivo, dataset_id)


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
