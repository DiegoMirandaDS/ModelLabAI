"""Lógica de negocio del servicio ModelLab AI (sin dependencias HTTP)."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import time
import unicodedata
from uuid import uuid4
from typing import Any

from servicio import cadena as cadena_rag
from servicio import config, observabilidad
from servicio.errores import ErrorValidacionNegocio, ServicioNoDisponibleError
from servicio.respaldo import ModeloRespaldo, respaldo_habilitado
from src.datos import CONTEXTO as CONTEXTO_IRANIAN, CSV as CSV_IRANIAN, FUENTE as FUENTE_IRANIAN
from src.ejecutor_etl import aplicar_plan_etl
from src.perfilador_generico import cargar_csv_generico, perfilar_csv_bytes, perfilar_iranian_churn

RAIZ = Path(__file__).resolve().parents[1]
DIR_CORPUS = RAIZ / "docs" / "rag"
TRAZAS_POR_DEFECTO = RAIZ / "salidas" / "api" / "trazas_api.jsonl"
CSV_SAAS_DEMO = RAIZ / "data" / "ejemplos" / "saas_churn_sucio.csv"

STOPWORDS_ES = {
    "a", "al", "algo", "ante", "asi", "como", "con", "contra", "cual", "cuales",
    "cuando", "de", "del", "desde", "donde", "el", "ella", "en", "entre", "es",
    "esa", "ese", "eso", "esta", "este", "esto", "fue", "ha", "hace", "hacer",
    "hay", "la", "las", "le", "les", "lo", "los", "mas", "me", "mi", "no", "o",
    "para", "pero", "por", "porque", "que", "se", "si", "sin", "sobre", "son",
    "su", "sus", "te", "tiene", "un", "una", "unas", "uno", "unos", "y", "ya",
}

CATALOGO_DATASETS: dict[str, dict[str, Any]] = {
    "iranian_churn": {
        "dataset_id": "iranian_churn",
        "nombre": "Iranian Churn (UCI)",
        "fuente": FUENTE_IRANIAN,
        "objetivo_por_defecto": "Churn",
        "filas": 3150,
        "columnas_total": 14,
        "descripcion": (
            "Dataset público de telecomunicaciones (3.150 registros y 14 columnas) "
            "para clasificación binaria de abandono de clientes."
        ),
    },
}
if CSV_SAAS_DEMO.exists():
    CATALOGO_DATASETS["saas_churn_sucio"] = {
        "dataset_id": "saas_churn_sucio",
        "nombre": "SaaS Churn Sucio (Demo sintético)",
        "fuente": "data/ejemplos/saas_churn_sucio.csv (sintético reproducible, semilla 42)",
        "objetivo_por_defecto": "churned",
        "filas": 448,
        "columnas_total": 11,
        "descripcion": (
            "Dataset sintético de suscripciones SaaS con nulos, identificador único, "
            "alta cardinalidad, duplicados exactos y grupos discordantes para probar ETL."
        ),
    }

_corpus_cache: list[dict[str, Any]] | None = None


def modo_modelo() -> str:
    valor = os.environ.get("MODELO", "simulado").strip().lower()
    return "real" if valor == "real" else "simulado"


def _validar_modo_real() -> str:
    clave = os.environ.get("GEMINI_API_KEY", "").strip()
    if not clave:
        raise ServicioNoDisponibleError(
            "El modo MODELO=real requiere configurar GEMINI_API_KEY en el entorno."
        )
    return os.environ.get("GEMINI_MODEL", "gemini-2.5-flash-lite").strip() or "gemini-2.5-flash-lite"


def _normalizar_texto(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    plano = "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9_]+", " ", plano).strip()


def _tokens(texto: str) -> set[str]:
    return {
        tok
        for tok in _normalizar_texto(texto).split()
        if (len(tok) >= 3 or tok.isdigit()) and tok not in STOPWORDS_ES
    }


def cargar_corpus_local(directorio: Path = DIR_CORPUS) -> list[dict[str, Any]]:
    """Lee las secciones Markdown reales de docs/rag/ de forma perezosa."""
    global _corpus_cache
    if _corpus_cache is not None and directorio == DIR_CORPUS:
        return _corpus_cache

    secciones: list[dict[str, Any]] = []
    if directorio.exists():
        for archivo in sorted(directorio.glob("*.md")):
            texto = archivo.read_text(encoding="utf-8")
            bloques = re.split(r"(?m)^## ", texto)
            for bloque in bloques[1:]:
                encabezado, _, cuerpo = bloque.partition("\n")
                m = re.search(r"\{#([\w-]+)\}", encabezado)
                ancla = m.group(1) if m else "general"
                titulo = re.sub(r"\s*\{#[\w-]+\}", "", encabezado).strip()
                cuerpo_limpio = re.sub(r"(?m)^Fuentes?:.*$", "", cuerpo).strip()
                referencia = f"{archivo.name}#{ancla}"
                secciones.append(
                    {
                        "archivo": archivo.name,
                        "ancla": ancla,
                        "referencia": referencia,
                        "titulo": titulo,
                        "texto": cuerpo_limpio,
                        "tokens": _tokens(f"{archivo.stem} {titulo} {cuerpo_limpio}"),
                    }
                )
    if directorio == DIR_CORPUS:
        _corpus_cache = secciones
    return secciones


def _registrar_traza(
    operacion: str,
    trace_id: str,
    modelo: str,
    entrada_len: int,
    fuentes_count: int,
    inicio: float,
    estado: str = "ok",
) -> None:
    """Guarda únicamente metadatos y conteos; nunca texto crudo ni claves."""
    ruta = Path(os.environ.get("API_TRAZAS_PATH", str(TRAZAS_POR_DEFECTO)))
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        evento = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "trace_id": trace_id,
            "operacion": operacion,
            "modelo": modelo,
            "entrada_len": int(entrada_len),
            "fuentes_count": int(fuentes_count),
            "latencia_ms": round((time.perf_counter() - inicio) * 1000, 2),
            "estado": estado,
        }
        with ruta.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(evento, ensure_ascii=False) + "\n")
    except OSError:
        pass


def listar_datasets() -> list[str]:
    return sorted(CATALOGO_DATASETS.keys())


def obtener_dataset(dataset_id: str) -> dict[str, Any] | None:
    return CATALOGO_DATASETS.get(dataset_id)


def _cargar_tabla_fuente(
    contenido_csv: bytes | None = None,
    nombre_archivo: str | None = None,
    dataset_id: str | None = None,
) -> tuple[Any, str]:
    """Carga un DataFrame desde bytes CSV subidos o desde el catálogo local."""
    if contenido_csv is not None:
        nombre = nombre_archivo or "dataset.csv"
        tabla = cargar_csv_generico(contenido_csv, nombre_archivo=nombre)
        ident = nombre.rsplit(".", 1)[0].strip().lower() or "csv_usuario"
        return tabla, ident
    if dataset_id:
        if dataset_id not in CATALOGO_DATASETS:
            raise KeyError(dataset_id)
        if dataset_id == "iranian_churn":
            return cargar_csv_generico(CSV_IRANIAN.read_bytes(), nombre_archivo="iranian_churn.csv"), "iranian_churn"
        if dataset_id == "saas_churn_sucio":
            return cargar_csv_generico(CSV_SAAS_DEMO.read_bytes(), nombre_archivo="saas_churn_sucio.csv"), "saas_churn_sucio"
    raise ErrorValidacionNegocio(
        "archivo",
        "Debes adjuntar un archivo .csv o indicar un dataset_id válido del catálogo.",
    )


def perfilar_dataset(
    contenido_csv: bytes | None = None,
    nombre_archivo: str | None = None,
    dataset_id: str | None = None,
    objetivo: str | None = None,
) -> dict[str, Any]:
    """Perfila un CSV subido o un dataset precargado del catálogo."""
    if contenido_csv is not None:
        return perfilar_csv_bytes(
            contenido=contenido_csv,
            nombre_archivo=nombre_archivo or "dataset.csv",
            objetivo=objetivo,
        )
    if dataset_id:
        if dataset_id not in CATALOGO_DATASETS:
            raise KeyError(dataset_id)
        if dataset_id == "iranian_churn":
            return perfilar_iranian_churn(objetivo=objetivo)
        if dataset_id == "saas_churn_sucio":
            return perfilar_csv_bytes(
                contenido=CSV_SAAS_DEMO.read_bytes(),
                nombre_archivo="saas_churn_sucio.csv",
                objetivo=objetivo,
            )
    raise ErrorValidacionNegocio(
        "archivo",
        "Debes adjuntar un archivo .csv o indicar un dataset_id válido del catálogo.",
    )


def recuperar_secciones_locales(consulta: str, k: int = 3) -> list[dict[str, Any]]:
    """Recuperación léxica determinista sobre docs/rag/ para modo simulado."""
    tokens_q = _tokens(consulta)
    if not tokens_q:
        return []

    candidatos: list[tuple[float, dict[str, Any]]] = []
    for sec in cargar_corpus_local():
        solapamiento = tokens_q & sec["tokens"]
        if not solapamiento:
            continue
        titulo_tokens = _tokens(f"{sec['archivo']} {sec['titulo']}")
        bonus_titulo = len(tokens_q & titulo_tokens) * 0.5
        puntaje = len(solapamiento) + bonus_titulo
        # Exige al menos 2 coincidencias significativas o 1 coincidencia directa en título/archivo
        if len(solapamiento) >= 2 or (len(solapamiento) == 1 and bonus_titulo > 0):
            candidatos.append((puntaje, sec))

    candidatos.sort(key=lambda item: (-item[0], item[1]["referencia"]))
    return [sec for _, sec in candidatos[:k]]


def _construir_plan_etl_desde_perfil(
    perfil: dict[str, Any],
    preferencias: dict[str, Any] | None = None,
) -> list[dict[str, str]]:
    objetivo = perfil["objetivo"]["columna"]
    filas = max(int(perfil.get("filas", 0)), 1)
    prefs = preferencias or {}
    excluidas = set(prefs.get("columnas_excluidas") or [])
    excluir_ids = bool(prefs.get("excluir_identificadores", False))
    agrupar_alta_card = bool(prefs.get("agrupar_alta_cardinalidad", True))
    proteger_fuga = bool(prefs.get("proteger_fuga", True))
    sufijo_fuga = " ajustado exclusivamente sobre la partición de entrenamiento." if proteger_fuga else "."
    plan: list[dict[str, str]] = []

    for col in perfil["columnas"]:
        nombre = col["nombre"]
        tipo_logico = col.get("tipo_logico", "numerica")
        nulos = int(col.get("nulos", 0))
        distintos = int(col.get("distintos", 0))
        fuera_dom = int(col.get("valores_fuera_de_dominio") or 0)

        if nombre == objetivo:
            op, motivo = "conservar", "Columna objetivo del problema; se preservan sus etiquetas originales."
        elif nombre in excluidas:
            op = "eliminar"
            motivo = (
                "Excluida manualmente por el usuario como predictor "
                "(prevención de fuga o irrelevancia para el problema)."
            )
        elif fuera_dom > 0:
            op = "revisar"
            motivo = (
                f"Se detectaron {fuera_dom} valor(es) fuera del dominio documentado; "
                "se conservan para revisión sin recortar ni descartar a ciegas."
            )
        elif tipo_logico == "posible_identificador":
            if excluir_ids:
                op = "eliminar"
                motivo = (
                    f"Identificador de alta unicidad ({distintos}/{filas}); "
                    "se propone excluir como predictor para evitar memorización o fuga."
                )
            else:
                op = "revisar_identificador"
                motivo = (
                    f"Cardinalidad única ({distintos}/{filas}); evaluar exclusión como predictor "
                    "para evitar memorización o fuga de información."
                )
        elif nulos > 0:
            if tipo_logico in ("numerica",):
                op = "imputar_mediana"
                motivo = (
                    f"Contiene {nulos} valor(es) nulos; imputar con mediana{sufijo_fuga}"
                )
            else:
                op = "imputar_moda"
                motivo = (
                    f"Contiene {nulos} valor(es) nulos en variable discreta/categórica; "
                    "imputar con la moda de entrenamiento y conservar categoría explícita para no vistas."
                )
        elif tipo_logico in ("categorica", "categorica_codificada"):
            if distintos <= 12 or not agrupar_alta_card:
                op = "codificar_indicadores"
                motivo = (
                    f"Variable categórica con {distintos} categorías; aplicar one-hot encoding"
                    f"{sufijo_fuga}"
                )
            else:
                op = "codificar_frecuencia"
                motivo = (
                    f"Variable categórica de alta cardinalidad ({distintos} categorías); "
                    "agrupar categorías poco frecuentes o usar codificación ordinal/frecuencia en entrenamiento."
                )
        else:
            op = "conservar"
            motivo = "Sin nulos ni discrepancias de dominio; se mantienen tipo y valores observados."

        plan.append({"columna": nombre, "operacion": op, "motivo": motivo})
    return plan


def _construir_estrategia_desde_perfil(
    perfil: dict[str, Any],
    preferencias: dict[str, Any] | None = None,
) -> dict[str, Any]:
    obj = perfil["objetivo"]
    tipo_tarea = obj.get("tipo_tarea", "clasificacion_binaria")
    desbalanceado = bool(obj.get("desbalanceado", False))
    duplicados = int(perfil.get("duplicados_exactos", 0))
    discordantes = int(perfil.get("grupos_predictores_discordantes", 0))
    prefs = preferencias or {}
    prioridad = str(prefs.get("prioridad_negocio") or "")
    conservar_dups = bool(prefs.get("conservar_duplicados", True))

    advertencias: list[str] = []
    if duplicados > 0:
        if conservar_dups:
            advertencias.append(
                f"Se observaron {duplicados} filas duplicadas exactas; no eliminarlas sin verificar identidad."
            )
        else:
            advertencias.append(
                f"El usuario eligió deduplicar {duplicados} filas exactas durante el ETL; documentar el impacto sobre la prevalencia."
            )
    if discordantes > 0:
        advertencias.append(
            f"Hay {discordantes} grupos con predictores idénticos y etiquetas discordantes; "
            "mantener cada grupo en una sola partición para evitar fuga."
        )
    if obj.get("nulos", 0) > 0:
        advertencias.append(
            f"La columna objetivo tiene {obj['nulos']} valores nulos; excluirlos del entrenamiento supervisado."
        )
    if perfil.get("dataset_id") == "iranian_churn":
        advertencias.append(CONTEXTO_IRANIAN["limite_temporal"] + ".")
    else:
        advertencias.append(
            "Verificar si existen fechas o identificadores de cliente externos para validar corte temporal o por entidad."
        )

    particion = (
        "Partición agrupada por huella de predictores (excluyendo el objetivo) para evitar fuga "
        "y ajuste de imputación/codificación solo sobre entrenamiento."
        if (duplicados > 0 or discordantes > 0)
        else "Validación cruzada estratificada (o k-fold) ajustando todas las transformaciones solo en entrenamiento."
    )

    if tipo_tarea == "clasificacion_binaria":
        if prioridad == "interpretabilidad":
            modelos = [
                "Regresión Logística regularizada (class_weight='balanced') con coeficientes interpretables",
                "Árbol de Decisión de profundidad acotada para reglas explicables a negocio",
                "HistGradientBoosting / LightGBM únicamente como techo de referencia (benchmark)",
            ]
        else:
            modelos = [
                "Baseline: predictor mayoritario + Regresión Logística con class_weight='balanced'",
                "Árboles impulsados (LightGBM / HistGradientBoosting / XGBoost) para relaciones no lineales",
                "Random Forest balanceado como contraste robusto ante escalas distintas",
            ]

        if prioridad == "recall":
            metricas = [
                "Recall de la clase positiva y ajuste de umbral de decisión sobre validación",
                "PR-AUC (Average Precision) para controlar falsos positivos al subir recall",
                "Matriz de confusión (FN vs FP) y Precisión operativa",
            ]
        elif prioridad == "equilibrio_f1":
            metricas = [
                "F1-score con umbral calibrado sobre validación cruzada",
                "Precisión y Recall de la clase minoritaria en equilibrio",
                "PR-AUC y ROC-AUC como referencia global",
            ]
        elif prioridad == "ranking_prauc":
            metricas = [
                "PR-AUC (Average Precision) frente a la prevalencia base",
                "Calibración de probabilidades (Brier score / curva de calibración)",
                "Recall@K / Lift en deciles superiores y ROC-AUC",
            ]
        else:
            metricas = (
                [
                    "PR-AUC (Average Precision) frente a la prevalencia",
                    "Recall y Precisión de la clase minoritaria",
                    "F1-score con umbral ajustado en validación",
                    "Matriz de confusión y ROC-AUC como contexto",
                ]
                if desbalanceado
                else [
                    "F1-score y ROC-AUC",
                    "Precisión, Recall y matriz de confusión",
                    "Accuracy como referencia complementaria",
                ]
            )
    elif tipo_tarea == "clasificacion_multiclase":
        modelos = [
            "Baseline: predictor mayoritario + Regresión Logística multinomial",
            "HistGradientBoosting / LightGBM multiclase",
            "Random Forest con ponderación por clase",
        ]
        metricas = [
            "Macro-F1 y Weighted-F1",
            "Recall por clase y matriz de confusión normalizada",
            "Log-loss multiclase si se requieren probabilidades calibradas",
        ]
    else:
        modelos = [
            "Baseline: mediana/media + Regresión Ridge/Lasso",
            "HistGradientBoostingRegressor / LightGBM Regressor",
            "RandomForestRegressor como contraste no lineal",
        ]
        metricas = [
            "MAE y RMSE en la escala original del objetivo",
            "R2 como medida complementaria de varianza explicada",
        ]

    return {
        "tipo_tarea": tipo_tarea,
        "particion": particion,
        "modelos_candidatos": modelos,
        "metricas_primarias": metricas,
        "advertencias": advertencias,
    }


def _construir_diagnostico(perfil: dict[str, Any]) -> list[str]:
    obj = perfil["objetivo"]
    nulos_cols = [c["nombre"] for c in perfil["columnas"] if int(c.get("nulos", 0)) > 0]
    anomalas = [
        f"{c['nombre']} ({c['valores_fuera_de_dominio']} fuera de dominio)"
        for c in perfil["columnas"]
        if (c.get("valores_fuera_de_dominio") or 0) > 0
    ]
    puntos = [
        f"Dimensiones observadas: {perfil['filas']} filas y {perfil['columnas_total']} columnas.",
        (
            f"Objetivo '{obj['columna']}' detectado como {obj['tipo_tarea']} "
            + ("con desbalance de clases." if obj.get("desbalanceado") else "sin desbalance severo.")
        ),
        (
            f"Valores nulos presentes en {len(nulos_cols)} columna(s): {', '.join(nulos_cols[:6])}."
            if nulos_cols
            else "No se detectaron valores nulos en las columnas evaluadas."
        ),
    ]
    if perfil.get("duplicados_exactos", 0) > 0:
        puntos.append(
            f"Se detectaron {perfil['duplicados_exactos']} duplicados exactos adicionales y "
            f"{perfil.get('grupos_predictores_discordantes', 0)} grupos con etiquetas discordantes."
        )
    if anomalas:
        puntos.append("Discrepancias de dominio detectadas: " + ", ".join(anomalas) + ".")
    return puntos


def recomendar_plan(
    dataset_id: str | None = None,
    objetivo: str | None = None,
    perfil: dict[str, Any] | None = None,
    mensaje: str = "Propón un plan de ETL por columna y una estrategia de modelado.",
    preferencias: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Genera diagnóstico, plan ETL por columna y estrategia de modelado con citas."""
    inicio = time.perf_counter()
    trace_id = str(uuid4())
    modo = modo_modelo()

    t_perf = time.perf_counter()
    if perfil is None:
        if not dataset_id:
            raise ErrorValidacionNegocio(
                "dataset_id",
                "Debes enviar 'dataset_id' del catálogo o el objeto 'perfil' calculado.",
            )
        if dataset_id not in CATALOGO_DATASETS:
            raise KeyError(dataset_id)
        perfil_uso = perfilar_dataset(dataset_id=dataset_id, objetivo=objetivo)
    else:
        if "columnas" not in perfil or "objetivo" not in perfil or "filas" not in perfil:
            raise ErrorValidacionNegocio(
                "perfil",
                "El perfil debe incluir al menos 'filas', 'columnas' y 'objetivo'.",
            )
        perfil_uso = perfil
    perfilado_ms = round((time.perf_counter() - t_perf) * 1000, 2)

    t_rec = time.perf_counter()
    consulta_rag = (
        f"preparacion etl transformaciones fuga particion metricas desbalance "
        f"{perfil_uso.get('dataset_id', '')} {mensaje}"
    )
    secciones = recuperar_secciones_locales(consulta_rag, k=3)
    fuentes = [s["referencia"] for s in secciones]
    if not fuentes:
        fuentes = ["preparacion-etl.md#transformaciones", "clasificacion-binaria.md#metricas"]
    recuperacion_ms = round((time.perf_counter() - t_rec) * 1000, 2)

    t_gen = time.perf_counter()
    diagnostico = _construir_diagnostico(perfil_uso)
    if preferencias:
        etiquetas_prioridad = {
            "recall": "Priorizar Recall (minimizar falsos negativos)",
            "equilibrio_f1": "Equilibrio Precision/Recall (F1)",
            "ranking_prauc": "Ranking y probabilidades (PR-AUC)",
            "interpretabilidad": "Máxima interpretabilidad de negocio",
        }
        prio = preferencias.get("prioridad_negocio")
        if prio in etiquetas_prioridad:
            diagnostico.append(f"Enfoque seleccionado por el usuario: {etiquetas_prioridad[prio]}.")
        excluidas = preferencias.get("columnas_excluidas") or []
        if excluidas:
            diagnostico.append(
                f"Columnas excluidas manualmente como predictores: {', '.join(excluidas)}."
            )
    plan_etl = _construir_plan_etl_desde_perfil(perfil_uso, preferencias=preferencias)
    estrategia = _construir_estrategia_desde_perfil(perfil_uso, preferencias=preferencias)
    modelo_usado = "simulado"

    if modo == "real":
        modelo_nombre = _validar_modo_real()
        from src.orquestacion import construir_cadena, crear_modelo

        cadena = construir_cadena(crear_modelo())
        salida = cadena.invoke({"perfil": perfil_uso, "mensaje": mensaje})
        resumen_llm = str(salida.get("diagnostico", "")).strip()
        if resumen_llm:
            diagnostico = [resumen_llm] + diagnostico
        modelo_usado = modelo_nombre
    generacion_ms = round((time.perf_counter() - t_gen) * 1000, 2)

    _registrar_traza(
        operacion="recomendar",
        trace_id=trace_id,
        modelo=modelo_usado,
        entrada_len=len(mensaje),
        fuentes_count=len(fuentes),
        inicio=inicio,
    )
    observabilidad.registrar_observabilidad(
        operacion="recomendar",
        trace_id=trace_id,
        pregunta=mensaje,
        modelo=modelo_usado,
        estado="ok",
        latencia_por_etapa_ms={
            "perfilado_ms": perfilado_ms,
            "recuperacion_ms": recuperacion_ms,
            "generacion_ms": generacion_ms,
            "total_ms": round((time.perf_counter() - inicio) * 1000, 2),
        },
        tokens_entrada=observabilidad.estimar_tokens(consulta_rag),
        tokens_salida=observabilidad.estimar_tokens(" ".join(diagnostico)),
        fuente_tokens=f"estimado_{modelo_usado}",
        fuentes=fuentes,
    )
    return {
        "dataset_id": str(perfil_uso.get("dataset_id", dataset_id or "csv_usuario")),
        "objetivo": str(perfil_uso["objetivo"]["columna"]),
        "diagnostico": diagnostico,
        "plan_etl": plan_etl,
        "estrategia_modelado": estrategia,
        "fuentes": fuentes,
        "modelo_usado": modelo_usado,
        "trace_id": trace_id,
    }


def responder_consulta(pregunta: str) -> dict[str, Any]:
    """Responde una pregunta técnica delegando en la cadena modular con citas o abstención."""
    inicio = time.perf_counter()
    trace_id = str(uuid4())
    metricas: dict[str, Any] = {}
    resultado = cadena_rag.ejecutar_cadena(pregunta, k=2, metricas=metricas)
    estado = "ok" if resultado["fuentes"] else "abstencion"
    _registrar_traza(
        operacion="consultas",
        trace_id=trace_id,
        modelo=resultado["modelo_usado"],
        entrada_len=len(pregunta),
        fuentes_count=len(resultado["fuentes"]),
        inicio=inicio,
        estado=estado,
    )
    observabilidad.registrar_observabilidad(
        operacion="consultas",
        trace_id=trace_id,
        pregunta=pregunta,
        modelo=resultado["modelo_usado"],
        estado=str(metricas.get("estado", estado)),
        latencia_por_etapa_ms=metricas.get(
            "latencia_por_etapa_ms",
            {"total_ms": round((time.perf_counter() - inicio) * 1000, 2)},
        ),
        tokens_entrada=int(metricas.get("tokens_entrada", 0)),
        tokens_salida=int(metricas.get("tokens_salida", 0)),
        fuente_tokens=str(metricas.get("fuente_tokens", f"estimado_{resultado['modelo_usado']}")),
        fuentes=resultado["fuentes"],
    )
    return {
        "respuesta": resultado["respuesta"],
        "fuentes": resultado["fuentes"],
        "trace_id": trace_id,
        "modelo_usado": resultado["modelo_usado"],
    }


def _parsear_plan_etl(plan_json: str) -> dict[str, Any]:
    try:
        datos = json.loads(plan_json)
    except (TypeError, ValueError):
        raise ErrorValidacionNegocio("plan_json", "El campo 'plan_json' debe ser un JSON válido.")
    if not isinstance(datos, dict):
        raise ErrorValidacionNegocio("plan_json", "El campo 'plan_json' debe ser un objeto JSON.")
    objetivo = str(datos.get("objetivo", "")).strip()
    if not objetivo:
        raise ErrorValidacionNegocio("objetivo", "Debes especificar la columna 'objetivo' en el plan ETL.")
    operaciones = datos.get("operaciones")
    if not isinstance(operaciones, list) or not operaciones:
        raise ErrorValidacionNegocio(
            "operaciones",
            "Debes incluir al menos una operación por columna en 'operaciones'.",
        )
    return datos


def previsualizar_etl(
    plan_json: str,
    contenido_csv: bytes | None = None,
    nombre_archivo: str | None = None,
    dataset_id: str | None = None,
) -> dict[str, Any]:
    """Previsualiza un plan ETL en memoria sin modificar el CSV original (RF-04)."""
    inicio = time.perf_counter()
    trace_id = str(uuid4())
    plan = _parsear_plan_etl(plan_json)
    tabla, ident = _cargar_tabla_fuente(
        contenido_csv=contenido_csv,
        nombre_archivo=nombre_archivo,
        dataset_id=dataset_id,
    )
    resultado = aplicar_plan_etl(
        tabla=tabla,
        dataset_id=ident,
        objetivo=str(plan["objetivo"]).strip(),
        operaciones=plan["operaciones"],
        eliminar_duplicados_exactos=bool(plan.get("eliminar_duplicados_exactos", False)),
        eliminar_objetivo_nulo=bool(plan.get("eliminar_objetivo_nulo", True)),
        generar_exportables=False,
    )
    resultado["trace_id"] = trace_id
    _registrar_traza(
        operacion="etl_previsualizar",
        trace_id=trace_id,
        modelo="determinista",
        entrada_len=len(plan["operaciones"]),
        fuentes_count=0,
        inicio=inicio,
    )
    return resultado


def ejecutar_etl(
    plan_json: str,
    contenido_csv: bytes | None = None,
    nombre_archivo: str | None = None,
    dataset_id: str | None = None,
) -> dict[str, Any]:
    """Ejecuta el plan ETL aprobado explícitamente y genera CSV limpio + script Python (RF-04)."""
    inicio = time.perf_counter()
    trace_id = str(uuid4())
    plan = _parsear_plan_etl(plan_json)
    if plan.get("aprobacion_explicita") is not True:
        raise ErrorValidacionNegocio(
            "aprobacion_explicita",
            "Para generar el CSV procesado debes confirmar aprobacion_explicita=true tras revisar la vista previa.",
        )
    tabla, ident = _cargar_tabla_fuente(
        contenido_csv=contenido_csv,
        nombre_archivo=nombre_archivo,
        dataset_id=dataset_id,
    )
    resultado = aplicar_plan_etl(
        tabla=tabla,
        dataset_id=ident,
        objetivo=str(plan["objetivo"]).strip(),
        operaciones=plan["operaciones"],
        eliminar_duplicados_exactos=bool(plan.get("eliminar_duplicados_exactos", False)),
        eliminar_objetivo_nulo=bool(plan.get("eliminar_objetivo_nulo", True)),
        generar_exportables=True,
    )
    resultado["trace_id"] = trace_id
    _registrar_traza(
        operacion="etl_ejecutar",
        trace_id=trace_id,
        modelo="determinista",
        entrada_len=len(plan["operaciones"]),
        fuentes_count=0,
        inicio=inicio,
    )
    return resultado
