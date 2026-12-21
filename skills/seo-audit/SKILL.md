---
name: seo-audit
description: Technical SEO audit of a whole site with fixes ranked by impact and effort. Checks status codes, redirects, canonicals, orphans, click depth, crawl traps, URL parameters, JavaScript rendering, images, Core Web Vitals and indexing. Use for "audit my site", "technical SEO", "why isn't Google indexing", "site health".
---

# Technical audit

## In plain words
- **Why:** this skill finds technical and on-page problems that stop Google from finding, understanding or ranking your pages, and ranks the fixes by impact and effort.
- **When:** at the start, after any redesign or migration, and every 1-3 months.
- **How to run:** say "Audit my site" or run `seo-pilot audit` (add `--max-pages 1000` for big sites). No setup needed: `seo-pilot quickcheck mysite.com`.
- **What you get:** a health score and Summary, Issues, Pages, Core Web Vitals, Schema and Fetch errors tabs.
- **What to look at next:** the Summary tab top to bottom: fix anything that blocks indexing first, then the quick wins (high impact, low effort).

## When to use
- A new site, a migration, a traffic drop, or a periodic health check.
- Not for one page's content quality (use `seo-write` / `seo-refresh`) or schema only (use `seo-schema`).

## Inputs
- Config with `site_url` (required), `gsc_property` (recommended, adds orphan and indexing data), `money_pages`.
- Optional: `--max-pages` (default 500), `--psi-pages` (PageSpeed checks, default 5), `--render-check N`
  (compare raw vs JavaScript-rendered HTML for N pages; needs Playwright installed).

## Steps
1. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot audit --max-pages 500`.
   For sites over 500 pages, raise the cap or audit section by section; tell the user the crawl size.
2. If the site is a JavaScript app (React/Vue/Angular, little HTML in the raw page), rerun with `--render-check 20`.
3. For the 5 most important pages that are not indexed or are noindexed, use Search Console URL Inspection
   (the monitor skill does this weekly) and include the verdict.
4. Start with the **Site overview**: how many pages the site has, by type, and how many were checked. If the crawl hit
   `--max-pages`, say so and offer a full run with a limit above the sitemap total.
5. Read the Summary tab and write the plan:
   - health score and crawl size
   - **Fix first**: the top 10 rows by priority, grouped by issue, with the exact fix
   - quick wins (impact >= 3, effort 1)
   - anything that blocks indexing gets called out at the top
6. Offer to fix what can be fixed in the repo (titles, metas, canonicals, alt text, redirects file) on approval.

## Output (Sheets tabs prefixed `Audit `, plus `reports/technical-audit-<date>.xlsx`)
| Tab | Contents |
|---|---|
| Site overview | sitemap found (and listed in robots.txt), total URLs in sitemaps by type (posts, pages, categories, authors...), pages checked vs the limit, sitemap coverage, pages not checked yet, pages missing from the sitemap |
| Sitemaps | each sub-sitemap, its type, URL count and how many were checked |
| Not checked yet / Missing from sitemap | the URL lists behind those numbers |
| Summary | each issue type, pages affected, impact 1-5, effort 1-5, priority, fix |
| Issues | every issue by URL, ranked by priority = impact x 2 / effort |
| Pages | status, depth, title/meta length, H1 count, words, canonical, robots, links out, response time, schema types |
| Core Web Vitals | field LCP/INP/CLS (CrUX via PageSpeed) and lab metrics for key pages |
| Schema | per-page schema score (details: `seo-schema`) |

Checks: 5xx, broken linked URLs, redirect chains and loops, links to redirects, missing/foreign/broken canonicals,
noindex in sitemap, noindexed money pages, missing/long/duplicate titles, missing/duplicate metas, H1 problems,
thin and duplicate content, orphans, click depth 4+, crawl traps and parameter URLs, slow responses, invalid JSON-LD,
missing `lang`, hreflang return links, poor Core Web Vitals, JavaScript-dependent content.

## Quality checklist
- [ ] Crawl size and any cap are stated.
- [ ] Every recommendation names the URL(s) and the exact change.
- [ ] Indexing blockers are first.
- [ ] No issue is reported from a page that failed to load (network errors are listed separately).

## Missing data
- No Search Console: orphans come from the sitemap only; indexing status is not checked.
- PageSpeed quota (HTTP 429): set the free `PAGESPEED_API_KEY` secret and rerun; the rest of the audit is still valid.
- Crawl cut off by `--max-pages`: orphan check is skipped and the Summary says so.
- robots.txt blocks a section: those URLs are listed as "blocked by robots.txt", not as errors.
