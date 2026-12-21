"""Weekly monitoring: compare this week's snapshot with last week's and raise alerts.

Snapshot shape (JSON): {"date", "queries": {query: {"position", "impressions", "page"}},
"pages": {url: {"status", "indexed", "schema_score", "lcp_ms", "inp_ms", "cls", "inbound_links", "clicks"}}}
"""
from __future__ import annotations

import json
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from urllib.parse import urlparse

from .google_api import cwv_rating

SEVERITY = {"critical": 3, "high": 2, "medium": 1}


def compare(prev: dict, cur: dict, rank_drop: float = 3.0, min_impressions: int = 50) -> list[dict]:
    alerts: list[dict] = []
    pq, cq = prev.get("queries", {}), cur.get("queries", {})
    for q, c in cq.items():
        p = pq.get(q)
        if p and c["impressions"] >= min_impressions and c["position"] - p["position"] >= rank_drop:
            sev = "high" if p["position"] <= 10 < c["position"] else "medium"
            alerts.append(_a(sev, "Ranking drop", c.get("page", ""), f"'{q}' {p['position']:.1f} -> {c['position']:.1f}",
                             "Check for content changes, a competitor update or lost links; compare with the live SERP."))
    pp, cp = prev.get("pages", {}), cur.get("pages", {})
    for url, c in cp.items():
        p = pp.get(url, {})
        if p.get("indexed") is True and c.get("indexed") is False:
            alerts.append(_a("critical", "Page deindexed", url, "was indexed last week",
                             "Run URL Inspection; check noindex, canonical, robots.txt and 5xx; then request indexing."))
        if c.get("status", 200) >= 400 and p.get("status", 200) < 400:
            alerts.append(_a("critical" if c.get("status", 0) >= 500 else "high", f"New {c['status']} error", url,
                             f"was {p.get('status', 'new')}", "Restore the page or 301 it to the closest replacement; fix internal links."))
        if p.get("inbound_links") and c.get("inbound_links") is not None and c["inbound_links"] < p["inbound_links"] * 0.8:
            alerts.append(_a("medium", "Lost backlinks", url, f"{p['inbound_links']} -> {c['inbound_links']}",
                             "Check the lost referring pages; ask for reinstatement if the link was removed by mistake."))
        for m in ("lcp_ms", "inp_ms", "cls"):
            before, after = cwv_rating(m, p.get(m)), cwv_rating(m, c.get(m))
            order = ["good", "needs improvement", "poor"]
            if before in order and after in order and order.index(after) > order.index(before):
                alerts.append(_a("high" if after == "poor" else "medium", f"Core Web Vitals drop ({m.split('_')[0].upper()})",
                                 url, f"{before} -> {after} ({p.get(m)} -> {c.get(m)})", "Compare recent deploys; check images, scripts and layout shifts."))
        if p.get("schema_score") is not None and c.get("schema_score") is not None and c["schema_score"] < p["schema_score"] - 15:
            alerts.append(_a("medium", "Schema errors", url, f"score {p['schema_score']} -> {c['schema_score']}",
                             "Run the schema skill on this URL and restore the missing fields."))
    for url in set(pp) - set(cp):
        if pp[url].get("clicks", 0) > 20:
            alerts.append(_a("high", "Page lost all search traffic", url, f"{pp[url]['clicks']} clicks last week",
                             "Check whether the page was removed, redirected or deindexed."))
    alerts.sort(key=lambda a: -SEVERITY[a["severity"]])
    return alerts


def _a(sev, kind, url, detail, action):
    return {"severity": sev, "alert": kind, "url": url, "detail": detail, "action": action, "status": "open"}


def load(path: Path | str) -> dict:
    p = Path(path)
    return json.loads(p.read_text()) if p.exists() else {}


def save(snapshot: dict, path: Path | str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(snapshot, indent=1))


def email_summary(alerts: list[dict], site: str, to: str, smtp_url: str | None = None) -> bool:
    """Send a plain-text summary. SMTP settings come only from SEO_PILOT_SMTP_URL."""
    smtp_url = smtp_url or os.environ.get("SEO_PILOT_SMTP_URL")
    if not smtp_url or not to:
        return False
    u = urlparse(smtp_url)
    msg = EmailMessage()
    crit = sum(1 for a in alerts if a["severity"] == "critical")
    msg["Subject"] = f"[seo-pilot] {site}: {len(alerts)} alert(s), {crit} critical"
    msg["From"] = u.username or "seo-pilot"
    msg["To"] = to
    lines = [f"{a['severity'].upper():9} {a['alert']}: {a['url']} ({a['detail']})" for a in alerts[:50]] or ["No alerts this week."]
    msg.set_content("\n".join(lines) + "\n\nFull list: Alerts tab in your report sheet.")
    cls = smtplib.SMTP_SSL if u.scheme == "smtps" else smtplib.SMTP
    with cls(u.hostname, u.port or (465 if u.scheme == "smtps" else 587)) as s:
        if u.scheme == "smtp":
            s.starttls()
        if u.username:
            s.login(u.username, u.password or "")
        s.send_message(msg)
    return True
