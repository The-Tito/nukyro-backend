"""Rutas del panel para solicitudes ARCO de cuentas (T-25, RF-069, RF-085, RF-086)."""

from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

from nukyro.modules.admin import arco
from nukyro.modules.admin.access import AdminIdentity, admin_operation, audit
from nukyro.modules.admin.documents import MAX_BYTES, InvalidDocument, extension_for
from nukyro.modules.admin.schemas import (
    ArcoRequestIn,
    DenyIn,
    ExecuteIn,
    ExtendIn,
    VerifyIdentityIn,
    WithdrawIn,
)

router = APIRouter(prefix="/api/v1/admin/arco-requests")


def _store(request: Request):
    return request.app.state.arco_documents


def _transition(request, identity, request_id, action, operation) -> dict:
    with admin_operation(request, identity) as (conn, admin):
        result = operation(conn, admin)
        audit(conn, admin, action, "arco_request", request_id)
        view = arco.read(conn, request_id)
    return {**view, **(result or {})}


@router.post("", status_code=201)
def register(request: Request, identity: AdminIdentity, body: ArcoRequestIn):
    with admin_operation(request, identity) as (conn, admin):
        request_id = arco.register(conn, body.model_dump())
        audit(conn, admin, "create", "arco_request", request_id)
        return arco.read(conn, request_id)


@router.get("")
def list_requests(request: Request, identity: AdminIdentity):
    with admin_operation(request, identity) as (conn, admin):
        requests = arco.list_requests(conn)
        audit(conn, admin, "list", "arco_request")
    return {"arco_requests": requests}


@router.get("/{request_id}")
def read(request: Request, identity: AdminIdentity, request_id: UUID):
    with admin_operation(request, identity) as (conn, admin):
        result = arco.read(conn, request_id)
        audit(conn, admin, "read", "arco_request", request_id)
    return result


@router.post("/{request_id}/request-info")
def request_info(request: Request, identity: AdminIdentity, request_id: UUID):
    return _transition(
        request, identity, request_id, "request_info", lambda c, a: arco.request_info(c, request_id)
    )


@router.post("/{request_id}/info-received")
def info_received(request: Request, identity: AdminIdentity, request_id: UUID):
    return _transition(
        request,
        identity,
        request_id,
        "info_received",
        lambda c, a: arco.info_received(c, request_id),
    )


async def _read_document(request: Request) -> bytes:
    declared = request.headers.get("content-length")
    if declared is not None and (not declared.isdigit() or int(declared) > MAX_BYTES):
        raise HTTPException(413, "document_too_large")
    data = bytearray()
    async for chunk in request.stream():
        data += chunk
        if len(data) > MAX_BYTES:
            raise HTTPException(413, "document_too_large")
    return bytes(data)


def _attach(request: Request, identity, request_id: UUID, data: bytes, extension: str) -> dict:
    store = _store(request)
    if store is None:
        raise HTTPException(503, "documents_unavailable")
    key = None
    try:
        with admin_operation(request, identity) as (conn, admin):
            arco.lock_for_document(conn, request_id)
            key = store.save(request_id, data, extension)
            arco.attach_document(conn, request_id, key)
            audit(conn, admin, "upload_document", "arco_request", request_id)
            result = arco.read(conn, request_id)
    except BaseException:
        if key is not None:
            store.delete(key)  # la base no lo registró: no queda archivo huérfano
        raise
    return result


@router.put("/{request_id}/identity-document")
async def identity_document(request: Request, identity: AdminIdentity, request_id: UUID):
    data = await _read_document(request)
    try:
        extension = extension_for(request.headers.get("content-type"), data)
    except InvalidDocument as exc:
        status = 413 if exc.code == "document_too_large" else 415
        raise HTTPException(status, exc.code) from None
    return await run_in_threadpool(_attach, request, identity, request_id, data, extension)


@router.post("/{request_id}/verify-identity")
def verify_identity(
    request: Request, identity: AdminIdentity, request_id: UUID, body: VerifyIdentityIn
):
    return _transition(
        request,
        identity,
        request_id,
        "verify_identity",
        lambda c, a: arco.verify_identity(c, request_id, a, body.method),
    )


@router.post("/{request_id}/extend")
def extend(request: Request, identity: AdminIdentity, request_id: UUID, body: ExtendIn):
    return _transition(
        request,
        identity,
        request_id,
        "extend",
        lambda c, a: arco.extend(c, request_id, body.deadline, body.reason),
    )


@router.post("/{request_id}/accept")
def accept(request: Request, identity: AdminIdentity, request_id: UUID):
    return _transition(
        request, identity, request_id, "accept", lambda c, a: arco.accept(c, request_id)
    )


@router.post("/{request_id}/deny")
def deny(request: Request, identity: AdminIdentity, request_id: UUID, body: DenyIn):
    store = _store(request)
    return _transition(
        request,
        identity,
        request_id,
        "deny",
        lambda c, a: arco.deny(c, request_id, body.reason, store),
    )


@router.post("/{request_id}/withdraw")
def withdraw(request: Request, identity: AdminIdentity, request_id: UUID, body: WithdrawIn):
    store = _store(request)
    return _transition(
        request,
        identity,
        request_id,
        "withdraw",
        lambda c, a: arco.withdraw(c, request_id, body.reason, store),
    )


@router.post("/{request_id}/execute")
def execute(
    request: Request, identity: AdminIdentity, request_id: UUID, body: ExecuteIn | None = None
):
    store = _store(request)
    changes = body.model_dump(exclude_none=True) if body else None
    if changes is not None and not changes.get("provider_updated"):
        changes.pop("provider_updated", None)
    return _transition(
        request,
        identity,
        request_id,
        "execute",
        lambda c, a: arco.execute(c, request_id, store, changes, request.app.state.erasure_ledger),
    )
