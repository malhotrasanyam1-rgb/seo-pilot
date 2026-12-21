"""The SEO guide's plain-language action plan: turns audit results into ordered steps with
why, how, do / don't, and the skill that helps. Saves progress so the next session continues."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

PROGRESS = Path(".seo-pilot/progress.json")

# issue title -> (stage, plain step, why it matters, do, don't, skill)
PLAIN: dict[str, tuple[int, str, str, str, str, str]] = {
    "Server error": (1, "Fix pages that crash (server errors)", "Google can't show pages that fail to load, and visitors leave.", "Ask your host/developer to check error logs.", "Don't ignore repeated 5xx errors; Google slows crawling.", "seo-audit"),
    "robots.txt blocks the whole site": (1, "Unblock your site in robots.txt", "This file is telling Google not to read your site at all.", "Remove 'Disallow: /' for all bots.", "Don't block CSS/JS or whole sections by accident.", "seo-audit"),
    "Money page is noindexed": (1, "Let Google index your most important pages", "A 'noindex' tag hides the page from Google completely.", "Remove noindex in your SEO plugin/page settings.", "Don't noindex pages you want customers to find.", "seo-audit"),
    "Noindex page listed in sitemap": (1, "Make your sitemap and noindex settings agree", "Mixed signals waste Google's time and can hide pages.", "Remove noindexed pages from the sitemap (or remove the noindex).", "", "seo-audit"),
    "Broken internal link target": (1, "Fix broken links on your site", "Broken links waste visitors' time and Google's crawl.", "Point links to the live page or redirect the dead URL.", "Don't redirect everything to the home page.", "seo-audit"),
    "No XML sitemap found": (1, "Create and submit a sitemap", "A sitemap is a list of your pages that helps Google find them all.", "Turn it on in your SEO plugin, then submit it in Search Console and Bing.", "", "seo-setup"),
    "Sitemap error": (1, "Fix your sitemap", "Google can't read a broken sitemap.", "Open the sitemap URL and fix errors.", "", "seo-audit"),
    "No mobile viewport tag": (1, "Make your site mobile-friendly", "Google ranks the mobile version of your site.", "Add the viewport tag (your theme should do this).", "", "seo-audit"),
    "Missing title": (2, "Give every page a title", "The title is the blue link people click in Google.", "Write a unique title under 60 characters with the main keyword first.", "Don't stuff several keywords.", "seo-audit"),
    "No H1": (2, "Add one main heading (H1) to each page", "The H1 tells readers and Google what the page is about.", "One clear H1 per page that matches the topic.", "Don't use the logo or 'Home' as the H1.", "seo-audit"),
    "Missing meta description": (2, "Write meta descriptions", "This is the grey text under your link in Google; a good one earns more clicks.", "Write 140-160 characters: what the page offers and why click.", "Don't copy the same description onto many pages.", "seo-audit"),
    "Duplicate title": (2, "Make titles unique", "Identical titles make pages compete with each other.", "Describe what's different about each page.", "", "seo-audit"),
    "Duplicate content": (2, "Merge or differentiate duplicate pages", "Copies split your ranking power.", "Keep one version; redirect or canonical the others.", "", "seo-cannibalization"),
    "Thin content (<250 words)": (3, "Strengthen thin pages", "Very short pages rarely answer the searcher fully.", "Add useful detail, examples, FAQs; merge tiny pages into stronger ones.", "Don't pad with filler just to hit a word count.", "seo-write"),
    "Title over 60 characters": (3, "Shorten long titles", "Google cuts off long titles, hiding your message.", "Keep the key words in the first 50-60 characters.", "", "seo-audit"),
    "Images without alt text": (3, "Describe your images (alt text)", "Alt text helps blind visitors and helps Google understand images.", "Write a short description of each informative image.", "Don't stuff keywords into alt text.", "seo-audit"),
    "Orphan page (no internal links in)": (3, "Link to pages nobody links to", "Pages without links are hard for Google and visitors to find.", "Add links from 2-3 related pages.", "", "seo-internal-links"),
    "No canonical tag": (3, "Add canonical tags", "They tell Google which URL is the main version.", "Turn on self-referencing canonicals in your SEO plugin.", "", "seo-audit"),
    "Core Web Vitals poor": (3, "Speed up your pages", "Slow pages lose visitors and can rank lower.", "Compress images, cut unused scripts, use caching/CDN.", "Don't add heavy plugins/widgets you don't need.", "seo-audit"),
    "Broken image": (3, "Fix broken images", "Broken images look unprofessional and waste crawl.", "Re-upload or remove them.", "", "seo-audit"),
    "Links to spammy sites (often from spam comments or a hack)": (1, "Remove spam links from your pages", "Links to casino/gambling/spam sites make Google trust your whole site less and can signal a hack.", "Delete the spam comments or links, turn on comment moderation or close comments, and scan the site for injected content.", "Don't leave comments open without moderation or an anti-spam plugin.", "seo-external-links"),
    "Broken outbound link": (3, "Fix links to other sites that no longer work", "Dead links make content look outdated.", "Replace with a live source.", "", "seo-external-links"),
}
SCHEMA_STEP = (2, "Add structured data (schema)", "Schema helps Google understand your business and pages and can unlock richer results.", "Add Organization on the home page and Article/Service/Product on matching pages.", "Don't mark up things that aren't visible on the page.", "seo-schema")
AI_STEP = (2, "Make your pages easy for AI assistants to cite", "ChatGPT, Perplexity and Google AI Overviews quote pages that answer clearly and can be crawled.", "Answer questions in the first lines, add sourced facts, show author and date.", "Don't block AI search crawlers unless you mean to.", "seo-ai-search")
GROWTH_STEPS = [
    (4, "Connect Google Search Console, GA4 and a Sheet", "Real data shows which searches bring visitors and what to improve.", "Follow the setup steps (about 15 minutes).", "Never paste keys into chat.", "seo-setup"),
    (4, "Find what people search and group it", "So each page targets a clear topic.", "Run keyword clustering on your Search Console data.", "", "seo-keywords"),
    (5, "Find content gaps", "Topics competitors cover and you don't are your next pages.", "Run the content gap analysis.", "", "seo-content-gap"),
    (5, "Write one great page a week", "Consistent, genuinely helpful content builds rankings.", "Use the writer with the top 5 ranking URLs.", "Don't mass-produce AI pages.", "seo-write"),
    (6, "Turn on weekly reports and alerts", "You'll know quickly when something improves or breaks.", "Enable the scheduled runs.", "", "seo-report"),
]


def plan(audit_rows: list[dict], schema_rows: list[dict] | None = None, ai_score: int | None = None, limit: int = 12) -> list[dict]:
    seen, steps = set(), []
    counts: dict[str, int] = {}
    for r in audit_rows:
        counts[r["issue"]] = counts.get(r["issue"], 0) + 1
    for r in sorted(audit_rows, key=lambda r: (-r["impact"], r["effort"])):
        if r["issue"] in seen:
            continue
        seen.add(r["issue"])
        info = PLAIN.get(r["issue"])
        if info:
            stage, step, why, do, dont, skill = info
        else:
            stage, step, why, do, dont, skill = (2 if r["impact"] >= 4 else 3), r["issue"], "Affects how well Google can read or rank the page.", r["fix"], "", "seo-audit"
        steps.append({"stage": stage, "step": step, "why": why, "do": do, "dont": dont, "pages_affected": counts[r["issue"]],
                      "example_url": r["url"], "skill": skill, "impact": r["impact"], "effort": r["effort"]})
    if schema_rows and sum(r["score"] for r in schema_rows) / len(schema_rows) < 70:
        steps.append(dict(zip(["stage", "step", "why", "do", "dont", "skill"], SCHEMA_STEP), pages_affected=len(schema_rows), example_url="", impact=3, effort=2))
    if ai_score is not None and ai_score < 70:
        steps.append(dict(zip(["stage", "step", "why", "do", "dont", "skill"], AI_STEP), pages_affected="", example_url="", impact=3, effort=2))
    steps.sort(key=lambda s: (s["stage"], -s["impact"], s["effort"]))
    steps = steps[:limit]
    steps += [dict(zip(["stage", "step", "why", "do", "dont", "skill"], g), pages_affected="", example_url="", impact="", effort="") for g in GROWTH_STEPS]
    for i, s in enumerate(steps, start=1):
        s["number"] = i
        s["status"] = "to do"
    return steps


def to_markdown(site: str, score: int, steps: list[dict]) -> str:
    lines = [f"# SEO action plan for {site}", "", f"Health score: **{score}/100**. Do the steps in order; each one says why.", ""]
    for s in steps:
        lines.append(f"## Step {s['number']}: {s['step']}")
        lines.append(f"- **Why:** {s['why']}")
        lines.append(f"- **Do:** {s['do']}")
        if s.get("dont"):
            lines.append(f"- **Don't:** {s['dont']}")
        if s.get("pages_affected"):
            lines.append(f"- **Pages affected:** {s['pages_affected']}" + (f" (e.g. {s['example_url']})" if s.get("example_url") else ""))
        lines.append(f"- **Help:** ask Claude to run `{s['skill']}`")
        lines.append("")
    return "\n".join(lines)


def save_progress(site: str, steps: list[dict], path: Path = PROGRESS) -> Path:
    old = json.loads(path.read_text()) if path.exists() else {}
    done = set(old.get("done", []))
    data = {"site": site, "updated": date.today().isoformat(), "done": sorted(done),
            "steps": [{k: s[k] for k in ("number", "step", "skill")} | {"status": "done" if s["step"] in done else "to do"} for s in steps]}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2))
    return path


def mark_done(step_name: str, path: Path = PROGRESS) -> dict:
    data = json.loads(path.read_text())
    data["done"] = sorted(set(data.get("done", [])) | {step_name})
    for s in data["steps"]:
        if s["step"] == step_name:
            s["status"] = "done"
    path.write_text(json.dumps(data, indent=2))
    return data


def next_step(path: Path = PROGRESS) -> dict | None:
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    return next((s for s in data["steps"] if s["status"] != "done"), None)
