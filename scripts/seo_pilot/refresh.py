"""Content refresh: find decaying or outdated pages worth rewriting."""
from __future__ import annotations

import re
from collections import defaultdict
from datetime import date


def monthly_series(rows: list[dict]) -> dict[str, dict[str, dict]]:
    """rows: GSC rows with page, date (YYYY-MM-DD), clicks, impressions, position -> {page: {YYYY-MM: totals}}."""
    out: dict[str, dict[str, dict]] = defaultdict(lambda: defaultdict(lambda: {"clicks": 0, "impressions": 0, "pos_w": 0.0}))
    for r in rows:
        m = out[r["page"]][r["date"][:7]]
        m["clicks"] += r["clicks"]
        m["impressions"] += r["impressions"]
        m["pos_w"] += r["position"] * r["impressions"]
    return out


def decay(series: dict[str, dict[str, dict]], min_peak_clicks: int = 30, min_drop: float = 0.3) -> list[dict]:
    rows = []
    for page, months in series.items():
        keys = sorted(months)
        if len(keys) < 4:
            continue
        def win(ks):
            c = sum(months[k]["clicks"] for k in ks)
            i = sum(months[k]["impressions"] for k in ks)
            p = sum(months[k]["pos_w"] for k in ks) / i if i else 0
            return c, i, p
        recent = keys[-3:]
        best = max((keys[i:i + 3] for i in range(len(keys) - 5)), key=lambda ks: win(ks)[0], default=None)
        if not best:
            continue
        pc, pi, pp = win(best)
        rc, ri, rp = win(recent)
        if pc < min_peak_clicks:
            continue
        drop = (pc - rc) / pc
        if drop >= min_drop:
            cause = ("rankings fell" if rp - pp >= 2 else "demand fell (impressions down, rank stable)" if ri < pi * 0.7
                     else "CTR fell (check SERP features / title)")
            rows.append({"page": page, "peak_months": f"{best[0]}..{best[-1]}", "peak_clicks": pc, "recent_clicks": rc,
                         "change_pct": -drop, "peak_position": round(pp, 1), "recent_position": round(rp, 1),
                         "likely_cause": cause, "clicks_at_stake": pc - rc})
    return sorted(rows, key=lambda r: -r["clicks_at_stake"])


def outdated_signals(title: str, text: str, date_modified: str | None, today: date | None = None) -> list[str]:
    today = today or date.today()
    out = []
    years = [int(y) for y in re.findall(r"\b(20\d{2})\b", title)]
    if years and max(years) < today.year:
        out.append(f"title mentions {max(years)}")
    if date_modified:
        try:
            y, m = int(date_modified[:4]), int(date_modified[5:7])
            months = (today.year - y) * 12 + today.month - m
            if months >= 12:
                out.append(f"not updated for {months} months")
        except ValueError:
            pass
    old_years = sorted({int(y) for y in re.findall(r"\b(20[0-2]\d)\b", text) if int(y) <= today.year - 3})
    if old_years:
        out.append(f"references years {', '.join(map(str, old_years[:4]))}")
    return out
