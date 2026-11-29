"""T-27: respaldo y restauración sin devolver a quien se dio de baja (RNF-14, A-12).

Se respalda, luego tres personas se dan de baja por caminos distintos (borrado anónimo, oposición y
cancelación ARCO de una cuenta) y se restaura en una base aparte con `scripts/restaurar`, que aplica
el registro de bajas y corre la retención. La base en uso por las demás pruebas no se toca.
"""

import json
import subprocess
import uuid
from pathlib import Path

import pytest

from .conftest import ACCEPT, WRITE, bearer, connect, participant_id

RAIZ = Path(__file__).resolve().parents[2]
ARCO = "/api/v1/admin/arco-requests"
SCENARIO = {"scenario_key": "DEMO-BECAS", "self_reported_first": True}


def run(*cmd: str) -> str:
    result = subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def anonymous(new_client):
    client = new_client()
    assert client.post("/api/v1/participants", json=ACCEPT, headers=WRITE).status_code == 201
    assert client.post("/api/v1/sessions", json=SCENARIO, headers=WRITE).status_code == 201
    return client


@pytest.fixture
def restored(settings, secrets, superuser):
    name = f"nukyro_restaurada_{uuid.uuid4().hex[:8]}"
    yield name
    superuser.execute(f"DROP DATABASE IF EXISTS {name} WITH (FORCE)")


def test_t27_restaurar_no_devuelve_a_quien_se_dio_de_baja(
    new_client, mint, superuser, settings, secrets, tmp_path, restored
):
    erased, opposed, control = (anonymous(new_client) for _ in range(3))
    ids = {
        name: participant_id(superuser, c)
        for name, c in (("erased", erased), ("opposed", opposed), ("control", control))
    }
    email = f"{uuid.uuid4().hex[:12]}@example.test"
    holder = new_client()
    headers = {**WRITE, **bearer(mint(email=email))}
    assert holder.post("/api/v1/account/login", json={}, headers=headers).status_code == 200
    account = superuser.execute(
        "SELECT id FROM nukyro.accounts WHERE email = %s", (email,)
    ).fetchone()[0]

    dump = tmp_path / "nukyro.dump"
    run("scripts/respaldo", str(dump))
    assert dump.stat().st_size > 0 and (dump.stat().st_mode & 0o777) == 0o600

    assert erased.delete("/api/v1/participants/me/data", headers=WRITE).status_code == 204
    assert (
        opposed.put("/api/v1/participants/me/statistics-opposition", headers=WRITE).status_code
        == 204
    )
    panel = new_client()
    panel.headers.update({**WRITE, **bearer(mint(groups=["admins"]))})
    body = {
        "account_id": str(account),
        "requester_email": email,
        "right_type": "cancellation",
        "description": "Cancelar mi cuenta",
    }
    request_id = panel.post(ARCO, json=body).json()["id"]
    for action, payload in (
        ("verify-identity", {"method": "account_data"}),
        ("accept", None),
        ("execute", None),
    ):
        assert panel.post(f"{ARCO}/{request_id}/{action}", json=payload).status_code == 200

    output = run("scripts/restaurar", str(dump), restored)
    replayed = json.loads(
        next(line for line in output.splitlines() if "participant_erased" in line)
    )
    # Las tres bajas posteriores al respaldo se aplicaron; las anteriores ya venían en él
    assert replayed["participant_erased"] >= 1 and replayed["account_cancelled"] >= 1
    assert replayed["participant_excluded"] >= 1

    with connect(settings, "postgres", secrets["NUKYRO_DB_SUPERUSER_PASSWORD"], restored) as db:
        present = {
            row[0]
            for row in db.execute(
                "SELECT id FROM nukyro.participants WHERE id = ANY(%s)", (list(ids.values()),)
            )
        }
        assert ids["erased"] not in present  # la baja posterior al respaldo no se deshizo
        assert {ids["opposed"], ids["control"]} <= present
        assert db.execute(
            "SELECT exclude_from_stats FROM nukyro.participants WHERE id = %s", (ids["opposed"],)
        ).fetchone() == (True,)
        assert db.execute(
            "SELECT exclude_from_stats FROM nukyro.participants WHERE id = %s", (ids["control"],)
        ).fetchone() == (False,)
        assert db.execute(
            "SELECT status, block_reason FROM nukyro.accounts WHERE id = %s", (account,)
        ).fetchone() == ("blocked", "user_request")
        # El contenido publicado y el calendario de ARCO vuelven completos
        assert db.execute(
            "SELECT count(*) FROM nukyro.scenarios WHERE key = 'DEMO-BECAS'"
        ).fetchone() == (1,)
        assert db.execute("SELECT count(*) FROM nukyro.non_business_days").fetchone() == (13,)
