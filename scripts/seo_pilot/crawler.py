"""A polite breadth-first crawler that records what SEO checks need.

Respects robots.txt, stays on the site's host, caps pages, and records redirect
chains, canonicals, robots directives, headings, links, images and JSON-LD.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from collections import deque
from dataclasses import dataclass, field
from urllib import robotparser
from urllib.parse import parse_qsl, urldefrag, urljoin, urlparse, urlencode

from bs4 import BeautifulSoup

from . import net

TRACKING_PARAMS = re.compile(r"^(utm_|gclid|fbclid|msclkid|mc_|_hs|ref$|ref_)", re.I)
SKIP_EXT = re.compile(r"\.(jpg|jpeg|png|gif|webp|avif|svg|ico|pdf|zip|gz|mp4|mp3|webm|woff2?|ttf|css|js|xml|json)$", re.I)


@dataclass
class Page:
    url: str
    status: int = 0
    final_url: str = ""
    redirect_chain: list[str] = field(default_factory=list)
    depth: int = 0
    content_type: str = ""
    title: str = ""
    meta_description: str = ""
    canonical: str = ""
    meta_robots: str = ""
    x_robots: str = ""
    h1: list[str] = field(default_factory=list)
    headings: list[tuple[str, str]] = field(default_factory=list)
    word_count: int = 0
    text: str = ""
    internal_links: list[tuple[str, str, str]] = field(default_factory=list)   # (href, anchor, rel)
    external_links: list[tuple[str, str, str]] = field(default_factory=list)
    images: list[tuple[str, str]] = field(default_factory=list)                # (src, alt)
    jsonld: list[dict] = field(default_factory=list)
    jsonld_errors: list[str] = field(default_factory=list)
    hreflang: list[tuple[str, str]] = field(default_factory=list)
    lang: str = ""
    content_hash: str = ""
    elapsed_ms: int = 0
    error: str = ""


def normalize(url: str, base: str | None = None) -> str:
    url = urljoin(base, url) if base else url
    url, _ = urldefrag(url)
    p = urlparse(url)
    query = urlencode([(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if not TRACKING_PARAMS.match(k)])
    path = p.path or "/"
    return p._replace(scheme=p.scheme.lower(), netloc=p.netloc.lower(), path=path, query=query, fragment="").geturl()


def same_site(url: str, root: str) -> bool:
    a, b = urlparse(url).netloc.lower(), urlparse(root).netloc.lower()
    return a.removeprefix("www.") == b.removeprefix("www.")


def parse(page: Page, html: str, root: str) -> Page:
    soup = BeautifulSoup(html, "lxml")
    base = page.final_url or page.url
    page.lang = (soup.html.get("lang", "") if soup.html else "") or ""
    page.title = (soup.title.string or "").strip() if soup.title and soup.title.string else ""
    md = soup.find("meta", attrs={"name": re.compile("^description$", re.I)})
    page.meta_description = (md.get("content") or "").strip() if md else ""
    mr = soup.find("meta", attrs={"name": re.compile("^robots$", re.I)})
    page.meta_robots = (mr.get("content") or "").lower() if mr else ""
    can = soup.find("link", rel=lambda v: v and "canonical" in v)
    page.canonical = normalize(can["href"], base) if can and can.get("href") else ""
    for alt in soup.find_all("link", rel=lambda v: v and "alternate" in v, hreflang=True):
        page.hreflang.append((alt.get("hreflang", ""), normalize(alt.get("href", ""), base)))
    for script in soup.find_all("script", type="application/ld+json"):
        raw = script.string or script.get_text() or ""
        try:
            data = json.loads(raw)
            items = data if isinstance(data, list) else data.get("@graph", [data]) if isinstance(data, dict) else []
            page.jsonld.extend(i for i in items if isinstance(i, dict))
        except json.JSONDecodeError as exc:
            page.jsonld_errors.append(f"Invalid JSON-LD: {exc.msg}")
    for tag in soup.find_all(["h1", "h2", "h3", "h4"]):
        txt = tag.get_text(" ", strip=True)
        page.headings.append((tag.name, txt))
        if tag.name == "h1":
            page.h1.append(txt)
    for img in soup.find_all("img"):
        page.images.append((img.get("src") or img.get("data-src") or "", (img.get("alt") or "").strip() if img.has_attr("alt") else None))
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith(("mailto:", "tel:", "javascript:", "#")):
            continue
        joined = urldefrag(urljoin(base, href))[0]
        absolute = normalize(joined) if same_site(joined, root) else joined
        rel = " ".join(a.get("rel", [])) if isinstance(a.get("rel"), list) else (a.get("rel") or "")
        entry = (absolute, a.get_text(" ", strip=True)[:120], rel)
        (page.internal_links if same_site(absolute, root) else page.external_links).append(entry)
    for t in soup(["script", "style", "noscript", "template"]):
        t.decompose()
    main = soup.find("main") or soup.find("article") or soup.body or soup
    page.text = re.sub(r"\s+", " ", main.get_text(" ", strip=True))
    page.word_count = len(page.text.split())
    page.content_hash = hashlib.sha1(page.text.lower().encode()).hexdigest()
    return page


def fetch_page(url: str, root: str, sess=None, guard: bool = True) -> tuple[Page, str]:
    page = Page(url=url)
    start = time.monotonic()
    try:
        resp = net.get(url, sess=sess, guard=guard, allow_redirects=True)
    except Exception as exc:
        page.error = str(exc)[:200]
        return page, ""
    page.elapsed_ms = int((time.monotonic() - start) * 1000)
    page.status = resp.status_code
    page.final_url = normalize(resp.url)
    if resp.history:
        page.redirect_chain = [f"{h.status_code} {normalize(h.url)}" for h in resp.history] + [f"{resp.status_code} {page.final_url}"]
    page.content_type = resp.headers.get("content-type", "")
    page.x_robots = resp.headers.get("x-robots-tag", "").lower()
    html = resp.text if "html" in page.content_type else ""
    if html:
        parse(page, html, root)
    return page, html


def sitemap_urls(root: str, sess=None, limit: int = 50000, guard: bool = True) -> list[str]:
    seen, urls = set(), []
    queue = deque([urljoin(root, "/sitemap.xml"), urljoin(root, "/sitemap_index.xml")])
    try:
        robots = net.get(urljoin(root, "/robots.txt"), sess=sess, guard=guard).text
        queue.extendleft(m.strip() for m in re.findall(r"(?im)^sitemap:\s*(\S+)", robots))
    except Exception:
        pass
    while queue and len(urls) < limit:
        sm = queue.popleft()
        if sm in seen:
            continue
        seen.add(sm)
        try:
            resp = net.get(sm, sess=sess, guard=guard)
        except Exception:
            continue
        if resp.status_code != 200:
            continue
        soup = BeautifulSoup(resp.content, "xml")
        if soup.find("sitemapindex"):
            queue.extend(loc.get_text(strip=True) for loc in soup.select("sitemap > loc"))
        else:
            urls.extend(normalize(loc.get_text(strip=True)) for loc in soup.select("url > loc"))
    return urls[:limit]


def crawl_trap_reason(url: str) -> str | None:
    p = urlparse(url)
    params = parse_qsl(p.query, keep_blank_values=True)
    segs = [s for s in p.path.split("/") if s]
    if len(url) > 300:
        return "very long URL"
    if len(params) >= 4:
        return "4+ query parameters (faceted navigation?)"
    if any(segs.count(s) >= 3 for s in set(segs)):
        return "repeating path segment (relative-link loop?)"
    if re.search(r"/(19|20)\d{2}/\d{1,2}(/\d{1,2})?/?$", p.path) and re.search(r"calendar|event", url, re.I):
        return "calendar pagination"
    if any(k.lower() in ("sessionid", "sid", "phpsessid", "jsessionid") for k, _ in params):
        return "session id in URL"
    if any(k.lower() in ("sort", "order", "orderby", "filter", "view") for k, _ in params):
        return "sort/filter parameter"
    return None


def crawl(root: str, max_pages: int = 500, delay: float = 0.3, sess=None, guard: bool = True,
          seeds: list[str] | None = None) -> dict[str, Page]:
    root = normalize(root)
    sess = sess or net.session()
    rp = robotparser.RobotFileParser()
    try:
        rp.parse(net.get(urljoin(root, "/robots.txt"), sess=sess, guard=guard).text.splitlines())
    except Exception:
        rp.parse([])
    pages: dict[str, Page] = {}
    queue = deque([(root, 0)])
    later = deque(normalize(s) for s in (seeds or []))   # sitemap URLs: crawled after link discovery runs dry
    queued = {root}
    while (queue or later) and len(pages) < max_pages:
        if not queue:
            u = later.popleft()
            if u in queued:
                continue
            queued.add(u)
            queue.append((u, 99))
        url, depth = queue.popleft()
        if not rp.can_fetch(net.USER_AGENT, url):
            pages[url] = Page(url=url, depth=depth, error="blocked by robots.txt")
            continue
        page, _ = fetch_page(url, root, sess=sess, guard=guard)
        page.depth = depth
        pages[url] = page
        for href, _, rel in page.internal_links:
            if href in queued or SKIP_EXT.search(urlparse(href).path) or crawl_trap_reason(href):
                continue
            queued.add(href)
            queue.append((href, depth + 1))
        if delay:
            time.sleep(delay)
    # seeds found via links get their real depth
    _recompute_depth(pages, root)
    return pages


def _recompute_depth(pages: dict[str, Page], root: str) -> None:
    graph = {u: [h for h, _, _ in p.internal_links] for u, p in pages.items()}
    dist = {root: 0}
    q = deque([root])
    while q:
        u = q.popleft()
        for v in graph.get(u, []):
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    for u, p in pages.items():
        p.depth = dist.get(u, dist.get(p.final_url, -1))
