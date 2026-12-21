"""AI search readiness: AI crawler access in robots.txt and page-level citation readiness."""
from __future__ import annotations

import re
from urllib import robotparser

from .crawler import Page

# (user agent, assistant, role). role: "answers" = needed to be cited, "training" = model training only
AI_BOTS = [
    ("OAI-SearchBot", "ChatGPT search", "answers"),
    ("ChatGPT-User", "ChatGPT (user fetch)", "answers"),
    ("GPTBot", "OpenAI training", "training"),
    ("PerplexityBot", "Perplexity", "answers"),
    ("Perplexity-User", "Perplexity (user fetch)", "answers"),
    ("Claude-SearchBot", "Claude search", "answers"),
    ("Claude-User", "Claude (user fetch)", "answers"),
    ("ClaudeBot", "Anthropic training", "training"),
    ("Googlebot", "Google Search, AI Overviews, AI Mode", "answers"),
    ("Google-Extended", "Gemini training/grounding outside Search", "training"),
    ("Bingbot", "Bing, Microsoft Copilot", "answers"),
    ("Applebot", "Apple Siri/Spotlight", "answers"),
    ("Applebot-Extended", "Apple training", "training"),
]


def bot_access(robots_txt: str, site_url: str, paths: list[str] | None = None) -> list[dict]:
    rp = robotparser.RobotFileParser()
    rp.parse(robots_txt.splitlines())
    paths = paths or ["/"]
    rows = []
    for ua, who, role in AI_BOTS:
        blocked = [p for p in paths if not rp.can_fetch(ua, site_url.rstrip("/") + p)]
        if blocked and role == "answers":
            advice = "Blocked: this assistant cannot cite these pages. Allow it unless you chose to opt out."
        elif blocked:
            advice = "Blocked for training only (your choice; does not stop citations)."
        else:
            advice = "Allowed"
        rows.append({"user_agent": ua, "used_for": who, "role": role, "blocked_paths": ", ".join(blocked) or "none",
                     "advice": advice})
    return rows


def page_readiness(page: Page, raw_html: str = "") -> dict:
    """Score how easy a page is to quote in an AI answer. Uses only what is on the page."""
    checks = []

    def add(name, ok, fix):
        checks.append({"check": name, "result": "PASS" if ok else "FAIL", "fix": "" if ok else fix})

    snippet_blocked = "nosnippet" in page.meta_robots or "nosnippet" in page.x_robots or "noindex" in page.meta_robots
    add("Indexable and snippet allowed", page.status == 200 and not snippet_blocked,
        "Remove noindex/nosnippet; AI features only use pages eligible for a snippet.")
    add("Server-rendered main content", page.word_count >= 150,
        "Main text is missing from the raw HTML; server-render it so bots that skip JavaScript can read it.")
    questions = [h for lvl, h in page.headings if lvl in ("h2", "h3") and h.strip().endswith("?")]
    add("Question-style headings", len(questions) >= 2, "Phrase key H2/H3s as the questions people ask.")
    first = " ".join(page.text.split()[:120]).lower()
    h1 = (page.h1[0] if page.h1 else page.title).lower()
    key_terms = [w for w in re.findall(r"[a-z0-9]+", h1) if len(w) > 3][:4]
    add("Answers early", bool(key_terms) and sum(t in first for t in key_terms) >= max(1, len(key_terms) // 2),
        "Give the direct answer in the first 2-3 sentences, before background.")
    html = raw_html.lower()
    add("Lists or tables", ("<ul" in html or "<ol" in html or "<table" in html) if html else True,
        "Add a list, steps or a table for scannable facts.")
    facts = re.findall(r"\b\d+(\.\d+)?\s?(%|percent|million|billion)", page.text)
    years = re.findall(r"\b20[12]\d\b", page.text)
    add("Specific, dated facts", bool(facts) and bool(years), "Add specific numbers with their source and year.")
    add("Outbound citations to sources", len(page.external_links) >= 1, "Link the primary sources behind your claims.")
    has_date = bool(re.search(r"(updated|published|reviewed)\s*(on)?\s*:?\s*\w+", page.text[:3000], re.I)) or \
        any(j.get("dateModified") for j in page.jsonld)
    add("Visible updated date", has_date, "Show a real last-updated date for time-sensitive content.")
    has_author = bool(re.search(r"\b(by|written by|reviewed by)\s+[A-Z][a-z]+\s+[A-Z][a-z]+", page.text[:3000])) or \
        any(isinstance(j.get("author"), (dict, list)) for j in page.jsonld)
    add("Named author or organisation", has_author, "Show who wrote or reviewed it, with credentials.")
    long_paras = 0
    if html:
        for p in re.findall(r"<p[^>]*>(.*?)</p>", raw_html, re.S | re.I):
            if len(re.sub("<[^>]+>", " ", p).split()) > 120:
                long_paras += 1
    add("Short paragraphs", long_paras == 0, "Split paragraphs over ~100 words.")
    passed = sum(1 for c in checks if c["result"] == "PASS")
    return {"url": page.url, "score": round(100 * passed / len(checks)), "checks": checks}


def prompt_tracker_rows(prompts: list[str], assistants: list[str] | None = None) -> list[dict]:
    assistants = assistants or ["Google AI Mode", "ChatGPT", "Perplexity", "Copilot", "Gemini", "Claude"]
    return [{"prompt": p, "assistant": a, "date_checked": "", "brand_mentioned": "", "cited_url": "",
             "competitors_cited": "", "notes": ""} for p in prompts for a in assistants]
