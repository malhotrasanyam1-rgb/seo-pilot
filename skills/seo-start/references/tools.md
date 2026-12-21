# Tools: free first, paid when it pays off

Prices and plans change often; check the vendor's site before recommending a plan. Recommend a paid tool only
when the user's step needs data the free path cannot give.

## Free (enough to start and grow)
| Need | Free option |
|---|---|
| Searches, clicks, indexing, AI Overviews/AI Mode data | Google Search Console |
| Visits, conversions, AI assistant referrals | Google Analytics 4 |
| Bing/Copilot data, backlinks sample, IndexNow | Bing Webmaster Tools |
| Speed / Core Web Vitals | PageSpeed Insights, CrUX |
| Local results | Google Business Profile, Bing Places |
| Keyword ideas | Search Console queries, Google autocomplete, People Also Ask, Google Trends, Keyword Planner (with an Ads account) |
| Crawl and audit | seo-pilot `seo-audit`; Screaming Frog SEO Spider free mode (up to 500 URLs) |
| Schema testing | Rich Results Test, Schema Markup Validator |
| Reports | seo-pilot to Google Sheets + Excel; Looker Studio |

## Paid (recommend by need)
| Need | Options | What it adds |
|---|---|---|
| Keyword volumes and difficulty, competitor keywords | Semrush, Ahrefs, Moz Pro, SE Ranking | search volume for keywords you don't rank for yet, competitor research |
| Backlink index and link gap | Ahrefs, Semrush, Majestic, Moz | much larger link data than free sources |
| Daily rank tracking (incl. local grids) | SE Ranking, Semrush, AccuRanker, Local Falcon (local) | daily positions, map pack by area |
| Pay-per-use data via API (works with seo-pilot) | DataForSEO | SERP top 10 for clustering, volumes, backlinks; set `dataforseo_monthly_cap_usd` |
| Large-site crawling | Screaming Frog (paid licence), Sitebulb | unlimited crawls, JavaScript rendering, scheduling |
| AI visibility tracking | vendor AI-visibility add-ons from the suites above, or dedicated AI visibility tools | automatic checking of prompts across assistants |
| Content editors | Surfer, Clearscope, Frase | term coverage scoring (seo-pilot guardrails already cover the essentials) |

Rule: one all-round suite (e.g. Semrush or Ahrefs) is usually enough for a small business; add DataForSEO only to
power seo-pilot's SERP clustering at scale under a monthly cap.
