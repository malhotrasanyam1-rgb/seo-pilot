---
name: seo-competitors
description: Competitor audit. Compares your site with up to 5 competitors on on-page SEO, technical health, schema, page speed and Core Web Vitals, search visibility and keyword overlap, backlinks and AI citations, and shows where you lead or fall behind. Use for "competitor audit", "compare me with X", "why does my competitor rank higher".
---

# Competitor audit

## In plain words
- **Why:** to see exactly what the sites beating you do better (more content, better titles, schema, speed, links, AI citations), so you copy the strategy, not the content.
- **When:** at the start, then every 3 months, or when a competitor suddenly overtakes you.
- **How to run:** say "Run a competitor audit against rival1.com and rival2.com", or run `seo-pilot competitors --competitor rival1.com --competitor rival2.com`.
- **What you get:** a side-by-side sheet (Sheets + Excel) with a "leader" column for every metric, plus search visibility, keyword overlap and AI citation share when that data exists.
- **What to look at next:** every row where you are "behind". Pick the 3 biggest gaps and use the skill named in the steps below to close them.

## Inputs
- Config with your site; competitors from config or `--competitor` (up to 5). If the user doesn't know their competitors, find them: the domains that appear most in Google for their main keywords (web search) or in Search Console's top queries.
- Optional `--serp keywords.csv` with columns `keyword,url,position` (from DataForSEO under the spend cap, a paid tool export, or a manual Google check of 10-30 keywords).
- Optional `--ai-tracker tracker.csv` (a filled Prompt tracker from `seo-ai-search`).

## Steps
1. Confirm the competitor list with the user (real business competitors and search competitors can differ).
2. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot competitors --competitor a.com --competitor b.com [--serp serp.csv] [--ai-tracker t.csv]`.
   It crawls a polite sample (default 100 pages per site, `--max-pages`) and checks PageSpeed for each home page.
3. **Search visibility (optional):** if no SERP file, offer two ways: (a) paid SERP data for the top 30 keywords (state the cost first), or (b) check 10-20 keywords by web search and record the top 10 URLs in a CSV.
4. **Backlinks:** for your own site use `seo-external-links` (free Bing data). Competitor backlink counts need a paid source (see `seo-start/references/tools.md`); say so instead of guessing.
5. **AI citations:** if the user has a filled prompt tracker, include it; otherwise suggest `seo-ai-search` to start one.
6. Explain the results in plain words: where you lead, where you trail, and the 3-5 actions that close the biggest gaps, each with the skill that does it (e.g. thin content -> `seo-write`; no schema -> `seo-schema`; slower -> `seo-audit`; content topics -> `seo-content-gap`).

## Output (Sheets tabs prefixed `Comp `, plus Excel)
| Tab | Contents |
|---|---|
| Side by side | metric, one column per site, leader, you vs leader: pages crawled, average words, title/meta/H1/alt/schema coverage, schema types, internal/external links, question headings, sitemap, robots.txt, https, response time, PageSpeed score, LCP/INP/CLS |
| Search visibility | per site: keywords in top 10, top 3, visibility % (click-weighted) |
| Keyword overlap | per keyword: your position vs each competitor, gap / behind / you win |
| AI citations | per site: prompts where it was cited, share |

## Quality checklist
- [ ] Crawl sample size stated; metrics are from a sample, not the whole site.
- [ ] No copying competitor text; recommend doing better, not the same.
- [ ] Paid data only with the user's OK and under the cap.

## Missing data
- A competitor blocks crawlers: report it and skip that site.
- No SERP data: visibility tabs are skipped; say how to add them.
