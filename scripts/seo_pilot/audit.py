"""Technical audit: turn crawl data into issues ranked by impact x effort."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass

from bs4 import BeautifulSoup

from .crawler import Page, crawl_trap_reason

# impact 1-5 (5 = blocks ranking/indexing), effort 1-5 (1 = minutes)
RULES: dict[str, tuple[int, int, str, str]] = {
    "5xx": (5, 3, "Server error", "Fix the server/application error; check logs and hosting capacity."),
    "4xx_linked": (4, 1, "Broken internal link target", "Update links to the live URL or 301-redirect the dead URL to its closest replacement."),
    "noindex_in_sitemap": (5, 1, "Noindex page listed in sitemap", "Either remove noindex or drop the URL from the sitemap."),
    "noindex_money": (5, 1, "Money page is noindexed", "Remove the noindex directive (meta robots or X-Robots-Tag)."),
    "redirect_chain": (3, 2, "Redirect chain (2+ hops)", "Point the first URL and all internal links straight at the final URL."),
    "redirect_loop": (5, 2, "Redirect loop", "Break the loop so the URL resolves to one 200 page."),
    "internal_link_to_redirect": (2, 1, "Internal link points at a redirect", "Update the link to the final URL."),
    "canonical_missing": (2, 1, "No canonical tag", "Add a self-referencing rel=canonical."),
    "canonical_to_non200": (4, 1, "Canonical points at a non-200 URL", "Point the canonical at the live, indexable version."),
    "canonical_other": (3, 2, "Canonicalised to another URL", "Confirm this is intended; if the page should rank, self-canonicalise it."),
    "title_missing": (4, 1, "Missing title", "Write a unique title under 60 characters with the main keyword near the start."),
    "title_long": (1, 1, "Title over 60 characters", "Shorten so the key message is not truncated."),
    "title_duplicate": (3, 2, "Duplicate title", "Give each page a unique title that matches its intent."),
    "meta_missing": (2, 1, "Missing meta description", "Write a 140-160 character description that earns the click."),
    "meta_duplicate": (1, 2, "Duplicate meta description", "Write unique descriptions."),
    "h1_missing": (3, 1, "No H1", "Add one H1 that states the page topic."),
    "h1_multiple": (1, 1, "Multiple H1s", "Keep one H1; demote the rest to H2."),
    "thin": (3, 3, "Thin content (<250 words)", "Expand with useful detail, merge into a stronger page, or noindex if it is a utility page."),
    "duplicate_content": (4, 3, "Duplicate content", "Consolidate: canonical or 301 duplicates to one version."),
    "orphan": (3, 1, "Orphan page (no internal links in)", "Link to it from 2-3 relevant pages, or remove it if obsolete."),
    "deep": (2, 2, "Click depth 4+", "Link it from a hub or the navigation so it sits within 3 clicks of home."),
    "img_alt": (1, 1, "Images without alt text", "Add short descriptive alt text (empty alt only for decorative images)."),
    "crawl_trap": (3, 3, "Possible crawl trap", "Block the parameter pattern in robots.txt or add nofollow/canonical; fix relative-link loops."),
    "slow": (2, 3, "Slow server response (>1.5s)", "Add caching/CDN, reduce server work."),
    "jsonld_invalid": (3, 1, "Invalid JSON-LD", "Fix the JSON syntax so search engines can read the structured data."),
    "js_dependent": (4, 4, "Key content only appears after JavaScript", "Server-render titles, canonicals, links and main text."),
    "lang_missing": (1, 1, "No html lang attribute", "Add lang=\"xx\" to the html element."),
    "cwv_poor": (3, 4, "Core Web Vitals poor", "Fix the failing metric (LCP image/fonts, INP long tasks, CLS reserved space)."),
    "not_indexed": (5, 2, "Indexable page not indexed by Google", "Check URL Inspection, improve internal links and uniqueness, then request indexing."),
    "hreflang_missing_return": (2, 2, "Hreflang without return link", "Each alternate must link back with a matching hreflang."),
    "robots_missing": (2, 1, "No robots.txt", "Add /robots.txt (it can allow everything) with a Sitemap: line."),
    "robots_blocks_all": (5, 1, "robots.txt blocks the whole site", "Remove 'Disallow: /' for User-agent: * unless the site must stay private."),
    "robots_no_sitemap": (1, 1, "robots.txt does not list the sitemap", "Add 'Sitemap: https://yoursite/sitemap.xml' to robots.txt."),
    "sitemap_missing": (3, 1, "No XML sitemap found", "Create an XML sitemap (most CMSs/SEO plugins do this) and submit it in Search Console and Bing."),
    "sitemap_error": (3, 1, "Sitemap error", "Fix the sitemap URL or its XML so search engines can read it."),
    "sitemap_bad_url": (3, 1, "Sitemap lists a URL that is not a live, indexable page", "List only final 200, indexable, self-canonical URLs in the sitemap."),
    "not_in_sitemap": (2, 1, "Indexable page missing from the sitemap", "Add it to the sitemap (check your SEO plugin's settings for that content type)."),
    "viewport_missing": (4, 1, "No mobile viewport tag", "Add <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">; Google indexes the mobile version."),
    "mixed_content": (3, 1, "Insecure (http) resources on an https page", "Load images, scripts and styles over https."),
    "broken_image": (2, 1, "Broken image", "Fix the image URL or remove the image."),
    "broken_outbound": (2, 1, "Broken outbound link", "Replace with a live source or remove the link."),
    "spam_outbound": (4, 1, "Links to spammy sites (often from spam comments or a hack)", "Delete the links/comments, close or moderate comments, and check the site for hacked content."),
    "title_short": (1, 1, "Title under 30 characters", "Use a fuller, descriptive title (30-60 characters)."),
    "meta_length": (1, 1, "Meta description outside 70-160 characters", "Rewrite to roughly 140-160 characters."),
    "heading_skip": (1, 1, "Heading levels skipped (e.g. H2 to H4)", "Use headings in order: H1, then H2, then H3."),
}


@dataclass
class Issue:
    rule: str
    url: str
    detail: str = ""

    def row(self) -> dict:
        impact, effort, title, fix = RULES[self.rule]
        return {"priority": round(impact * 2 / effort, 2), "impact": impact, "effort": effort, "issue": title,
                "url": self.url, "detail": self.detail, "fix": fix}


def _indexable(p: Page) -> bool:
    return p.status == 200 and "noindex" not in p.meta_robots and "noindex" not in p.x_robots and "html" in p.content_type


def run_checks(pages: dict[str, Page], sitemap: list[str] | None = None, money_pages: list[str] | None = None,
               known_urls: list[str] | None = None, crawl_complete: bool = True) -> list[Issue]:
    """known_urls: URLs from GSC/sitemap used to detect orphans. Orphans are only reported when the
    crawl finished (not cut off by max_pages), otherwise uncrawled pages would look orphaned."""
    issues: list[Issue] = []
    sitemap = set(sitemap or [])
    money = set(money_pages or [])
    by_status = {u: p.status for u, p in pages.items()}
    inbound: dict[str, int] = defaultdict(int)
    for p in pages.values():
        for href, _, _ in p.internal_links:
            inbound[href] += 1
    titles, metas, hashes = defaultdict(list), defaultdict(list), defaultdict(list)

    for url, p in pages.items():
        if p.error:
            continue
        if p.status >= 500:
            issues.append(Issue("5xx", url, str(p.status)))
        if 400 <= p.status < 500 and inbound.get(url):
            issues.append(Issue("4xx_linked", url, f"{p.status}, linked from {inbound[url]} page(s)"))
        if len(p.redirect_chain) > 2:
            issues.append(Issue("redirect_chain", url, " -> ".join(p.redirect_chain)))
        if p.redirect_chain and len(set(p.redirect_chain)) < len(p.redirect_chain):
            issues.append(Issue("redirect_loop", url))
        if p.redirect_chain and inbound.get(url):
            issues.append(Issue("internal_link_to_redirect", url, f"{inbound[url]} link(s) -> {p.final_url}"))
        if p.status != 200 or "html" not in p.content_type:
            continue
        noindex = "noindex" in p.meta_robots or "noindex" in p.x_robots
        if noindex and url in sitemap:
            issues.append(Issue("noindex_in_sitemap", url))
        if noindex and url in money:
            issues.append(Issue("noindex_money", url))
        if not p.canonical:
            issues.append(Issue("canonical_missing", url))
        elif p.canonical != url and p.canonical != p.final_url:
            st = by_status.get(p.canonical)
            if st and st != 200:
                issues.append(Issue("canonical_to_non200", url, f"{p.canonical} ({st})"))
            else:
                issues.append(Issue("canonical_other", url, p.canonical))
        if not p.title:
            issues.append(Issue("title_missing", url))
        else:
            titles[p.title.lower()].append(url)
            if len(p.title) > 60:
                issues.append(Issue("title_long", url, f"{len(p.title)} chars"))
            elif len(p.title) < 30:
                issues.append(Issue("title_short", url, f"{len(p.title)} chars"))
        if p.meta_description and not 70 <= len(p.meta_description) <= 160:
            issues.append(Issue("meta_length", url, f"{len(p.meta_description)} chars"))
        if not p.viewport:
            issues.append(Issue("viewport_missing", url))
        if p.mixed_content:
            issues.append(Issue("mixed_content", url, f"{p.mixed_content} resource(s)"))
        levels = [int(t[1]) for t, _ in p.headings]
        if any(b > a + 1 for a, b in zip(levels, levels[1:])):
            issues.append(Issue("heading_skip", url))
        if not p.meta_description:
            issues.append(Issue("meta_missing", url))
        else:
            metas[p.meta_description.lower()].append(url)
        if not p.h1:
            issues.append(Issue("h1_missing", url))
        elif len(p.h1) > 1:
            issues.append(Issue("h1_multiple", url, f"{len(p.h1)} H1s"))
        if not noindex and p.word_count < 250 and p.depth != 0:
            issues.append(Issue("thin", url, f"{p.word_count} words"))
        if not noindex and p.word_count > 50:
            hashes[p.content_hash].append(url)
        missing_alt = [s for s, alt in p.images if alt is None]
        if missing_alt:
            issues.append(Issue("img_alt", url, f"{len(missing_alt)} image(s)"))
        if p.depth >= 4:
            issues.append(Issue("deep", url, f"depth {p.depth}"))
        if p.elapsed_ms > 1500:
            issues.append(Issue("slow", url, f"{p.elapsed_ms} ms"))
        if p.jsonld_errors:
            issues.append(Issue("jsonld_invalid", url, "; ".join(p.jsonld_errors)))
        if not p.lang:
            issues.append(Issue("lang_missing", url))
        if (r := crawl_trap_reason(url)):
            issues.append(Issue("crawl_trap", url, r))
        for lang, alt in p.hreflang:
            ap = pages.get(alt)
            if ap and ap.status == 200 and not any(h == url or h == p.final_url for _, h in ap.hreflang):
                issues.append(Issue("hreflang_missing_return", url, f"{lang} -> {alt}"))

    for group, rule in ((titles, "title_duplicate"), (metas, "meta_duplicate"), (hashes, "duplicate_content")):
        for urls in group.values():
            if len(urls) > 1:
                for u in urls:
                    issues.append(Issue(rule, u, f"same as {len(urls) - 1} other page(s): {', '.join(x for x in urls if x != u)[:300]}"))

    roots = {u for u, p in pages.items() if p.depth == 0}
    for u in (set(known_urls or []) | sitemap) if crawl_complete else ():
        if u not in roots and not inbound.get(u):
            issues.append(Issue("orphan", u, "in sitemap/Search Console but not linked from crawled pages"))
    return issues


def site_checks(pages: dict[str, Page], sitemap: list[str], report: dict, crawl_complete: bool = True) -> list[Issue]:
    """robots.txt and XML sitemap validity and coverage. `report` comes from crawler.sitemap_urls."""
    from urllib import robotparser
    issues: list[Issue] = []
    root = next((u for u, p in pages.items() if p.depth == 0), next(iter(pages), ""))
    if report.get("robots_status") != 200:
        issues.append(Issue("robots_missing", root + "robots.txt", str(report.get("robots_status"))))
    else:
        rp = robotparser.RobotFileParser()
        rp.parse(report.get("robots_txt", "").splitlines())
        if root and not rp.can_fetch("Googlebot", root):
            issues.append(Issue("robots_blocks_all", root + "robots.txt"))
        if not report.get("robots_sitemaps"):
            issues.append(Issue("robots_no_sitemap", root + "robots.txt"))
    for err in report.get("errors", []):
        issues.append(Issue("sitemap_error", err.rsplit(": ", 1)[0], err))
    if not report.get("sitemaps") and not sitemap:
        issues.append(Issue("sitemap_missing", root))
        return issues
    in_map = set(sitemap)
    for u in in_map:
        p = pages.get(u)
        if not p or p.error:
            continue
        noindex = "noindex" in p.meta_robots or "noindex" in p.x_robots
        foreign_canonical = bool(p.canonical) and p.canonical not in (u, p.final_url)
        why = (f"status {p.status}" if p.status != 200 else "redirects" if p.redirect_chain else
               "noindex" if noindex else f"canonical -> {p.canonical}" if foreign_canonical else "")
        if why:
            issues.append(Issue("sitemap_bad_url", u, why))
    if crawl_complete:
        for u, p in pages.items():
            if u not in in_map and _indexable(p) and (not p.canonical or p.canonical == u) and p.depth != 99:
                issues.append(Issue("not_in_sitemap", u))
    return issues


def resource_checks(pages: dict[str, Page], sess=None, max_images: int = 300, max_outbound: int = 300) -> list[Issue]:
    """Check image URLs and outbound links for 4xx/5xx (HEAD, falling back to GET)."""
    from urllib.parse import urljoin
    from . import net
    sess = sess or net.session()
    issues: list[Issue] = []

    def status(url: str):
        try:
            r = sess.head(url, allow_redirects=True, timeout=15)
            if r.status_code in (403, 405, 501):
                r = sess.get(url, allow_redirects=True, timeout=15, stream=True)
            return r.status_code
        except Exception as exc:
            return f"error: {type(exc).__name__}"

    imgs: dict[str, str] = {}
    outs: dict[str, str] = {}
    for u, p in pages.items():
        for src, _ in p.images:
            if src and not src.startswith("data:"):
                imgs.setdefault(urljoin(p.final_url or u, src), u)
        for href, _, _ in p.external_links:
            outs.setdefault(href, u)
    from .external_links import spam_reason
    for target, src in outs.items():
        if (why := spam_reason(target)):
            issues.append(Issue("spam_outbound", src, f"{target} ({why})"))
    for group, rule, limit in ((imgs, "broken_image", max_images), (outs, "broken_outbound", max_outbound)):
        for target, src in list(group.items())[:limit]:
            st = status(target)
            # Only a real HTTP error counts as broken. Connection/proxy errors mean "could not check".
            if isinstance(st, int) and st >= 400 and st not in (401, 403, 429):
                issues.append(Issue(rule, src, f"{target} ({st})"))
    return issues


def render_diff(raw_html: str, rendered_html: str) -> dict:
    """Compare pre- and post-JavaScript HTML. Large differences mean search engines may miss content."""
    def facts(html: str) -> dict:
        soup = BeautifulSoup(html or "", "lxml")
        for t in soup(["script", "style", "noscript"]):
            t.decompose()
        can = soup.find("link", rel=lambda v: v and "canonical" in v)
        return {
            "title": (soup.title.get_text(strip=True) if soup.title else ""),
            "canonical": can.get("href", "") if can else "",
            "h1": [h.get_text(" ", strip=True) for h in soup.find_all("h1")],
            "links": len(soup.find_all("a", href=True)),
            "words": len(soup.get_text(" ", strip=True).split()),
        }
    a, b = facts(raw_html), facts(rendered_html)
    changed = [k for k in ("title", "canonical", "h1") if a[k] != b[k]]
    word_gain = (b["words"] - a["words"]) / b["words"] if b["words"] else 0.0
    link_gain = (b["links"] - a["links"]) / b["links"] if b["links"] else 0.0
    return {"raw": a, "rendered": b, "changed": changed, "word_gain": round(word_gain, 2),
            "link_gain": round(link_gain, 2), "js_dependent": bool(changed) or word_gain > 0.3 or link_gain > 0.3}


def rendered_html(url: str) -> str | None:
    """Render with Playwright if it is installed; otherwise return None (the check is skipped)."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.goto(url, wait_until="networkidle", timeout=45000)
        html = page.content()
        browser.close()
    return html


def rank(issues: list[Issue]) -> list[dict]:
    rows = [i.row() for i in issues]
    rows.sort(key=lambda r: (-r["priority"], -r["impact"], r["url"]))
    return rows


def summary(rows: list[dict]) -> list[dict]:
    agg: dict[str, dict] = {}
    for r in rows:
        a = agg.setdefault(r["issue"], {"issue": r["issue"], "pages": 0, "impact": r["impact"], "effort": r["effort"],
                                        "priority": r["priority"], "fix": r["fix"]})
        a["pages"] += 1
    return sorted(agg.values(), key=lambda r: (-r["priority"], -r["pages"]))


def health_score(rows: list[dict], page_count: int) -> int:
    if not page_count:
        return 0
    penalty = sum(r["impact"] for r in rows) / page_count
    return max(0, round(100 - penalty * 8))


def page_rows(pages: dict[str, Page]) -> list[dict]:
    return [{"url": u, "status": p.status, "depth": p.depth, "title": p.title, "title_length": len(p.title),
             "meta_length": len(p.meta_description), "h1_count": len(p.h1), "word_count": p.word_count,
             "canonical": p.canonical, "robots": p.meta_robots or p.x_robots, "internal_links_out": len(p.internal_links),
             "response_ms": p.elapsed_ms, "schema_types": ", ".join(sorted({str(j.get("@type")) for j in p.jsonld}))}
            for u, p in pages.items()]


def asdict_issue(i: Issue) -> dict:
    return asdict(i)
