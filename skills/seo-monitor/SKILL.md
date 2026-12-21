---
name: seo-monitor
description: Weekly monitoring and alerts. Detects ranking drops, deindexed pages, new 404/5xx errors, lost backlinks, Core Web Vitals drops and schema errors, writes an Alerts tab and emails a summary. Use for "monitor my site", "alerts", "did anything break", and on the weekly schedule.
---

# Monitor and alerts

## In plain words
- **Why:** this skill watches your site every week and warns you when something breaks: ranking drops, pages dropped from Google, new errors, lost links, slower pages, broken schema.
- **When:** automatically every Monday once scheduled; or after any big site change.
- **How to run:** say "Check for SEO problems" or run `seo-pilot monitor`. The first run saves a baseline.
- **What you get:** an Alerts tab (and an email if set up) with severity, page and what to do.
- **What to look at next:** critical alerts first (deindexed pages, server errors) the same day; high ones this week.

## When to use
- Every Monday via the schedule (`seo-pilot scheduled` runs the weekly report and then this).
- On demand after a deploy or migration.

## What is watched
Money pages plus the top pages by clicks (`--pages`, default 50):
| Alert | Rule | Severity |
|---|---|---|
| Ranking drop | query with 50+ impressions dropped 3+ positions | high if it fell off page 1, else medium |
| Page deindexed | URL Inspection verdict changed from PASS | critical |
| New 4xx/5xx | page was fine last week | critical (5xx) / high (4xx) |
| Lost backlinks | inbound links fell 20%+ (Bing data) | medium |
| Core Web Vitals drop | LCP/INP/CLS rating got worse (money pages) | high if now poor |
| Schema errors | schema score fell 15+ points | medium |
| Lost all traffic | page with 20+ clicks vanished from Search Console | high |

## Steps
1. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot monitor`. The first run saves a baseline and reports no alerts.
2. For each critical/high alert, check the live page and give the likely cause and the fix.
3. Email: if `alert_email` is set in config and the `SEO_PILOT_SMTP_URL` secret exists, a summary is emailed automatically.
   Otherwise tell the user where the Alerts tab is.

## Output
- **Alerts** tab in Sheets and `reports/alerts-<date>.xlsx`: severity, alert, URL, detail, action, status.
- Snapshot in `.seo-pilot/monitor-snapshot.json` (kept between runs; in GitHub Actions it is stored in the Actions cache).

## Quality checklist
- [ ] Critical alerts are confirmed against the live site before telling the user "it is down".
- [ ] No alert spam: one row per problem.

## Missing data
- No URL Inspection access: deindexing is not checked; say so.
- No Bing key: backlink alerts are off.
- PageSpeed quota: CWV alerts skipped for that week.
