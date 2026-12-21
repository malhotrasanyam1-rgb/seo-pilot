"""Lightweight text similarity (no external models): tokenising, TF-IDF cosine and shingles.

Used for semantic clustering, cannibalization merge decisions, internal link matching
and the writer's originality check. Works offline and in CI.
"""
from __future__ import annotations

import math
import re
from collections import Counter

STOP = set("""a an and are as at be but by can could did do does for from had has have how i if in into is it its
just more most my no not of on or our out so than that the their them then there these they this to too up us
was we what when where which who why will with you your vs versus best top guide 2024 2025 2026""".split())


def tokens(text: str, stem: bool = True) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    out = [w for w in words if w not in STOP and len(w) > 1]
    return [_stem(w) for w in out] if stem else out


def _stem(w: str) -> str:
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and w.endswith("es") and w[-3] in "sxzh":
        return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    for suf in ("ing", "ed", "ly"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def tfidf_vectors(docs: list[str]) -> list[dict[str, float]]:
    toks = [Counter(tokens(d)) for d in docs]
    df = Counter(t for c in toks for t in c)
    n = len(docs)
    vecs = []
    for c in toks:
        v = {t: (1 + math.log(f)) * (math.log((1 + n) / (1 + df[t])) + 1) for t, f in c.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs.append({t: x / norm for t, x in v.items()})
    return vecs


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b.get(t, 0.0) for t, x in a.items())


def similarity(a: str, b: str) -> float:
    va, vb = tfidf_vectors([a, b])
    return cosine(va, vb)


def shingles(text: str, k: int = 5) -> set[tuple[str, ...]]:
    w = tokens(text, stem=False)
    return {tuple(w[i:i + k]) for i in range(max(0, len(w) - k + 1))}


def overlap(a: str, b: str, k: int = 5) -> float:
    """Share of a's k-word shingles that also appear in b (copied-phrasing check)."""
    sa, sb = shingles(a, k), shingles(b, k)
    return len(sa & sb) / len(sa) if sa else 0.0
