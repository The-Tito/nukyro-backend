"""Solicitudes ARCO de cuentas desde el panel (T-25, RF-069, RF-085, RF-086, D-30, D-43).

Cada función recibe la conexión de la transacción del panel. La base guarda las transiciones, los
campos inmutables y el efecto de cada derecho (defecto 13); este módulo calcula los plazos, decide
qué transición pedir y ejecuta el derecho con los permisos del rol admin.
"""

from datetime import date
from uuid import UUID

from sqlalchemy import Connection, text

from nukyro.engine.model import DomainError
from nukyro.modules.admin import deadlines
from nukyro.modules.admin.documents import LocalDocumentStore
from nukyro.modules.rights.queries import export_data

ZONE = "America/Mexico_City"  # fecha local de los plazos
OPEN = ("received", "awaiting_info", "in_review", "accepted")
ANSWERABLE = ("received", "in_review")
PROJECTION = f"""
    id, account_id, requester_email, right_type, description, status, received_at,
    (received_at AT TIME ZONE '{ZONE}')::date AS received_on,
    info_requested_at, info_due_on, info_received_at, response_due_on, response_extended,
    response_extension_reason, responded_at, execution_due_on, execution_extended,
    execution_extension_reason, executed_at, denial_reason, withdrawal_reason, identity_verified_at,
    identity_verification_method, identity_doc_key, identity_doc_deleted_at, closed_at
"""


def calendar(conn: Connection) -> deadlines.Calendar:
    days = conn.execute(text("SELECT day FROM nukyro.non_business_days")).scalars().all()
    covered = conn.execute(
        text("SELECT covers_from, covers_to FROM nukyro.business_calendars ORDER BY covers_from")
    ).all()
    return deadlines.Calendar(frozenset(days), tuple((a, b) for a, b in covered))


def today(conn: Connection) -> date:
    return conn.execute(text(f"SELECT (now() AT TIME ZONE '{ZONE}')::date")).scalar_one()


def _load(conn: Connection, request_id: UUID, *, lock: bool):
    row = (
        conn.execute(
            text(
                f"SELECT {PROJECTION} FROM nukyro.arco_requests WHERE id = :id"
                + (" FOR UPDATE" if lock else "")
            ),
            {"id": request_id},
        )
        .mappings()
        .one_or_none()
    )
    if row is None:
        raise DomainError("not_found")
    return row


def _active_deadline(row, now: date) -> dict | None:
    kind, due = {
        "received": ("response", row["response_due_on"]),
        "in_review": ("response", row["response_due_on"]),
        "awaiting_info": ("info", row["info_due_on"]),
        "accepted": ("execution", row["execution_due_on"]),
    }.get(row["status"], (None, None))
    if kind is None:
        return None
    return {"kind": kind, "due_on": due, "overdue": now > due}


def view(row, cal: deadlines.Calendar, now: date) -> dict:
    """Proyección pública: nunca la clave del documento, solo si hay uno."""
    result = {k: v for k, v in row.items() if k not in ("identity_doc_key", "received_on")}
    result["has_identity_document"] = row["identity_doc_key"] is not None
    result["active_deadline"] = _active_deadline(row, now)
    last = max(
        d for d in (row["response_due_on"], row["info_due_on"], row["execution_due_on"]) if d
    )
    result["calendar_complete"] = cal.covers(row["received_on"], last)
    return result


def register(conn: Connection, body: dict) -> UUID:
    exists = conn.execute(
        text("SELECT EXISTS (SELECT 1 FROM nukyro.accounts WHERE id = :a)"),
        {"a": body["account_id"]},
    ).scalar_one()
    if not exists:
        raise DomainError("unknown_account")
    received = conn.execute(
        text(
            f"SELECT coalesce(CAST(:at AS timestamptz), now()) AS at, "
            f"(coalesce(CAST(:at AS timestamptz), now()) AT TIME ZONE '{ZONE}')::date AS day, "
            "coalesce(CAST(:at AS timestamptz), now()) <= now() AS past"
        ),
        {"at": body.get("received_at")},
    ).one()
    if not received.past:
        raise DomainError("received_in_future")
    due = deadlines.response_due(calendar(conn), received.day)
    return conn.execute(
        text(
            "INSERT INTO nukyro.arco_requests (account_id, requester_email, right_type, "
            "description, received_at, response_due_on) "
            "VALUES (:a, :e, :r, :d, :at, :due) RETURNING id"
        ),
        {
            "a": body["account_id"],
            "e": body["requester_email"],
            "r": body["right_type"],
            "d": body["description"],
            "at": received.at,
            "due": due.due_on,
        },
    ).scalar_one()


def list_requests(conn: Connection) -> list[dict]:
    cal, now = calendar(conn), today(conn)
    rows = conn.execute(
        text(
            f"SELECT {PROJECTION} FROM nukyro.arco_requests "
            "ORDER BY closed_at IS NOT NULL, received_at, id"
        )
    ).mappings()
    return [view(row, cal, now) for row in rows]


def read(conn: Connection, request_id: UUID) -> dict:
    return view(_load(conn, request_id, lock=False), calendar(conn), today(conn))


def _update(conn: Connection, request_id: UUID, sets: str, params: dict | None = None) -> None:
    conn.execute(
        text(f"UPDATE nukyro.arco_requests SET {sets} WHERE id = :id"),
        {"id": request_id, **(params or {})},
    )


def _require(condition: bool, code: str = "invalid_transition") -> None:
    if not condition:
        raise DomainError(code)


def request_info(conn: Connection, request_id: UUID) -> None:
    row = _load(conn, request_id, lock=True)
    _require(row["status"] == "received" and row["info_requested_at"] is None)
    cal, now = calendar(conn), today(conn)
    _require(now <= deadlines.info_request_limit(cal, row["received_on"]).due_on, "deadline_passed")
    due = deadlines.info_due(cal, now)
    _update(
        conn,
        request_id,
        "status = 'awaiting_info', info_requested_at = now(), info_due_on = :due",
        {"due": due.due_on},
    )


def info_received(conn: Connection, request_id: UUID) -> None:
    row = _load(conn, request_id, lock=True)
    _require(row["status"] == "awaiting_info")
    cal, now = calendar(conn), today(conn)
    _require(now <= row["info_due_on"], "deadline_passed")
    due = deadlines.response_due_after_info(cal, now)
    _update(
        conn,
        request_id,
        "status = 'in_review', info_received_at = now(), response_due_on = :due",
        {"due": due.due_on},
    )


def lock_for_document(conn: Connection, request_id: UUID) -> None:
    row = _load(conn, request_id, lock=True)
    _require(row["status"] in OPEN)
    # Un solo documento por solicitud: el que se recibió no se reemplaza ni se vuelve a pedir
    _require(
        row["identity_doc_key"] is None
        and row["identity_doc_deleted_at"] is None
        and row["identity_verified_at"] is None,
        "document_present",
    )


def attach_document(conn: Connection, request_id: UUID, key: str) -> None:
    _update(conn, request_id, "identity_doc_key = :key", {"key": key})


def verify_identity(conn: Connection, request_id: UUID, admin: UUID, method: str) -> None:
    row = _load(conn, request_id, lock=True)
    _require(row["status"] in OPEN and row["identity_verified_at"] is None)
    if method == "identity_document":
        _require(row["identity_doc_key"] is not None, "document_required")
    _update(
        conn,
        request_id,
        "identity_verified_at = now(), identity_verified_by = :admin, "
        "identity_verification_method = :method",
        {"admin": admin, "method": method},
    )


def extend(conn: Connection, request_id: UUID, deadline: str, reason: str) -> None:
    row = _load(conn, request_id, lock=True)
    cal, now = calendar(conn), today(conn)
    if deadline == "response":
        _require(row["status"] in ANSWERABLE and not row["response_extended"])
        due, days = row["response_due_on"], deadlines.RESPONSE_DAYS
    else:
        _require(row["status"] == "accepted" and not row["execution_extended"])
        due, days = row["execution_due_on"], deadlines.EXECUTION_DAYS
    # La ampliación se notifica dentro del plazo que amplía (Reglamento art. 97)
    _require(now <= due, "deadline_passed")
    new_due = deadlines.extension(cal, due, days)
    _update(
        conn,
        request_id,
        f"{deadline}_extended = true, {deadline}_extension_reason = :reason, "
        f"{deadline}_due_on = :due",
        {"reason": reason, "due": new_due.due_on},
    )


def accept(conn: Connection, request_id: UUID) -> None:
    row = _load(conn, request_id, lock=True)
    _require(row["status"] in ANSWERABLE)
    _require(row["identity_verified_at"] is not None, "identity_not_verified")
    due = deadlines.execution_due(calendar(conn), today(conn))
    _update(
        conn,
        request_id,
        "status = 'accepted', responded_at = now(), execution_due_on = :due",
        {"due": due.due_on},
    )


def _close(conn: Connection, row, store: LocalDocumentStore | None, sets: str, params: dict):
    key = row["identity_doc_key"]
    if key is not None:
        if store is None:
            raise DomainError("documents_unavailable")
        # Primero el archivo: si la transacción falla, repetir el cierre encuentra el archivo ya
        # borrado y lo toma por borrado (RF-086)
        store.delete(key)
    _update(
        conn,
        row["id"],
        f"{sets}, closed_at = now(), identity_doc_key = NULL, identity_doc_deleted_at = "
        "CASE WHEN identity_doc_key IS NULL THEN identity_doc_deleted_at ELSE now() END",
        params,
    )


def deny(conn: Connection, request_id: UUID, reason: str, store) -> None:
    row = _load(conn, request_id, lock=True)
    _require(row["status"] in ANSWERABLE)
    _close(
        conn,
        row,
        store,
        "status = 'denied', responded_at = now(), denial_reason = :reason",
        {"reason": reason},
    )


def withdraw(conn: Connection, request_id: UUID, reason: str, store) -> None:
    row = _load(conn, request_id, lock=True)
    _require(row["status"] in OPEN)
    if reason == "info_not_provided":
        # Se tiene por no presentada solo si venció el plazo del titular (Reglamento art. 96)
        _require(row["status"] == "awaiting_info", "invalid_transition")
        _require(today(conn) > row["info_due_on"], "deadline_not_reached")
    _close(
        conn,
        row,
        store,
        "status = 'withdrawn', withdrawal_reason = :reason",
        {"reason": reason},
    )


def _account_data(conn: Connection, account: UUID) -> dict:
    params = {"a": account}
    data = dict(
        conn.execute(
            text(
                "SELECT email, nickname, newsletter_opt_in, surveys_opt_in, status, created_at, "
                "last_login_at, blocked_at, block_reason, deletion_due_at "
                "FROM nukyro.accounts WHERE id = :a"
            ),
            params,
        )
        .mappings()
        .one()
    )
    data["consent_events"] = [
        dict(row)
        for row in conn.execute(
            text(
                "SELECT consent_type, granted, source, occurred_at FROM nukyro.consent_events "
                "WHERE account_id = :a ORDER BY occurred_at, consent_type"
            ),
            params,
        ).mappings()
    ]
    participant = conn.execute(
        text("SELECT id FROM nukyro.participants WHERE account_id = :a"), params
    ).scalar_one_or_none()
    data["participant"] = export_data(conn, participant) if participant else None
    return data


def _revoke(conn: Connection, account: UUID, status: str) -> None:
    current = conn.execute(
        text("SELECT newsletter_opt_in, surveys_opt_in FROM nukyro.accounts WHERE id = :a"),
        {"a": account},
    ).one()
    revoked = [
        kind
        for kind, granted in (
            ("newsletter", current.newsletter_opt_in),
            ("surveys", current.surveys_opt_in),
        )
        if granted
    ]
    if not revoked:
        return  # nada que revocar: también en una cuenta ya bloqueada
    _require(status == "active", "account_blocked")
    conn.execute(
        text(
            "UPDATE nukyro.accounts SET newsletter_opt_in = false, surveys_opt_in = false "
            "WHERE id = :a"
        ),
        {"a": account},
    )
    for kind in revoked:
        conn.execute(
            text(
                "INSERT INTO nukyro.consent_events (account_id, consent_type, granted, source) "
                "VALUES (:a, :k, false, 'arco_request')"
            ),
            {"a": account, "k": kind},
        )


def execute(conn: Connection, request_id: UUID, store, changes: dict | None, ledger=None) -> dict:
    """Ejecuta el derecho aceptado y cierra la solicitud.

    El acceso devuelve los datos sin guardarlos.
    """
    account = conn.execute(
        text("SELECT account_id FROM nukyro.arco_requests WHERE id = :id"), {"id": request_id}
    ).scalar_one_or_none()
    status = None
    if account is not None:
        # Orden de bloqueo del esquema: primero la cuenta, después lo que depende de ella
        status = conn.execute(
            text("SELECT status FROM nukyro.accounts WHERE id = :a FOR UPDATE"), {"a": account}
        ).scalar_one_or_none()
    row = _load(conn, request_id, lock=True)
    _require(row["status"] == "accepted")
    right, account = row["right_type"], row["account_id"]
    _require(right == "rectification" or not changes, "validation_error")
    if account is None or status is None:
        _require(right == "cancellation", "account_missing")
    result: dict = {}
    if account is not None and status is not None:
        if right == "access":
            result["data"] = _account_data(conn, account)
        elif right == "rectification":
            _require(status == "active", "account_blocked")
            _require(
                bool(changes) and changes.pop("provider_updated", False), "provider_not_updated"
            )
            _require(bool(changes), "validation_error")
            sets = ", ".join(f"{field} = :{field}" for field in sorted(changes))
            conn.execute(
                text(f"UPDATE nukyro.accounts SET {sets} WHERE id = :a"), {"a": account, **changes}
            )
        elif right == "cancellation":
            if ledger is not None:  # antes de confirmar (A-12)
                ledger.record("account_cancelled", account)
            # Mismo bloqueo que la inactividad: 30 días antes de la purga (RF-080, D-20)
            conn.execute(
                text(
                    "SELECT nukyro.block_account(:a, 'user_request', now() + interval '720 hours')"
                ),
                {"a": account},
            )
        elif right in ("opposition", "limitation"):
            participant = conn.execute(
                text("SELECT id FROM nukyro.participants WHERE account_id = :a"), {"a": account}
            ).scalar_one_or_none()
            if ledger is not None and participant is not None:
                ledger.record("participant_excluded", participant)
            # D-30 y D-43: se conservan los datos y la cuenta sale de reportes, encuesta y archivo
            conn.execute(
                text(
                    "UPDATE nukyro.participants SET exclude_from_stats = true "
                    "WHERE account_id = :a AND NOT exclude_from_stats"
                ),
                {"a": account},
            )
        elif right == "revocation":
            if ledger is not None:
                ledger.record("account_revoked", account)
            _revoke(conn, account, status)
    _close(conn, row, store, "status = 'executed', executed_at = now()", {})
    return result
