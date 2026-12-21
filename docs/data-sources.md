# Data sources

Free first. Paid only if you switch it on, with a monthly cap.

| Source | Cost | Used for | Needs |
|---|---|---|---|
| Google Search Console API | free | clicks, impressions, CTR, position, queries, pages, URL Inspection | service account added to the property |
| GA4 Data API | free | sessions, engagement, conversions (key events), AI assistant referrals | service account as Viewer |
| Google Sheets API | free | report output | sheet shared with service account |
| PageSpeed Insights API (includes CrUX field data) | free | Core Web Vitals LCP/INP/CLS, lab metrics | optional key for quota |
| Bing Webmaster Tools API | free | inbound links, anchors, crawl issues | API key |
| IndexNow | free | notify Bing, Yandex, Seznam, Naver of changed URLs | key file on your site |
| Own crawler | free | status codes, redirects, canonicals, links, headings, schema, content | none (respects robots.txt) |
| Web search (by Claude) | free | writer research pass, unlinked mentions, resource pages | none |
| Common Crawl | free | optional: large-scale page discovery for prospecting and competitor research | none; large downloads, use selectively |
| DataForSEO | paid, capped | SERP top 10 for clustering, search volume, backlink data | login + cap in config |

## Limits to be honest about
- Search Console anonymises rare queries, and row totals are lower than the property total.
- Free backlink data (Bing) is a subset of the web. Treat counts as trends, not absolutes.
- PageSpeed field data needs enough Chrome traffic; small sites may only have lab data.
