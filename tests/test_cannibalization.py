from seo_pilot import cannibalization as c


def r(q, p, clicks, imp, pos):
    return {"query": q, "page": p, "clicks": clicks, "impressions": imp, "position": pos}


ROWS = [
    r("drain cleaning", "/a", 20, 300, 6), r("drain cleaning", "/b", 2, 200, 9),          # flagged
    r("tiny", "/a", 1, 40, 8), r("tiny", "/b", 1, 40, 8),                                  # < 100 impressions
    r("top3", "/a", 50, 500, 2), r("top3", "/b", 5, 300, 7),                              # winner at pos 2 -> only one >= 4
    r("minor", "/a", 30, 950, 5), r("minor", "/c", 0, 50, 30),                             # /c share 5% < 15%
]


def test_detect_rule():
    found = c.detect(ROWS)
    assert [f["query"] for f in found] == ["drain cleaning"]
    f = found[0]
    assert f["winner_page"] == "/a" and f["competing_page"] == "/b"
    assert f["winner_share"] == 0.6 and "Merge" in f["fix"]


def test_money_page_wins():
    found = c.detect(ROWS, money_pages=["/b"])
    assert found[0]["winner_page"] == "/b"


def test_recommendations():
    w, l = {"clicks": 50}, {"clicks": 40}
    assert "301" in c.recommend(w, l, 0.9)
    assert "re-angle" in c.recommend(w, l, 0.2)


def test_snapshot_diff(tmp_path):
    snap = tmp_path / "s.json"
    first = c.diff_snapshot(c.detect(ROWS), snap)
    assert first[0]["status"] == "new"
    second = c.diff_snapshot([], snap)
    assert second[0]["status"] == "resolved"
    assert c.summary_by_page_pair(c.detect(ROWS))[0]["queries"] == 1
