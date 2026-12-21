"""Content gap analysis: what searchers and competitors cover that your site does not."""
from __future__ import annotations

import re
from collections import Counter, defaultdict

from .crawler import Page
from .textsim import cosine, tfidf_vectors, tokens


def _page_doc(p: Page) -> str:
    return f"{p.title} {' '.join(h for _, h in p.headings)} {p.text[:4000]}"


def unserved_queries(gsc_rows: list[dict], pages: dict[str, Page], min_impressions: int = 20,
                     match_threshold: float = 0.25) -> list[dict]:
    """Queries people already find you for, where no page really targets them:
    best position worse than 20, or the ranking page's title/headings barely match the query."""
    best: dict[str, dict] = {}
    for r in gsc_rows:
        b = best.get(r["query"])
        if not b:
            best[r["query"]] = dict(r)
        else:
            b["impressions"] += r["impressions"]
            b["clicks"] += r["clicks"]
            if r["position"] < b["position"]:
                b["position"], b["page"] = r["position"], r["page"]
    urls = [u for u, p in pages.items() if p.status == 200 and p.text]
    head_vecs = dict(zip(urls, tfidf_vectors([pages[u].title + " " + " ".join(h for _, h in pages[u].headings) for u in urls])))
    out = []
    for q, r in best.items():
        if r["impressions"] < min_impressions:
            continue
        qv = tfidf_vectors([q] + [""])[0]
        match = cosine(qv, head_vecs[r["page"]]) if r.get("page") in head_vecs else 0.0
        if r["position"] > 20 or match < match_threshold:
            out.append({"query": q, "impressions": r["impressions"], "clicks": r["clicks"], "best_position": round(r["position"], 1),
                        "ranking_page": r.get("page", ""), "title_heading_match": round(match, 2),
                        "gap_type": "no page targets this" if match < match_threshold else "page too weak (position > 20)",
                        "suggested_action": "create a dedicated page/section" if match < match_threshold else "expand the ranking page for this query"})
    return sorted(out, key=lambda r: -r["impressions"])


QUESTION = re.compile(r"^(how|what|why|when|where|who|which|can|does|do|is|are|should|will)\b.*", re.I)


def _questions(p: Page) -> set[str]:
    qs = {h.strip() for _, h in p.headings if h.strip().endswith("?") or QUESTION.match(h.strip())}
    return {q for q in qs if 3 <= len(q.split()) <= 20}


def _entities(text: str) -> set[str]:
    ents = re.findall(r"\b([A-Z][a-zA-Z0-9]+(?:\s[A-Z][a-zA-Z0-9]+){0,3})\b", text)
    common = {"The", "This", "That", "What", "How", "Why", "When", "In", "On", "For", "And", "If", "It", "We", "You", "Our", "A"}
    return {e for e in ents if e not in common and len(e) > 2}


def competitor_gaps(our_pages: dict[str, Page], competitor_pages: dict[str, dict[str, Page]], min_sites: int = 2) -> dict:
    """Headings/questions, entities and topic terms that appear on >= min_sites competitor sites but nowhere on ours."""
    our_text = " ".join(_page_doc(p) for p in our_pages.values()).lower()
    our_tokens = set(tokens(our_text))
    q_sites, e_sites, t_sites = defaultdict(set), defaultdict(set), defaultdict(set)
    q_example = {}
    for site, pages in competitor_pages.items():
        site_text = " ".join(_page_doc(p) for p in pages.values())
        for p in pages.values():
            for q in _questions(p):
                key = " ".join(sorted(set(tokens(q))))
                q_sites[key].add(site)
                q_example.setdefault(key, (q, p.url))
        for e in _entities(site_text):
            e_sites[e].add(site)
        for t, _ in Counter(tokens(site_text)).most_common(300):
            t_sites[t].add(site)
    questions = []
    for key, sites in q_sites.items():
        q, url = q_example[key]
        if len(sites) >= min_sites or len(competitor_pages) == 1:
            if not set(key.split()) <= our_tokens or q.lower() not in our_text:
                covered = len(set(key.split()) & our_tokens) / max(1, len(key.split()))
                if covered < 0.8:
                    questions.append({"question": q, "competitors": len(sites), "example_url": url, "partly_covered": round(covered, 2)})
    entities = [{"entity": e, "competitors": len(s)} for e, s in e_sites.items()
                if (len(s) >= min_sites or len(competitor_pages) == 1) and e.lower() not in our_text]
    terms = [{"topic_term": t, "competitors": len(s)} for t, s in t_sites.items()
             if (len(s) >= min_sites or len(competitor_pages) == 1) and t not in our_tokens and len(t) > 3]
    key = lambda r: -r["competitors"]
    return {"questions": sorted(questions, key=key)[:200], "entities": sorted(entities, key=key)[:200], "terms": sorted(terms, key=key)[:200]}


def unanswered_questions(questions: list[str], our_pages: dict[str, Page]) -> list[dict]:
    """People Also Ask / customer questions: which ones no page on the site answers."""
    urls = list(our_pages)
    docs = [_page_doc(our_pages[u]) for u in urls]
    out = []
    for q in questions:
        vecs = tfidf_vectors([q] + docs)
        scores = [cosine(vecs[0], v) for v in vecs[1:]]
        best = max(range(len(urls)), key=lambda i: scores[i]) if urls else None
        s = scores[best] if best is not None else 0.0
        out.append({"question": q, "best_page": urls[best] if best is not None and s >= 0.2 else "",
                    "match": round(s, 2), "answered": "partly" if 0.2 <= s < 0.45 else "yes" if s >= 0.45 else "no"})
    return sorted(out, key=lambda r: r["match"])


def prioritise(unserved: list[dict], questions: list[dict], unanswered: list[dict]) -> list[dict]:
    rows = [{"gap": r["query"], "source": "Search Console", "evidence": f"{r['impressions']} impressions, pos {r['best_position']}",
             "action": r["suggested_action"], "priority": round(r["impressions"] / 10 + (5 if r["gap_type"].startswith("no page") else 0), 1)}
            for r in unserved]
    rows += [{"gap": q["question"], "source": "Competitors", "evidence": f"covered by {q['competitors']} competitor(s)",
              "action": "answer it in the most relevant page (question H2 + 40-60 word answer) or a new page",
              "priority": 3 * q["competitors"]} for q in questions]
    rows += [{"gap": q["question"], "source": "People Also Ask / customers", "evidence": f"answered: {q['answered']}",
              "action": "add a direct answer" if q["answered"] == "partly" else "add a section or FAQ answer",
              "priority": 4 if q["answered"] == "no" else 2} for q in unanswered if q["answered"] != "yes"]
    return sorted(rows, key=lambda r: -r["priority"])
