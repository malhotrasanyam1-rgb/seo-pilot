"""Internal link suggestions driven by Search Console: help pages ranking 5-20 move up.

For each target page with queries at positions 5-20, find other pages on the site
that already talk about that query, do not link to the target yet, and are
topically related. Suggest a sentence, a varied anchor and the source page.
"""
from __future__ import annotations

import re
from collections import defaultdict

from .crawler import Page
from .textsim import cosine, tfidf_vectors, tokens


def targets_from_gsc(rows: list[dict], min_pos: float = 5, max_pos: float = 20, min_impressions: int = 20) -> dict[str, list[dict]]:
    """rows: GSC query+page rows. Returns {page: [query rows sorted by impressions]}."""
    out: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        if min_pos <= r["position"] <= max_pos and r["impressions"] >= min_impressions:
            out[r["page"]].append(r)
    for p in out:
        out[p].sort(key=lambda r: -r["impressions"])
    return dict(out)


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if 30 <= len(s.strip()) <= 400]


def _find_mention(sentences: list[str], phrase: str) -> tuple[str, str] | None:
    """Exact phrase first, then all content words present in one sentence (anchor = matched span)."""
    pat = re.compile(r"\b" + re.escape(phrase) + r"\b", re.I)
    for s in sentences:
        m = pat.search(s)
        if m:
            return s, m.group(0)
    words = tokens(phrase, stem=False)
    if len(words) < 2:
        return None
    for s in sentences:
        low = s.lower()
        if all(re.search(r"\b" + re.escape(w), low) for w in words):
            idx = [low.find(w) for w in words]
            start, end = min(idx), max(i + len(w) for i, w in zip(idx, words))
            if end - start <= len(phrase) + 25:
                return s, s[start:end]
    return None


def suggest(pages: dict[str, Page], gsc_rows: list[dict], max_per_target: int = 5, max_per_source: int = 3,
            min_relevance: float = 0.12, authority: dict[str, float] | None = None) -> list[dict]:
    targets = targets_from_gsc(gsc_rows)
    ok_pages = {u: p for u, p in pages.items() if p.status == 200 and p.text}
    urls = list(ok_pages)
    vecs = dict(zip(urls, tfidf_vectors([ok_pages[u].title + " " + ok_pages[u].text[:5000] for u in urls])))
    inbound: dict[str, int] = defaultdict(int)
    for p in ok_pages.values():
        for h, _, _ in p.internal_links:
            inbound[h] += 1
    authority = authority or {u: inbound.get(u, 0) for u in urls}
    used_per_source: dict[str, int] = defaultdict(int)
    out = []
    # orphans and weakly linked targets first
    for target in sorted(targets, key=lambda t: (inbound.get(t, 0), -sum(r["impressions"] for r in targets[t]))):
        tvec = vecs.get(target)
        if tvec is None:
            continue
        anchors_used: set[str] = set()
        made = 0
        sources = sorted((u for u in urls if u != target), key=lambda u: -(cosine(tvec, vecs[u]) + 0.01 * authority.get(u, 0)))
        for src in sources:
            if made >= max_per_target:
                break
            sp = ok_pages[src]
            if used_per_source[src] >= max_per_source or any(h == target for h, _, _ in sp.internal_links):
                continue
            rel = cosine(tvec, vecs[src])
            if rel < min_relevance:
                break
            sents = _sentences(sp.text)
            for q in targets[target]:
                hit = _find_mention(sents, q["query"])
                if not hit:
                    continue
                sentence, anchor = hit
                if anchor.lower() in anchors_used and len(targets[target]) > 1:
                    continue
                anchors_used.add(anchor.lower())
                used_per_source[src] += 1
                made += 1
                out.append({"source_page": src, "target_page": target, "anchor": anchor, "sentence": sentence,
                            "target_query": q["query"], "target_position": round(q["position"], 1),
                            "query_impressions": q["impressions"], "relevance": round(rel, 2),
                            "target_inbound_links": inbound.get(target, 0), "approved": ""})
                break
    return out


def apply_link(text: str, sentence: str, anchor: str, url: str, fmt: str = "markdown") -> tuple[str, bool]:
    """Insert one link into the first occurrence of `anchor` inside `sentence`. Returns (new_text, changed)."""
    idx = text.find(sentence)
    if idx < 0:
        return text, False
    a_idx = sentence.find(anchor)
    if a_idx < 0:
        return text, False
    link = f"[{anchor}]({url})" if fmt == "markdown" else f'<a href="{url}">{anchor}</a>'
    new_sentence = sentence[:a_idx] + link + sentence[a_idx + len(anchor):]
    return text[:idx] + new_sentence + text[idx + len(sentence):], True
