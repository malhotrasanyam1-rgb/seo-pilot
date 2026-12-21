"""Competitor audit: compare your site with competitors on the things you can measure for free,
plus search visibility and AI citations from SERP / prompt-tracker data when available."""
from __future__ import annotations

from collections import Counter, defaultdict
from urllib.parse import urlparse

from .crawler import Page

# Expected click share by organic position (rough industry average curve; relative comparisons only).
CTR_CURVE = {1: 0.28, 2: 0.15, 3: 0.10, 4: 0.07, 5: 0.05, 6: 0.04, 7: 0.03, 8: 0.025, 9: 0.02, 10: 0.018}


def domain(url: str) -> str:
    return urlparse(url if "//" in url else "https://" + url).netloc.lower().removeprefix("www.")


def site_profile(pages: dict[str, Page], site_facts: dict | None = None) -> dict:
    ok = [p for p in pages.values() if p.status == 200 and p.text]
    n = len(ok) or 1
    schema = Counter(str(j.get("@type")) for p in ok for j in p.jsonld)
    facts = site_facts or {}
    return {
        "pages_crawled": len(ok),
        "avg_words": round(sum(p.word_count for p in ok) / n),
        "pages_over_1000_words_pct": sum(p.word_count >= 1000 for p in ok) / n,
        "title_ok_pct": sum(1 for p in ok if 30 <= len(p.title) <= 60) / n,
        "meta_description_pct": sum(1 for p in ok if p.meta_description) / n,
        "one_h1_pct": sum(1 for p in ok if len(p.h1) == 1) / n,
        "images_alt_pct": (sum(1 for p in ok for _, a in p.images if a) / max(1, sum(len(p.images) for p in ok))),
        "schema_pages_pct": sum(1 for p in ok if p.jsonld) / n,
        "schema_types": ", ".join(f"{t} ({c})" for t, c in schema.most_common(6)),
        "avg_internal_links": round(sum(len(p.internal_links) for p in ok) / n, 1),
        "avg_external_links": round(sum(len(p.external_links) for p in ok) / n, 1),
        "question_headings_pct": sum(1 for p in ok if any(h.endswith("?") for _, h in p.headings)) / n,
        "has_sitemap": bool(facts.get("sitemaps")),
        "has_robots": facts.get("robots_status") == 200,
        "https": all((p.final_url or p.url).startswith("https://") for p in ok),
        "avg_response_ms": round(sum(p.elapsed_ms for p in ok) / n),
        **{k: facts[k] for k in ("performance_score", "lcp_ms", "inp_ms", "cls") if k in facts},
    }


def compare_profiles(profiles: dict[str, dict], you: str) -> list[dict]:
    """One row per metric, one column per site, plus who leads."""
    metrics = list(next(iter(profiles.values())).keys())
    lower_better = {"avg_response_ms", "lcp_ms", "inp_ms", "cls"}
    rows = []
    for m in metrics:
        row = {"metric": m}
        vals = {}
        for site, prof in profiles.items():
            row[site] = prof.get(m, "")
            if isinstance(prof.get(m), (int, float)) and not isinstance(prof.get(m), bool):
                vals[site] = prof[m]
        if vals:
            best = (min if m in lower_better else max)(vals, key=vals.get)
            row["leader"] = best
            row["you_vs_leader"] = "you lead" if best == you else "behind"
        rows.append(row)
    return rows


def serp_visibility(serp_rows: list[dict], sites: list[str]) -> list[dict]:
    """serp_rows: [{keyword, url, position}] for the same keyword set (from paid SERP data or a manual check).
    Visibility = sum of expected click share across keywords; also counts top-3 and top-10."""
    sites = [domain(s) for s in sites]
    acc = {s: {"site": s, "keywords_top10": 0, "keywords_top3": 0, "visibility": 0.0} for s in sites}
    keywords = {r["keyword"] for r in serp_rows}
    for r in serp_rows:
        d = domain(r["url"])
        pos = int(r["position"])
        if d in acc and pos <= 10:
            acc[d]["keywords_top10"] += 1
            acc[d]["keywords_top3"] += pos <= 3
            acc[d]["visibility"] += CTR_CURVE.get(pos, 0)
    for a in acc.values():
        a["visibility_pct"] = a["visibility"] / max(1, len(keywords)) / CTR_CURVE[1]
    return sorted(acc.values(), key=lambda a: -a["visibility"])


def keyword_overlap(serp_rows: list[dict], you: str, competitors: list[str]) -> list[dict]:
    """Per keyword: your position vs each competitor's; flags keywords where competitors rank and you don't."""
    you = domain(you)
    comps = [domain(c) for c in competitors]
    by_kw: dict[str, dict[str, int]] = defaultdict(dict)
    for r in serp_rows:
        d = domain(r["url"])
        if d == you or d in comps:
            by_kw[r["keyword"]].setdefault(d, int(r["position"]))
    rows = []
    for kw, pos in by_kw.items():
        best_comp = min((pos[c] for c in comps if c in pos), default=None)
        status = ("gap: competitors rank, you don't" if you not in pos and best_comp else
                  "you win" if best_comp is None or pos.get(you, 99) < best_comp else "behind")
        rows.append({"keyword": kw, "your_position": pos.get(you, ""), "best_competitor_position": best_comp or "",
                     **{f"pos_{c}": pos.get(c, "") for c in comps}, "status": status})
    order = {"gap: competitors rank, you don't": 0, "behind": 1, "you win": 2}
    return sorted(rows, key=lambda r: order[r["status"]])


def ai_citation_share(tracker_rows: list[dict], sites: list[str]) -> list[dict]:
    """From a filled prompt tracker (cited_url, competitors_cited): how often each site is cited."""
    sites = [domain(s) for s in sites]
    counts = Counter()
    total = 0
    for r in tracker_rows:
        if not (r.get("cited_url") or r.get("competitors_cited") or r.get("brand_mentioned")):
            continue
        total += 1
        cited = {domain(u.strip()) for u in f"{r.get('cited_url', '')},{r.get('competitors_cited', '')}".split(",") if u.strip()}
        for s in sites:
            if s in cited:
                counts[s] += 1
    return [{"site": s, "prompts_cited": counts[s], "share_pct": counts[s] / total if total else 0.0} for s in sites]
