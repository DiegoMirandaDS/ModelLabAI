"""Dataset local de clasificación de intención para el laboratorio del bloque 29."""

from collections import Counter
import json
import unicodedata

from google.genai import types

INTENCIONES = ("preparacion", "modelado", "consulta")
EJEMPLOS = [
    ("Revisa qué columnas tienen nulos antes de preparar el CSV.", {"intencion": "preparacion"}),
    ("Identifica si Tariff Plan necesita codificación categórica.", {"intencion": "preparacion"}),
    ("Propón una operación para valores fuera del dominio de Charge Amount.", {"intencion": "preparacion"}),
    ("Quiero comparar el esquema del archivo antes y después del ETL.", {"intencion": "preparacion"}),
    ("¿Con qué baseline comparo mi clasificador de abandono?", {"intencion": "modelado"}),
    ("¿Cómo separo entrenamiento y prueba si hay predictores repetidos?", {"intencion": "modelado"}),
    ("¿Qué métricas reporto si solo me interesa detectar clientes que se van?", {"intencion": "modelado"}),
    ("¿Cómo elijo un umbral si puedo llamar como máximo a cien clientes?", {"intencion": "modelado"}),
    ("Buenos días, ¿en qué me puedes ayudar?", {"intencion": "consulta"}),
    ("¿Qué significa ETL en términos sencillos?", {"intencion": "consulta"}),
    ("Necesito ayuda con mi proyecto pero todavía no sé qué analizar.", {"intencion": "consulta"}),
    ("¿Qué tipo de solicitudes entiende ModelLab AI?", {"intencion": "consulta"}),
]


def chequear_balance(ejemplos):
    return Counter(salida["intencion"] for _, salida in ejemplos)


def validar_dataset(ejemplos):
    errores = []
    if len(ejemplos) < 10:
        errores.append("El laboratorio requiere al menos 10 ejemplos.")
    vistos = set()
    categorias = set()
    for numero, (entrada, salida) in enumerate(ejemplos, start=1):
        if not isinstance(entrada, str) or not entrada.strip():
            errores.append(f"Ejemplo {numero}: text_input vacío o inválido.")
        else:
            clave = " ".join(unicodedata.normalize("NFKC", entrada).casefold().split())
            if clave in vistos:
                errores.append(f"Ejemplo {numero}: text_input duplicado.")
            vistos.add(clave)
        if not isinstance(salida, dict) or set(salida) != {"intencion"} or salida["intencion"] not in INTENCIONES:
            errores.append(f"Ejemplo {numero}: output debe tener una intención válida.")
        else:
            categorias.add(salida["intencion"])
    if categorias != set(INTENCIONES):
        errores.append("Faltan categorías del enrutamiento de ModelLab AI.")
    return errores


def ejemplos_sdk(ejemplos):
    errores = validar_dataset(ejemplos)
    if errores:
        raise ValueError("\n".join(errores))
    return [
        types.TuningExample(text_input=entrada, output=json.dumps(salida, ensure_ascii=False))
        for entrada, salida in ejemplos
    ]


def main():
    ejemplos = ejemplos_sdk(EJEMPLOS)
    print(json.dumps({"ejemplos": len(ejemplos), "balance": chequear_balance(EJEMPLOS), "errores": []},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
