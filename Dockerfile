# Imagen de la API: multi-stage, sin dependencias de desarrollo y sin root.
FROM ghcr.io/astral-sh/uv:0.11.19@sha256:b46b03ddfcfbf8f547af7e9eaefdf8a39c8cebcba7c98858d3162bd28cf536f6 AS uv

FROM python:3.15-slim@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e AS builder
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM python:3.15-slim@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e AS runtime
ENV PATH="/app/.venv/bin:$PATH" PYTHONPATH=/app/src PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin nukyro
# Documentos de identidad de ARCO (A-11): el volumen hereda este dueño y estos permisos
RUN install -d -m 0700 -o 10001 -g 10001 /var/lib/nukyro/arco-documents
# Registro de bajas fuera de la base respaldada (A-12)
RUN install -d -m 0700 -o 10001 -g 10001 /var/lib/nukyro/bajas
WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
COPY src ./src
COPY migrations ./migrations
COPY alembic.ini ./
COPY demo/documents.json demo/scenario-becas.json ./demo/
USER 10001
EXPOSE 8000
# Varios procesos con TCP_NODELAY (T-27): ver src/nukyro/serve.py
CMD ["python", "-m", "nukyro.serve"]
