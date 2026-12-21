"""Topical map: pillars and clusters, coverage % vs competitors, and missing pages."""
from __future__ import annotations

from collections import defaultdict

from .textsim import cosine, tfidf_vectors


def coverage(clusters: list[dict], site_pages: dict[str, str], competitor_pages: dict[str, dict[str, str]],
             match_threshold: float = 0.35) -> dict:
    """clusters: rows from clustering.cluster_sheet (need primary_keyword, supporting_keywords, cluster_id).
    site_pages / competitor_pages[domain]: {url: 'title h1 headings text'}.
    Returns per-cluster coverage and per-domain coverage %."""
    topics = [f"{c['primary_keyword']} {c.get('supporting_keywords', '')}" for c in clusters]

    def covered(pages: dict[str, str]) -> list[tuple[bool, str]]:
        if not pages:
            return [(False, "")] * len(topics)
        urls = list(pages)
        vecs = tfidf_vectors(topics + [pages[u] for u in urls])
        tv, pv = vecs[: len(topics)], vecs[len(topics):]
        res = []
        for t in tv:
            best = max(range(len(urls)), key=lambda i: cosine(t, pv[i]))
            score = cosine(t, pv[best])
            res.append((score >= match_threshold, urls[best] if score >= match_threshold else ""))
        return res

    ours = covered(site_pages)
    theirs = {d: covered(p) for d, p in competitor_pages.items()}
    rows = []
    for i, c in enumerate(clusters):
        comp_hits = [d for d, res in theirs.items() if res[i][0]]
        rows.append({"cluster_id": c["cluster_id"], "topic": c["primary_keyword"], "pillar": c.get("pillar", ""),
                     "covered": "yes" if ours[i][0] else "no", "our_page": ours[i][1],
                     "competitors_covering": len(comp_hits), "competitor_domains": ", ".join(comp_hits),
                     "action": "keep/improve" if ours[i][0] else ("create (competitors have it)" if comp_hits else "create (gap for everyone)")})
    n = len(clusters) or 1
    pct = {"you": sum(1 for r in ours if r[0]) / n}
    for d, res in theirs.items():
        pct[d] = sum(1 for r in res if r[0]) / n
    return {"rows": rows, "coverage_pct": pct}


def assign_pillars(clusters: list[dict], pillar_min: float = 0.25) -> list[dict]:
    """Group clusters under pillars: the highest-demand cluster in each related group becomes the pillar."""
    ordered = sorted(clusters, key=lambda c: -c.get("total_demand", 0))
    vecs = tfidf_vectors([f"{c['primary_keyword']} {c.get('supporting_keywords', '')}" for c in ordered])
    pillars: list[int] = []
    out = []
    for i, c in enumerate(ordered):
        best = max(pillars, key=lambda p: cosine(vecs[i], vecs[p]), default=None)
        if best is not None and cosine(vecs[i], vecs[best]) >= pillar_min:
            out.append({**c, "pillar": ordered[best]["primary_keyword"], "role": "cluster"})
        else:
            pillars.append(i)
            out.append({**c, "pillar": c["primary_keyword"], "role": "pillar"})
    return out


def missing_pages(rows: list[dict]) -> list[dict]:
    by = defaultdict(list)
    for r in rows:
        if r["covered"] == "no":
            by[r["pillar"]].append(r)
    out = []
    for pillar, rs in by.items():
        for r in sorted(rs, key=lambda x: -x["competitors_covering"]):
            out.append({"pillar": pillar, "page_to_create": r["topic"], "competitors_covering": r["competitors_covering"],
                        "link_from": f"pillar page for '{pillar}'"})
    return out
