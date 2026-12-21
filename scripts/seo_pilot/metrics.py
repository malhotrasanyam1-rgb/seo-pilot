"""Pure functions over Search Console / GA4 rows. No network; fully unit tested."""
from __future__ import annotations

from collections import defaultdict
from typing import Iterable


def totals(rows: Iterable[dict]) -> dict:
    clicks = impressions = weighted_pos = 0.0
    for r in rows:
        clicks += r.get("clicks", 0)
        impressions += r.get("impressions", 0)
        weighted_pos += r.get("position", 0) * r.get("impressions", 0)
    return {
        "clicks": int(clicks),
        "impressions": int(impressions),
        "ctr": clicks / impressions if impressions else 0.0,
        "position": weighted_pos / impressions if impressions else 0.0,
    }


def pct_change(cur: float, prev: float) -> float | str:
    if prev == 0:
        return "new" if cur else 0.0
    return (cur - prev) / prev


def index_by(rows: Iterable[dict], key: str) -> dict[str, dict]:
    """Aggregate rows by one dimension (weighted position)."""
    acc: dict[str, list] = defaultdict(lambda: [0.0, 0.0, 0.0])
    for r in rows:
        a = acc[r[key]]
        a[0] += r.get("clicks", 0)
        a[1] += r.get("impressions", 0)
        a[2] += r.get("position", 0) * r.get("impressions", 0)
    return {k: {key: k, "clicks": int(c), "impressions": int(i), "ctr": c / i if i else 0.0,
                "position": p / i if i else 0.0} for k, (c, i, p) in acc.items()}


def compare(cur_rows: list[dict], prev_rows: list[dict], key: str) -> list[dict]:
    cur, prev = index_by(cur_rows, key), index_by(prev_rows, key)
    out = []
    for k in set(cur) | set(prev):
        c = cur.get(k, {"clicks": 0, "impressions": 0, "ctr": 0.0, "position": 0.0})
        p = prev.get(k, {"clicks": 0, "impressions": 0, "ctr": 0.0, "position": 0.0})
        out.append({
            key: k,
            "clicks": c["clicks"], "clicks_prev": p["clicks"], "clicks_change": c["clicks"] - p["clicks"],
            "impressions": c["impressions"], "impressions_prev": p["impressions"],
            "ctr": c["ctr"], "position": round(c["position"], 1), "position_prev": round(p["position"], 1),
            "position_change": round(p["position"] - c["position"], 1) if c["position"] and p["position"] else "",
            "status": "new" if k not in prev else "lost" if k not in cur else "",
        })
    out.sort(key=lambda r: (-r["clicks"], -r["impressions"]))
    return out


def gainers_losers(compared: list[dict], key: str, n: int = 25) -> list[dict]:
    moved = [r for r in compared if r["clicks_change"] != 0]
    gainers = sorted(moved, key=lambda r: -r["clicks_change"])[:n]
    losers = sorted(moved, key=lambda r: r["clicks_change"])[:n]
    return ([{"type": "gainer", **r} for r in gainers if r["clicks_change"] > 0] +
            [{"type": "loser", **r} for r in losers if r["clicks_change"] < 0])


def new_and_lost(compared: list[dict], min_impressions: int = 10) -> list[dict]:
    return [r for r in compared if r["status"] == "new" and r["impressions"] >= min_impressions] + \
           [r for r in compared if r["status"] == "lost" and r["impressions_prev"] >= min_impressions]


# --------------------------------------------------------------------------- AI referrals
AI_SOURCES = {
    "chatgpt.com": "ChatGPT", "chat.openai.com": "ChatGPT", "openai.com": "ChatGPT",
    "perplexity.ai": "Perplexity", "www.perplexity.ai": "Perplexity",
    "gemini.google.com": "Gemini", "bard.google.com": "Gemini",
    "copilot.microsoft.com": "Copilot", "edgeservices.bing.com": "Copilot",
    "claude.ai": "Claude", "you.com": "You.com", "phind.com": "Phind",
    "chat.deepseek.com": "DeepSeek", "deepseek.com": "DeepSeek", "meta.ai": "Meta AI",
    "grok.com": "Grok", "x.ai": "Grok", "chat.mistral.ai": "Mistral", "kagi.com": "Kagi",
}


def ai_platform(source: str) -> str | None:
    s = (source or "").lower().strip()
    s = s.split("/")[0]
    if s in AI_SOURCES:
        return AI_SOURCES[s]
    for domain, name in AI_SOURCES.items():
        if s.endswith("." + domain):
            return name
    return None


def ai_traffic(ga_rows: list[dict], source_key: str = "sessionSource") -> list[dict]:
    acc: dict[str, dict] = {}
    for r in ga_rows:
        name = ai_platform(r.get(source_key, ""))
        if not name:
            continue
        a = acc.setdefault(name, {"platform": name, "sessions": 0.0, "engaged_sessions": 0.0, "conversions": 0.0})
        a["sessions"] += r.get("sessions", 0) or 0
        a["engaged_sessions"] += r.get("engagedSessions", 0) or 0
        a["conversions"] += r.get("keyEvents", r.get("conversions", 0)) or 0
    return sorted(acc.values(), key=lambda r: -r["sessions"])
