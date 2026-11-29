"""Autorización del panel y bitácora de operaciones (T-23, RF-081 y RF-087)."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated, Literal
from uuid import UUID

from fastapi import Depends, HTTPException, Request
from sqlalchemy import Connection, text
from sqlalchemy.exc import DataError, IntegrityError

from nukyro.auth import require_identity
from nukyro.engine.model import DomainError
from nukyro.identity import Identity

Entity = Literal["admin", "scenario", "scenario_version", "arco_request"]
Action = Literal[
    "access",
    "list",
    "read",
    "create",
    "copy",
    "replace",
    "validate",
    "publish",
    "retire",
    "delete",
    "request_info",
    "info_received",
    "upload_document",
    "verify_identity",
    "extend",
    "accept",
    "deny",
    "withdraw",
    "execute",
]
# Códigos de ARCO que el panel distingue (409 salvo los indicados)
ARCO_CODES = {
    "invalid_transition": 409,
    "identity_not_verified": 409,
    "deadline_passed": 409,
    "deadline_not_reached": 409,
    "document_present": 409,
    "document_required": 409,
    "account_missing": 409,
    "account_blocked": 409,
    "provider_not_updated": 409,
    "unknown_account": 422,
    "received_in_future": 422,
    "validation_error": 422,
    "documents_unavailable": 503,
}


def require_admin_identity(request: Request) -> Identity:
    return require_identity(request, admin=True)


AdminIdentity = Annotated[Identity, Depends(require_admin_identity)]


def _admin(conn: Connection, identity: Identity) -> UUID:
    # El bloqueo comparte lectura con otras peticiones y ordena una desactivación concurrente.
    select_admin = text(
        "SELECT id, is_active FROM nukyro.admin_users WHERE cognito_sub = :sub FOR SHARE"
    )
    params = {"sub": identity.sub}
    admin = conn.execute(select_admin, params).one_or_none()
    if admin is None:
        conn.execute(
            text(
                "INSERT INTO nukyro.admin_users (cognito_sub, email, display_name) "
                "VALUES (:sub, :email, :name) ON CONFLICT (cognito_sub) DO NOTHING"
            ),
            {**params, "email": identity.email or "", "name": identity.nickname or "Administrador"},
        )
        admin = conn.execute(select_admin, params).one()
    if not admin.is_active:
        raise HTTPException(403)
    return admin.id


@contextmanager
def admin_operation(request: Request, identity: Identity) -> Iterator[tuple[Connection, UUID]]:
    """Mantiene autorización, operación y bitácora dentro de la misma transacción."""
    try:
        with request.app.state.engines["admin"].begin() as conn:
            yield conn, _admin(conn, identity)
    except DomainError as exc:
        status = {
            "not_found": 404,
            "not_draft": 409,
            "not_published": 409,
            "admin_inactive": 403,
            "scenario_key_mismatch": 422,
            "unknown_reference": 422,
            **ARCO_CODES,
        }.get(exc.code)
        if status is None:
            raise
        raise HTTPException(status, exc.code) from None
    except IntegrityError as exc:
        state = getattr(exc.orig, "sqlstate", None)
        if state == "23505":
            raise HTTPException(409) from None
        if state in {"23503", "23514"}:
            raise HTTPException(422) from None
        raise
    except DataError:
        raise HTTPException(422) from None


def audit(conn: Connection, admin: UUID, action: Action, entity: Entity, entity_id=None) -> None:
    """Registra campos cerrados. El detalle de la fila queda vacío."""
    conn.execute(
        text(
            "INSERT INTO nukyro.admin_audit_log (admin_user_id, action, entity_type, entity_id) "
            "VALUES (:admin, :action, :entity, :id)"
        ),
        {"admin": admin, "action": action, "entity": entity, "id": entity_id},
    )
