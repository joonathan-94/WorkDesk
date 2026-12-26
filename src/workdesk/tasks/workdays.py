"""Contar y avanzar en días laborales entre las fechas de las tareas (docs/06, RN-203).

Se trabaja con **momentos**: el momento `d` es el comienzo del día `d`. Una tarea que termina el
viernes termina en el momento del sábado, y así «empezar el lunes» y «terminar el viernes» quedan a
cero días laborales uno del otro.
"""

from datetime import date, timedelta
from functools import cached_property

from ..sla.work_calendar import resolve_work_calendar

ONE_DAY = timedelta(days=1)


class Workdays:
    """Con el calendario laboral vigente, que se lee una sola vez y solo si hace falta."""

    def __init__(self) -> None:
        self._known: dict[tuple[date, date], int] = {}

    @cached_property
    def _clock(self):
        return resolve_work_calendar().clock

    @property
    def weekdays(self) -> list[int]:
        """Los días de la semana en que se trabaja. El lunes es 0."""
        return self._clock.weekdays

    @property
    def holidays(self) -> list[date]:
        return sorted(self._clock.holidays)

    def between(self, start: date, end: date) -> int:
        """Los días laborales de un momento a otro; negativo si `end` es anterior."""
        if end < start:
            return -self.between(end, start)

        return sum(
            self._clock.is_workday(start + timedelta(days=offset))
            for offset in range((end - start).days)
        )

    def length(self, start: date, end: date) -> int:
        """Los de una tarea, con su primer y su último día."""
        if (start, end) not in self._known:
            self._known[start, end] = self.between(start, end + ONE_DAY)

        return self._known[start, end]

    def moved(self, moment: date, days: int) -> date:
        """El momento que está a `days` días laborales de `moment`."""
        while days > 0:
            days -= self._clock.is_workday(moment)
            moment += ONE_DAY

        while days < 0:
            moment -= ONE_DAY
            days += self._clock.is_workday(moment)

        return moment

    def starting(self, moment: date) -> date:
        """El primer día de lo que empieza en ese momento."""
        return self._clock.next_workday(moment)

    def ending(self, moment: date) -> date:
        """El último día de lo que termina en ese momento."""
        return self._clock.previous_workday(moment - ONE_DAY)
