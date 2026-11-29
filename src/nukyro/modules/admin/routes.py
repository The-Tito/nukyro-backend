"""Rutas administrativas de acceso y contenido (T-23 y T-24)."""

from uuid import UUID

from fastapi import APIRouter, Request, Response
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from nukyro.modules.admin import content
from nukyro.modules.admin.access import AdminIdentity, admin_operation, audit
from nukyro.modules.admin.schemas import ScenarioSpec
from nukyro.modules.publishing.service import InvalidScenario, publish_in_transaction

router = APIRouter(prefix="/api/v1/admin")


@router.get("/me")
def me(request: Request, identity: AdminIdentity):
    with admin_operation(request, identity) as (conn, admin):
        audit(conn, admin, "access", "admin", admin)
    return {"id": admin}


@router.get("/scenarios")
def list_scenarios(request: Request, identity: AdminIdentity):
    with admin_operation(request, identity) as (conn, admin):
        scenarios = content.list_scenarios(conn)
        audit(conn, admin, "list", "scenario")
    return {"scenarios": scenarios}


@router.post("/scenarios", status_code=201)
def create_scenario(request: Request, identity: AdminIdentity, body: ScenarioSpec):
    with admin_operation(request, identity) as (conn, admin):
        version = content.create_draft(conn, body.model_dump(by_alias=True), admin)
        result = content.read_version(conn, version)
        audit(conn, admin, "create", "scenario_version", version)
    return result


@router.post("/scenarios/{scenario_id}/draft", status_code=201)
def copy_published(request: Request, identity: AdminIdentity, scenario_id: UUID):
    with admin_operation(request, identity) as (conn, admin):
        version = content.copy_published(conn, scenario_id, admin)
        result = content.read_version(conn, version)
        audit(conn, admin, "copy", "scenario_version", version)
    return result


@router.get("/scenario-versions/{version_id}")
def read_version(request: Request, identity: AdminIdentity, version_id: UUID):
    with admin_operation(request, identity) as (conn, admin):
        result = content.read_version(conn, version_id)
        audit(conn, admin, "read", "scenario_version", version_id)
    return result


@router.put("/scenario-versions/{version_id}")
def replace_draft(request: Request, identity: AdminIdentity, version_id: UUID, body: ScenarioSpec):
    with admin_operation(request, identity) as (conn, admin):
        content.replace_draft(conn, version_id, body.model_dump(by_alias=True))
        result = content.read_version(conn, version_id)
        audit(conn, admin, "replace", "scenario_version", version_id)
    return result


@router.post("/scenario-versions/{version_id}/validate")
def validate_draft(request: Request, identity: AdminIdentity, version_id: UUID):
    with admin_operation(request, identity) as (conn, admin):
        issues = content.validate_draft(conn, version_id)
        audit(conn, admin, "validate", "scenario_version", version_id)
    return {"valid": not issues, "issues": issues}


@router.post("/scenario-versions/{version_id}/publish")
def publish_draft(request: Request, identity: AdminIdentity, version_id: UUID):
    try:
        with admin_operation(request, identity) as (conn, admin):
            publish_in_transaction(conn, version_id, admin)
            audit(conn, admin, "publish", "scenario_version", version_id)
    except InvalidScenario as exc:
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "invalid_scenario",
                    "message": "El borrador no supera la validación",
                },
                "issues": jsonable_encoder(exc.issues),
            },
        )
    return {"id": version_id, "status": "published"}


@router.post("/scenario-versions/{version_id}/retire")
def retire_version(request: Request, identity: AdminIdentity, version_id: UUID):
    with admin_operation(request, identity) as (conn, admin):
        content.retire_version(conn, version_id)
        audit(conn, admin, "retire", "scenario_version", version_id)
    return {"id": version_id, "status": "retired", "published_version_id": None}


@router.delete("/scenario-versions/{version_id}", status_code=204)
def delete_draft(request: Request, identity: AdminIdentity, version_id: UUID):
    with admin_operation(request, identity) as (conn, admin):
        content.delete_draft(conn, version_id)
        audit(conn, admin, "delete", "scenario_version", version_id)
    return Response(status_code=204)
