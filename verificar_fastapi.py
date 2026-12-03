"""Comprueba que las dependencias base de FastAPI estan instaladas."""

import fastapi
import httpx2
import pydantic
import uvicorn

if __name__ == "__main__":
    print(f"fastapi {fastapi.__version__}")
    print(f"uvicorn {uvicorn.__version__}")
    print(f"pydantic {pydantic.__version__}")
    print(f"httpx2 {httpx2.__version__}")
    print("Importaciones correctas")
