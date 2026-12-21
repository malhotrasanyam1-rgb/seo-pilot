---
name: seo-refresh
description: Find decaying or outdated pages from 16 months of Search Console data and rewrite them with the writer guardrails. Use for "content decay", "refresh old posts", "traffic dropped on this page", "update outdated content".
---

# Content refresh

## In plain words
- **Why:** this skill finds pages that are losing traffic or are out of date and rewrites them to win it back.
- **When:** monthly, after the monthly report.
- **How to run:** say "Which pages should I refresh?" or run `seo-pilot refresh` (needs Search Console).
- **What you get:** a list of decaying pages with clicks lost and the likely cause, then a rewritten page for each one you pick.
- **What to look at next:** pages where rankings fell: refresh those first; pages where demand fell may just be seasonal.

## When to use
- Pages that once earned clicks are losing them, or content is visibly out of date.
- Monthly, after the monthly report.

## How decay is found
For each page: compare clicks in the last 3 months with its best 3-month window in the last ~16 months.
Flag when the best window had 30+ clicks and recent clicks fell 30% or more. Likely cause:
- **rankings fell** (position worse by 2+): content or competition problem, refresh
- **demand fell** (impressions down, rank stable): seasonal or topic decline, usually do not rewrite
- **CTR fell**: SERP features or a weak title/meta, rewrite title and meta first

Outdated signals on the top pages: old year in the title, not modified for 12+ months, references to years 3+ years ago.

## Steps
1. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot refresh`.
2. Pick the top candidates by clicks at stake, skipping "demand fell" pages unless the user wants them.
3. For each chosen page: get its current top 5 competitors for the main query (ask the user to supply them, as in `seo-write`),
   compare, and list what is missing, outdated or wrong.
4. Rewrite following `seo-write` steps 4-8 and its guardrails; keep the URL (no slug change), keep what still ranks,
   update facts and statistics with dated sources, update `dateModified` only for meaningful changes.
5. After publishing, submit the URL with IndexNow (`seo-pilot indexnow <url>`) and request indexing in Search Console.

## Output (Sheets tab `Refresh Decaying pages`, plus Excel)
page, peak months, peak clicks, recent clicks, change %, peak vs recent position, likely cause, clicks at stake, outdated signals;
plus the rewritten article package and scorecard for each refreshed page.

## Quality checklist
- [ ] URL unchanged; redirects only if pages are merged.
- [ ] Every guardrail passes.
- [ ] Changes are real updates, not just a new date.

## Missing data
- Under 6 months of data: decay detection is unreliable; say so and use outdated signals only.
