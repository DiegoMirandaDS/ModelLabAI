"""Analiza y aplica un plan ETL reproducible a Iranian Churn."""

import argparse
from datetime import datetime, timezone
import hashlib
import html
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal
from uuid import uuid4

from langchain_core.tools import tool
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

from src.agente import construir_agente, texto_salida_agente
from src.datos import CONTEXTO, CSV, cargar_csv, guardar_json, perfilar
from src.orquestacion import crear_modelo

DOMINIOS = CONTEXTO["codigos_categoricos"]
NOMINALES = {"Complains", "Status", "Tariff Plan"}
OBJETIVO = "Churn"
Operador = Literal["conservar", "revisar", "codificar_indicadores", "imputar_mediana", "imputar_moda"]


class DecisionColumna(BaseModel):
    model_config = ConfigDict(extra="forbid")

    columna: str = Field(description="Nombre exacto de la columna observada en el perfil.")
    operacion: Operador
    motivo: str = Field(description="Motivo ligado a la evidencia de la columna.", min_length=1, max_length=500)


class PlanETL(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: Literal[1] = 1
    dataset: Literal["iranian_churn"] = "iranian_churn"
    objetivo: Literal["Churn"] = OBJETIVO
    sha256_origen: str = Field(pattern="^[0-9a-f]{64}$")
    origen_decisiones: Literal["reglas_locales", "agente"]
    decisiones: list[DecisionColumna]


def cargar_origen(ruta):
    contenido = ruta.read_bytes()
    return cargar_csv(io.BytesIO(contenido)), hashlib.sha256(contenido).hexdigest()


def tipo_logico(nombre):
    if nombre == OBJETIVO:
        return "objetivo binario"
    if nombre in NOMINALES:
        return "categórico nominal"
    if nombre in DOMINIOS:
        return "categórico ordinal"
    return "numérico"


def planificar(tabla, huella, decisiones=None):
    perfil = perfilar(tabla)
    sugerencias = {} if decisiones is None else {d.columna: d for d in decisiones}
    if decisiones is not None and (len(sugerencias) != len(decisiones) or sugerencias.keys() - set(tabla.columns)):
        raise ValueError("Cada decisión debe referirse a una columna existente y aparecer una sola vez")
    plan = []
    for dato in perfil["columnas"]:
        nombre = dato["nombre"]
        operacion, motivo = "conservar", "Se mantienen el tipo y los valores observados."
        if nombre == OBJETIVO:
            motivo = "Es la etiqueta binaria; se preservan sus valores."
        elif dato.get("valores_fuera_de_dominio"):
            operacion, motivo = "revisar", "Hay códigos fuera del dominio documentado. Se conservan para revisión."
        elif decisiones is None and dato["nulos"]:
            operacion = "imputar_moda" if nombre in DOMINIOS else "imputar_mediana"
            motivo = "El perfil detectó nulos. Se ajusta la imputación con filas de entrenamiento."
        elif decisiones is None and nombre in NOMINALES:
            operacion, motivo = "codificar_indicadores", "Sus códigos son categorías nominales documentadas."
        plan.append(sugerencias.get(nombre) or DecisionColumna(columna=nombre, operacion=operacion, motivo=motivo))
    return PlanETL(sha256_origen=huella, origen_decisiones="reglas_locales" if decisiones is None else "agente",
                   decisiones=plan)


def particionar(tabla):
    """Mantiene juntos los registros con predictores originales idénticos."""
    grupos = pd.util.hash_pandas_object(tabla.drop(columns=OBJETIVO), index=False)
    return (grupos % 5).map(lambda grupo: "prueba" if grupo == 0 else "entrenamiento")


def huella_plan(plan):
    return hashlib.sha256(plan.model_dump_json().encode("utf-8")).hexdigest()


def ejecutar_plan(tabla, huella, plan):
    """Valida y previsualiza en memoria. Solo la CLI puede publicar el resultado."""
    if plan.sha256_origen != huella:
        raise ValueError("La huella del CSV cambió; vuelve a analizar el origen")
    columnas = [d.columna for d in plan.decisiones]
    if len(columnas) != len(tabla.columns) or set(columnas) != set(tabla.columns):
        raise ValueError("El plan necesita exactamente una decisión por columna del CSV")
    if "particion" in tabla.columns:
        raise ValueError("El nombre particion está reservado para la salida")
    antes = perfilar(tabla)
    anomalas = {c["nombre"] for c in antes["columnas"] if c.get("valores_fuera_de_dominio")}
    separacion = particionar(tabla)
    procesada = tabla.copy()
    cambios = {}
    for decision in plan.decisiones:
        nombre, operacion = decision.columna, decision.operacion
        serie = tabla[nombre]
        salida = {"filas_afectadas": 0, "columnas_salida": [nombre]}
        dominio = DOMINIOS.get(nombre)
        if nombre == OBJETIVO and operacion != "conservar":
            raise ValueError("El objetivo Churn solo admite conservar")
        if nombre in anomalas and operacion != "revisar":
            raise ValueError(f"{nombre} contiene códigos fuera de dominio; usa revisar")
        if operacion == "codificar_indicadores":
            if nombre not in NOMINALES or serie.isna().any() or not serie.isin(dominio).all():
                raise ValueError(f"{nombre} requiere una categoría nominal con dominio válido y sin nulos")
            indicadores = [f"{nombre}_{codigo}" for codigo in dominio]
            if set(indicadores) & set(procesada.columns):
                raise ValueError(f"Los indicadores de {nombre} colisionan con columnas existentes")
            for codigo, indicador in zip(dominio, indicadores):
                procesada[indicador] = serie.eq(codigo).astype("int8")
            procesada = procesada.drop(columns=nombre)
            salida = {"filas_afectadas": len(tabla), "columnas_salida": indicadores}
        elif operacion in {"imputar_mediana", "imputar_moda"}:
            requiere_moda = operacion == "imputar_moda"
            if requiere_moda != (dominio is not None):
                raise ValueError(f"El tipo lógico de {nombre} no admite {operacion}")
            if serie.isna().any():
                entrenamiento = serie.loc[separacion.eq("entrenamiento")].dropna()
                if entrenamiento.empty:
                    raise ValueError(f"{nombre} no tiene valores de entrenamiento para ajustar la imputación")
                ajuste = entrenamiento.mode().iloc[0] if requiere_moda else entrenamiento.median()
                procesada[nombre] = serie.fillna(ajuste)
                salida.update(filas_afectadas=int(serie.isna().sum()),
                              valor_imputado=ajuste.item(), filas_ajuste=len(entrenamiento))
        cambios[nombre] = salida
    despues = perfilar(procesada)
    procesada["particion"] = separacion
    return procesada, {"antes": antes, "despues": despues, "cambios": cambios,
                       "particiones": {"entrenamiento": int(separacion.eq("entrenamiento").sum()),
                                       "prueba": int(separacion.eq("prueba").sum())}}


PETICION_ETL = (
    "Perfila Iranian Churn y previsualiza un plan ETL para predecir Churn. "
    "Representa con indicadores las categorías nominales válidas y explica las decisiones por columna."
)
INSTRUCCIONES_ETL = (
    "Para una solicitud de preparación ETL, usa consultar_perfil_etl y luego llama a previsualizar_plan_etl "
    "con decisiones justificadas por columna. Conserva Churn, los duplicados y los códigos fuera de dominio. "
    "Marca con revisar los códigos anómalos o decisiones que necesiten contexto. "
    "Complains, Status y Tariff Plan son nominales. Age Group y Charge Amount son ordinales. "
    "Puedes codificar categorías nominales válidas. Usa imputación solo si el perfil reporta nulos. "
    "Resume el resultado observado y formula una pregunta cuando falte contexto. La herramienta solo previsualiza."
)


def analizar_con_agente(tabla, huella, modelo, mensaje):
    @tool
    def consultar_perfil_etl() -> str:
        """Obtiene el perfil agregado por columna y el contexto de Iranian Churn para la preparación."""
        perfil = perfilar(tabla)
        for columna in perfil["columnas"]:
            columna["tipo_logico"] = tipo_logico(columna["nombre"])
        return json.dumps(perfil, ensure_ascii=False)

    @tool
    def previsualizar_plan_etl(decisiones: list[DecisionColumna]) -> str:
        """Valida y previsualiza un plan por columna para Iranian Churn. No escribe la copia procesada."""
        try:
            if {d.columna for d in decisiones} != set(tabla.columns):
                raise ValueError("Indica una decisión por cada columna observada")
            plan = planificar(tabla, huella, decisiones)
            _, impacto = ejecutar_plan(tabla, huella, plan)
        except ValueError as error:
            return json.dumps({"error": str(error)}, ensure_ascii=False)
        return json.dumps({"plan": plan.model_dump(), "cambios": impacto["cambios"],
                           "particiones": impacto["particiones"]}, ensure_ascii=False)

    agente = construir_agente(modelo, [consultar_perfil_etl, previsualizar_plan_etl], INSTRUCCIONES_ETL)
    resultado = agente.invoke({"entrada": mensaje})
    respuesta = texto_salida_agente(resultado["output"])
    if not respuesta.strip() or respuesta.startswith("Agent stopped"):
        raise ValueError("El agente no completó su respuesta")
    acciones = [{"herramienta": paso.tool, "argumentos": paso.tool_input, "observacion": observacion}
                for paso, observacion in resultado["intermediate_steps"]]
    vistas = [a for a in acciones if a["herramienta"] == "previsualizar_plan_etl"]
    observacion = json.loads(vistas[-1]["observacion"]) if vistas else {}
    if "plan" not in observacion or not any(a["herramienta"] == "consultar_perfil_etl" for a in acciones):
        raise ValueError("El agente no completó el análisis y la vista previa del plan ETL")
    plan = PlanETL.model_validate(observacion["plan"])
    return plan, {"fecha_utc": fecha_utc(), "session_id": uuid4().hex, "entrada": mensaje,
                  "acciones": acciones, "respuesta_final": respuesta, "sha256_origen": huella,
                  "sha256_plan": huella_plan(plan)}


def fecha_utc():
    return datetime.now(timezone.utc).isoformat()


def celda(valor):
    return html.escape(str(valor)).replace("|", r"\|").replace("\n", " ").replace("\r", " ")


def informe(plan, impacto, aplicado):
    antes, despues = impacto["antes"], impacto["despues"]
    comparacion = [
        ("Filas", antes["filas"], despues["filas"]),
        ("Columnas de datos", antes["columnas_total"], despues["columnas_total"]),
        ("Celdas nulas", sum(c["nulos"] for c in antes["columnas"]), sum(c["nulos"] for c in despues["columnas"])),
        ("Duplicados exactos adicionales", antes["duplicados_exactos_adicionales"],
         despues["duplicados_exactos_adicionales"]),
        ("Clase positiva Churn", antes["objetivo"]["conteos"]["1"], despues["objetivo"]["conteos"]["1"]),
    ]
    lineas = [
        "# Informe ETL de Iranian Churn", "",
        f"Estado **{'aplicado' if aplicado else 'vista previa'}**. Decisiones de **{plan.origen_decisiones}**.", "",
        f"Huella del CSV de origen `{plan.sha256_origen}`.", "",
        f"Huella del plan `{huella_plan(plan)}`.", "",
        "| Control | Antes | Después |", "|---|---:|---:|",
        *[f"| {titulo} | {inicial} | {final} |" for titulo, inicial, final in comparacion], "",
        "## Diagnóstico y decisiones por columna", "",
        "| Columna | Tipo observado y lógico | Nulos / distintos / fuera de dominio | Operación y motivo "
        "| Filas afectadas | Salida (tipo; nulos) |",
        "|---|---|---|---|---:|---|",
    ]
    decisiones = {d.columna: d for d in plan.decisiones}
    perfiles_finales = {c["nombre"]: c for c in despues["columnas"]}
    for dato in antes["columnas"]:
        nombre = dato["nombre"]
        d, cambio = decisiones[nombre], impacto["cambios"][nombre]
        evidencia = f"{dato['nulos']} / {dato['distintos']} / {dato.get('valores_fuera_de_dominio', '—')}"
        if "minimo" in dato:
            evidencia += f". Rango {dato['minimo']:g} a {dato['maximo']:g}"
        salidas = [perfiles_finales[c] for c in cambio["columnas_salida"]]
        resumen_salida = ", ".join(f"{c['nombre']} ({c['tipo_observado']}; {c['nulos']})" for c in salidas)
        motivo = d.motivo
        if "valor_imputado" in cambio:
            motivo += f" Valor aplicado: {cambio['valor_imputado']} ({cambio['filas_ajuste']} filas de ajuste)."
        fila = [nombre, f"{dato['tipo_observado']} · {tipo_logico(nombre)}", evidencia,
                f"{d.operacion}: {motivo}", cambio["filas_afectadas"], resumen_salida]
        lineas.append("| " + " | ".join(map(celda, fila)) + " |")
    abiertas = [f"- **{celda(d.columna)}**. {celda(d.motivo)}" for d in plan.decisiones if d.operacion == "revisar"]
    particiones = impacto["particiones"]
    lineas.extend([
        "", "## Partición y limitaciones", "",
        f"- Entrenamiento: {particiones['entrenamiento']} filas. Prueba: {particiones['prueba']} filas.",
        "- La asignación agrupa predictores originales idénticos. El CSV carece de fechas individuales "
        "e identificadores verificables para validar tiempo o identidad.",
        "- Las imputaciones se ajustan en entrenamiento. La columna `particion` indica el conjunto y se excluye "
        "junto con `Churn` de los predictores. El conteo de columnas de datos excluye `particion`.",
        "- Las filas duplicadas se conservan. La ejecución prepara datos para el análisis y se detiene antes del entrenamiento.",
        "", "## Decisiones pendientes", "", *(abiertas or ["Ninguna columna quedó marcada para revisión."]), "",
    ])
    return "\n".join(lineas)


def guardar_resultado(destino, plan, impacto, procesada=None, traza=None):
    """Publica el conjunto completo de archivos en un directorio nuevo."""
    if destino.exists():
        raise FileExistsError(f"El destino ya existe: {destino}")
    destino.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destino.parent) as temporal:
        preparado = Path(temporal) / "resultado"
        preparado.mkdir()
        guardar_json(preparado / "plan_etl.json", plan.model_dump())
        (preparado / "informe_etl.md").write_text(informe(plan, impacto, procesada is not None), encoding="utf-8")
        if procesada is not None:
            procesada.to_csv(preparado / "iranian_churn_procesado.csv", index=False)
        if traza is not None:
            (preparado / "trazas_agente.jsonl").write_text(
                json.dumps(traza, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
            )
        if destino.exists():
            raise FileExistsError(f"El destino ya existe: {destino}")
        preparado.rename(destino)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modos = parser.add_subparsers(dest="modo", required=True)
    analizar = modos.add_parser("analizar", help="Propone y previsualiza un plan")
    analizar.add_argument("--dataset", choices=["iranian_churn"], default="iranian_churn")
    analizar.add_argument("--objetivo", choices=[OBJETIVO], default=OBJETIVO)
    analizar.add_argument("--consultar", action="store_true", help="Genera el plan con Gemini")
    analizar.add_argument("--mensaje", default=PETICION_ETL)
    analizar.add_argument("--salida", type=Path, default=Path("salidas/analisis"))
    aplicar = modos.add_parser("aplicar", help="Autoriza crear una copia procesada con el plan")
    aplicar.add_argument("--plan", type=Path, required=True)
    aplicar.add_argument("--salida", type=Path, default=Path("salidas/aplicado"))
    args = parser.parse_args(argv)

    try:
        if args.salida.exists():
            raise FileExistsError(f"El destino ya existe: {args.salida}")
        tabla, huella = cargar_origen(CSV)
        traza = None
        if args.modo == "aplicar":
            plan = PlanETL.model_validate_json(args.plan.read_text(encoding="utf-8"))
            traza = {"fecha_utc": fecha_utc(), "accion": "aplicar_plan_etl", "autorizacion": "comando aplicar",
                     "sha256_origen": huella, "sha256_plan": huella_plan(plan)}
        elif args.consultar:
            plan, traza = analizar_con_agente(tabla, huella, crear_modelo(), args.mensaje)
        else:
            plan = planificar(tabla, huella)

        procesada, impacto = ejecutar_plan(tabla, huella, plan)
        guardar_resultado(args.salida, plan, impacto, procesada if args.modo == "aplicar" else None, traza)
    except (KeyError, OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"ETL: {error}\n")
    print(args.salida)
    if traza and "respuesta_final" in traza:
        print(traza["respuesta_final"])


if __name__ == "__main__":
    main()
