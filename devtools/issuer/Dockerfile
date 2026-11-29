# Emisor de identidad simulado (D-34). Solo para el entorno local y las pruebas: no es parte de la API.
FROM ghcr.io/astral-sh/uv:0.13.10@sha256:a3ea1357342c1a4bf9a0c53a3deb1b55379aefa037338d8113d5771efa01774f AS uv

FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS builder
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock ./
# Las mismas versiones fijadas del proyecto (PyJWT y cryptography); la API no se instala
RUN uv sync --frozen --no-dev --no-install-project

FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN useradd --uid 10002 --no-create-home --shell /usr/sbin/nologin issuer
WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
COPY devtools/issuer/issuer.py ./issuer.py
USER 10002
EXPOSE 8080
CMD ["python", "issuer.py"]
