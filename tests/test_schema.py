import json

from seo_pilot import schema_check
from conftest import ROOT, make_page

ARTICLE = """<html><head><title>How to fix a leaking tap</title>
<script type="application/ld+json">%s</script></head><body><main><h1>How to fix a leaking tap</h1>
<p>By Jo Smith. Published 2026-01-02.</p><p>Turn off the water first.</p></main></body></html>"""


def page_with(ld, url="https://example.com/blog/fix-a-leak/"):
    return make_page(url, ARTICLE % json.dumps(ld))


def test_detect_page_types():
    assert schema_check.detect_page_type(make_page(ROOT, "<p>x</p>")) == "home"
    assert schema_check.detect_page_type(make_page("https://example.com/services/drains/", "<p>x</p>")) == "service"
    assert schema_check.detect_page_type(make_page("https://example.com/contact/", "<p>x</p>")) == "contact"
    assert schema_check.detect_page_type(make_page("https://example.com/x/", "<p>Add to cart now</p>")) == "product"


def test_good_article_scores_high():
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": "How to fix a leaking tap",
          "author": {"@type": "Person", "name": "Jo Smith", "url": "https://example.com/authors/jo/"},
          "datePublished": "2026-01-02", "dateModified": "2026-02-01", "image": "https://example.com/a.jpg",
          "publisher": {"@type": "Organization", "name": "Acme", "url": ROOT}, "mainEntityOfPage": "x",
          "description": "d", "wordCount": 100}
    ld = {"@context": "https://schema.org", "@graph": [ld, {"@type": "BreadcrumbList", "itemListElement": [1]}]}
    r = schema_check.check_page(page_with(ld))
    assert r["page_type"] == "article" and r["score"] >= 85, r
    assert "BlogPosting" in r["rich_result_eligible"]


def test_bad_article_flags_problems():
    ld = {"@type": "Article", "headline": "Totally different headline", "author": "Someone Else", "datePublished": "Jan 2 2026"}
    r = schema_check.check_page(page_with(ld))
    text = " ".join(r["findings"])
    assert "does not appear on the page" in text and "Person object" in text and "ISO 8601" in text
    assert "BreadcrumbList" in text and r["score"] < 70


def test_faq_and_deprecated():
    ld = [{"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": "Invisible question?"}]}, {"@type": "HowTo", "name": "x"}]
    r = schema_check.check_page(page_with(ld, "https://example.com/faq/"))
    text = " ".join(r["findings"])
    assert "not visible" in text and "HowTo" in text


def test_corrected_jsonld_never_invents(cfg):
    p = page_with({"@type": "Article", "headline": "How to fix a leaking tap"})
    out = schema_check.corrected_jsonld(p, cfg)
    art = out["@graph"][0]
    assert art["headline"] == "How to fix a leaking tap"
    assert "TODO" in art["datePublished"] and "TODO" in art["author"]["name"]
    assert out["@graph"][1]["@type"] == "BreadcrumbList"
    home = schema_check.corrected_jsonld(make_page(ROOT, "<p>x</p>"), cfg)
    assert home["@graph"][0]["@type"] == "LocalBusiness" and home["@graph"][1]["@type"] == "WebSite"
