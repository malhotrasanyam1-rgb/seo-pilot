"""Keyword cannibalization: queries where 2+ of your pages split impressions and none wins.

Rule (defaults): last 90 days of Search Console query+page data. A query is flagged
when it has >= 100 impressions and at least two pages each take >= 15% of its
impressions with an average position of 4 or worse.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

MIN_IMPRESSIONS = 100
MIN_SHARE = 0.15
MIN_POSITION = 4.0


def detect(rows: list[dict], money_pages: list[str] | None = None, min_impressions: int = MIN_IMPRESSIONS,
           min_share: float = MIN_SHARE, min_position: float = MIN_POSITION,
           similarity: dict[tuple[str, str], float] | None = None) -> list[dict]:
    """rows: GSC rows with query, page, clicks, impressions, position.
    similarity: optional {(page_a, page_b): 0..1} content similarity to choose merge vs re-angle."""
    money = set(money_pages or [])
    by_query: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_query[r["query"]].append(r)
    out = []
    for query, prs in by_query.items():
        total = sum(r["impressions"] for r in prs)
        if total < min_impressions:
            continue
        competing = [dict(r, share=r["impressions"] / total) for r in prs
                     if r["impressions"] / total >= min_share and r["position"] >= min_position]
        if len(competing) < 2:
            continue
        competing.sort(key=lambda r: (r["page"] not in money, -r["clicks"], -r["impressions"], r["position"]))
        winner = competing[0]
        for loser in competing[1:]:
            sim = (similarity or {}).get((winner["page"], loser["page"])) or (similarity or {}).get((loser["page"], winner["page"]))
            out.append({
                "query": query, "total_impressions": total,
                "winner_page": winner["page"], "winner_clicks": winner["clicks"],
                "winner_position": round(winner["position"], 1), "winner_share": round(winner["share"], 3),
                "competing_page": loser["page"], "competing_clicks": loser["clicks"],
                "competing_position": round(loser["position"], 1), "competing_share": round(loser["share"], 3),
                "severity": _severity(total, len(competing), winner, loser),
                "fix": recommend(winner, loser, sim),
            })
    out.sort(key=lambda r: (-r["severity"], -r["total_impressions"]))
    return out


def _severity(total: int, n: int, winner: dict, loser: dict) -> int:
    score = 1
    if total >= 1000:
        score += 1
    if n >= 3:
        score += 1
    if abs(winner["share"] - loser["share"]) < 0.2:
        score += 1
    if winner["position"] <= 10:
        score += 1  # close to page one: consolidating pays off fast
    return min(score, 5)


def recommend(winner: dict, loser: dict, similarity: float | None = None) -> str:
    if similarity is not None and similarity >= 0.8:
        return "Near-duplicate: 301-redirect the competing page to the winner (or rel=canonical if it must stay live)."
    if loser["clicks"] <= max(2, winner["clicks"] * 0.1):
        return "Merge: move any unique sections into the winner, then 301-redirect the competing page. Update internal links."
    if similarity is not None and similarity < 0.4:
        return "Different content, same query: re-angle the competing page to a distinct intent/keyword and de-optimise this query (title, H1, anchors)."
    return ("Re-angle or merge: if both serve the same intent, merge into the winner and 301; if not, retarget the competing "
            "page to a different keyword and point internal links for this query at the winner.")


def summary_by_page_pair(findings: list[dict]) -> list[dict]:
    pairs: dict[tuple[str, str], dict] = {}
    for f in findings:
        key = (f["winner_page"], f["competing_page"])
        p = pairs.setdefault(key, {"winner_page": key[0], "competing_page": key[1], "queries": 0, "impressions": 0,
                                   "top_queries": [], "fix": f["fix"]})
        p["queries"] += 1
        p["impressions"] += f["total_impressions"]
        if len(p["top_queries"]) < 5:
            p["top_queries"].append(f["query"])
    return sorted(pairs.values(), key=lambda p: -p["impressions"])


# ------------------------------------------------------------------ monitoring
def diff_snapshot(findings: list[dict], snapshot_path: Path | str) -> list[dict]:
    """Compare with the previous run, write the new snapshot, and return new/resolved pairs."""
    path = Path(snapshot_path)
    old = set(tuple(x) for x in json.loads(path.read_text())) if path.exists() else set()
    new = {(f["query"], f["competing_page"]) for f in findings}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sorted(new)))
    changes = [{"status": "new", "query": q, "page": p} for q, p in sorted(new - old)]
    changes += [{"status": "resolved", "query": q, "page": p} for q, p in sorted(old - new)]
    return changes
