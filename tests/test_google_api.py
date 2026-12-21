from datetime import date

import pytest

from seo_pilot import google_api


class Creds:
    valid, token = True, "t"


class Resp:
    def __init__(self, data, status=200):
        self._d, self.status_code, self.content, self.text = data, status, b"x", str(data)

    def json(self):
        return self._d


class Sess:
    def __init__(self, pages):
        self.pages, self.calls = pages, []

    def request(self, method, url, **kw):
        self.calls.append((method, url, kw.get("json")))
        return Resp(self.pages.pop(0))


def test_gsc_paging(monkeypatch):
    monkeypatch.setattr(google_api, "GSC_ROW_LIMIT", 2)
    s = Sess([{"rows": [{"keys": ["a"], "clicks": 1, "impressions": 2, "ctr": .5, "position": 3}] * 2},
              {"rows": [{"keys": ["b"], "clicks": 0, "impressions": 1, "ctr": 0, "position": 9}]}])
    c = google_api.GoogleClient(creds=Creds(), sess=s)
    rows = c.gsc_query("sc-domain:e.com", date(2026, 1, 1), date(2026, 1, 31), ["query"])
    assert len(rows) == 3 and rows[2]["query"] == "b"
    assert "sc-domain%3Ae.com" in s.calls[0][1] and s.calls[1][2]["startRow"] == 2


def test_ga4_parse():
    s = Sess([{"rows": [{"dimensionValues": [{"value": "Organic Search"}], "metricValues": [{"value": "12"}]}]}])
    c = google_api.GoogleClient(creds=Creds(), sess=s)
    assert c.ga4_report("1", date(2026, 1, 1), date(2026, 1, 2), ["sessionDefaultChannelGroup"], ["sessions"]) == \
        [{"sessionDefaultChannelGroup": "Organic Search", "sessions": 12.0}]


def test_api_error():
    class Bad(Sess):
        def request(self, *a, **k):
            return Resp({"error": "no"}, 403)
    with pytest.raises(RuntimeError, match="403"):
        google_api.GoogleClient(creds=Creds(), sess=Bad([])).gsc_sites()


def test_missing_credentials(monkeypatch):
    for k in ("GOOGLE_SERVICE_ACCOUNT_JSON", "GOOGLE_APPLICATION_CREDENTIALS", "GOOGLE_OAUTH_REFRESH_TOKEN"):
        monkeypatch.delenv(k, raising=False)
    with pytest.raises(google_api.MissingCredentials):
        google_api.credentials()


def test_cwv_rating():
    assert google_api.cwv_rating("lcp_ms", 2000) == "good"
    assert google_api.cwv_rating("inp_ms", 300) == "needs improvement"
    assert google_api.cwv_rating("cls", 0.3) == "poor"
    assert google_api.cwv_rating("cls", None) == "no data"
