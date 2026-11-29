"""Documento de contenido aceptado por la API administrativa (A-10)."""

from datetime import date
from typing import Annotated, Literal

from pydantic import AfterValidator, Field, JsonValue, model_validator

from nukyro.modules.entry.schemas import StrictInput

Key = Annotated[str, Field(min_length=1)]
Integer = Annotated[int, Field(ge=-(2**31), le=2**31 - 1)]
Category = Literal["ethical", "professional", "normative", "legal"]
SetType = Literal["pretest", "posttest", "transfer", "causal"]
Phase = Literal["requirements", "design", "development", "testing", "delivery", "incident_response"]


def _iso_date(value: str) -> str:
    return date.fromisoformat(value).isoformat()


IsoDate = Annotated[str, AfterValidator(_iso_date)]


class Objective(StrictInput):
    key: Key
    description: str


class Variable(StrictInput):
    key: Key
    label: str
    initial: Integer
    min: Integer | None = None
    max: Integer | None = None
    indicator_label: str | None = None


class Reference(StrictInput):
    key: Key
    category: Category
    title: str
    source: str
    url: str | None = None
    section: str | None = None
    version_label: str | None = None
    jurisdiction: str | None = None
    consulted_on: IsoDate | None = None
    valid_from: IsoDate | None = None


class Feedback(StrictInput):
    category: Category
    body: str
    option: Key | None = None


class Choice(StrictInput):
    key: Key
    label: str
    description: str = ""
    effects: list[JsonValue]
    next: Key | None = None


class Answer(StrictInput):
    key: Key
    label: str
    correct: bool


class NodeFields(StrictInput):
    key: Key
    title: str
    body: str
    next: Key | None = None
    phase: Phase | None = None
    feedback: list[Feedback] = Field(default_factory=list)


class Narrative(NodeFields):
    type: Literal["intro", "info", "event", "outcome"]


class Decision(NodeFields):
    type: Literal["decision"]
    objective: Key
    affected_parties: str
    requires_justification: bool
    h05: bool = False
    min_correct: int = Field(default=1, ge=0, le=32767)
    references: list[Key]
    options: list[Choice]
    reasons: list[Answer] = Field(default_factory=list)


class Rule(StrictInput):
    key: Key
    type: Literal["event", "transition"]
    from_: Key = Field(alias="from")
    target: Key
    condition: dict[str, JsonValue]
    relation: Literal["causal", "risk"]
    priority: Integer
    explanation: str


class Question(StrictInput):
    key: Key
    prompt: str
    topic: str
    objective: Key
    assesses: Key | None = None
    requires: Key | None = None
    options: list[Answer]


class ScenarioSpec(StrictInput):
    key: str = Field(min_length=1, max_length=100)
    title: str
    introduction: str
    rubric_version: str = "1"
    objectives: list[Objective]
    variables: list[Variable]
    references: list[Reference]
    nodes: list[Annotated[Narrative | Decision, Field(discriminator="type")]]
    rules: list[Rule]
    question_sets: dict[SetType, list[Question]]
    question_set_requirements: dict[SetType, bool] = Field(default_factory=dict)

    @model_validator(mode="after")
    def check_question_sets(self):
        if self.question_set_requirements.keys() - self.question_sets.keys():
            raise ValueError("El requisito debe corresponder a un conjunto incluido")
        return self
