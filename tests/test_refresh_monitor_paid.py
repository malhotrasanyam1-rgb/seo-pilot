from datetime import date

import pytest

from seo_pilot import monitor, paid, refresh


def test_decay():
    rows = []
    for m, clicks, pos in [("2026-01", 100, 3), ("2026-02", 110, 3), ("2026-03", 105, 3), ("2026-04", 90, 4),
                           ("2026-05", 60, 6), ("2026-06", 40, 7), ("2026-07", 30, 8), ("2026-08", 25, 8)]:
        rows.append({"page": "/a", "date": f"{m}-15", "clicks": clicks, "impressions": 1000, "position": pos})
    out = refresh.decay(refresh.monthly_series(rows))
    assert out[0]["page"] == "/a" and out[0]["likely_cause"] == "rankings fell" and out[0]["change_pct"] < -0.5


def test_outdated_signals():
    s = refresh.outdated_signals("Best tools 2024", "In 2019 we...", "2025-01-01", today=date(2026, 12, 21))
    assert any("2024" in x for x in s) and any("months" in x for x in s) and any("2019" in x for x in s)


def test_monitor_alerts():
    prev = {"queries": {"q": {"position": 6, "impressions": 100, "page": "/a"}},
            "pages": {"/a": {"status": 200, "indexed": True, "inbound_links": 100, "lcp_ms": 2000, "schema_score": 90},
                      "/gone": {"status": 200, "clicks": 50}}}
    cur = {"queries": {"q": {"position": 12, "impressions": 100, "page": "/a"}},
           "pages": {"/a": {"status": 404, "indexed": False, "inbound_links": 50, "lcp_ms": 5000, "schema_score": 40}}}
    kinds = {a["alert"] for a in monitor.compare(prev, cur)}
    assert {"Ranking drop", "Page deindexed", "New 404 error", "Lost backlinks", "Core Web Vitals drop (LCP)",
            "Schema errors", "Page lost all search traffic"} <= kinds
    alerts = monitor.compare(prev, cur)
    assert alerts[0]["severity"] == "critical"


def test_snapshot_io(tmp_path):
    p = tmp_path / "s.json"
    assert monitor.load(p) == {}
    monitor.save({"date": "x"}, p)
    assert monitor.load(p)["date"] == "x"


def test_email_skipped_without_smtp(monkeypatch):
    monkeypatch.delenv("SEO_PILOT_SMTP_URL", raising=False)
    assert monitor.email_summary([], "s", "a@b.c") is False


def test_spend_cap(tmp_path, monkeypatch):
    monkeypatch.setattr(paid, "LEDGER", tmp_path / "spend.json")
    d = date(2026, 12, 1)
    with pytest.raises(paid.SpendCapExceeded):
        paid.check(0, "serp_google_organic_live")
    cost = paid.check(1.0, "serp_google_organic_live", today=d)
    paid.record(0.99, today=d)
    with pytest.raises(paid.SpendCapExceeded):
        paid.check(1.0, "keywords_search_volume", today=d)
    assert paid.month_spend(d) == 0.99 and cost == 0.002
