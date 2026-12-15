FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY servicio/ servicio/
COPY src/ src/
COPY docs/rag/ docs/rag/
COPY data/raw/iranian_churn.csv data/raw/iranian_churn.csv
COPY data/ejemplos/ data/ejemplos/

RUN useradd --create-home --uid 10001 app \
    && mkdir -p /app/salidas/api /app/logs /app/vectorstore \
    && chown -R app:app /app/salidas /app/logs /app/vectorstore
USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
