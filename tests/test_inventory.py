from seo_pilot import inventory
from seo_pilot.crawler import Page

REPORT = {"sitemaps": ["https://e.com/post-sitemap.xml", "https://e.com/page-sitemap.xml"], "index": "https://e.com/sitemap_index.xml",
          "robots_sitemaps": ["https://e.com/sitemap_index.xml"],
          "sitemap_counts": {"https://e.com/post-sitemap.xml": 3, "https://e.com/page-sitemap.xml": 1},
          "sitemap_of": {"https://e.com/2026/01/02/a/": "https://e.com/post-sitemap.xml", "https://e.com/2026/01/03/b/": "https://e.com/post-sitemap.xml",
                         "https://e.com/2026/01/04/c/": "https://e.com/post-sitemap.xml", "https://e.com/about/": "https://e.com/page-sitemap.xml"}}
SITEMAP = list(REPORT["sitemap_of"])


def test_url_type():
    assert inventory.url_type("https://e.com/x", "https://e.com/category-sitemap.xml") == "categories"
    assert inventory.url_type("https://e.com/author/jo/") == "authors"
    assert inventory.url_type("https://e.com/") == "home"
    assert inventory.url_type("https://e.com/2026/01/02/a/") == "posts"


def test_build_capped():
    crawled = {u: Page(url=u, status=200, depth=1) for u in ["https://e.com/", "https://e.com/2026/01/02/a/", "https://e.com/about/"]}
    inv = inventory.build("https://e.com/", REPORT, SITEMAP, crawled, max_pages=3)
    s = inv["summary"]
    assert s == {"sitemap_found": True, "sitemap_urls": 4, "by_type": {"posts": 3, "pages": 1}, "checked": 3, "limit": 3, "capped": True}
    rows = {r["item"]: r for r in inv["overview"]}
    assert rows["Coverage of sitemap"]["value"] == "2 of 4"
    assert "--max-pages" in rows["Pages checked in this run"]["meaning"]
    assert inv["not_crawled"] == ["https://e.com/2026/01/03/b/", "https://e.com/2026/01/04/c/"]
    assert inv["not_in_sitemap"] == ["https://e.com/"]
    assert {r["sitemap"]: r["checked"] for r in inv["sitemaps"]} == {"https://e.com/post-sitemap.xml": 1, "https://e.com/page-sitemap.xml": 1}


def test_build_no_sitemap():
    inv = inventory.build("https://e.com/", {}, [], {"https://e.com/": Page(url="https://e.com/", status=200)}, 150)
    assert inv["summary"]["sitemap_found"] is False and inv["overview"][0]["value"] == "no"
    assert "whole site" in {r["item"]: r for r in inv["overview"]}["Pages checked in this run"]["meaning"]


def test_type_counts_only_sitemap_pages():
    crawled = {u: Page(url=u, status=200, depth=1) for u in ["https://e.com/2026/01/02/a/", "https://e.com/author/jo/page/2/"]}
    rows = {r["item"].strip(): r for r in inventory.build("https://e.com/", REPORT, SITEMAP, crawled, 150)["overview"]}
    assert rows["posts"]["meaning"].startswith("1 of these")
