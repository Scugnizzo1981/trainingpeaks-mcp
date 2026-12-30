FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir . uvicorn starlette

CMD ["python", "web_server.py"]
