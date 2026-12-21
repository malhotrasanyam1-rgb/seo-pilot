from seo_pilot import audit, crawler
from conftest import ROOT, make_page

HOME = """<html lang="en"><head><title>Acme Plumbing | Home</title><meta name="description" content="Fast plumbers.">
<link rel="canonical" href="https://example.com/"></head><body><main><h1>Acme</h1>
<a href="/services/drains/">Drains</a><a href="/blog/fix-a-leak/?utm_source=x">Leak</a><a href="https://other.org/x">Other</a>
<img src="a.jpg"><p>""" + "word " * 300 + "</p></main></body></html>"
THIN = """<html><head><title>Acme Plumbing | Home</title></head><body><h1>A</h1><h1>B</h1><p>short</p></body></html>"""


def test_normalize_strips_tracking_and_fragment():
    assert crawler.normalize("/a/?utm_source=x&id=2#top", ROOT) == "https://example.com/a/?id=2"
    assert crawler.same_site("https://www.example.com/x", ROOT)


def test_parse_extracts_fields():
    p = make_page(ROOT, HOME, depth=0)
    assert p.title.startswith("Acme") and p.canonical == ROOT and p.lang == "en"
    assert ("https://example.com/blog/fix-a-leak/", "Leak", "") in p.internal_links
    assert p.external_links[0][0] == "https://other.org/x"
    assert p.images == [("a.jpg", None)] and p.word_count > 300


def test_jsonld_parse_and_error():
    html = '<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"Organization","name":"A"}]}</script>' \
           '<script type="application/ld+json">{bad</script>'
    p = make_page(ROOT, html)
    assert p.jsonld[0]["@type"] == "Organization" and p.jsonld_errors


def test_crawl_traps():
    assert crawler.crawl_trap_reason("https://e.com/a?a=1&b=2&c=3&d=4")
    assert crawler.crawl_trap_reason("https://e.com/x/x/x/page")
    assert crawler.crawl_trap_reason("https://e.com/shop?sort=price")
    assert crawler.crawl_trap_reason("https://e.com/blog/post") is None


def test_audit_checks_and_ranking():
    pages = {ROOT: make_page(ROOT, HOME, depth=0),
             "https://example.com/thin/": make_page("https://example.com/thin/", THIN, depth=5),
             "https://example.com/gone/": crawler.Page(url="https://example.com/gone/", status=404)}
    pages[ROOT].internal_links.append(("https://example.com/gone/", "x", ""))
    issues = audit.run_checks(pages, sitemap=["https://example.com/orphan/"], known_urls=[])
    rules = {i.rule for i in issues}
    assert {"4xx_linked", "img_alt", "h1_multiple", "thin", "deep", "title_duplicate", "orphan", "canonical_missing"} <= rules
    rows = audit.rank(issues)
    assert rows[0]["priority"] >= rows[-1]["priority"]
    assert 0 <= audit.health_score(rows, 3) <= 100
    assert audit.summary(rows)[0]["pages"] >= 1


def test_render_diff():
    raw = "<html><head><title>T</title></head><body><div id=app></div></body></html>"
    rendered = "<html><head><title>T</title></head><body><h1>Big</h1>" + "<p>text</p>" * 50 + "</body></html>"
    d = audit.render_diff(raw, rendered)
    assert d["js_dependent"] and "h1" in d["changed"]
    assert not audit.render_diff(rendered, rendered)["js_dependent"]


def test_ssrf_guard():
    import pytest
    from seo_pilot import net
    with pytest.raises(net.BlockedURL):
        net.check_public_url("http://127.0.0.1/")
    with pytest.raises(net.BlockedURL):
        net.check_public_url("file:///etc/passwd")


def test_orphans_skipped_when_crawl_cut_off():
    pages = {ROOT: make_page(ROOT, HOME, depth=0)}
    issues = audit.run_checks(pages, sitemap=["https://example.com/orphan/"], crawl_complete=False)
    assert "orphan" not in {i.rule for i in issues}


def test_unresolvable_host_allowed_only_behind_proxy(monkeypatch):
    import pytest
    from seo_pilot import net
    monkeypatch.delenv("HTTPS_PROXY", raising=False)
    monkeypatch.delenv("https_proxy", raising=False)
    with pytest.raises(net.BlockedURL):
        net.check_public_url("https://no-such-host.invalid/")
    monkeypatch.setenv("HTTPS_PROXY", "http://proxy:3128")
    net.check_public_url("https://no-such-host.invalid/")


def test_site_checks_robots_and_sitemap():
    home = make_page(ROOT, HOME, depth=0)
    noidx = make_page("https://example.com/n/", '<meta name="robots" content="noindex"><p>x</p>')
    extra = make_page("https://example.com/extra/", '<link rel="canonical" href="https://example.com/extra/"><p>x</p>', depth=1)
    pages = {ROOT: home, "https://example.com/n/": noidx, "https://example.com/extra/": extra}
    rep = {"robots_status": 200, "robots_txt": "User-agent: *\nDisallow: /\n", "robots_sitemaps": [],
           "sitemaps": ["https://example.com/sitemap.xml"], "errors": ["https://example.com/s2.xml: HTTP 404"]}
    rules = {i.rule: i for i in audit.site_checks(pages, [ROOT, "https://example.com/n/"], rep)}
    assert {"robots_blocks_all", "robots_no_sitemap", "sitemap_error", "sitemap_bad_url", "not_in_sitemap"} <= set(rules)
    assert rules["sitemap_bad_url"].detail == "noindex" and rules["not_in_sitemap"].url == "https://example.com/extra/"
    none = audit.site_checks(pages, [], {"robots_status": 404, "sitemaps": [], "errors": []})
    assert {"robots_missing", "sitemap_missing"} <= {i.rule for i in none}


def test_onpage_extras():
    html = '<html><head><title>Short</title><meta name="description" content="tiny"></head><body><h1>A</h1><h3>skip</h3>' \
           '<img src="http://x.com/a.png" alt="a"></body></html>'
    p = make_page("https://example.com/p/", html)
    rules = {i.rule for i in audit.run_checks({"https://example.com/p/": p})}
    assert {"viewport_missing", "title_short", "meta_length", "heading_skip", "mixed_content"} <= rules


def test_resource_checks():
    p = make_page("https://example.com/p/", '<img src="/ok.png" alt=""><img src="/gone.png" alt=""><a href="https://dead.org/">d</a>')

    class R:
        def __init__(self, c): self.status_code = c

    class S:
        def head(self, url, **k): return R(404 if ("gone" in url or "dead" in url) else 200)
        def get(self, url, **k): return self.head(url)
    found = {(i.rule, i.detail.split(" ")[0]) for i in audit.resource_checks({p.url: p}, sess=S())}
    assert found == {("broken_image", "https://example.com/gone.png"), ("broken_outbound", "https://dead.org/")}

    class Down(S):
        def head(self, url, **k): raise ConnectionError("proxy")
    spam = make_page("https://example.com/s/", '<a href="https://jogar-fortune-ox.com/">x</a><a href="https://unreachable.org/">y</a>')
    rules = [i.rule for i in audit.resource_checks({spam.url: spam}, sess=Down())]
    assert rules == ["spam_outbound"]   # unreachable is "not checked", never "broken"


def test_main_content_picks_largest_block():
    html = "<body><article><p>teaser</p></article><div class='entry-content'>" + "word " * 400 + "</div></body>"
    assert make_page("https://example.com/x/", html).word_count >= 400
