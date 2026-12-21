"""Bing Webmaster Tools API (free) and IndexNow."""
from __future__ import annotations

import os

import requests

BASE = "https://ssl.bing.com/webmaster/api.svc/json/"


def _get(method: str, **params) -> dict:
    key = os.environ.get("BING_WEBMASTER_API_KEY")
    if not key:
        raise RuntimeError("BING_WEBMASTER_API_KEY not set (free: Bing Webmaster Tools > Settings > API access).")
    resp = requests.get(BASE + method, params={**params, "apikey": key}, timeout=60)
    resp.raise_for_status()
    return resp.json().get("d", {})


def link_counts(site_url: str, page: int = 0) -> list[dict]:
    """Pages on your site with inbound link counts."""
    d = _get("GetLinkCounts", siteUrl=site_url, page=page)
    return [{"url": x.get("Url"), "inbound_links": x.get("Count")} for x in (d.get("Links") or [])]


def url_links(site_url: str, link: str, page: int = 0) -> list[dict]:
    """Inbound links pointing at one URL: source URL and anchor text."""
    d = _get("GetUrlLinks", siteUrl=site_url, link=link, page=page)
    return [{"source_url": x.get("Url"), "anchor": x.get("AnchorText"), "target_url": link} for x in (d.get("Details") or [])]


def crawl_issues(site_url: str) -> list[dict]:
    return _get("GetCrawlIssues", siteUrl=site_url) or []


def indexnow(host: str, urls: list[str], key: str | None = None, key_location: str | None = None) -> int:
    """Notify Bing, Yandex, Seznam, Naver etc. of changed URLs. Returns HTTP status (200/202 = accepted)."""
    key = key or os.environ.get("INDEXNOW_KEY")
    if not key:
        raise RuntimeError("INDEXNOW_KEY not set. Host the key at https://<host>/<key>.txt first.")
    body = {"host": host, "key": key, "urlList": urls[:10000]}
    if key_location:
        body["keyLocation"] = key_location
    resp = requests.post("https://api.indexnow.org/indexnow", json=body, timeout=30)
    return resp.status_code
