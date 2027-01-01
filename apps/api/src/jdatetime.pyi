"""The calendar conversion API used by the availability and holiday services."""

import datetime

class date:
    year: int
    month: int
    day: int
    @classmethod
    def fromgregorian(cls, *, date: datetime.date) -> date: ...
    def togregorian(self) -> datetime.date: ...
    def weekday(self) -> int: ...
