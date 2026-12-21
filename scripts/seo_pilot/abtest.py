"""SEO A/B testing with Search Console data.

Two designs:
* split-URL test: similar pages split into control and variant groups; change only the variant pages.
  The control group absorbs seasonality, Google updates and demand swings.
* time-based test: one page or group changed on a date, no control. Weaker: report it as an estimate.

Analysis ("causal impact lite"): fit variant = a + b * control on the pre-period (daily clicks),
predict what the variant would have done without the change, compare with what actually happened,
and give a 95% interval. For time-based tests the model is the pre-period mean by weekday.
"""
from __future__ import annotations

import math
import random
from collections import defaultdict
from datetime import date, timedelta

MIN_DAYS = 21          # at least 3 full weeks after the change
MIN_PRE_DAYS = 28
MIN_PAGES_PER_GROUP = 10
MIN_DAILY_CLICKS = 30  # per group, so noise does not swamp the effect


def assign_groups(pages: list[dict], seed: int = 7) -> list[dict]:
    """pages: [{page, clicks}] for similar page templates (e.g. all product pages).
    Stratified: sort by clicks, then randomly assign within each pair so both groups get similar traffic."""
    rng = random.Random(seed)
    ordered = sorted(pages, key=lambda p: -p.get("clicks", 0))
    out = []
    for i in range(0, len(ordered), 2):
        pair = ordered[i:i + 2]
        groups = ["control", "variant"]
        rng.shuffle(groups)
        for p, g in zip(pair, groups):
            out.append({**p, "group": g})
    return out


def _daily(rows: list[dict], pages: set[str], metric: str) -> dict[str, float]:
    out: dict[str, float] = defaultdict(float)
    for r in rows:
        if r["page"] in pages:
            out[r["date"]] += r.get(metric, 0)
    return out


def _ols(x: list[float], y: list[float]) -> tuple[float, float, float]:
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx if sxx else 0.0
    a = my - b * mx
    resid = [c - (a + b * xx) for xx, c in zip(x, y)]
    sd = math.sqrt(sum(r * r for r in resid) / max(1, n - 2))
    return a, b, sd


def analyze(rows: list[dict], groups: list[dict] | None, change: date, pre_days: int = 56,
            metric: str = "clicks", today: date | None = None) -> dict:
    """rows: GSC daily rows [{date 'YYYY-MM-DD', page, clicks, impressions}]."""
    variant = {g["page"] for g in groups or [] if g["group"] == "variant"} or {r["page"] for r in rows}
    control = {g["page"] for g in groups or [] if g["group"] == "control"}
    pre_start = change - timedelta(days=pre_days)
    v, c = _daily(rows, variant, metric), _daily(rows, control, metric)
    days = sorted({r["date"] for r in rows})
    pre = [d for d in days if pre_start.isoformat() <= d < change.isoformat()]
    post = [d for d in days if d >= change.isoformat()]
    warnings = []
    if len(post) < MIN_DAYS:
        warnings.append(f"Only {len(post)} days after the change; wait for at least {MIN_DAYS}.")
    if len(pre) < MIN_PRE_DAYS:
        warnings.append(f"Only {len(pre)} days before the change; {MIN_PRE_DAYS}+ gives a reliable baseline.")
    if groups and min(len(variant), len(control)) < MIN_PAGES_PER_GROUP:
        warnings.append(f"Fewer than {MIN_PAGES_PER_GROUP} pages in a group; results are fragile.")
    if pre and sum(v.get(d, 0) for d in pre) / len(pre) < MIN_DAILY_CLICKS:
        warnings.append(f"Variant gets under {MIN_DAILY_CLICKS} {metric}/day; only large effects will be detectable.")
    if not pre or not post:
        return {"design": "split-URL" if control else "time-based", "warnings": warnings + ["Not enough data."], "verdict": "not enough data"}

    if control:
        a, b, sd = _ols([c.get(d, 0) for d in pre], [v.get(d, 0) for d in pre])
        predicted = [a + b * c.get(d, 0) for d in post]
        design = "split-URL (control vs variant)"
    else:
        by_wd: dict[int, list[float]] = defaultdict(list)
        for d in pre:
            by_wd[date.fromisoformat(d).weekday()].append(v.get(d, 0))
        means = {k: sum(x) / len(x) for k, x in by_wd.items()}
        overall = sum(v.get(d, 0) for d in pre) / len(pre)
        resid = [v.get(d, 0) - means[date.fromisoformat(d).weekday()] for d in pre]
        sd = math.sqrt(sum(r * r for r in resid) / max(1, len(resid) - 1))
        predicted = [means.get(date.fromisoformat(d).weekday(), overall) for d in post]
        design = "time-based (no control group)"
        warnings.append("No control group: Google updates, seasonality or news can cause the change. Treat as an estimate.")
    actual = [v.get(d, 0) for d in post]
    effect = sum(actual) - sum(predicted)
    margin = 1.96 * sd * math.sqrt(len(post))
    lift = effect / sum(predicted) if sum(predicted) else 0.0
    if effect - margin > 0:
        verdict = "positive: roll out to all similar pages"
    elif effect + margin < 0:
        verdict = "negative: roll back the change"
    else:
        verdict = "inconclusive: keep running (up to 6 weeks) or test a bolder change"
    return {"design": design, "metric": metric, "pre_days": len(pre), "post_days": len(post),
            "actual": round(sum(actual), 1), "expected_without_change": round(sum(predicted), 1),
            "effect": round(effect, 1), "effect_low": round(effect - margin, 1), "effect_high": round(effect + margin, 1),
            "lift_pct": round(lift, 4), "verdict": verdict, "warnings": warnings,
            "daily": [{"date": d, "actual": round(x, 1), "expected": round(p, 1)} for d, x, p in zip(post, actual, predicted)]}
