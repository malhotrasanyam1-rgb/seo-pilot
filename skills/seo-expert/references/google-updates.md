---
last_checked: 2026-12-21
source: https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history
---

# Google Search updates log

The seo-expert skill reads this file before giving advice. If `last_checked` is more than 30 days old, it checks the
[Search Status Dashboard](https://status.search.google.com/summary) with web search first, uses what it finds, and
offers to send the new entries to the repo (`seo-feedback` skill). A GitHub Action (`algorithm-watch`) also opens an
issue in this repo when Google lists a new ranking update.

## Announced, not started yet

| Announced | Expected | Update |
|---|---|---|
| 2026-12-16 | January 2027 (no exact date given) | January 2027 core update: Google says it focuses on content evaluation including freshness, especially for longer, complex queries ([SER](https://www.seroundtable.com/google-preannounces-january-2027-core-update-42786.html)) |

When it starts, move it to the table below with its real start date.

## Ranking updates (from Google's Search Status Dashboard)

Start = the date Google says the rollout began (not the announcement date). End = Google's completion notice.

| Start | End | Update |
|---|---|---|
| 2026-12-08 | 2026-12-09 | December 2026 spam update |
| 2026-12-02 | 2026-12-18 | December 2026 core update (announced 2026-11-24; start date disclosed 2026-12-16) ([SER](https://www.seroundtable.com/google-december-2026-core-update-done-42784.html)) |
| 2026-11-10 | 2026-11-24 | November 2026 core update |
| 2026-09-24 | 2026-10-07 | September 2026 spam update |
| 2026-08-18 | 2026-08-21 | August 2026 spam update |
| 2026-06-24 | 2026-06-26 | June 2026 spam update |
| 2026-05-21 | 2026-06-02 | May 2026 core update |
| 2026-03-27 | 2026-04-08 | March 2026 core update |
| 2026-03-24 | 2026-03-25 | March 2026 spam update |
| 2026-02-05 | 2026-02-27 | February 2026 Discover core update |
| 2025-12-11 | 2025-12-29 | December 2025 core update |
| 2025-08-26 | 2025-09-22 | August 2025 spam update |
| 2025-06-30 | 2025-07-17 | June 2025 core update |
| 2025-03-13 | 2025-03-27 | March 2025 core update |

Note: with core updates in May, November and December 2026 (and another due in January 2027) so close together, compare traffic
year-over-year and against each rollout window, not just week-over-week.

## What recent core updates rewarded and demoted
Observed patterns (industry analysis of affected sites, not Google statements), November 2026 core update
([Search Engine Journal](https://searchenginejournal.com/november-core-update-hit-scaled-and-commodity-content-patterns-from-30-sites/600622)):
- **Rewarded**: real practitioners (especially in YMYL), pages that answer early, strong core service pages,
  pages with tools/calculators, clean layouts with fewer ads, original data and first-hand experience.
- **Demoted**: commodity content that fails the "logo-swap" test (could be on any site), main content buried under
  intros or ads, scaled/templated query-variation pages, outdated statistics and inaccurate content.
- Recovery usually takes months and often a later core update.

Google's own guidance that does not change between updates:
- Helpful, reliable, people-first content: https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- Spam policies (scaled content abuse, site reputation abuse, expired domain abuse, keyword stuffing, hidden text,
  doorways, link spam): https://developers.google.com/search/docs/essentials/spam-policies
- Fake or unverifiable author profiles are a low-quality signal (rater guidelines).

## Search features and reporting changes
| Date | Change |
|---|---|
| 2026-12-01 | Search Console generative AI reports add clicks and CTR from AI Overviews and AI Mode, query groups and AI impression share ([SER](https://seroundtable.com/google-search-console-generative-ai-data-42650.html)) |
| 2026-12 | Google announces generative AI performance data in the Search Console API ([blog archive](https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports)); seo-pilot will add it once documented |
| 2026-12-02 | Google updates "Optimizing your website for generative AI features" ([doc](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)) |
| 2026-08-31 | Search Console "Search generative AI" control (opt out of AI Overviews/AI Mode) live worldwide; generative AI performance report live ([SEL](https://searchengineland.com/google-search-console-ai-performance-reports-and-search-generative-ai-control-rolling-out-globally-486269)) |
| 2026-06 | Search Generative AI performance reports introduced in Search Console |
| 2026-05-07 | FAQ rich results no longer shown in Google Search |
| 2025-06 / 2025-11 | Several structured data features retired (Book actions, Course info, ClaimReview, Estimated salary, Learning video, Special announcement, Vehicle listing, more) |
