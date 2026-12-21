import json
import random
from datetime import date, timedelta

from seo_pilot import abtest, competitors, content_gap, guide
from conftest import make_page


def site(prefix, n, words, schema=True, meta=True):
    pages = {}
    for i in range(n):
        u = f"https://{prefix}/p{i}/"
        ld = '<script type="application/ld+json">{"@type":"Article","headline":"x"}</script>' if schema else ""
        md = '<meta name="description" content="' + "d" * 150 + '">' if meta else ""
        html = f"<html><head><title>Page {i} about drain cleaning tips</title>{md}{ld}</head><body><main><h1>H{i}</h1>" \
               f"<h2>How much does drain cleaning cost?</h2><p>{'word ' * words}</p></main></body></html>"
        pages[u] = make_page(u, html)
    return pages


def test_profiles_and_compare():
    ours = competitors.site_profile(site("you.com", 3, 100, schema=False, meta=False), {"robots_status": 200, "sitemaps": ["x"]})
    theirs = competitors.site_profile(site("rival.com", 3, 1200), {"robots_status": 200, "sitemaps": [], "lcp_ms": 2000})
    assert ours["schema_pages_pct"] == 0 and theirs["schema_pages_pct"] == 1
    rows = {r["metric"]: r for r in competitors.compare_profiles({"you.com": ours, "rival.com": theirs}, "you.com")}
    assert rows["avg_words"]["leader"] == "rival.com" and rows["avg_words"]["you_vs_leader"] == "behind"


def test_serp_visibility_and_overlap():
    serp = [{"keyword": "a", "url": "https://you.com/x", "position": 1}, {"keyword": "a", "url": "https://www.rival.com/y", "position": 2},
            {"keyword": "b", "url": "https://rival.com/z", "position": 3}]
    vis = competitors.serp_visibility(serp, ["you.com", "rival.com"])
    by = {v["site"]: v for v in vis}
    assert vis[0]["site"] == "you.com" and by["rival.com"]["keywords_top10"] == 2 and by["you.com"]["keywords_top3"] == 1
    ov = competitors.keyword_overlap(serp, "you.com", ["rival.com"])
    assert ov[0]["keyword"] == "b" and ov[0]["status"].startswith("gap")
    assert any(r["keyword"] == "a" and r["status"] == "you win" for r in ov)


def test_ai_citation_share():
    rows = [{"cited_url": "https://you.com/a", "competitors_cited": "rival.com"}, {"cited_url": "", "competitors_cited": "https://rival.com/b"},
            {"cited_url": "", "competitors_cited": ""}]
    out = {r["site"]: r for r in competitors.ai_citation_share(rows, ["you.com", "rival.com"])}
    assert out["rival.com"]["prompts_cited"] == 2 and out["you.com"]["share_pct"] == 0.5


def test_unserved_queries():
    pages = site("you.com", 2, 300)
    rows = [{"query": "drain cleaning tips", "page": "https://you.com/p0/", "clicks": 5, "impressions": 100, "position": 4},
            {"query": "boiler repair price", "page": "https://you.com/p1/", "clicks": 0, "impressions": 80, "position": 35},
            {"query": "rare", "page": "https://you.com/p1/", "clicks": 0, "impressions": 3, "position": 50}]
    out = content_gap.unserved_queries(rows, pages)
    assert [r["query"] for r in out] == ["boiler repair price"] and out[0]["gap_type"] == "no page targets this"


def test_competitor_gaps_and_priorities():
    ours = site("you.com", 1, 50)
    def comp(name):
        html = "<main><h1>Drains</h1><h2>Can you use Hydro Jetting on old pipes?</h2><p>Hydro Jetting and Rapid Rooter explained. " + "jetting " * 30 + "</p></main>"
        return {f"https://{name}/a": make_page(f"https://{name}/a", html)}
    gaps = content_gap.competitor_gaps(ours, {"r1": comp("r1.com"), "r2": comp("r2.com")})
    assert gaps["questions"][0]["question"].startswith("Can you use Hydro Jetting")
    assert any(e["entity"] == "Rapid Rooter" for e in gaps["entities"])
    un = content_gap.unanswered_questions(["How much does drain cleaning cost?", "Is jetting safe for septic tanks?"], ours)
    assert {u["question"]: u["answered"] for u in un}["Is jetting safe for septic tanks?"] == "no"
    pri = content_gap.prioritise([], gaps["questions"], un)
    assert pri[0]["priority"] >= pri[-1]["priority"]


def _series(pages, start, days, lift_from=None, lift=0.0, seed=1):
    rng = random.Random(seed)
    rows = []
    for d in range(days):
        day = start + timedelta(days=d)
        season = 1 + 0.2 * (day.weekday() < 5)
        for p in pages:
            base = 20 * season * (1 + rng.uniform(-0.1, 0.1))
            if lift_from and day >= lift_from and p.startswith("/v"):
                base *= 1 + lift
            rows.append({"date": day.isoformat(), "page": p, "clicks": base, "impressions": base * 20})
    return rows


def test_assign_groups_balanced():
    pages = [{"page": f"/p{i}", "clicks": 100 - i} for i in range(20)]
    g = abtest.assign_groups(pages)
    c = sum(x["clicks"] for x in g if x["group"] == "control")
    v = sum(x["clicks"] for x in g if x["group"] == "variant")
    assert abs(c - v) <= 10 and len([x for x in g if x["group"] == "variant"]) == 10


def test_split_test_detects_lift_and_null():
    pages = [f"/v{i}" for i in range(10)] + [f"/c{i}" for i in range(10)]
    groups = [{"page": p, "group": "variant" if p.startswith("/v") else "control"} for p in pages]
    change = date(2026, 6, 1)
    win = abtest.analyze(_series(pages, change - timedelta(days=56), 84, change, 0.2), groups, change)
    assert win["verdict"].startswith("positive") and 0.12 < win["lift_pct"] < 0.28, win
    null = abtest.analyze(_series(pages, change - timedelta(days=56), 84, change, 0.0, seed=3), groups, change)
    assert not null["verdict"].startswith("positive")


def test_time_based_and_warnings():
    pages = ["/v1"]
    change = date(2026, 6, 1)
    res = abtest.analyze(_series(pages, change - timedelta(days=20), 30), None, change)
    assert res["design"].startswith("time-based") and any("No control group" in w for w in res["warnings"])
    assert any("days after the change" in w for w in res["warnings"])


def test_guide_plan_and_progress(tmp_path):
    rows = [{"issue": "Missing meta description", "impact": 2, "effort": 1, "url": "u1", "fix": "f", "priority": 4},
            {"issue": "robots.txt blocks the whole site", "impact": 5, "effort": 1, "url": "u2", "fix": "f", "priority": 10},
            {"issue": "Something new", "impact": 4, "effort": 2, "url": "u3", "fix": "do x", "priority": 4}]
    steps = guide.plan(rows, [{"score": 40}], ai_score=50)
    assert steps[0]["step"].startswith("Unblock") and steps[0]["why"]
    names = [s["step"] for s in steps]
    assert "Add structured data (schema)" in names and any("AI assistants" in n for n in names)
    assert names[-1] == "Turn on weekly reports and alerts"
    md = guide.to_markdown("https://e.com/", 55, steps)
    assert "## Step 1:" in md and "**Why:**" in md
    p = tmp_path / "progress.json"
    guide.save_progress("https://e.com/", steps, p)
    assert guide.next_step(p)["step"] == steps[0]["step"]
    guide.mark_done(steps[0]["step"], p)
    assert guide.next_step(p)["step"] == steps[1]["step"]
    assert json.loads(p.read_text())["done"] == [steps[0]["step"]]
