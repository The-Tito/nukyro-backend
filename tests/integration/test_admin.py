"""Puerta A de E7: autorización, bitácora y edición con los roles reales de la base."""

import uuid
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy

import pytest
from acceso import ADMIN, ADMIN_IDS, RUTAS, rutas_de
from demo_spec import SPEC

from .conftest import WRITE, bearer

ADMIN_URL = "/api/v1/admin"
VERSIONS = f"{ADMIN_URL}/scenario-versions"


@pytest.fixture
def panel(new_client, mint):
    client = new_client()
    client.headers.update({**WRITE, **bearer(mint(groups=["admins"]))})
    return client


@pytest.fixture
def draft_spec():
    spec = deepcopy(SPEC)
    spec["key"] = f"E7-{uuid.uuid4().hex}"
    spec["rubric_version"] = "2"
    spec["variables"][0]["indicator_label"] = "Indicador de prueba"
    spec["references"][0]["url"] = "https://example.test/reference"
    decision = next(node for node in spec["nodes"] if node["type"] == "decision")
    decision["options"][0]["description"] = "Descripción de prueba"
    decision["feedback"][0]["option"] = decision["options"][0]["key"]
    spec["question_set_requirements"] = {"transfer": False}
    return spec


def create(panel, spec):
    response = panel.post(f"{ADMIN_URL}/scenarios", json=spec)
    assert response.status_code == 201, response.text
    return response.json()


@pytest.mark.parametrize(("method", "template"), rutas_de(ADMIN))
def test_solo_los_administradores_entran_a_cada_ruta(new_client, person, mint, method, template):
    path = template.format(**ADMIN_IDS)
    body = RUTAS[(method, template)][1]
    participant = new_client()
    participant.headers.update(bearer(mint()))
    for client, status in ((person, 401), (participant, 403)):
        response = client.request(method, path, json=body, headers=WRITE)
        assert response.status_code == status, (method, path, response.text)


def test_administrador_inactivo_y_token_vencido_se_rechazan(panel, mint, superuser):
    me = panel.get(f"{ADMIN_URL}/me")
    assert me.status_code == 200 and set(me.json()) == {"id"}
    assert panel.get(f"{ADMIN_URL}/me").json() == me.json()
    admin_id = me.json()["id"]
    superuser.execute("UPDATE nukyro.admin_users SET is_active = false WHERE id = %s", (admin_id,))
    assert panel.get(f"{ADMIN_URL}/me").status_code == 403
    expired = mint(groups=["admins"], iat_offset=-4000)
    assert panel.get(f"{ADMIN_URL}/me", headers=bearer(expired)).status_code == 401
    assert (
        superuser.execute(
            "SELECT action, entity_id, detail FROM nukyro.admin_audit_log "
            "WHERE admin_user_id = %s ORDER BY id",
            (admin_id,),
        ).fetchall()
        == [("access", uuid.UUID(admin_id), {})] * 2
    )


def test_una_escritura_admin_requiere_las_cabeceras_de_origen(panel, draft_spec):
    assert (
        panel.post(
            f"{ADMIN_URL}/scenarios", json=draft_spec, headers={"X-Nukyro-Request": "0"}
        ).status_code
        == 403
    )
    assert create(panel, draft_spec)["status"] == "draft"


def test_el_documento_exportado_se_puede_reemplazar_y_copiar_sin_perder_datos(panel, draft_spec):
    draft = create(panel, draft_spec)
    path = f"{VERSIONS}/{draft['id']}"
    spec = draft["spec"]
    assert panel.get(path).json() == draft
    assert spec["rubric_version"] == "2"
    assert {row["key"]: row["indicator_label"] for row in spec["variables"]}[
        draft_spec["variables"][0]["key"]
    ] == "Indicador de prueba"
    assert any(row["url"] == "https://example.test/reference" for row in spec["references"])
    decision = next(row for row in spec["nodes"] if row["type"] == "decision")
    assert decision["options"][0]["description"] == "Descripción de prueba"
    assert decision["feedback"][0]["option"] == decision["options"][0]["key"]
    assert spec["question_set_requirements"] == {"transfer": False}
    assert panel.put(path, json=spec).json() == draft
    assert panel.post(f"{path}/publish").status_code == 200
    copy_url = f"{ADMIN_URL}/scenarios/{draft['scenario_id']}/draft"
    copied = panel.post(copy_url)
    assert copied.status_code == 201, copied.text
    assert copied.json()["based_on_version_id"] == draft["id"]
    assert copied.json()["spec"] == spec
    assert panel.post(copy_url).status_code == 409
    copy_path = f"{VERSIONS}/{copied.json()['id']}"
    assert panel.delete(copy_path).status_code == 204
    assert panel.get(copy_path).status_code == 404
    assert panel.get(path).json()["status"] == "published"


def test_reemplazo_invalido_revierte_el_contenido_y_la_bitacora(panel, draft_spec, superuser):
    draft = create(panel, draft_spec)
    path = f"{VERSIONS}/{draft['id']}"
    unknown = deepcopy(draft_spec)
    unknown["nodes"][0]["unexpected"] = True
    assert panel.put(path, json=unknown).status_code == 422
    missing = deepcopy(draft_spec)
    missing["nodes"][0]["next"] = "missing"
    assert panel.put(path, json=missing).status_code == 422
    other = {**draft_spec, "key": "other-key"}
    assert panel.put(path, json=other).status_code == 422
    assert panel.get(path).json() == draft
    assert superuser.execute(
        "SELECT action FROM nukyro.admin_audit_log WHERE entity_id = %s ORDER BY id",
        (draft["id"],),
    ).fetchall() == [("create",), ("read",)]


def test_solo_se_publica_si_supera_rf066_y_una_publicada_o_retirada_no_se_edita(panel, draft_spec):
    invalid = {**draft_spec, "question_sets": {}, "question_set_requirements": {}}
    draft = create(panel, invalid)
    path = f"{VERSIONS}/{draft['id']}"
    validation = panel.post(f"{path}/validate")
    assert validation.status_code == 200
    assert validation.json()["valid"] is False and validation.json()["issues"]
    assert panel.post(f"{path}/publish").status_code == 422
    assert panel.post(f"{path}/retire").status_code == 409
    assert panel.get(path).json()["status"] == "draft"
    assert panel.put(path, json=draft_spec).status_code == 200
    assert panel.post(f"{path}/validate").json() == {"valid": True, "issues": []}
    assert panel.post(f"{path}/publish").status_code == 200
    for status in ("published", "retired"):
        assert panel.put(path, json=draft_spec).status_code == 409
        assert panel.delete(path).status_code == 409
        assert panel.get(path).json()["status"] == status
        if status == "published":
            assert panel.post(f"{path}/retire").json()["published_version_id"] is None


def test_creacion_concurrente_de_borrador_respeta_rn16(panel, draft_spec):
    draft = create(panel, draft_spec)
    assert panel.post(f"{VERSIONS}/{draft['id']}/publish").status_code == 200
    url = f"{ADMIN_URL}/scenarios/{draft['scenario_id']}/draft"
    with ThreadPoolExecutor(2) as executor:
        responses = executor.map(lambda _: panel.post(url), range(2))
        assert sorted(response.status_code for response in responses) == [201, 409]
    listed = panel.get(f"{ADMIN_URL}/scenarios").json()["scenarios"]
    scenario = next(s for s in listed if s["id"] == draft["scenario_id"])
    assert [v["status"] for v in scenario["versions"]] == ["draft", "published"]


def test_la_bitacora_solo_guarda_atribucion_y_accion(panel, draft_spec, superuser):
    admin = panel.get(f"{ADMIN_URL}/me").json()["id"]
    draft = create(panel, {**draft_spec, "title": "Contenido que no va a la bitácora"})
    path = f"{VERSIONS}/{draft['id']}"
    assert panel.get(f"{ADMIN_URL}/scenarios").status_code == 200
    assert panel.get(path).status_code == 200
    assert panel.post(f"{path}/validate").status_code == 200
    assert panel.post(f"{path}/publish").status_code == 200
    assert panel.post(f"{path}/retire").status_code == 200
    rows = superuser.execute(
        "SELECT action, entity_type, entity_id, detail FROM nukyro.admin_audit_log "
        "WHERE admin_user_id = %s ORDER BY id",
        (admin,),
    ).fetchall()
    version_id = uuid.UUID(draft["id"])
    assert rows == [
        ("access", "admin", uuid.UUID(admin), {}),
        ("create", "scenario_version", version_id, {}),
        ("list", "scenario", None, {}),
        *[
            (action, "scenario_version", version_id, {})
            for action in ("read", "validate", "publish", "retire")
        ],
    ]
