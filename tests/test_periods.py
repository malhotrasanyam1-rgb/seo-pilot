from datetime import date

from seo_pilot import periods


def test_weekly_on_monday():
    cur, prev, yoy = periods.weekly(date(2026, 12, 21))  # Monday
    assert (cur.start, cur.end) == (date(2026, 12, 14), date(2026, 12, 20))
    assert cur.start.weekday() == 0 and cur.end.weekday() == 6
    assert (prev.start, prev.end) == (date(2026, 12, 7), date(2026, 12, 13))
    assert yoy.start.weekday() == 0 and yoy.days == 7


def test_monthly_on_first():
    cur, prev, yoy = periods.monthly(date(2026, 3, 1))
    assert (cur.start, cur.end) == (date(2026, 2, 1), date(2026, 2, 28))
    assert (prev.start, prev.end) == (date(2026, 1, 1), date(2026, 1, 31))
    assert (yoy.start, yoy.end) == (date(2025, 2, 1), date(2025, 2, 28))


def test_monthly_january():
    cur, prev, _ = periods.monthly(date(2027, 1, 1))
    assert cur.start == date(2026, 12, 1) and prev.start == date(2026, 11, 1)


def test_trailing():
    w = periods.trailing(date(2026, 12, 21), 90)
    assert w.days == 90 and w.end == date(2026, 12, 18)
