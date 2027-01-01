# Imagen de caja negra: NO contiene src/, solo habla con la API por HTTPS.
FROM ghcr.io/astral-sh/uv:0.14.0@sha256:63f073253f2826c7776cfd6072c08003422c4ada0ed87c7edc734ad2358f2c7f AS uv

FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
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
