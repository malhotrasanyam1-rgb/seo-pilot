"""Turn a user's missing feature, bug or algorithm news into a ready-to-file GitHub issue for seo-pilot."""
from __future__ import annotations

from urllib.parse import urlencode

REPO = "malhotrasanyam1-rgb/seo-pilot"
TEMPLATES = {
    "feature": ("feature_request.yml", "[Feature] "),
    "bug": ("bug_report.yml", "[Bug] "),
    "update": ("algorithm_update.yml", "[Update] "),
    "skill": ("skill_request.yml", "[Skill] "),
}


def issue_url(kind: str, title: str, body: str = "", repo: str = REPO) -> str:
    """A link that opens GitHub's new-issue form prefilled. The user reviews and submits it themselves."""
    if kind not in TEMPLATES:
        raise ValueError(f"kind must be one of {sorted(TEMPLATES)}")
    template, prefix = TEMPLATES[kind]
    title = title if title.startswith(prefix) else prefix + title
    params = {"template": template, "title": title[:200]}
    if body:
        params["body"] = body[:6000]
    return f"https://github.com/{repo}/issues/new?{urlencode(params)}"


def issue_body(kind: str, summary: str, details: dict[str, str]) -> str:
    lines = [summary.strip(), ""]
    for k, v in details.items():
        if v:
            lines += [f"### {k}", v.strip(), ""]
    lines.append("_Drafted with the seo-feedback skill. Please remove any private details (site names, data) you do not want public._")
    return "\n".join(lines)


def parse_status_incidents(incidents: list[dict], known_names: set[str]) -> list[dict]:
    """New ranking updates from Google's Search Status Dashboard incidents feed (tolerant of field names)."""
    out = []
    for inc in incidents:
        name = (inc.get("external_desc") or inc.get("title") or inc.get("name") or "").strip()
        service = (inc.get("service_name") or inc.get("product") or "").lower()
        if not name or (service and "ranking" not in service):
            continue
        if not re.search(r"\b(core|spam|update|helpful|review|discover)\b", name, re.I):
            continue
        if name.lower() in {k.lower() for k in known_names}:
            continue
        out.append({"name": name, "begin": (inc.get("begin") or inc.get("start") or "")[:10],
                    "end": (inc.get("end") or "")[:10], "uri": inc.get("uri", "")})
    return out


import re  # noqa: E402  (kept at the bottom so the public helpers read first)
