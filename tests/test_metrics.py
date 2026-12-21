from seo_pilot import metrics

CUR = [{"query": "a", "clicks": 10, "impressions": 100, "position": 2.0},
       {"query": "b", "clicks": 0, "impressions": 100, "position": 12.0},
       {"query": "new", "clicks": 5, "impressions": 50, "position": 6.0}]
PREV = [{"query": "a", "clicks": 4, "impressions": 80, "position": 3.0},
        {"query": "b", "clicks": 6, "impressions": 100, "position": 8.0},
        {"query": "gone", "clicks": 2, "impressions": 40, "position": 9.0}]


def test_totals_weighted_position():
    t = metrics.totals(CUR)
    assert t["clicks"] == 15 and t["impressions"] == 250
    assert round(t["position"], 2) == round((200 + 1200 + 300) / 250, 2)


def test_pct_change():
    assert metrics.pct_change(15, 10) == 0.5
    assert metrics.pct_change(5, 0) == "new"


def test_compare_and_gainers():
    rows = metrics.compare(CUR, PREV, "query")
    by = {r["query"]: r for r in rows}
    assert by["new"]["status"] == "new" and by["gone"]["status"] == "lost"
    assert by["b"]["position_change"] == -4.0
    gl = metrics.gainers_losers(rows, "query")
    assert gl[0]["type"] == "gainer" and gl[0]["query"] == "a"
    assert any(r["type"] == "loser" and r["query"] == "b" for r in gl)
    nl = metrics.new_and_lost(rows)
    assert {r["query"] for r in nl} == {"new", "gone"}


def test_ai_platform():
    assert metrics.ai_platform("chatgpt.com") == "ChatGPT"
    assert metrics.ai_platform("www.perplexity.ai") == "Perplexity"
    assert metrics.ai_platform("google") is None
    rows = [{"sessionSource": "chatgpt.com", "sessions": 3, "keyEvents": 1},
            {"sessionSource": "claude.ai", "sessions": 2}, {"sessionSource": "google", "sessions": 99}]
    out = metrics.ai_traffic(rows)
    assert out[0] == {"platform": "ChatGPT", "sessions": 3, "engaged_sessions": 0.0, "conversions": 1}
    assert len(out) == 2
