"""Keyword clustering: SERP overlap + meaning + intent, built to scale past thousands of keywords.

Each keyword dict: {"keyword", optional "volume"/"impressions", "clicks", "position", "page",
"serp" (list of top-10 URLs), "difficulty"}. SERP data is optional: without it,
clustering falls back to meaning + intent. Candidate pairs come from inverted
indexes (shared tokens, shared SERP URLs) so we never compare every pair.
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from itertools import combinations

from .textsim import cosine, tfidf_vectors, tokens

INTENT_PATTERNS = [
    ("transactional", r"\b(buy|price|prices|pricing|cost|cheap|deal|discount|coupon|order|hire|quote|book|near me|for sale|subscription|trial)\b"),
    ("commercial", r"\b(best|top|vs|versus|review|reviews|compare|comparison|alternative|alternatives|recommended)\b"),
    ("navigational", r"\b(login|log in|sign in|account|dashboard|official|website|app download|contact)\b"),
    ("informational", r"\b(how|what|why|when|where|who|which|guide|tutorial|tips|ideas|examples|meaning|definition|learn|is|does|can)\b"),
]


def intent(keyword: str, brand_terms: list[str] | None = None) -> str:
    k = keyword.lower()
    if brand_terms and any(b.lower() in k for b in brand_terms):
        return "navigational"
    for name, pat in INTENT_PATTERNS:
        if re.search(pat, k):
            return name
    return "unclear"


def serp_overlap(a: list[str], b: list[str], depth: int = 10) -> int:
    return len(set(a[:depth]) & set(b[:depth]))


class _DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)


def cluster(keywords: list[dict], serp_min_shared: int = 4, semantic_min: float = 0.55,
            brand_terms: list[str] | None = None, max_bucket: int = 400) -> list[dict]:
    """Returns keywords annotated with cluster_id, intent and primary flag."""
    n = len(keywords)
    texts = [k["keyword"] for k in keywords]
    vecs = tfidf_vectors(texts)
    intents = [intent(t, brand_terms) for t in texts]
    dsu = _DSU(n)

    # candidate generation
    candidates: set[tuple[int, int]] = set()
    url_index: dict[str, list[int]] = defaultdict(list)
    tok_index: dict[str, list[int]] = defaultdict(list)
    for i, k in enumerate(keywords):
        for u in (k.get("serp") or [])[:10]:
            url_index[u].append(i)
        for t in set(tokens(k["keyword"])):
            tok_index[t].append(i)
    for bucket in list(url_index.values()) + list(tok_index.values()):
        if len(bucket) > max_bucket:  # very common token: too generic to signal similarity
            continue
        candidates.update(combinations(sorted(bucket), 2))

    for i, j in candidates:
        pair = {intents[i], intents[j]}
        if len(pair) > 1 and "unclear" not in pair and pair != {"commercial", "transactional"}:
            continue
        a, b = keywords[i].get("serp"), keywords[j].get("serp")
        if a and b:
            if serp_overlap(a, b) >= serp_min_shared:
                dsu.union(i, j)
            continue  # when both have SERPs, Google's view decides
        if cosine(vecs[i], vecs[j]) >= semantic_min:
            dsu.union(i, j)

    groups: dict[int, list[int]] = defaultdict(list)
    for i in range(n):
        groups[dsu.find(i)].append(i)
    # a cluster takes the most common explicit intent of its members
    out = []
    for cid, (root, members) in enumerate(sorted(groups.items(), key=lambda g: -sum(_demand(keywords[i]) for i in g[1])), start=1):
        primary = max(members, key=lambda i: (_demand(keywords[i]), -len(keywords[i]["keyword"])))
        explicit = Counter(intents[i] for i in members if intents[i] != "unclear")
        group_intent = explicit.most_common(1)[0][0] if explicit else "unclear"
        for i in members:
            out.append({**keywords[i], "cluster_id": cid, "cluster_primary": keywords[primary]["keyword"],
                        "intent": intents[i] if intents[i] != "unclear" else group_intent, "is_primary": i == primary})
    return out


def _demand(k: dict) -> float:
    return float(k.get("volume") or k.get("impressions") or 0)


def cluster_sheet(annotated: list[dict], site_pages: dict[str, str] | None = None) -> list[dict]:
    """One row per cluster: primary keyword, intent, target page, priority.
    site_pages: {url: title} used to suggest an existing target page."""
    by: dict[int, list[dict]] = defaultdict(list)
    for k in annotated:
        by[k["cluster_id"]].append(k)
    page_vecs = None
    urls = list((site_pages or {}).keys())
    if site_pages:
        page_vecs = tfidf_vectors([f"{site_pages[u]} {u.replace('-', ' ').replace('/', ' ')}" for u in urls])
    rows = []
    for cid, ks in by.items():
        primary = next(k for k in ks if k["is_primary"])
        demand = sum(_demand(k) for k in ks)
        ranking = Counter(k.get("page") for k in ks if k.get("page"))
        target = ranking.most_common(1)[0][0] if ranking else ""
        how = "ranking page" if target else ""
        if not target and page_vecs:
            qv = tfidf_vectors([primary["keyword"]] + [f"{site_pages[u]}" for u in urls])[0]
            best = max(range(len(urls)), key=lambda i: cosine(qv, page_vecs[i]))
            if cosine(qv, page_vecs[best]) >= 0.3:
                target, how = urls[best], "closest existing page"
        positions = [k["position"] for k in ks if k.get("position")]
        best_pos = min(positions) if positions else None
        difficulty = sum(k.get("difficulty") or 30 for k in ks) / len(ks)
        intent_weight = {"transactional": 1.5, "commercial": 1.3, "informational": 1.0, "unclear": 1.0, "navigational": 0.5}[primary["intent"]]
        striking = 1.5 if best_pos and 4 <= best_pos <= 20 else 1.0
        priority = round(demand * intent_weight * striking / max(difficulty, 5), 2)
        rows.append({"cluster_id": cid, "primary_keyword": primary["keyword"], "intent": primary["intent"],
                     "keywords": len(ks), "total_demand": int(demand), "best_position": round(best_pos, 1) if best_pos else "",
                     "target_page": target or "NEW PAGE", "target_source": how or "create",
                     "priority": priority, "supporting_keywords": ", ".join(k["keyword"] for k in ks if not k["is_primary"])[:1000]})
    rows.sort(key=lambda r: -r["priority"])
    return rows
