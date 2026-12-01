# Imagen de caja negra: NO contiene src/, solo habla con la API por HTTPS.
FROM ghcr.io/astral-sh/uv:0.11.19@sha256:b46b03ddfcfbf8f547af7e9eaefdf8a39c8cebcba7c98858d3162bd28cf536f6 AS uv

FROM python:3.15-slim@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never PATH="/app/.venv/bin:$PATH"
COPY pyproject.toml uv.lock ./
# Solo lo que las pruebas necesitan: pytest y httpx
RUN uv sync --frozen --no-install-project --only-group dev
COPY tests/conftest.py tests/recorridos.py tests/evaluaciones.py tests/demo_spec.py tests/
COPY demo/scenario-becas.json demo/
COPY tests/blackbox tests/blackbox
CMD ["pytest", "tests/blackbox"]
