"""Vuelve a aplicar el registro de bajas después de restaurar un respaldo (T-27, A-12, RNF-14).

Cada baja se aplica en su propia transacción y es idempotente: lo que ya no existe o ya estaba
aplicado no cambia nada. El borrado anónimo usa el rol api; la cancelación, la exclusión y la
revocación pedidas por ARCO usan el rol admin, como en la operación normal.
"""

from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy import Engine, text
from sqlalchemy.exc import DBAPIError

from nukyro.erasures import ErasureLedger


def replay(api: Engine, admin: Engine, ledger: ErasureLedger) -> dict[str, int]:
    applied = {
        "participant_erased": 0,
        "participant_excluded": 0,
        "account_cancelled": 0,
        "account_revoked": 0,
        "skipped": 0,
    }
    for entry in ledger.entries():
        kind, subject = entry["kind"], UUID(entry["id"])
        at = datetime.fromisoformat(entry["at"])
        try:
            changed = _apply(api, admin, kind, subject, at)
        except DBAPIError:
            changed = False  # ya purgado o con un estado que no admite el cambio
        applied[kind if changed else "skipped"] += 1
    return applied


def _apply(api: Engine, admin: Engine, kind: str, subject: UUID, at: datetime) -> bool:
    params = {"id": subject}
    if kind == "participant_erased":
        with api.begin() as conn:
            return conn.execute(
                text("SELECT nukyro.erase_anonymous_participant(:id)"), params
            ).scalar_one()
    if kind == "participant_excluded":
        with api.begin() as conn:
            return (
                conn.execute(
                    text(
                        "UPDATE nukyro.participants SET exclude_from_stats = true "
                        "WHERE id = :id AND NOT exclude_from_stats"
                    ),
                    params,
                ).rowcount
                > 0
            )
    if kind == "account_cancelled":
        with admin.begin() as conn:
            exists = conn.execute(
                text("SELECT EXISTS (SELECT 1 FROM nukyro.accounts WHERE id = :id)"), params
            ).scalar_one()
            if not exists:
                return False
            # Conserva el plazo original de 30 días; si ya venció, la purga queda a una hora
            return conn.execute(
                text(
                    "SELECT nukyro.block_account(:id, 'user_request', "
                    "greatest(CAST(:due AS timestamptz), now() + interval '1 hour'))"
                ),
                {**params, "due": at + timedelta(hours=720)},
            ).scalar_one()
    if kind == "account_revoked":
        with admin.begin() as conn:
            revoked = conn.execute(
                text(
                    "UPDATE nukyro.accounts SET newsletter_opt_in = false, surveys_opt_in = false "
                    "WHERE id = :id AND status = 'active' "
                    "AND (newsletter_opt_in OR surveys_opt_in) RETURNING id"
                ),
                params,
            ).scalar_one_or_none()
            if revoked is None:
                return False
            conn.execute(
                text(
                    "INSERT INTO nukyro.consent_events (account_id, consent_type, granted, source) "
                    "VALUES (:id, 'newsletter', false, 'arco_request'), "
                    "(:id, 'surveys', false, 'arco_request')"
                ),
                params,
            )
            return True
    raise ValueError(f"Tipo de baja desconocido: {kind}")
