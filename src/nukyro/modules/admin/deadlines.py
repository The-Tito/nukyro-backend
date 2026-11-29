"""Plazos de ARCO en días hábiles (RF-085, A-08, A-09, D-43). Puro: sin base de datos ni reloj.

Fuentes: LFPDPPP art. 3 fr. VIII (los días son hábiles) y art. 31 (20 días para responder, 15
para hacer efectivo y una ampliación por un periodo igual); Reglamento arts. 95 a 97 (requerimiento
dentro de 5 días, 10 para el titular y el plazo de respuesta vuelve a correr al día siguiente de
atenderlo).

Cómputo (interpretación declarada en D-43): el plazo «contado desde» la recepción incluye el día de
recepción si es hábil; los plazos «siguientes» a un hecho empiezan el día hábil posterior. Sábados y
domingos son inhábiles siempre; los demás inhábiles vienen de un acuerdo publicado. Si algún día del
cómputo cae fuera del periodo que cubre un acuerdo, el resultado lo marca como incompleto.
"""

from dataclasses import dataclass
from datetime import date, timedelta

RESPONSE_DAYS = 20
EXECUTION_DAYS = 15
INFO_REQUEST_DAYS = 5
INFO_DAYS = 10
_DAY = timedelta(days=1)


@dataclass(frozen=True)
class Calendar:
    holidays: frozenset[date]
    covered: tuple[tuple[date, date], ...]

    def is_business_day(self, day: date) -> bool:
        return day.weekday() < 5 and day not in self.holidays

    def is_covered(self, day: date) -> bool:
        return any(start <= day <= end for start, end in self.covered)

    def covers(self, start: date, end: date) -> bool:
        day = start
        while day <= end:
            if not self.is_covered(day):
                return False
            day += _DAY
        return True


@dataclass(frozen=True)
class Deadline:
    due_on: date
    calendar_complete: bool


def count_from(calendar: Calendar, first: date, days: int) -> Deadline:
    """Día hábil número `days`, contando `first` como el primero si es hábil."""
    if days < 1:
        raise ValueError("El plazo debe ser de al menos un día")
    day, counted, complete = first, 0, True
    while True:
        complete = complete and calendar.is_covered(day)
        if calendar.is_business_day(day):
            counted += 1
            if counted == days:
                return Deadline(day, complete)
        day += _DAY


def response_due(calendar: Calendar, received_on: date) -> Deadline:
    return count_from(calendar, received_on, RESPONSE_DAYS)


def info_request_limit(calendar: Calendar, received_on: date) -> Deadline:
    return count_from(calendar, received_on + _DAY, INFO_REQUEST_DAYS)


def info_due(calendar: Calendar, requested_on: date) -> Deadline:
    return count_from(calendar, requested_on + _DAY, INFO_DAYS)


def response_due_after_info(calendar: Calendar, info_received_on: date) -> Deadline:
    return count_from(calendar, info_received_on + _DAY, RESPONSE_DAYS)


def execution_due(calendar: Calendar, responded_on: date) -> Deadline:
    return count_from(calendar, responded_on + _DAY, EXECUTION_DAYS)


def extension(calendar: Calendar, due_on: date, days: int) -> Deadline:
    """Ampliación única por un periodo igual: empieza el día siguiente al vencimiento original."""
    return count_from(calendar, due_on + _DAY, days)
