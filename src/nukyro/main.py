"""Punto de entrada de la API: create_app, errores JSON y logs sin datos del cliente."""

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from starlette.exceptions import HTTPException as StarletteHTTPException

from nukyro import erasures, security
from nukyro.config import load_oidc_settings, load_settings, load_web_settings
from nukyro.db import build_engines, verify_engines
from nukyro.identity import OidcVerifier
from nukyro.identity_provider import LocalIdentityProvider
from nukyro.modules.account.routes import router as account_router
from nukyro.modules.admin.access import ARCO_CODES
from nukyro.modules.admin.arco_routes import router as arco_router
from nukyro.modules.admin.documents import LocalDocumentStore
from nukyro.modules.admin.routes import router as admin_router
from nukyro.modules.assessment.routes import router as assessment_router
from nukyro.modules.entry import service as entry_service
from nukyro.modules.entry.routes import router as entry_router
from nukyro.modules.rights.routes import router as rights_router
from nukyro.modules.simulation.routes import router as simulation_router
from nukyro.modules.summary.routes import router as summary_router
from nukyro.modules.survey.routes import router as survey_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("nukyro")

# Detalles de HTTPException que se publican como código (nunca texto libre ni datos de la persona)
ERROR_CODES = (
    {"account_blocked", "documents_required", "email_not_verified"}
    | set(ARCO_CODES)
    | {
        "invalid_document",
        "document_too_large",
    }
)


def error_response(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = load_settings()
    engines = build_engines(settings)
    verify_engines(settings, engines)
    web = load_web_settings()  # falla al arrancar si falta NUKYRO_ORIGIN
    app.state.origin = web.origin
    app.state.verifier = OidcVerifier.from_settings(load_oidc_settings())  # falla si falta
    issuer_url = os.environ.get("NUKYRO_LOCAL_IDENTITY_URL")
    app.state.identity_provider = LocalIdentityProvider(issuer_url) if issuer_url else None
    app.state.documents = entry_service.load_documents(web.documents_path)
    # Documentos de identidad de ARCO (A-11): sin carpeta configurada, el panel no los recibe
    arco_dir = os.environ.get("NUKYRO_ARCO_DOCUMENTS_DIR")
    app.state.arco_documents = LocalDocumentStore(Path(arco_dir)) if arco_dir else None
    app.state.erasure_ledger = erasures.from_env()  # registro de bajas (A-12)
    app.state.engines = engines
    log.info("API lista: %d conexiones verificadas", len(engines))
    yield
    for engine in engines.values():
        engine.dispose()


def create_app() -> FastAPI:
    # Sin documentación pública: el contrato vive en el repositorio
    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)

    security.install(app)

    @app.middleware("http")
    async def access_log(request: Request, call_next):
        # Solo método, ruta y estado: ni cookies, ni cuerpo, ni query
        response = await call_next(request)
        log.info("%s %s %d", request.method, request.url.path, response.status_code)
        return response

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException):
        code = {
            401: "unauthorized",
            403: "forbidden",
            404: "not_found",
            405: "method_not_allowed",
        }.get(exc.status_code, "http_error")
        if exc.detail in ERROR_CODES:  # códigos estables que el cliente distingue
            code = exc.detail
        return error_response(exc.status_code, code, "Solicitud no válida")

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        # No se devuelve la entrada ni el detalle de los campos
        return error_response(422, "validation_error", "La solicitud no es válida")

    @app.exception_handler(Exception)
    async def unexpected_error(request: Request, exc: Exception):
        log.error("Error no controlado: %s", type(exc).__name__)  # sin traza ni mensaje
        return error_response(500, "internal_error", "Error interno")

    @app.get("/api/v1/health")
    def health(request: Request):
        try:
            with request.app.state.engines["api"].connect() as conn:
                conn.execute(text("SELECT 1"))
        except Exception as exc:
            log.error("Health: la base no responde (%s)", type(exc).__name__)
            return error_response(503, "database_unavailable", "La base de datos no responde")
        return {"status": "ok"}

    app.include_router(admin_router)
    app.include_router(arco_router)
    app.include_router(account_router)
    app.include_router(entry_router)
    app.include_router(rights_router)
    app.include_router(simulation_router)
    app.include_router(assessment_router)
    app.include_router(summary_router)
    app.include_router(survey_router)
    return app


app = create_app()
