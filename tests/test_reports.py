from datetime import date

from seo_pilot import periods, reports


def rows(dim, items):
    return [{dim: k, "clicks": c, "impressions": i, "position": p} for k, c, i, p in items]


def test_build_report_tabs():
    w = periods.weekly(date(2026, 12, 21))
    gsc = {
        "cur": {"query": rows("query", [("a", 10, 100, 3), ("b", 2, 50, 9)]), "page": rows("page", [("/x", 12, 150, 4)])},
        "prev": {"query": rows("query", [("a", 5, 90, 4)]), "page": rows("page", [("/x", 5, 90, 4)])},
        "yoy": {"query": [], "page": rows("page", [("/x", 1, 10, 20)])},
    }
    ga = {k: [{"sessionDefaultChannelGroup": "Organic Search", "sessionSource": "google", "sessions": s, "keyEvents": 1,
               "engagedSessions": 1, "totalUsers": 1},
              {"sessionDefaultChannelGroup": "Referral", "sessionSource": "chatgpt.com", "sessions": 4, "keyEvents": 0,
               "engagedSessions": 2, "totalUsers": 3}] for k, s in (("cur", 20), ("prev", 10), ("yoy", 5))}
    rep = reports.build("weekly", w, gsc, ga, "https://example.com/")
    assert [t.name for t in rep.tabs] == ["Summary", "Queries", "Pages", "Gainers-Losers", "New-Lost Keywords", "GA4", "AI traffic"]
    summary = {r["metric"]: r for r in rep.tab("Summary").rows}
    assert summary["Clicks"]["this_period"] == 12 and summary["Clicks"]["change_pct"] == 1.4
    assert summary["Organic sessions"]["change_pct"] == 1.0
    assert rep.tab("AI traffic").rows[0]["platform"] == "ChatGPT"
    assert "2026-12-14" in rep.tab("Summary").note


def test_build_without_ga4():
    w = periods.monthly(date(2026, 12, 1))
    empty = {"query": [], "page": []}
    rep = reports.build("monthly", w, {"cur": empty, "prev": empty, "yoy": empty}, None, "https://e.com/")
    assert "not connected" in rep.tab("GA4").note
