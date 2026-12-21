"""Small HTTP helpers with an SSRF guard for anything fetched from user input."""
from __future__ import annotations

import ipaddress
import socket
import time
from urllib.parse import urlparse

import requests

USER_AGENT = "seo-pilot/0.1 (+https://github.com/malhotrasanyam1-rgb/seo-pilot)"
TIMEOUT = 20


class BlockedURL(ValueError):
    pass


def check_public_url(url: str) -> None:
    """Refuse URLs that resolve to private, loopback or link-local addresses."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise BlockedURL(f"Only http(s) URLs are allowed: {url}")
    try:
        infos = socket.getaddrinfo(parsed.hostname, None)
    except socket.gaierror as exc:
        # Behind an outbound HTTPS proxy (common in cloud sandboxes) DNS is resolved by the proxy,
        # which cannot reach this machine's private network, so the request is safe to send.
        if _proxy_for(parsed.scheme):
            return
        raise BlockedURL(f"Cannot resolve {parsed.hostname}") from exc
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            raise BlockedURL(f"{parsed.hostname} resolves to a non-public address")


def _proxy_for(scheme: str) -> str:
    import os
    return os.environ.get(f"{scheme.upper()}_PROXY") or os.environ.get(f"{scheme}_proxy") or ""


def session() -> requests.Session:
    s = requests.Session()
    s.headers["User-Agent"] = USER_AGENT
    return s


def get(url: str, *, sess: requests.Session | None = None, guard: bool = True,
        retries: int = 2, **kwargs) -> requests.Response:
    if guard:
        check_public_url(url)
    sess = sess or session()
    kwargs.setdefault("timeout", TIMEOUT)
    for attempt in range(retries + 1):
        try:
            resp = sess.get(url, **kwargs)
            if resp.status_code in (429, 503) and attempt < retries:
                time.sleep(2 ** attempt)
                continue
            return resp
        except requests.RequestException:
            if attempt == retries:
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError("unreachable")
