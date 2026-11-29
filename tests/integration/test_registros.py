"""T-27: la salida de la API no guarda datos de las personas ni secretos (RNF-15).

Un recorrido con correo, token, cookie, respuestas y texto de una solicitud ARCO; después se revisa
toda la salida del contenedor de la API (también la de las pruebas anteriores de la suite).
"""

import re
import uuid

from .conftest import ACCEPT, WRITE, bearer, compose, secret_of

SCENARIO = {"scenario_key": "DEMO-BECAS", "self_reported_first": True}


def test_t27_los_registros_no_contienen_correos_tokens_cookies_ni_textos(
    new_client, mint, superuser
):
    marker = uuid.uuid4().hex
    email = f"registro-{marker[:10]}@example.test"
    token = mint(email=email)
    client = new_client()
    headers = {**WRITE, **bearer(token)}
    assert client.post("/api/v1/account/login", json={}, headers=headers).status_code == 200
    person = new_client()
    assert person.post("/api/v1/participants", json=ACCEPT, headers=WRITE).status_code == 201
    secret = secret_of(person)
    assert person.post("/api/v1/sessions", json=SCENARIO, headers=WRITE).status_code == 201
    assert person.get("/api/v1/sessions/no-existe").status_code == 404

    account = superuser.execute(
        "SELECT id FROM nukyro.accounts WHERE email = %s", (email,)
    ).fetchone()[0]
    panel = new_client()
    panel.headers.update({**WRITE, **bearer(mint(groups=["admins"]))})
    description = f"Texto privado {marker}"
    body = {
        "account_id": str(account),
        "requester_email": email,
        "right_type": "access",
        "description": description,
    }
    assert panel.post("/api/v1/admin/arco-requests", json=body).status_code == 201

    logs = compose("logs", "--no-color", "api")
    assert "/api/v1/participants" in logs  # se registra método, ruta y estado
    for leaked in (email, token, secret, description, marker):
        assert leaked not in logs
    assert not re.search(r"[\w.+-]+@example\.test", logs), "un correo quedó en los registros"
    assert not re.search(r"eyJ[\w-]{10,}\.[\w-]{10,}\.", logs), "un token quedó en los registros"
    assert "Traceback" not in logs
