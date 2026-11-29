# Imagen de la API: multi-stage, sin dependencias de desarrollo y sin root.
FROM ghcr.io/astral-sh/uv:0.13.10@sha256:a3ea1357342c1a4bf9a0c53a3deb1b55379aefa037338d8113d5771efa01774f AS uv

FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS builder
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS runtime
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
