"""Site inventory: how many pages the site has (from its sitemaps) vs how many were crawled."""
from __future__ import annotations

import re
from collections import Counter
from urllib.parse import urlparse

TYPE_FROM_SITEMAP = [
    (r"post|blog|article|news", "posts"), (r"page", "pages"), (r"product", "products"),
    (r"categor|collection|product_cat", "categories"), (r"tag", "tags"), (r"author|user", "authors"),
    (r"video", "videos"), (r"image", "images"), (r"location|store", "locations"),
]
TYPE_FROM_URL = [
    (r"/(19|20)\d{2}/\d{2}/", "posts"), (r"/(blog|news|articles?|posts?)/.+", "posts"),
    (r"/(products?|shop)/.+", "products"), (r"/(category|categories|collections?)/", "categories"),
    (r"/tag/", "tags"), (r"/author/", "authors"), (r"/page/\d+/?$", "pagination"),
]


def url_type(url: str, sitemap: str = "") -> str:
    name = urlparse(sitemap).path.rsplit("/", 1)[-1].lower() if sitemap else ""
    for pat, kind in TYPE_FROM_SITEMAP:
        if name and re.search(pat, name):
            return kind
    path = urlparse(url).path
    if path in ("", "/"):
        return "home"
    for pat, kind in TYPE_FROM_URL:
        if re.search(pat, path, re.I):
            return kind
    return "pages"


def build(site: str, report: dict, sitemap_urls: list[str], crawled: dict, max_pages: int) -> dict:
    """crawled: {url: Page}. Returns overview rows, per-sitemap rows and the difference lists."""
    in_map = set(sitemap_urls)
    ok = {u for u, p in crawled.items() if getattr(p, "status", 0) == 200}
    crawled_set = set(crawled)
    by_type = Counter(url_type(u, report.get("sitemap_of", {}).get(u, "")) for u in sitemap_urls)
    crawled_types = Counter(url_type(u, report.get("sitemap_of", {}).get(u, "")) for u in crawled_set & in_map)
    not_crawled = sorted(in_map - crawled_set)
    not_in_map = sorted(u for u in ok - in_map if getattr(crawled[u], "depth", 0) != 99)
    sitemaps = report.get("sitemaps", [])
    capped = len(crawled) >= max_pages
    rows = [
        {"item": "Sitemap found", "value": "yes" if sitemaps else "no",
         "meaning": "A sitemap lists your pages so Google can find them." if sitemaps else "No XML sitemap found: create one and submit it in Search Console."},
        {"item": "Sitemap listed in robots.txt", "value": "yes" if report.get("robots_sitemaps") else "no",
         "meaning": ", ".join(report.get("robots_sitemaps", [])) or "Add a 'Sitemap:' line to robots.txt."},
        {"item": "Sitemap index", "value": report.get("index", "") or "(single sitemap)", "meaning": ""},
        {"item": "Total URLs in sitemaps", "value": len(in_map), "meaning": "How many pages your site says it has."},
    ]
    rows += [{"item": f"  {kind}", "value": n, "meaning": f"{crawled_types.get(kind, 0)} of these checked in this run"}
             for kind, n in by_type.most_common()]
    rows += [
        {"item": "Pages checked in this run", "value": len(crawled),
         "meaning": (f"Stopped at the limit of {max_pages}. Run again with --max-pages {max(len(in_map) + 50, max_pages)} to check every page."
                     if capped else "The whole site was checked.")},
        {"item": "Pages that loaded OK (200)", "value": len(ok), "meaning": ""},
        {"item": "Coverage of sitemap", "value": f"{len(in_map & crawled_set)} of {len(in_map)}" if in_map else "n/a",
         "meaning": "Sitemap pages included in this check."},
        {"item": "In sitemap, not checked yet", "value": len(not_crawled),
         "meaning": "Not checked because of the page limit." if capped else "Linked nowhere we could reach; see orphan pages."},
        {"item": "Found by links, missing from sitemap", "value": len(not_in_map),
         "meaning": "Add real pages to the sitemap; ignore pagination/filters." if not_in_map else ""},
    ]
    per_sitemap = [{"sitemap": sm, "type": url_type("", sm), "urls": n, "checked": sum(1 for u, s in report.get("sitemap_of", {}).items() if s == sm and u in crawled_set)}
                   for sm, n in report.get("sitemap_counts", {}).items()]
    return {"overview": rows, "sitemaps": per_sitemap, "not_crawled": not_crawled, "not_in_sitemap": not_in_map,
            "summary": {"sitemap_found": bool(sitemaps), "sitemap_urls": len(in_map), "by_type": dict(by_type),
                        "checked": len(crawled), "limit": max_pages, "capped": capped}}
