# Emisor de identidad simulado (D-34). Solo para el entorno local y las pruebas: no es parte de la API.
FROM ghcr.io/astral-sh/uv:0.11.19@sha256:b46b03ddfcfbf8f547af7e9eaefdf8a39c8cebcba7c98858d3162bd28cf536f6 AS uv

FROM python:3.15-slim@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e AS builder
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock ./
# Las mismas versiones fijadas del proyecto (PyJWT y cryptography); la API no se instala
RUN uv sync --frozen --no-dev --no-install-project

FROM python:3.15-slim@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN useradd --uid 10002 --no-create-home --shell /usr/sbin/nologin issuer
WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
COPY devtools/issuer/issuer.py ./issuer.py
USER 10002
EXPOSE 8080
CMD ["python", "issuer.py"]
