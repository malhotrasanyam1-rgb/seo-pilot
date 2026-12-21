"""Reporting periods: weekly (Mon-Sun) and monthly, with previous and year-over-year windows."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class Window:
    start: date
    end: date

    @property
    def days(self) -> int:
        return (self.end - self.start).days + 1

    def label(self) -> str:
        return f"{self.start.isoformat()} to {self.end.isoformat()}"


def _month_end(d: date) -> date:
    nxt = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
    return nxt - timedelta(days=1)


def _shift_year(d: date, years: int) -> date:
    try:
        return d.replace(year=d.year + years)
    except ValueError:  # 29 Feb
        return d.replace(year=d.year + years, day=28)


def weekly(today: date) -> tuple[Window, Window, Window]:
    """Last complete Monday-Sunday week before `today`, the week before it, and the same weekdays 52 weeks earlier."""
    last_sunday = today - timedelta(days=today.weekday() + 1)
    cur = Window(last_sunday - timedelta(days=6), last_sunday)
    prev = Window(cur.start - timedelta(days=7), cur.end - timedelta(days=7))
    yoy = Window(cur.start - timedelta(weeks=52), cur.end - timedelta(weeks=52))
    return cur, prev, yoy


def monthly(today: date) -> tuple[Window, Window, Window]:
    """Last complete calendar month, the month before it, and the same month last year."""
    first_this = today.replace(day=1)
    cur_end = first_this - timedelta(days=1)
    cur = Window(cur_end.replace(day=1), cur_end)
    prev_end = cur.start - timedelta(days=1)
    prev = Window(prev_end.replace(day=1), prev_end)
    yoy_start = _shift_year(cur.start, -1)
    yoy = Window(yoy_start, _month_end(yoy_start))
    return cur, prev, yoy


def trailing(today: date, days: int, lag: int = 3) -> Window:
    """`days` days ending `lag` days ago (Search Console data settles after ~2-3 days)."""
    end = today - timedelta(days=lag)
    return Window(end - timedelta(days=days - 1), end)


def for_kind(kind: str, today: date) -> tuple[Window, Window, Window]:
    if kind == "weekly":
        return weekly(today)
    if kind == "monthly":
        return monthly(today)
    raise ValueError("kind must be weekly or monthly")
