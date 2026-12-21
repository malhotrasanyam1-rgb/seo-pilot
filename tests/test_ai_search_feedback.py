import json
from urllib.parse import parse_qs, urlparse

from seo_pilot import ai_search, feedback, updates_watch
from seo_pilot.cli import main
from conftest import make_page

ROBOTS = """User-agent: GPTBot
Disallow: /

User-agent: PerplexityBot
Disallow: /private/

User-agent: *
Allow: /
"""


def test_bot_access():
    rows = {r["user_agent"]: r for r in ai_search.bot_access(ROBOTS, "https://e.com/", ["/", "/private/x"])}
    assert rows["GPTBot"]["blocked_paths"] == "/, /private/x" and "training only" in rows["GPTBot"]["advice"]
    assert rows["PerplexityBot"]["blocked_paths"] == "/private/x" and "cannot cite" in rows["PerplexityBot"]["advice"]
    assert rows["OAI-SearchBot"]["advice"] == "Allowed"


GOOD_HTML = """<html><body><main><h1>Drain cleaning cost</h1><p>Drain cleaning cost in Leeds is usually 80 to 150 pounds.
Written by Jo Smith, updated 2026-12-01.</p><h2>How much does drain cleaning cost?</h2><p>About 12% more in 2026
(<a href="https://ons.gov.uk/x">ONS</a>).</p><h2>Why does drain cleaning cost vary?</h2><ul><li>Access</li></ul>
<p>""" + "detail " * 200 + "</p></main></body></html>"


def test_page_readiness():
    p = make_page("https://e.com/cost/", GOOD_HTML)
    r = ai_search.page_readiness(p, GOOD_HTML)
    failed = [c["check"] for c in r["checks"] if c["result"] == "FAIL"]
    assert r["score"] >= 80, failed
    bad = make_page("https://e.com/x/", "<html><head><meta name='robots' content='nosnippet'></head><body><p>hi</p></body></html>")
    assert ai_search.page_readiness(bad, "")["score"] < 50


def test_prompt_tracker():
    rows = ai_search.prompt_tracker_rows(["best plumber leeds"], ["ChatGPT", "Perplexity"])
    assert len(rows) == 2 and rows[0]["assistant"] == "ChatGPT"


def test_issue_url():
    url = feedback.issue_url("feature", "Add YouTube SEO", "body text")
    q = parse_qs(urlparse(url).query)
    from seo_pilot.project import REPO
    assert url.startswith(f"https://github.com/{REPO}/issues/new?")
    assert q["template"] == ["feature_request.yml"] and q["title"] == ["[Feature] Add YouTube SEO"]
    import pytest
    with pytest.raises(ValueError):
        feedback.issue_url("nope", "x")


def test_issue_body():
    b = feedback.issue_body("bug", "Report fails", {"Steps": "run report", "Empty": ""})
    assert "### Steps" in b and "Empty" not in b and "private" in b


def test_status_incidents_and_log():
    known = updates_watch.known_updates(updates_watch.LOG.read_text())
    assert {"May 2026 core update", "December 2026 core update", "January 2027 core update"} <= known and len(known) >= 15
    incidents = [{"external_desc": "May 2026 core update", "begin": "2026-05-21T00:00:00", "service_name": "Ranking"},
                 {"external_desc": "February 2027 core update", "begin": "2027-02-02T09:00:00", "service_name": "Ranking"},
                 {"external_desc": "Crawling delays", "begin": "2027-01-01", "service_name": "Crawling"}]
    new = feedback.parse_status_incidents(incidents, known)
    assert new == [{"name": "February 2027 core update", "begin": "2027-02-02", "end": "", "uri": ""}]


def test_cli_feedback(capsys):
    assert main(["feedback", "skill", "--title", "App store SEO", "--summary", "Please add ASO"]) == 0
    assert "skill_request.yml" in json.loads(capsys.readouterr().out)["open_this_link_to_submit"]
