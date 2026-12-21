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
