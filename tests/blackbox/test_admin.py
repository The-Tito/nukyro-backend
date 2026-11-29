"""Un escenario creado por el panel se juega por HTTPS hasta terminar (T-24, RF-083)."""

import uuid
from copy import deepcopy

from demo_spec import SPEC
from evaluaciones import ORDEN_FINAL
from test_account import bearer, mint
from test_assessment import answer_all, do_pretest, play, submit
from test_entry import ACCEPT, WRITE, new_client

ADMIN = "/api/v1/admin"
VERSIONS = f"{ADMIN}/scenario-versions"
OUTCOME = "OUT_SOLID"


def test_escenario_creado_solo_por_api_conserva_la_version_de_una_sesion_en_curso():
    spec = deepcopy(SPEC)
    spec["key"] = f"E7-{uuid.uuid4().hex}"
    with new_client() as panel, new_client() as participant, new_client() as another:
        panel.headers.update({**WRITE, **bearer(mint(groups=["admins"]))})
        for client in (participant, another):
            assert (
                client.post("/api/v1/participants", json=ACCEPT, headers=WRITE).status_code == 201
            )
        start = {"scenario_key": spec["key"], "self_reported_first": True}
        created = panel.post(f"{ADMIN}/scenarios", json=spec)
        assert created.status_code == 201, created.text
        assert participant.post("/api/v1/sessions", json=start, headers=WRITE).status_code == 404
        first = created.json()
        assert panel.post(f"{VERSIONS}/{first['id']}/publish").status_code == 200

        first_session = participant.post("/api/v1/sessions", json=start, headers=WRITE)
        assert first_session.status_code == 201
        sid = first_session.json()["id"]
        do_pretest(participant, sid, OUTCOME)

        copied = panel.post(f"{ADMIN}/scenarios/{first['scenario_id']}/draft").json()
        second_spec = {**copied["spec"], "introduction": "Segunda versión de demostración"}
        assert panel.put(f"{VERSIONS}/{copied['id']}", json=second_spec).status_code == 200
        assert panel.post(f"{VERSIONS}/{copied['id']}/publish").status_code == 200
        assert panel.get(f"{VERSIONS}/{first['id']}").json()["status"] == "retired"

        new_session = another.post("/api/v1/sessions", json=start, headers=WRITE)
        assert new_session.status_code == 201
        assert new_session.json()["scenario"]["version_number"] == 2
        assert new_session.json()["scenario"]["introduction"] == second_spec["introduction"]
        assert panel.post(f"{VERSIONS}/{copied['id']}/retire").status_code == 200

        play(participant, sid, OUTCOME)
        for kind in ORDEN_FINAL:
            answer_all(participant, sid, OUTCOME, kind)
            assert submit(participant, sid, kind).status_code == 200
        finished = participant.get(f"/api/v1/sessions/{sid}").json()
        assert finished["state"] == "completed" and finished["current_node"]["key"] == OUTCOME
        assert finished["scenario"]["version_number"] == 1
        assert finished["scenario"]["introduction"] == spec["introduction"]
