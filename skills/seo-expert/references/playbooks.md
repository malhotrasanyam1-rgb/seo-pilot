# Playbooks

## Traffic drop diagnosis (do in this order)
1. **Is it real?** Compare YoY and the same weekday range; check GA4 tracking and Search Console both drop.
2. **When exactly?** Match the date against `google-updates.md` (core/spam rollout windows), site deploys, migrations, outages.
3. **Where?** `seo-report` Gainers-Losers: which pages, which queries, which countries/devices. Sitewide = quality/technical; a few pages = competition/content/cannibalization.
4. **What kind?** Position down = rankings; impressions down with stable position = demand or SERP change (AI Overviews, new features); CTR down = SERP features or title.
5. **Technical check:** `seo-audit` + `seo-monitor` (noindex, canonicals, robots.txt, 5xx, redirects, rendering).
6. **Spam/manual action:** Search Console > Security & Manual actions.
7. **Act:** see core update recovery below, or fix the technical cause and request indexing.

## Core update recovery
- Core updates re-assess overall quality and relevance. There is no single fix; recovery often needs months and a later core update.
- Audit affected pages honestly: logo-swap test (could any competitor publish this?), two-scroll test (is the answer and proof visible quickly?), real expertise and experience, outdated or wrong facts, ads/intros burying content.
- Improve or consolidate weak pages; remove or noindex pages with no unique value; don't mass-rewrite cosmetically.
- Strengthen what AI summaries can't replace: original data, tools, first-hand testing, clear human perspective.
- Re-measure after the next update, comparing like-for-like periods.

## New site launch
`seo-setup` > `seo-audit` (before launch on staging if possible) > `seo-schema` > `seo-keywords` > `seo-topical-map` > money pages first > `seo-write` weekly > `seo-report`/`seo-monitor` scheduled.

## Site migration (domain, CMS or URL changes)
Crawl old site and export all URLs with traffic and links; map every old URL to its best new URL (301, one hop);
keep titles/content/schema; update internal links, canonicals, hreflang, sitemaps; test on staging with `seo-audit`;
launch, submit sitemaps, use the Change of Address tool for domain moves; watch `seo-monitor` daily for 4 weeks.

## Local business
Google Business Profile complete and active (categories, services, photos, posts, reviews with replies);
consistent name/address/phone everywhere; one strong page per service and per real location (no doorway city pages);
LocalBusiness schema; local links (chambers, sponsorships, local press).

## Ecommerce
Unique product and category copy; Product + Offer schema with real price/availability; Merchant Center feed;
handle out-of-stock (keep page, show alternatives) and faceted navigation (crawl traps, canonicals);
reviews; buying guides that link to categories.

## Publisher / blog
Topic focus over volume; named expert authors; original reporting/data; update or prune stale posts (`seo-refresh`);
avoid scaled content and site reputation abuse (third-party content unrelated to your expertise).

## YMYL (health, money, legal, safety)
Qualified authors and reviewers with visible credentials; cite primary sources (official bodies, studies);
review dates; disclaimers; extra caution with AI-written drafts.
