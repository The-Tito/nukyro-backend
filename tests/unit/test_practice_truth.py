"""Compara las 3⁸ rutas de cada práctica con el motor y verifica las claves causales."""

from itertools import product

import pytest
from demo_spec import rows
from practice_spec import OUTCOMES, PRACTICE, expected, load_practice

from nukyro.engine.engine import advance, decide, initial_state
from nukyro.modules.simulation.service import _content


@pytest.mark.parametrize("name", PRACTICE)
def test_practice_routes(name):
    spec = load_practice(name)
    content = _content(rows(spec))
    decisions = [node for node in spec["nodes"] if node["type"] == "decision"]
    assert [node["key"] for node in decisions] == [f"D{step}" for step in range(1, 9)]
    sets = spec["question_sets"]
    assert {kind: len(questions) for kind, questions in sets.items()} == {
        "pretest": 6,
        "posttest": 6,
        "transfer": 5,
        "causal": 5,
    }
    assert {q["assesses"] for kind, qs in sets.items() if kind != "causal" for q in qs} == {
        node["key"] for node in decisions
    }
    outcomes, event_sequences = set(), set()
    for choices in product(*[[option["key"] for option in node["options"]] for node in decisions]):
        outcome, events, states = expected(name, choices)
        state = advance(content, initial_state(content), "intro").state
        triggered = []
        for node, choice, scores in zip(decisions, choices, states, strict=True):
            key = node["key"]
            reason = next(reason.key for reason in content.nodes[key].reasons if reason.correct)
            result = decide(content, state, key, choice, [reason])
            state = result.state
            assert state.values == scores, (name, choices, key)
            triggered += [a.target_key for a in result.activations if a.kind == "event"]
        assert (state.current_node_key, triggered) == (outcome, events), choices
        outcomes.add(outcome)
        event_sequences.add(tuple(events))
        shown = [q for q in sets["causal"] if q["requires"] in [outcome, *events]]
        assert len(shown) == 1 + len(events)
        for question in shown:
            check_causal(name, question, outcome, states)
    assert outcomes == set(OUTCOMES)
    assert event_sequences == {(), ("EV_TESTS",), ("EV_RELEASE",), ("EV_TESTS", "EV_RELEASE")}


def check_causal(name, question, outcome, states):
    primary, secondary, _, _ = PRACTICE[name]
    node = question["requires"]
    if node in {"EV_TESTS", "EV_RELEASE"}:
        variable, step = (secondary, 6) if node == "EV_TESTS" else (primary, 7)
        label = load_labels(name)[variable]
        score = states[step - 1][variable]
        claims = {
            f"El indicador de {label} quedó en 4 o menos al terminar D{step}.": score <= 4,
            f"El indicador de {label} quedó en 7 o más al terminar D{step}.": score >= 7,
            f"El indicador de {label} empezó en 4 o menos.": False,
            f"El indicador de {label} ya era de 4 o menos al inicio de la partida.": False,
        }
    else:
        limited = (
            "Al menos un indicador quedó debajo de 7 y no se cumplió ninguna condición de pausa."
        )
        claims = {
            "Los tres indicadores quedaron en 7 o más.": outcome == "OUT_READY",
            limited: outcome == "OUT_LIMITED",
        }
        p, s, t = (load_labels(name)[key] for key in PRACTICE[name][:3])
        pause = (
            f"El indicador de {p} quedó en 3 o menos, o los de {s} y {t} "
            "quedaron en 3 y 4 o menos, respectivamente."
        )
        claims[pause] = outcome == "OUT_PAUSE"
    for option in question["options"]:
        assert claims[option["label"]] is option["correct"], option


def load_labels(name):
    return LABELS[name]


LABELS = {
    name: {
        variable["key"]: variable["label"].lower() for variable in load_practice(name)["variables"]
    }
    for name in PRACTICE
}
