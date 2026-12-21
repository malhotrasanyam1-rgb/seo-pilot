"""Google APIs over plain REST: Search Console, GA4 Data API, Sheets, PageSpeed, CrUX.

Credentials come from the environment only:
  * GOOGLE_SERVICE_ACCOUNT_JSON (key JSON text) or GOOGLE_APPLICATION_CREDENTIALS (path), or
  * GOOGLE_OAUTH_CLIENT_ID + GOOGLE_OAUTH_CLIENT_SECRET + GOOGLE_OAUTH_REFRESH_TOKEN.
The service account email must be added as a user in Search Console, GA4 and the Sheet.
"""
from __future__ import annotations

import json
import os
from datetime import date
from typing import Any, Iterable

import requests

SCOPES = [
    "https://www.googleapis.com/auth/webmasters.readonly",
    "https://www.googleapis.com/auth/analytics.readonly",
    "https://www.googleapis.com/auth/spreadsheets",
]

GSC_ROW_LIMIT = 25000


class MissingCredentials(RuntimeError):
    pass


def credentials(scopes: list[str] = SCOPES):
    """Return google-auth credentials from environment variables."""
    from google.auth.transport.requests import Request

    raw = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON")
    path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if raw or path:
        from google.oauth2 import service_account
        info = json.loads(raw) if raw else json.loads(open(path).read())
        creds = service_account.Credentials.from_service_account_info(info, scopes=scopes)
    elif os.environ.get("GOOGLE_OAUTH_REFRESH_TOKEN"):
        from google.oauth2.credentials import Credentials
        creds = Credentials(
            None,
            refresh_token=os.environ["GOOGLE_OAUTH_REFRESH_TOKEN"],
            client_id=os.environ.get("GOOGLE_OAUTH_CLIENT_ID"),
            client_secret=os.environ.get("GOOGLE_OAUTH_CLIENT_SECRET"),
            token_uri="https://oauth2.googleapis.com/token",
            scopes=scopes,
        )
    else:
        raise MissingCredentials(
            "No Google credentials. Set GOOGLE_SERVICE_ACCOUNT_JSON (recommended) as a cloud secret. "
            "See docs/google-setup.md."
        )
    creds.refresh(Request())
    return creds


class GoogleClient:
    def __init__(self, creds=None, sess: requests.Session | None = None):
        self._creds = creds
        self.sess = sess or requests.Session()

    def _headers(self) -> dict:
        if self._creds is None:
            self._creds = credentials()
        if not self._creds.valid:
            from google.auth.transport.requests import Request
            self._creds.refresh(Request())
        return {"Authorization": f"Bearer {self._creds.token}"}

    def _call(self, method: str, url: str, **kwargs) -> dict:
        resp = self.sess.request(method, url, headers=self._headers(), timeout=60, **kwargs)
        if resp.status_code >= 400:
            raise RuntimeError(f"Google API {resp.status_code} on {url}: {resp.text[:500]}")
        return resp.json() if resp.content else {}

    # ---------------- Search Console ----------------
    def gsc_sites(self) -> list[dict]:
        return self._call("GET", "https://www.googleapis.com/webmasters/v3/sites").get("siteEntry", [])

    def gsc_query(self, prop: str, start: date, end: date, dimensions: list[str],
                  filters: list[dict] | None = None, search_type: str = "web",
                  max_rows: int = 100000) -> list[dict]:
        """Return flat rows: {dim1:..., clicks, impressions, ctr, position}. Pages through results."""
        url = f"https://www.googleapis.com/webmasters/v3/sites/{requests.utils.quote(prop, safe='')}/searchAnalytics/query"
        rows: list[dict] = []
        start_row = 0
        while start_row < max_rows:
            body: dict[str, Any] = {
                "startDate": start.isoformat(), "endDate": end.isoformat(),
                "dimensions": dimensions, "rowLimit": GSC_ROW_LIMIT, "startRow": start_row,
                "type": search_type, "dataState": "final",
            }
            if filters:
                body["dimensionFilterGroups"] = [{"filters": filters}]
            batch = self._call("POST", url, json=body).get("rows", [])
            for r in batch:
                row = dict(zip(dimensions, r.get("keys", [])))
                row.update(clicks=r.get("clicks", 0), impressions=r.get("impressions", 0),
                           ctr=r.get("ctr", 0.0), position=r.get("position", 0.0))
                rows.append(row)
            if len(batch) < GSC_ROW_LIMIT:
                break
            start_row += GSC_ROW_LIMIT
        return rows

    def gsc_inspect(self, prop: str, url: str) -> dict:
        return self._call("POST", "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect",
                          json={"inspectionUrl": url, "siteUrl": prop}).get("inspectionResult", {})

    # ---------------- GA4 ----------------
    def ga4_report(self, property_id: str, start: date, end: date, dimensions: list[str],
                   metrics: list[str], dim_filter: dict | None = None, limit: int = 100000) -> list[dict]:
        body: dict[str, Any] = {
            "dateRanges": [{"startDate": start.isoformat(), "endDate": end.isoformat()}],
            "dimensions": [{"name": d} for d in dimensions],
            "metrics": [{"name": m} for m in metrics],
            "limit": limit,
        }
        if dim_filter:
            body["dimensionFilter"] = dim_filter
        data = self._call("POST", f"https://analyticsdata.googleapis.com/v1beta/properties/{property_id}:runReport", json=body)
        out = []
        for r in data.get("rows", []):
            row = {d: v.get("value") for d, v in zip(dimensions, r.get("dimensionValues", []))}
            for m, v in zip(metrics, r.get("metricValues", [])):
                try:
                    row[m] = float(v.get("value", 0))
                except ValueError:
                    row[m] = v.get("value")
            out.append(row)
        return out

    # ---------------- Sheets ----------------
    def sheets_meta(self, spreadsheet_id: str) -> dict:
        return self._call("GET", f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}?fields=sheets.properties")

    def sheets_batch_update(self, spreadsheet_id: str, requests_: list[dict]) -> dict:
        return self._call("POST", f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}:batchUpdate",
                          json={"requests": requests_})

    def sheets_write(self, spreadsheet_id: str, tab: str, values: list[list]) -> dict:
        base = f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}/values/"
        whole = requests.utils.quote(f"'{tab}'", safe="")
        self._call("POST", f"{base}{whole}:clear", json={})
        rng = requests.utils.quote(f"'{tab}'!A1", safe="")
        return self._call("PUT", f"{base}{rng}",
                          params={"valueInputOption": "USER_ENTERED"}, json={"values": values})


# ---------------- Free, key-optional Google endpoints ----------------
def pagespeed(url: str, strategy: str = "mobile", sess: requests.Session | None = None) -> dict:
    params = {"url": url, "strategy": strategy, "category": "performance"}
    if os.environ.get("PAGESPEED_API_KEY"):
        params["key"] = os.environ["PAGESPEED_API_KEY"]
    resp = (sess or requests).get("https://www.googleapis.com/pagespeedonline/v5/runPagespeed", params=params, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    field = data.get("loadingExperience", {}).get("metrics", {})
    lab = data.get("lighthouseResult", {}).get("audits", {})
    return {
        "url": url,
        "strategy": strategy,
        "performance_score": round(100 * (data.get("lighthouseResult", {}).get("categories", {}).get("performance", {}).get("score") or 0)),
        "lcp_ms": field.get("LARGEST_CONTENTFUL_PAINT_MS", {}).get("percentile"),
        "inp_ms": field.get("INTERACTION_TO_NEXT_PAINT", {}).get("percentile"),
        "cls": (field.get("CUMULATIVE_LAYOUT_SHIFT_SCORE", {}).get("percentile") or 0) / 100 if field else None,
        "lab_lcp_ms": lab.get("largest-contentful-paint", {}).get("numericValue"),
        "lab_cls": lab.get("cumulative-layout-shift", {}).get("numericValue"),
        "lab_tbt_ms": lab.get("total-blocking-time", {}).get("numericValue"),
    }


CWV_THRESHOLDS = {"lcp_ms": (2500, 4000), "inp_ms": (200, 500), "cls": (0.1, 0.25)}


def cwv_rating(metric: str, value: float | None) -> str:
    if value is None:
        return "no data"
    good, poor = CWV_THRESHOLDS[metric]
    return "good" if value <= good else "needs improvement" if value <= poor else "poor"


def chunk(items: Iterable, size: int):
    buf = []
    for item in items:
        buf.append(item)
        if len(buf) == size:
            yield buf
            buf = []
    if buf:
        yield buf
