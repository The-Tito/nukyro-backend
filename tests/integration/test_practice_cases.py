"""Publica y recorre las prácticas con los roles de la API y la base locales."""

import pytest
from practice_spec import OUTCOMES, PRACTICE, expected, load_practice, route_choices

from .conftest import WRITE, bearer


@pytest.fixture(params=PRACTICE)
def practice(request, new_client, mint):
    name = request.param
    spec = load_practice(name)
    panel = new_client()
    panel.headers.update({**WRITE, **bearer(mint(groups=["admins"]))})
    created = panel.post("/api/v1/admin/scenarios", json=spec)
    assert created.status_code == 201, created.text
    path = f"/api/v1/admin/scenario-versions/{created.json()['id']}"
    validation = panel.post(f"{path}/validate")
    assert validation.json() == {"valid": True, "issues": []}
    published = panel.post(f"{path}/publish")
    assert published.status_code == 200, published.text
    yield name, spec
    assert panel.post(f"{path}/retire").status_code == 200


def submit(person, session, kind, questions):
    path = f"{session}/assessments/{kind}"
    assessment = person.get(path)
    assert assessment.status_code == 200, assessment.text
    options = {q["key"]: next(o["key"] for o in q["options"] if o["correct"]) for q in questions}
    assert {q["key"] for q in assessment.json()["questions"]} == set(options)
    for key, option in options.items():
        answered = person.put(f"{path}/answers/{key}", json={"option_key": option}, headers=WRITE)
        assert answered.status_code == 200, answered.text
    finished = person.post(f"{path}/submit", headers=WRITE)
    assert finished.status_code == 200, finished.text


def test_practice_cases_can_be_published_and_played(person, practice):
    name, spec = practice
    found = person.get("/api/v1/entry").json()["scenarios"]
    assert {row["key"] for row in found} >= {"DEMO-BECAS", spec["key"]}
    assert (
        next(row for row in found if row["key"] == spec["key"])["introduction"]
        == spec["introduction"]
    )
    sets = spec["question_sets"]
    decisions = [n for n in spec["nodes"] if n["type"] == "decision"]
    for letter, expected_outcome in zip("abc", OUTCOMES, strict=True):
        choices = route_choices(letter)
        outcome, events, _ = expected(name, choices)
        assert outcome == expected_outcome
        started = person.post(
            "/api/v1/sessions",
            json={"scenario_key": spec["key"], "self_reported_first": letter == "a"},
            headers=WRITE,
        )
        assert started.status_code == 201, started.text
        data = started.json()
        assert data["scenario"]["title"] == spec["title"]
        session = f"/api/v1/sessions/{data['id']}"
        submit(person, session, "pretest", sets["pretest"])
        intro = person.post(f"{session}/advance", json={"from_node_key": "intro"}, headers=WRITE)
        assert intro.status_code == 200, intro.text
        for node, choice in zip(decisions, choices, strict=True):
            body = {
                "node_key": node["key"],
                "option_key": choice,
                "reason_keys": [next(r["key"] for r in node["reasons"] if r["correct"])],
            }
            decision = person.post(f"{session}/decisions", json=body, headers=WRITE)
            assert decision.status_code == 200, decision.text
        detail = person.get(session).json()
        assert detail["current_node"]["key"] == outcome
        titles = {node["key"]: node["title"] for node in spec["nodes"]}
        assert [event["title"] for event in detail["events"]] == [titles[key] for key in events]
        for kind in ("posttest", "transfer"):
            submit(person, session, kind, sets[kind])
        submit(
            person,
            session,
            "causal",
            [q for q in sets["causal"] if q["requires"] in [outcome, *events]],
        )
        assert person.get(f"{session}/summary").status_code == 200
