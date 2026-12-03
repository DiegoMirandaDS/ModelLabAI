"""Presupuesto de alcance para el MVP web de ModelLab AI (Unidad 3.1)."""

FACTOR_NOVEDAD = 1.5
HORAS_DISPONIBLES = 20
RESERVA_PRUEBAS_DOCS = 0.30
MARGEN_IMPREVISTOS = 0.20
CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

funcionalidades = [
    {
        "id": "RF-01",
        "horas": 2,
        "capa": "api",
        "nombre": "Perfilado determinista de CSV y Servicio FastAPI validado",
        "tipo": "imprescindible",
        "novedad": True,
        "sistema_real": False,
    },
    {
        "id": "RF-02",
        "horas": 2,
        "capa": "rag",
        "nombre": "Recomendación ETL y estrategia de modelado con citas en Chroma",
        "tipo": "imprescindible",
        "novedad": False,
        "sistema_real": False,
    },
    {
        "id": "RF-03",
        "horas": 1,
        "capa": "rag",
        "nombre": "Endpoint de consultas RAG con citas, abstención y modo simulado/real",
        "tipo": "imprescindible",
        "novedad": False,
        "sistema_real": False,
    },
    {
        "id": "RF-05",
        "horas": 2,
        "capa": "contenedor",
        "nombre": "Interfaz web y composición en Docker Compose (api + interfaz)",
        "tipo": "imprescindible",
        "novedad": True,
        "sistema_real": False,
    },
    {
        "id": "RF-04",
        "horas": 2,
        "capa": "otra",
        "nombre": "Previsualización y aplicación aprobada de ETL con descarga web",
        "tipo": "deseable",
        "novedad": False,
        "sistema_real": False,
    },
    {
        "id": "RF-06",
        "horas": 10,
        "capa": "otra",
        "nombre": "Entrenamiento productivo automático y endpoint de inferencia MLOps",
        "tipo": "deseable",
        "novedad": True,
        "sistema_real": False,
    },
    {
        "id": "RF-07",
        "horas": 8,
        "capa": "otra",
        "nombre": "Conexión directa a bases corporativas reales y SSO",
        "tipo": "imprescindible",
        "novedad": True,
        "sistema_real": True,
    },
]


def horas_reales(funcionalidad: dict) -> float:
    return funcionalidad["horas"] * (FACTOR_NOVEDAD if funcionalidad["novedad"] else 1)


def presupuesto() -> float:
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPREVISTOS
    return round(HORAS_DISPONIBLES * neto, 2)


def recortar(lista: list[dict]) -> tuple[list[dict], list[tuple[dict, str]], float]:
    limite = presupuesto()
    usado = 0.0
    dentro: list[dict] = []
    fuera: list[tuple[dict, str]] = []
    orden = sorted(
        lista,
        key=lambda f: (f["tipo"] != "imprescindible", horas_reales(f)),
    )
    for item in orden:
        horas = horas_reales(item)
        if item["sistema_real"]:
            fuera.append((item, "requiere datos o sistemas reales"))
        elif usado + horas <= limite:
            dentro.append(item)
            usado += horas
        else:
            fuera.append((item, "no cabe en el presupuesto"))
    return dentro, fuera, usado


def informe(lista: list[dict]) -> None:
    pedido = sum(horas_reales(f) for f in lista)
    dentro, fuera, usado = recortar(lista)
    print(
        f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto():.1f} h "
        f"({pedido / presupuesto():.1f} veces lo disponible)"
    )
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for item in dentro:
        print(
            f"  {item['id']} {item['nombre']} [{item['capa']}, {horas_reales(item):.1f} h]"
        )
    print("\nFUERA DE ALCANCE:")
    for item, motivo in fuera:
        print(f"  {item['id']} {item['nombre']} -> {motivo}")
    faltantes = CAPAS_OBLIGATORIAS - {f["capa"] for f in dentro}
    if faltantes:
        print(
            "\nATENCION: capas obligatorias sin cubrir:",
            ", ".join(sorted(faltantes)),
        )
    else:
        print("\nLas tres capas obligatorias estan cubiertas.")


if __name__ == "__main__":
    informe(funcionalidades)
