"""External links: outbound link audit, free backlink profile, prospecting and outreach tracker."""
from __future__ import annotations

import re
from collections import defaultdict
from urllib.parse import urlparse

from . import net
from .crawler import Page

SPAM_TLDS = {"xyz", "top", "click", "loan", "work", "gq", "cf", "tk", "ml", "ga", "buzz", "rest", "cam", "monster"}
SPAM_WORDS = re.compile(r"(casino|viagra|cialis|payday|porn|xxx|escort|replica|crack|keygen|essay-?writ|betting|slots?\b|"
                        r"fortune-?(tiger|ox|rabbit|dragon)|aviator-game|tigrinho|bet[a-z]*andreas|jogar-)", re.I)
AFFILIATE = re.compile(r"([?&](ref|aff|affiliate|tag|aff_id|partner)=|/go/|/recommends/|amzn\.to|shareasale|awin1|impact\.com|clickbank)", re.I)
UGC_AREAS = re.compile(r"/(comments?|forum|community|reviews?)/", re.I)

OUTREACH_COLUMNS = ["prospect_url", "domain", "type", "contact_name", "contact_email", "our_target_url",
                    "pitch_angle", "status", "first_contact", "follow_up", "reply", "link_live_url", "notes"]
OUTREACH_STATUSES = ["to research", "to contact", "contacted", "followed up", "replied", "won", "lost"]


def domain(url: str) -> str:
    return urlparse(url).netloc.lower().removeprefix("www.")


def spam_reason(url: str) -> str | None:
    d = domain(url)
    if d.rsplit(".", 1)[-1] in SPAM_TLDS:
        return f"low-trust TLD .{d.rsplit('.', 1)[-1]}"
    if SPAM_WORDS.search(url):
        return "spam keyword in URL"
    if re.search(r"\d{4,}", d.split(".")[0]) or d.count("-") >= 3:
        return "machine-like domain"
    return None


def outbound_audit(pages: dict[str, Page], competitors: list[str] | None = None, check_status: bool = True,
                   sess=None, max_checks: int = 500) -> list[dict]:
    competitors = {c.lower().removeprefix("www.") for c in (competitors or [])}
    links: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for src, p in pages.items():
        for href, anchor, rel in p.external_links:
            links[href].append((src, anchor, rel))
    status_cache: dict[str, int | str] = {}
    if check_status:
        sess = sess or net.session()
        for href in list(links)[:max_checks]:
            try:
                r = sess.head(href, allow_redirects=True, timeout=15)
                if r.status_code in (403, 405, 501):
                    r = net.get(href, sess=sess, stream=True)
                status_cache[href] = r.status_code
            except Exception as exc:
                status_cache[href] = f"error: {type(exc).__name__}"
    rows = []
    for href, refs in links.items():
        for src, anchor, rel in refs:
            problems = []
            st = status_cache.get(href, "")
            if isinstance(st, int) and st >= 400 or isinstance(st, str) and st.startswith("error"):
                problems.append(f"broken ({st})")
            if (r := spam_reason(href)):
                problems.append(f"spam risk: {r}")
            if AFFILIATE.search(href) and "sponsored" not in rel and "nofollow" not in rel:
                problems.append("affiliate/paid link without rel=sponsored")
            if UGC_AREAS.search(src) and "ugc" not in rel and "nofollow" not in rel:
                problems.append("user-generated link without rel=ugc")
            if domain(href) in competitors:
                problems.append("links to a competitor")
            if href.startswith("http://"):
                problems.append("insecure http link")
            rows.append({"source_page": src, "external_url": href, "anchor": anchor, "rel": rel or "(follow)",
                         "status": st, "problems": "; ".join(problems), "action": _action(problems)})
    rows.sort(key=lambda r: (r["problems"] == "", r["source_page"]))
    return rows


def _action(problems: list[str]) -> str:
    if not problems:
        return "ok"
    if any(p.startswith("broken") for p in problems):
        return "Replace with a live authoritative source or remove"
    if any(p.startswith("spam") for p in problems):
        return "Remove the link (or add rel=nofollow if it must stay)"
    if any("sponsored" in p for p in problems):
        return "Add rel=\"sponsored\""
    if any("ugc" in p for p in problems):
        return "Add rel=\"ugc\""
    if any("competitor" in p for p in problems):
        return "Replace with a neutral authoritative source"
    return "Switch to https"


def backlink_profile(links: list[dict]) -> dict:
    """links: [{source_url, anchor, target_url}] from Bing, a Search Console links export or paid data."""
    by_domain: dict[str, dict] = {}
    anchors: dict[str, int] = defaultdict(int)
    for l in links:
        d = domain(l["source_url"])
        e = by_domain.setdefault(d, {"referring_domain": d, "links": 0, "targets": set(), "spam_risk": spam_reason(l["source_url"]) or ""})
        e["links"] += 1
        e["targets"].add(l.get("target_url", ""))
        anchors[(l.get("anchor") or "(empty)").strip().lower()] += 1
    domains = sorted(({**v, "targets": len(v["targets"])} for v in by_domain.values()), key=lambda r: -r["links"])
    total = sum(anchors.values()) or 1
    anchor_rows = sorted(({"anchor": a, "links": n, "share": n / total} for a, n in anchors.items()), key=lambda r: -r["links"])
    return {"domains": domains, "anchors": anchor_rows}


def link_gap(our_domains: set[str], competitor_domains: dict[str, set[str]]) -> list[dict]:
    """Domains linking to 2+ competitors but not to you (best prospects first)."""
    counts: dict[str, list[str]] = defaultdict(list)
    for comp, doms in competitor_domains.items():
        for d in doms - our_domains:
            counts[d].append(comp)
    rows = [{"prospect_domain": d, "links_to_competitors": len(c), "competitors": ", ".join(sorted(c)),
             "type": "competitor gap", "status": "to research"} for d, c in counts.items()]
    return sorted(rows, key=lambda r: -r["links_to_competitors"])


def unlinked_mentions(candidate_urls: list[str], brand: str, our_domain: str, sess=None) -> list[dict]:
    """Check pages that mention the brand (found by web search) for a missing link to our domain."""
    out = []
    sess = sess or net.session()
    for url in candidate_urls:
        if domain(url) == our_domain:
            continue
        try:
            html = net.get(url, sess=sess).text
        except Exception:
            continue
        if not re.search(re.escape(brand), html, re.I):
            continue
        if re.search(r"href=[\"'][^\"']*" + re.escape(our_domain), html, re.I):
            continue
        out.append({"prospect_url": url, "domain": domain(url), "type": "unlinked mention", "status": "to contact",
                    "pitch_angle": f"Thanks for mentioning {brand}; ask to link the mention to us"})
    return out


def broken_link_prospects(resource_pages: dict[str, Page], audit_rows: list[dict]) -> list[dict]:
    """From an outbound audit of other sites' resource pages: dead links we could replace."""
    return [{"prospect_url": r["source_page"], "domain": domain(r["source_page"]), "type": "broken link building",
             "dead_link": r["external_url"], "anchor": r["anchor"], "status": "to research",
             "pitch_angle": "Their link is dead; offer our page as a working replacement"}
            for r in audit_rows if r["problems"].startswith("broken")]


def tracker(rows: list[dict]) -> list[dict]:
    return [{c: r.get(c, "") for c in OUTREACH_COLUMNS} for r in rows]
