"""Writing guardrails. Every check returns pass/fail with a concrete fix.

The writer skill drafts, runs `check_all`, rewrites the failing parts, and repeats
until every check passes (or reports what it could not fix and why).
Input article is Markdown with one '# ' H1.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from urllib.parse import urlparse

from .textsim import overlap, similarity, tokens

AI_FILLER = [
    "in today's fast-paced", "in today's digital", "in the ever-evolving", "ever-changing landscape", "delve into",
    "dive into", "deep dive", "it's important to note", "it is important to note", "it's worth noting", "in conclusion",
    "unlock the power", "unleash", "game-changer", "game changer", "look no further", "navigating the",
    "in the realm of", "a testament to", "tapestry", "embark on", "seamlessly", "elevate your", "harness the power",
    "whether you're a beginner or", "at the end of the day", "first and foremost", "when it comes to",
    "plays a crucial role", "plays a pivotal role", "revolutionize", "cutting-edge", "robust", "leverage",
    "we've got you covered", "without further ado", "buckle up", "stands as", "serves as a",
]
EXPERIENCE_MARKERS = re.compile(r"\b(we tested|i tested|in our (experience|tests?)|we found|i found|when we|our team|"
                                r"we tried|i tried|hands-on|we measured|our data|case study|we interviewed|from our clients)\b", re.I)
YMYL_DISCLAIMER = re.compile(r"\b(not (medical|financial|legal) advice|consult (a|your) (doctor|physician|lawyer|attorney|"
                             r"financial advisor|professional)|for informational purposes)\b", re.I)


@dataclass
class Brief:
    keyword: str
    target_words: int
    title: str
    meta_description: str
    slug: str
    site_domain: str
    author_name: str = ""
    author_bio: str = ""
    reviewer: str = ""
    ymyl: bool = False
    intent: str = "informational"
    competitor_texts: list[str] = field(default_factory=list)        # top-5 page texts
    competitor_headings: list[list[str]] = field(default_factory=list)
    competitor_domains: list[str] = field(default_factory=list)
    schema: dict | None = None
    brand_voice_banned: list[str] = field(default_factory=list)
    link_status: dict[str, int] = field(default_factory=dict)       # url -> HTTP status (filled by the skill)


@dataclass
class Check:
    group: str
    name: str
    passed: bool
    detail: str
    fix: str = ""

    def row(self) -> dict:
        return {"group": self.group, "check": self.name, "result": "PASS" if self.passed else "FAIL",
                "detail": self.detail, "fix": "" if self.passed else self.fix}


# ------------------------------------------------------------------ parsing helpers
def headings(md: str) -> list[tuple[int, str]]:
    return [(len(m.group(1)), m.group(2).strip()) for m in re.finditer(r"^(#{1,6})\s+(.+)$", md, re.M)]


def links(md: str) -> list[tuple[str, str, str]]:
    """(anchor, url, rel) from Markdown links and HTML anchors."""
    out = [(a, u, "") for a, u in re.findall(r"(?<!!)\[([^\]]+)\]\((https?://[^)\s]+|/[^)\s]*)\)", md)]
    for m in re.finditer(r"<a\s+([^>]*)>(.*?)</a>", md, re.I | re.S):
        attrs = m.group(1)
        href = re.search(r'href="([^"]+)"', attrs)
        rel = re.search(r'rel="([^"]+)"', attrs)
        if href:
            out.append((re.sub("<[^>]+>", "", m.group(2)), href.group(1), rel.group(1) if rel else ""))
    return out


def plain(md: str) -> str:
    t = re.sub(r"```.*?```", " ", md, flags=re.S)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"^[#>*\-|\s]+", "", t, flags=re.M)
    return re.sub(r"[ \t]+", " ", t)


def body_paragraphs(md: str) -> list[str]:
    blocks = [b.strip() for b in re.split(r"\n\s*\n", md)]
    return [b for b in blocks if b and not b.startswith(("#", "|", "-", "*", "1.", "!", "<", ">", "```"))]


def syllables(word: str) -> int:
    w = word.lower()
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups) - (1 if w.endswith("e") and len(groups) > 1 else 0)
    return max(1, n)


def grade_level(text: str) -> float:
    sents = [s for s in re.split(r"[.!?]+\s", text) if s.strip()]
    words = re.findall(r"[A-Za-z']+", text)
    if not sents or not words:
        return 0.0
    syl = sum(syllables(w) for w in words)
    return round(0.39 * len(words) / len(sents) + 11.8 * syl / len(words) - 15.59, 1)


def word_count(md: str) -> int:
    return len(re.findall(r"\b\w[\w'-]*\b", plain(md)))


# ------------------------------------------------------------------ checks
def check_all(md: str, b: Brief) -> list[Check]:
    c: list[Check] = []
    text = plain(md)
    low = text.lower()
    kw = b.keyword.lower()
    hs = headings(md)
    wc = word_count(md)
    words = re.findall(r"\b\w[\w'-]*\b", low)

    # --- people-first / spam policies
    h2s = [h for lvl, h in hs if lvl == 2]
    comp_h = {_norm_h(h) for hl in b.competitor_headings for h in hl}
    unique = [h for h in h2s if _norm_h(h) not in comp_h and not any(_close(h, ch) for ch in comp_h)]
    c.append(Check("People-first", "Adds something the top 5 lack", bool(unique) or not b.competitor_headings,
                   f"{len(unique)} section(s) not covered by the top 5: {', '.join(unique[:4])}",
                   "Add at least one section with original data, a worked example, a template or first-hand findings the top 5 don't have."))
    density = words.count(kw) / len(words) if kw and " " not in kw and words else _phrase_density(low, kw, len(words))
    c.append(Check("Spam policies", "No keyword stuffing", density <= 0.025, f"Keyword density {density:.1%}",
                   "Use the exact keyword less; use natural variations and pronouns."))
    hidden = re.search(r"display\s*:\s*none|font-size\s*:\s*0|visibility\s*:\s*hidden|color\s*:\s*#?fff(fff)?\b", md, re.I)
    c.append(Check("Spam policies", "No hidden text", not hidden, "none found" if not hidden else hidden.group(0),
                   "Remove hidden or invisible text."))
    rep = _repeated_sentences(text)
    c.append(Check("Spam policies", "Not templated/mass-produced", not rep, f"{len(rep)} repeated sentence(s)",
                   "Rewrite repeated boilerplate sentences; each section must say something specific."))
    c.append(_intent_check(md, b))

    # --- E-E-A-T
    c.append(Check("E-E-A-T", "Named author with bio/credentials", bool(b.author_name and b.author_bio),
                   b.author_name or "no author", "Add a real author name and a short bio with relevant credentials (no invented people)."))
    exp = EXPERIENCE_MARKERS.findall(text)
    c.append(Check("E-E-A-T", "First-hand experience shown", bool(exp), f"{len(exp)} experience marker(s)",
                   "Add what the author actually did, saw or measured (tests, client results, photos, screenshots)."))
    unsourced = _unsourced_stats(md)
    c.append(Check("E-E-A-T", "Every statistic sourced and dated", not unsourced,
                   f"{len(unsourced)} unsourced stat(s): " + " | ".join(s[:80] for s in unsourced[:3]),
                   "Link each number to its primary source and state the year, or remove it."))
    if b.ymyl:
        c.append(Check("E-E-A-T", "YMYL: expert reviewer named", bool(b.reviewer), b.reviewer or "none",
                       "Name a qualified reviewer (e.g. 'Medically reviewed by ...') before publishing."))
        c.append(Check("E-E-A-T", "YMYL: disclaimer present", bool(YMYL_DISCLAIMER.search(text)), "",
                       "Add a short disclaimer recommending a qualified professional."))

    # --- originality
    sims = [similarity(text, ct) for ct in b.competitor_texts if ct]
    ovl = [overlap(text, ct) for ct in b.competitor_texts if ct]
    max_sim = max(sims, default=0.0)
    max_ovl = max(ovl, default=0.0)
    c.append(Check("Originality", "Not too similar to any top-5 page", max_sim < 0.6 and max_ovl < 0.05,
                   f"max topic similarity {max_sim:.2f}, max copied 5-word phrases {max_ovl:.1%}",
                   "Rewrite sections that mirror a competitor; change structure and add original material."))
    filler = sorted({p for p in AI_FILLER + b.brand_voice_banned if p in low})
    c.append(Check("Originality", "No AI filler or banned phrases", not filler, ", ".join(filler) or "none",
                   "Replace these phrases with specific, plain statements."))

    # --- on-page
    h1s = [h for lvl, h in hs if lvl == 1]
    c.append(Check("On-page", "Exactly one H1", len(h1s) == 1, f"{len(h1s)} H1(s)", "Keep one H1; demote others to H2."))
    tpos = b.title.lower().find(kw)
    c.append(Check("On-page", "Title <= 60 chars, keyword near start", len(b.title) <= 60 and 0 <= tpos <= 25,
                   f"{len(b.title)} chars, keyword at {tpos}", "Shorten the title and move the keyword into the first few words."))
    c.append(Check("On-page", "Meta description 140-160 chars", 140 <= len(b.meta_description) <= 160,
                   f"{len(b.meta_description)} chars", "Rewrite to 140-160 characters with the keyword and a reason to click."))
    first100 = " ".join(re.findall(r"\b\w[\w'-]*\b", plain(re.sub(r"^#\s.*$", "", md, count=1, flags=re.M)).lower())[:100])
    c.append(Check("On-page", "Keyword in first 100 words", kw in first100, "", "Mention the keyword naturally in the intro."))
    slug_ok = bool(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+){0,5}", b.slug)) and not re.search(r"\b(19|20)\d{2}\b", b.slug)
    c.append(Check("On-page", "Clean slug", slug_ok, b.slug, "Lowercase words joined by hyphens, max 6 words, no dates or stop-word padding."))
    order_ok, why = _heading_order(hs)
    c.append(Check("On-page", "Logical H2/H3 structure", order_ok, why, "Do not skip levels (H2 before H3) and use at least 3 H2s."))
    imgs = re.findall(r"!\[([^\]]*)\]\([^)]+\)", md) + re.findall(r"<img\s+[^>]*?alt=\"([^\"]*)\"", md)
    bare_imgs = len(re.findall(r"<img(?![^>]*\balt=)[^>]*>", md))
    no_alt = sum(1 for a in imgs if not a.strip()) + bare_imgs
    c.append(Check("On-page", "Images have alt text", no_alt == 0, f"{len(imgs) + bare_imgs} image(s), {no_alt} without alt",
                   "Add descriptive alt text to every informative image."))
    lo, hi = b.target_words * 0.9, b.target_words * 1.1
    c.append(Check("On-page", "Word count within +/-10% of target", lo <= wc <= hi, f"{wc} words (target {b.target_words})",
                   "Expand thin sections or cut repetition to land within range."))

    # --- links
    ls = links(md)
    internal = [l for l in ls if l[1].startswith("/") or _dom(l[1]) == b.site_domain]
    external = [l for l in ls if l not in internal]
    per_k = len(internal) / max(wc / 1000, 1)
    c.append(Check("Links", "3-5 internal links per 1000 words", 3 <= per_k <= 5.5, f"{len(internal)} internal ({per_k:.1f}/1000 words)",
                   "Add or remove internal links to land at 3-5 per 1000 words."))
    anchors = [a.lower().strip() for a, _, _ in internal]
    c.append(Check("Links", "Internal anchors varied", len(set(anchors)) == len(anchors), f"{len(anchors) - len(set(anchors))} repeated",
                   "Use a different descriptive anchor for each internal link."))
    c.append(Check("Links", "2-4 authoritative external links", 2 <= len(external) <= 4, f"{len(external)} external",
                   "Cite 2-4 primary, authoritative sources (studies, official docs, government data)."))
    comp = [u for _, u, _ in external if _dom(u) in {d.lower().removeprefix('www.') for d in b.competitor_domains}]
    c.append(Check("Links", "No links to competitors", not comp, ", ".join(comp) or "none", "Replace competitor links with neutral sources."))
    bad_rel = [u for _, u, r in external if re.search(r"[?&](ref|aff|tag)=|/go/", u) and "sponsored" not in r]
    c.append(Check("Links", "Correct rel attributes", not bad_rel, ", ".join(bad_rel) or "ok", 'Add rel="sponsored" to paid/affiliate links.'))
    broken = [u for u, s in b.link_status.items() if s >= 400 or s == 0]
    c.append(Check("Links", "No broken links", not broken, ", ".join(broken) or ("checked" if b.link_status else "not checked"),
                   "Replace or remove broken links."))

    # --- AI / LLM citation readiness
    qa = _question_answers(md)
    bad_qa = [q for q, n in qa if not 40 <= n <= 60]
    c.append(Check("AI citation", "40-60 word answer under each question heading", bool(qa) and not bad_qa,
                   f"{len(qa)} question heading(s), {len(bad_qa)} with answer outside 40-60 words",
                   "Phrase key H2s as questions and open each with a direct 40-60 word answer."))
    long_paras = [p for p in body_paragraphs(md) if len(p.split()) > 90]
    c.append(Check("AI citation", "Short paragraphs", not long_paras, f"{len(long_paras)} paragraph(s) over 90 words",
                   "Split long paragraphs (2-4 sentences each)."))
    has_struct = bool(re.search(r"^\s*([-*]|\d+\.)\s+", md, re.M)) or "|---" in md.replace(" ", "")
    c.append(Check("AI citation", "Uses lists or tables", has_struct, "", "Add a list, steps or a comparison table where it helps."))
    faq = any(re.search(r"\b(faq|frequently asked|questions)\b", h, re.I) for _, h in hs)
    c.append(Check("AI citation", "FAQ section", faq, "", "Add a short FAQ answering real follow-up questions (People Also Ask)."))
    g = grade_level(text)
    c.append(Check("AI citation", "Readable (about grade 8)", g <= 9.5, f"grade {g}", "Shorter sentences, simpler words."))
    ents = len(set(re.findall(r"\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)+\b", text)))
    c.append(Check("AI citation", "Names specific entities", ents >= 3, f"{ents} named entities",
                   "Name specific tools, organisations, places, standards or people instead of vague references."))

    # --- schema
    c.extend(_schema_checks(b, h1s[0] if h1s else ""))
    return c


def _schema_checks(b: Brief, h1: str) -> list[Check]:
    s = b.schema
    if not s:
        return [Check("Schema", "Article schema present", False, "none", "Add Article/BlogPosting JSON-LD.")]
    items = s.get("@graph", [s]) if isinstance(s, dict) else s
    art = next((i for i in items if str(i.get("@type")) in ("Article", "BlogPosting", "NewsArticle")), None)
    out = [Check("Schema", "Right type (Article/BlogPosting)", art is not None, ", ".join(str(i.get("@type")) for i in items),
                 "Use Article or BlogPosting for editorial content.")]
    if art:
        miss = [f for f in ("headline", "author", "datePublished", "dateModified", "publisher", "image") if not art.get(f)]
        out.append(Check("Schema", "Author, dates, publisher present", not miss, ", ".join(miss) or "all present",
                         "Fill in the missing fields with real values."))
        a = art.get("author") or {}
        a_name = a.get("name") if isinstance(a, dict) else str(a)
        out.append(Check("Schema", "Schema matches content", (art.get("headline", "").lower() in (h1.lower(), b.title.lower())
                                                              and (not b.author_name or a_name == b.author_name)),
                         f"headline='{art.get('headline', '')}', author='{a_name}'",
                         "Make headline equal the H1 or title and author equal the byline."))
        todo = "TODO" in json.dumps(art)
        out.append(Check("Schema", "Validates (no placeholders, ISO dates)", not todo and all(
            re.match(r"^\d{4}-\d{2}-\d{2}", str(art.get(k, "2000-01-01"))) for k in ("datePublished", "dateModified")),
                         "", "Replace TODO values and use ISO 8601 dates; test in the Rich Results Test."))
    return out


def _norm_h(h: str) -> str:
    return " ".join(sorted(set(tokens(h))))


def _close(a: str, b_norm: str) -> bool:
    ta, tb = set(tokens(a)), set(b_norm.split())
    return bool(ta) and len(ta & tb) / len(ta) >= 0.7


def _phrase_density(low: str, kw: str, total: int) -> float:
    if not kw or not total:
        return 0.0
    return low.count(kw) * len(kw.split()) / total


def _repeated_sentences(text: str) -> list[str]:
    seen, rep = set(), []
    for s in re.split(r"(?<=[.!?])\s+", text):
        k = s.strip().lower()
        if len(k) > 40:
            if k in seen:
                rep.append(s)
            seen.add(k)
    return rep


def _unsourced_stats(md: str) -> list[str]:
    out = []
    for para in re.split(r"\n\s*\n", md):
        if para.lstrip().startswith("#"):
            continue
        for s in re.split(r"(?<=[.!?])\s+", para):
            if re.search(r"\b\d+(\.\d+)?\s?(%|percent|per cent|million|billion|x\b)", s, re.I):
                has_link = bool(re.search(r"\]\(https?://|href=\"https?://", s))
                has_year = bool(re.search(r"\b(19|20)\d{2}\b", s))
                if not (has_link and has_year):
                    out.append(s.strip())
    return out


def _heading_order(hs: list[tuple[int, str]]) -> tuple[bool, str]:
    prev = 1
    for lvl, h in hs:
        if lvl > prev + 1:
            return False, f"H{lvl} '{h[:40]}' follows H{prev}"
        prev = lvl
    n_h2 = sum(1 for l, _ in hs if l == 2)
    return n_h2 >= 3, f"{n_h2} H2s"


def _question_answers(md: str) -> list[tuple[str, int]]:
    out = []
    parts = re.split(r"^(#{2,3}\s+.+)$", md, flags=re.M)
    for i in range(1, len(parts) - 1, 2):
        h = parts[i].lstrip("#").strip()
        if h.endswith("?"):
            paras = body_paragraphs(parts[i + 1])
            out.append((h, len(plain(paras[0]).split()) if paras else 0))
    return out


def _intent_check(md: str, b: Brief) -> Check:
    has_table = "|---" in md.replace(" ", "")
    has_list = bool(re.search(r"^\s*([-*]|\d+\.)\s+", md, re.M))
    has_steps = bool(re.search(r"^\s*\d+\.\s+", md, re.M)) or bool(re.search(r"^#{2,3}\s+step\b", md, re.I | re.M))
    need = {"commercial": (has_table or has_list, "comparison table or ranked list"),
            "transactional": (bool(re.search(r"\b(price|pricing|cost|buy|book|quote|contact)\b", md, re.I)), "pricing/next-step info"),
            "informational": (True, "explanatory sections"),
            "how-to": (has_steps, "numbered steps")}
    ok, what = need.get(b.intent, (True, ""))
    return Check("People-first", "Format matches search intent", ok, f"intent={b.intent}",
                 f"Top results for this intent use {what}; add it.")


def _dom(u: str) -> str:
    return urlparse(u).netloc.lower().removeprefix("www.")


def scorecard(checks: list[Check]) -> dict:
    passed = sum(1 for c in checks if c.passed)
    return {"passed": passed, "total": len(checks), "score_pct": round(100 * passed / len(checks)) if checks else 0,
            "all_passed": passed == len(checks), "rows": [c.row() for c in checks],
            "note": "Passing every guardrail improves the odds; no one can guarantee a top-5 ranking."}
