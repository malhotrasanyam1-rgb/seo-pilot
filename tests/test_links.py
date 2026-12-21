from seo_pilot import external_links as ext
from seo_pilot import internal_links as il
from conftest import make_page

BODY = "<html><body><main><h1>{h}</h1><p>{t}</p>{links}</main></body></html>"


def pg(url, h, text, links=""):
    return make_page(url, BODY.format(h=h, t=text, links=links))


def test_internal_suggestions():
    pages = {
        "https://example.com/drains/": pg("https://example.com/drains/", "Drain cleaning", "Drain cleaning service for blocked drains. We clear drains fast with jetting."),
        "https://example.com/blog/a/": pg("https://example.com/blog/a/", "Blocked drains guide",
                                          "Blocked drains smell bad. A professional drain cleaning service uses jetting to clear drains safely. Call a plumber."),
        "https://example.com/blog/b/": pg("https://example.com/blog/b/", "Cakes", "Birthday cakes and frosting recipes for parties are fun to make."),
    }
    gsc = [{"query": "drain cleaning service", "page": "https://example.com/drains/", "clicks": 3, "impressions": 200, "position": 8.2}]
    s = il.suggest(pages, gsc)
    assert len(s) == 1
    assert s[0]["source_page"] == "https://example.com/blog/a/" and s[0]["anchor"].lower() == "drain cleaning service"
    assert "jetting" in s[0]["sentence"]


def test_no_suggestion_when_already_linked():
    a = pg("https://example.com/blog/a/", "x", "A drain cleaning service is useful for blocked pipes in old houses.",
           '<a href="/drains/">drains</a>')
    pages = {"https://example.com/drains/": pg("https://example.com/drains/", "Drain cleaning service", "drain cleaning service jetting"),
             "https://example.com/blog/a/": a}
    gsc = [{"query": "drain cleaning service", "page": "https://example.com/drains/", "clicks": 1, "impressions": 100, "position": 9}]
    assert il.suggest(pages, gsc) == []


def test_apply_link():
    text = "Intro. A drain cleaning service helps. End."
    new, ok = il.apply_link(text, "A drain cleaning service helps.", "drain cleaning service", "/drains/")
    assert ok and "[drain cleaning service](/drains/)" in new
    assert il.apply_link(text, "missing sentence", "x", "/y")[1] is False


def test_outbound_audit():
    p = pg("https://example.com/forum/t/", "x", "text",
           '<a href="https://shop.com/item?ref=me">aff</a><a href="https://rival.com/">rival</a>'
           '<a href="http://cheap-pills-casino.xyz/">spam</a><a href="https://who.int/">ok</a>')
    rows = ext.outbound_audit({p.url: p}, competitors=["rival.com"], check_status=False)
    probs = {r["external_url"]: r["problems"] for r in rows}
    assert "sponsored" in probs["https://shop.com/item?ref=me"]
    assert "competitor" in probs["https://rival.com/"]
    assert "spam" in probs["http://cheap-pills-casino.xyz/"]
    assert "ugc" in probs["https://who.int/"]


def test_backlink_profile_and_gap():
    links = [{"source_url": "https://a.com/1", "anchor": "Acme", "target_url": "/"},
             {"source_url": "https://a.com/2", "anchor": "acme", "target_url": "/x"},
             {"source_url": "https://b.org/", "anchor": "", "target_url": "/"}]
    prof = ext.backlink_profile(links)
    assert prof["domains"][0] == {"referring_domain": "a.com", "links": 2, "targets": 2, "spam_risk": ""}
    assert prof["anchors"][0]["anchor"] == "acme"
    gap = ext.link_gap({"a.com"}, {"r1": {"a.com", "c.com", "d.com"}, "r2": {"c.com"}})
    assert gap[0]["prospect_domain"] == "c.com" and gap[0]["links_to_competitors"] == 2
    assert list(ext.tracker([{"prospect_url": "u"}])[0]) == ext.OUTREACH_COLUMNS


def test_unlinked_mentions(monkeypatch):
    class R:
        def __init__(self, t): self.text = t
    pages = {"https://blog.com/a": "We love Acme Plumbing!", "https://blog.com/b": 'Acme <a href="https://example.com/">x</a>'}
    monkeypatch.setattr(ext.net, "get", lambda url, sess=None: R(pages[url]))
    out = ext.unlinked_mentions(list(pages), "Acme", "example.com")
    assert [o["prospect_url"] for o in out] == ["https://blog.com/a"]
