"""Casos de práctica y oráculo independiente de sus recorridos esperados."""

import json
from pathlib import Path

DEMO = Path(__file__).parents[1] / "demo"
PRACTICE = {
    "licencias": (
        "obligations",
        "provenance",
        "delivery",
        (
            "provenance",
            "obligations",
            "obligations",
            "provenance",
            "obligations",
            "provenance",
            "delivery",
            "delivery",
        ),
    ),
    "equidad": (
        "fairness",
        "recourse",
        "reliability",
        (
            "fairness",
            "recourse",
            "recourse",
            "fairness",
            "reliability",
            "recourse",
            "fairness",
            "reliability",
        ),
    ),
    "incidentes": (
        "protection",
        "evidence",
        "readiness",
        (
            "protection",
            "evidence",
            "evidence",
            "readiness",
            "protection",
            "evidence",
            "protection",
            "readiness",
        ),
    ),
    "accesibilidad": (
        "access",
        "coverage",
        "delivery",
        ("access", "access", "access", "delivery", "access", "coverage", "access", "delivery"),
    ),
}
OUTCOMES = ("OUT_READY", "OUT_LIMITED", "OUT_PAUSE")


def load_practice(name):
    return json.loads((DEMO / f"scenario-{name}.json").read_text(encoding="utf-8"))


def route_choices(letter):
    return tuple(f"d{step}_{letter}" for step in range(1, 9))


def expected(name, choices):
    primary, secondary, tertiary, order = PRACTICE[name]
    scores = dict.fromkeys((primary, secondary, tertiary), 5)
    events = []
    states = []
    for index, (topic, choice) in enumerate(zip(order, choices, strict=True), 1):
        delta = {"a": 2, "b": 0, "c": -2}[choice[-1]]
        scores[topic] = min(10, max(0, scores[topic] + delta))
        states.append(dict(scores))
        if index == 6 and scores[secondary] <= 4:
            events.append("EV_TESTS")
        if index == 7 and scores[primary] <= 4:
            events.append("EV_RELEASE")
    p, s, t = (scores[indicator] for indicator in (primary, secondary, tertiary))
    if p <= 3 or (s <= 3 and t <= 4):
        outcome = "OUT_PAUSE"
    elif min(p, s, t) >= 7:
        outcome = "OUT_READY"
    else:
        outcome = "OUT_LIMITED"
    return outcome, events, states
