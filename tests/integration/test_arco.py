"""T-25: solicitudes ARCO por HTTPS con los roles reales de la base (RF-069, RF-085 a RF-087).

Las fechas de plazo se mueven con `session_replication_role = replica` solo para preparar cada caso:
así se prueba el último día de cada plazo sin esperar semanas. La API nunca se salta la guarda.
"""

import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta

import pytest

from nukyro.db import make_engine
from nukyro.identity_provider import LocalIdentityProvider
from nukyro.modules.admin import deadlines
from nukyro.retention import run_retention

from .conftest import ACCEPT, WRITE, bearer, compose

ARCO = "/api/v1/admin/arco-requests"
SCENARIO = {"scenario_key": "DEMO-BECAS", "self_reported_first": True}
PDF = b"%PDF-1.7\n" + b"0" * 64
DOCS = "/var/lib/nukyro/arco-documents"
ZONE = "America/Mexico_City"


@pytest.fixture
def panel(new_client, mint):
    client = new_client()
    client.headers.update({**WRITE, **bearer(mint(groups=["admins"]))})
    return client


@pytest.fixture
def account(new_client, mint, superuser):
    """Cuenta con participante y una sesión: (id, correo)."""

    def make(**consents):
        client, email = new_client(), f"{uuid.uuid4().hex[:12]}@example.test"
        headers = {**WRITE, **bearer(mint(email=email))}
        assert (
            client.post("/api/v1/account/login", json=consents, headers=headers).status_code == 200
        )
        assert client.post("/api/v1/participants", json=ACCEPT, headers=headers).status_code == 201
        assert client.post("/api/v1/sessions", json=SCENARIO, headers=headers).status_code == 201
        row = superuser.execute(
            "SELECT id FROM nukyro.accounts WHERE email = %s", (email,)
        ).fetchone()
        return row[0], email

    return make


def register(panel, account_id, email, right="access", **extra):
    body = {
        "account_id": str(account_id),
        "requester_email": email,
        "right_type": right,
        "description": "Solicitud de prueba",
        **extra,
    }
    response = panel.post(ARCO, json=body)
    assert response.status_code == 201, response.text
    return response.json()


def act(panel, request_id, action, body=None, status=200):
    response = panel.post(f"{ARCO}/{request_id}/{action}", json=body)
    assert response.status_code == status, (action, response.text)
    return response.json()


def code(response):
    return response.json()["error"]["code"]


def calendar_and_today(superuser):
    days = frozenset(r[0] for r in superuser.execute("SELECT day FROM nukyro.non_business_days"))
    covered = tuple(
        superuser.execute("SELECT covers_from, covers_to FROM nukyro.business_calendars").fetchall()
    )
    today = superuser.execute(f"SELECT (now() AT TIME ZONE '{ZONE}')::date").fetchone()[0]
    return deadlines.Calendar(days, covered), today


def prepare(superuser, request_id, **fields):
    """Mueve fechas de la solicitud para preparar el caso, sin pasar por la guarda."""
    sets = ", ".join(f"{name} = %({name})s" for name in fields)
    with superuser.transaction():
        superuser.execute("SET LOCAL session_replication_role = replica")
        superuser.execute(
            f"UPDATE nukyro.arco_requests SET {sets} WHERE id = %(id)s",
            {**fields, "id": request_id},
        )


def ready_to_execute(panel, superuser, account_id, email, right):
    """Solicitud verificada y aceptada cuyo plazo de ejecución vence hoy (último día)."""
    request = register(panel, account_id, email, right)
    act(panel, request["id"], "verify-identity", {"method": "account_data"})
    act(panel, request["id"], "accept")
    _, today = calendar_and_today(superuser)
    prepare(superuser, request["id"], execution_due_on=today)
    viewed = panel.get(f"{ARCO}/{request['id']}").json()
    assert viewed["active_deadline"] == {
        "kind": "execution",
        "due_on": today.isoformat(),
        "overdue": False,
    }
    return request["id"]


def documents_in(request_id) -> int:
    output = compose("exec", "-T", "api", "sh", "-c", f"find {DOCS}/{request_id} -type f | wc -l")
    return int(output.strip() or 0)


# ------------------------------- RF-085: alta y plazos -------------------------------


def test_rf085_el_alta_calcula_el_plazo_habil_y_rechaza_lo_que_no_cuadra(panel, account, superuser):
    account_id, email = account()
    cal, today = calendar_and_today(superuser)
    request = register(panel, account_id, email)
    expected = deadlines.response_due(cal, today)
    assert request["status"] == "received"
    assert request["response_due_on"] == expected.due_on.isoformat()
    assert request["calendar_complete"] is cal.covers(today, expected.due_on)
    assert request["active_deadline"]["overdue"] is False
    assert request["has_identity_document"] is False and "identity_doc_key" not in request
    listed = panel.get(ARCO).json()["arco_requests"]
    assert request["id"] in {item["id"] for item in listed}

    future = (datetime.now(UTC) + timedelta(days=1)).isoformat()
    response = panel.post(
        ARCO,
        json={
            "account_id": str(account_id),
            "requester_email": email,
            "right_type": "access",
            "description": "Futura",
            "received_at": future,
        },
    )
    assert (response.status_code, code(response)) == (422, "received_in_future")
    response = panel.post(
        ARCO,
        json={
            "account_id": str(uuid.uuid4()),
            "requester_email": email,
            "right_type": "access",
            "description": "Sin cuenta",
        },
    )
    assert (response.status_code, code(response)) == (422, "unknown_account")
    assert panel.post(ARCO, json={"right_type": "olvido"}).status_code == 422


def test_rf085_el_ultimo_dia_no_vence_y_el_siguiente_si(panel, account, superuser):
    account_id, email = account()
    request_id = register(panel, account_id, email)["id"]
    _, today = calendar_and_today(superuser)
    prepare(superuser, request_id, response_due_on=today)
    assert panel.get(f"{ARCO}/{request_id}").json()["active_deadline"]["overdue"] is False
    prepare(superuser, request_id, response_due_on=today - timedelta(days=1))
    assert panel.get(f"{ARCO}/{request_id}").json()["active_deadline"]["overdue"] is True
    # Vencido el plazo ya no se amplía: la ampliación se notifica dentro de él (Reglamento art. 97)
    response = panel.post(
        f"{ARCO}/{request_id}/extend", json={"deadline": "response", "reason": "data_location"}
    )
    assert (response.status_code, code(response)) == (409, "deadline_passed")


def test_rf085_una_sola_ampliacion_por_plazo_y_por_un_periodo_igual(panel, account, superuser):
    account_id, email = account()
    request = register(panel, account_id, email)
    cal, _ = calendar_and_today(superuser)
    original = date.fromisoformat(request["response_due_on"])
    body = {"deadline": "response", "reason": "request_volume"}
    extended = act(panel, request["id"], "extend", body)
    assert extended["response_extended"] is True
    assert extended["response_due_on"] == (
        deadlines.extension(cal, original, 20).due_on.isoformat()
    )
    assert code(panel.post(f"{ARCO}/{request['id']}/extend", json=body)) == "invalid_transition"
    response = panel.post(
        f"{ARCO}/{request['id']}/extend", json={"deadline": "execution", "reason": "data_location"}
    )
    assert code(response) == "invalid_transition"  # todavía no está aceptada
    act(panel, request["id"], "verify-identity", {"method": "account_data"})
    accepted = act(panel, request["id"], "accept")
    first = act(
        panel, request["id"], "extend", {"deadline": "execution", "reason": "data_location"}
    )
    assert first["execution_due_on"] == (
        deadlines.extension(
            cal, date.fromisoformat(accepted["execution_due_on"]), 15
        ).due_on.isoformat()
    )
    response = panel.post(
        f"{ARCO}/{request['id']}/extend", json={"deadline": "execution", "reason": "data_location"}
    )
    assert (response.status_code, code(response)) == (409, "invalid_transition")
    assert (
        panel.post(
            f"{ARCO}/{request['id']}/extend", json={"deadline": "response", "reason": "porque sí"}
        ).status_code
        == 422
    )


def test_rf085_el_requerimiento_es_unico_y_reinicia_el_plazo_de_respuesta(
    panel, account, superuser
):
    account_id, email = account()
    cal, today = calendar_and_today(superuser)
    request_id = register(panel, account_id, email, "rectification")["id"]
    waiting = act(panel, request_id, "request-info")
    assert waiting["status"] == "awaiting_info"
    assert waiting["info_due_on"] == deadlines.info_due(cal, today).due_on.isoformat()
    assert waiting["active_deadline"]["kind"] == "info"
    assert code(panel.post(f"{ARCO}/{request_id}/request-info")) == "invalid_transition"
    reviewed = act(panel, request_id, "info-received")
    assert reviewed["status"] == "in_review"
    assert reviewed["response_due_on"] == (
        deadlines.response_due_after_info(cal, today).due_on.isoformat()
    )
    assert code(panel.post(f"{ARCO}/{request_id}/request-info")) == "invalid_transition"

    # El requerimiento se hace dentro de los 5 días siguientes a la recepción
    late = register(panel, account_id, email)["id"]
    prepare(superuser, late, received_at=datetime.now(UTC) - timedelta(days=30))
    response = panel.post(f"{ARCO}/{late}/request-info")
    assert (response.status_code, code(response)) == (409, "deadline_passed")

    # Sin respuesta del titular queda como no presentada, pero solo vencidos sus 10 días
    silent = register(panel, account_id, email)["id"]
    act(panel, silent, "request-info")
    response = panel.post(f"{ARCO}/{silent}/withdraw", json={"reason": "info_not_provided"})
    assert (response.status_code, code(response)) == (409, "deadline_not_reached")
    prepare(superuser, silent, info_due_on=today - timedelta(days=1))
    response = panel.post(f"{ARCO}/{silent}/info-received")
    assert (response.status_code, code(response)) == (409, "deadline_passed")
    closed = act(panel, silent, "withdraw", {"reason": "info_not_provided"})
    assert (closed["status"], closed["withdrawal_reason"]) == ("withdrawn", "info_not_provided")
    assert closed["closed_at"] is not None and closed["active_deadline"] is None


# --------------------------- RF-069: verificación manual ---------------------------


def test_rf069_sin_verificar_la_identidad_no_se_acepta_ni_se_ejecuta(panel, account):
    account_id, email = account()
    request_id = register(panel, account_id, email, "cancellation")["id"]
    response = panel.post(f"{ARCO}/{request_id}/accept")
    assert (response.status_code, code(response)) == (409, "identity_not_verified")
    response = panel.post(f"{ARCO}/{request_id}/execute")
    assert (response.status_code, code(response)) == (409, "invalid_transition")
    response = panel.post(
        f"{ARCO}/{request_id}/verify-identity", json={"method": "identity_document"}
    )
    assert (response.status_code, code(response)) == (409, "document_required")
    verified = act(panel, request_id, "verify-identity", {"method": "account_data"})
    assert verified["identity_verification_method"] == "account_data"
    assert verified["identity_verified_at"] is not None
    assert code(
        panel.post(f"{ARCO}/{request_id}/verify-identity", json={"method": "account_data"})
    ) == ("invalid_transition")
    # Negar por identidad no acreditada no exige verificarla
    other = register(panel, account_id, email)["id"]
    denied = act(panel, other, "deny", {"reason": "identity_not_accredited"})
    assert (denied["status"], denied["denial_reason"]) == ("denied", "identity_not_accredited")


# ---------------------------- RF-086: documento de identidad ----------------------------


def test_rf086_el_documento_se_valida_es_unico_y_no_queda_al_cerrar(panel, account):
    account_id, email = account()
    request_id = register(panel, account_id, email)["id"]
    url = f"{ARCO}/{request_id}/identity-document"
    fake = panel.put(url, content=b"MZ\x90\x00" + b"0" * 64, headers={"Content-Type": "image/png"})
    assert (fake.status_code, code(fake)) == (415, "invalid_document")
    big = panel.put(
        url,
        content=b"%PDF-" + b"0" * (5 * 1024 * 1024),
        headers={"Content-Type": "application/pdf"},
    )
    assert (big.status_code, code(big)) == (413, "document_too_large")
    saved = panel.put(url, content=PDF, headers={"Content-Type": "application/pdf"})
    assert saved.status_code == 200, saved.text
    assert saved.json()["has_identity_document"] is True
    assert documents_in(request_id) == 1
    again = panel.put(url, content=PDF, headers={"Content-Type": "application/pdf"})
    assert (again.status_code, code(again)) == (409, "document_present")
    act(panel, request_id, "verify-identity", {"method": "identity_document"})
    act(panel, request_id, "accept")
    executed = act(panel, request_id, "execute")
    assert executed["status"] == "executed" and executed["has_identity_document"] is False
    assert executed["identity_doc_deleted_at"] is not None
    assert documents_in(request_id) == 0


def test_rf086_cerrar_con_el_archivo_ya_borrado_no_falla(panel, account, superuser):
    account_id, email = account()
    request_id = register(panel, account_id, email)["id"]
    saved = panel.put(
        f"{ARCO}/{request_id}/identity-document",
        content=PDF,
        headers={"Content-Type": "application/pdf"},
    )
    assert saved.status_code == 200
    compose("exec", "-T", "api", "sh", "-c", f"rm -f {DOCS}/{request_id}/*")
    denied = act(panel, request_id, "deny", {"reason": "data_not_held"})
    assert denied["status"] == "denied" and denied["has_identity_document"] is False
    assert superuser.execute(
        "SELECT identity_doc_key IS NULL AND identity_doc_deleted_at IS NOT NULL "
        "FROM nukyro.arco_requests WHERE id = %s",
        (request_id,),
    ).fetchone() == (True,)
    assert code(panel.post(f"{ARCO}/{request_id}/deny", json={"reason": "data_not_held"})) == (
        "invalid_transition"
    )


# ------------------------ Los seis derechos en su último día ------------------------


def test_acceso_devuelve_los_datos_de_la_cuenta_sin_guardarlos(panel, account, superuser):
    account_id, email = account()
    request_id = ready_to_execute(panel, superuser, account_id, email, "access")
    executed = act(panel, request_id, "execute")
    data = executed["data"]
    assert data["email"] == email and len(data["participant"]["sessions"]) == 1
    assert {e["source"] for e in data["consent_events"]} == {"registration"}
    assert executed["status"] == "executed"


def test_rectificacion_exige_el_cambio_en_el_proveedor_y_lo_copia(panel, account, superuser):
    account_id, email = account()
    request_id = ready_to_execute(panel, superuser, account_id, email, "rectification")
    response = panel.post(f"{ARCO}/{request_id}/execute", json={"nickname": "Corregido"})
    assert (response.status_code, code(response)) == (409, "provider_not_updated")
    response = panel.post(f"{ARCO}/{request_id}/execute", json={"provider_updated": True})
    assert (response.status_code, code(response)) == (422, "validation_error")
    act(panel, request_id, "execute", {"nickname": "Corregido", "provider_updated": True})
    assert superuser.execute(
        "SELECT nickname FROM nukyro.accounts WHERE id = %s", (account_id,)
    ).fetchone() == ("Corregido",)


def test_cancelacion_bloquea_la_cuenta_30_dias_antes_de_la_purga(panel, account, superuser):
    account_id, email = account()
    request_id = ready_to_execute(panel, superuser, account_id, email, "cancellation")
    act(panel, request_id, "execute")
    status, reason, days = superuser.execute(
        "SELECT status, block_reason, deletion_due_at - blocked_at FROM nukyro.accounts "
        "WHERE id = %s",
        (account_id,),
    ).fetchone()
    assert (status, reason, days) == ("blocked", "user_request", timedelta(days=30))


@pytest.mark.parametrize("right", ["opposition", "limitation"])
def test_oposicion_y_limitacion_conservan_los_datos_y_excluyen_de_estadisticas(
    panel, account, superuser, right
):
    account_id, email = account()
    request_id = ready_to_execute(panel, superuser, account_id, email, right)
    act(panel, request_id, "execute")
    assert superuser.execute(
        "SELECT p.exclude_from_stats, count(s.id) FROM nukyro.participants p "
        "JOIN nukyro.sessions s ON s.participant_id = p.id WHERE p.account_id = %s "
        "GROUP BY p.exclude_from_stats",
        (account_id,),
    ).fetchone() == (True, 1)
    assert superuser.execute(
        "SELECT status FROM nukyro.accounts WHERE id = %s", (account_id,)
    ).fetchone() == ("active",)


def test_revocacion_apaga_los_consentimientos_y_deja_constancia(panel, account, superuser):
    account_id, email = account(newsletter_opt_in=True, surveys_opt_in=True)
    request_id = ready_to_execute(panel, superuser, account_id, email, "revocation")
    act(panel, request_id, "execute")
    assert superuser.execute(
        "SELECT newsletter_opt_in, surveys_opt_in FROM nukyro.accounts WHERE id = %s", (account_id,)
    ).fetchone() == (False, False)
    assert superuser.execute(
        "SELECT consent_type, granted FROM nukyro.consent_events "
        "WHERE account_id = %s AND source = 'arco_request' ORDER BY consent_type",
        (account_id,),
    ).fetchall() == [("newsletter", False), ("surveys", False)]


def test_revocacion_sin_consentimientos_se_cierra_aunque_la_cuenta_este_bloqueada(
    panel, account, superuser
):
    account_id, email = account()
    request_id = ready_to_execute(panel, superuser, account_id, email, "revocation")
    superuser.execute(
        "SELECT nukyro.block_account(%s, 'user_request', now() + interval '720 hours')",
        (account_id,),
    )
    assert act(panel, request_id, "execute")["status"] == "executed"


def test_un_cuerpo_de_rectificacion_no_se_acepta_en_otro_derecho(panel, account, superuser):
    account_id, email = account()
    request_id = ready_to_execute(panel, superuser, account_id, email, "opposition")
    response = panel.post(
        f"{ARCO}/{request_id}/execute", json={"nickname": "X", "provider_updated": True}
    )
    assert (response.status_code, code(response)) == (422, "validation_error")


# ------------------------------ Concurrencia y bitácora ------------------------------


def test_dos_aceptaciones_simultaneas_dejan_una_sola(panel, account, new_client, mint):
    account_id, email = account()
    request_id = register(panel, account_id, email)["id"]
    act(panel, request_id, "verify-identity", {"method": "account_data"})
    others = []
    for _ in range(2):
        client = new_client()
        client.headers.update({**WRITE, **bearer(mint(groups=["admins"]))})
        others.append(client)
    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = sorted(
            pool.map(lambda c: c.post(f"{ARCO}/{request_id}/accept").status_code, others)
        )
    assert statuses == [200, 409]


def test_rf087_la_bitacora_registra_cada_accion_sin_datos_de_la_solicitud(
    panel, account, superuser
):
    account_id, email = account()
    request_id = register(panel, account_id, email)["id"]
    act(panel, request_id, "verify-identity", {"method": "account_data"})
    act(panel, request_id, "accept")
    act(panel, request_id, "execute")
    rows = superuser.execute(
        "SELECT action, detail FROM nukyro.admin_audit_log "
        "WHERE entity_type = 'arco_request' AND entity_id = %s ORDER BY id",
        (request_id,),
    ).fetchall()
    assert [action for action, _ in rows] == ["create", "verify_identity", "accept", "execute"]
    assert all(detail == {} for _, detail in rows)
    assert not superuser.execute(
        "SELECT 1 FROM nukyro.admin_audit_log WHERE detail::text LIKE %s", (f"%{email}%",)
    ).fetchone()


# ------------------------------- RET-07: purga a 12 meses -------------------------------


def test_ret07_la_purga_borra_la_solicitud_cerrada_a_los_12_meses(
    panel, account, superuser, settings, issuer_url, secrets
):
    at = datetime(2001, 2, 28, 12, tzinfo=UTC)
    account_id, email = account()
    ids = []
    for _ in range(2):
        request_id = register(panel, account_id, email)["id"]
        act(panel, request_id, "deny", {"reason": "data_not_held"})
        ids.append(request_id)
    open_id = register(panel, account_id, email)["id"]
    prepare(superuser, ids[0], closed_at=datetime(2000, 2, 28, 12, tzinfo=UTC))
    prepare(
        superuser,
        ids[1],
        closed_at=datetime(2000, 2, 28, 12, tzinfo=UTC) + timedelta(microseconds=1),
    )
    engine = make_engine(settings, "jobs")
    provider = LocalIdentityProvider(issuer_url, secrets["NUKYRO_LOCAL_IDENTITY_ADMIN_KEY"])
    try:
        first = run_retention(engine, provider, at)
        second = run_retention(engine, provider, at)
    finally:
        engine.dispose()
    assert (first["arco_requests_purged"], second["arco_requests_purged"]) == (1, 0)
    remaining = {
        str(row[0])
        for row in superuser.execute(
            "SELECT id FROM nukyro.arco_requests WHERE id::text = ANY(%s)", ([*ids, open_id],)
        )
    }
    assert remaining == {ids[1], open_id}
