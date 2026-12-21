---
name: seo-report
description: Weekly and monthly SEO performance reports from Search Console and GA4, written to Google Sheets and Excel. Use for "weekly report", "monthly report", "how did SEO do", traffic changes, gainers and losers, AI assistant traffic.
---

# Reports

## In plain words
- **Why:** this skill shows how your site is doing in Google every week and month: clicks, searches, top pages, what went up or down, and visits from AI assistants.
- **When:** automatically every Monday (weekly) and on the 1st (monthly) once scheduled; or any time you ask.
- **How to run:** say "Give me my weekly report" or run `seo-pilot report weekly` (or `monthly`).
- **What you get:** Summary, Queries, Pages, Gainers-Losers, New-Lost Keywords, GA4 and AI traffic tabs in Sheets and Excel, plus a short written summary.
- **What to look at next:** the Summary (is the trend up or down vs last period and last year?) and the biggest losers (fix those first with the suggested skill).

Weekly runs every **Monday** (last full Monday-Sunday week). Monthly runs on the **1st** (last full calendar month).
Both compare with the previous period and the same period last year.

## When to use
- The user asks for a report, a traffic summary, or "what changed".
- Scheduled: GitHub Actions or a scheduled task calls `seo-pilot scheduled` (see `docs/scheduling.md`).

## Inputs
- `seo-pilot.config.json` with `gsc_property` (required), `ga4_property_id` and `spreadsheet_id` (recommended).
- Kind: `weekly` or `monthly`. Optional `--date YYYY-MM-DD` to rebuild a past report.

## Steps
1. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot report weekly` (or `monthly`).
2. Read the JSON result. If `sheets_error` is set, tell the user Excel was still written and why Sheets failed.
3. Open the Summary and Gainers-Losers tabs from the Excel file and write a 5-8 line narrative:
   - headline numbers vs previous period and last year (clicks, impressions, CTR, position, organic sessions, conversions)
   - the 3 biggest gainers and 3 biggest losers with a likely reason
   - AI assistant traffic trend
   - one or two recommended next actions (e.g. run `seo-cannibalization` on a loser query, `seo-refresh` on a decaying page)
4. Do not invent causes. If a reason is a guess, say "possibly".

## Output (same tabs in Sheets and Excel)
| Tab | Contents |
|---|---|
| Summary | clicks, impressions, CTR, position, organic sessions, conversions, AI sessions: this period, previous, % change, last year, YoY % |
| Queries | up to 1,000 queries with current vs previous clicks, impressions, CTR, position, status |
| Pages | same for pages |
| Gainers-Losers | top 25 up and down by click change, queries and pages |
| New-Lost Keywords | queries that appeared or disappeared (10+ impressions) |
| GA4 | sessions, engaged sessions, conversions, users by channel |
| AI traffic | sessions from ChatGPT, Perplexity, Gemini, Copilot, Claude and others |

In Sheets the tabs are prefixed `Weekly ` or `Monthly ` so both reports can live in one spreadsheet.

## Quality checklist
- [ ] Periods in the Summary note are correct (weekly = Mon-Sun).
- [ ] Narrative numbers match the Summary tab exactly.
- [ ] Losers include a suggested next step.

## Missing data
- Search Console data for the last 2-3 days is still settling; numbers for the final days can move slightly.
- No GA4: GA4 and AI traffic tabs explain it is not connected; the rest of the report runs.
- New site with no last-year data: YoY shows "new" or 0; say so instead of calling it growth.
