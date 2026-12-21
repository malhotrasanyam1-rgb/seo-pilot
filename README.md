# seo-pilot

**SEO for Claude Code, free data first, running in the cloud.**
Sixteen skills that turn Search Console, GA4 and your own site into ranked fixes, clean reports in
**Google Sheets and Excel**, and articles that pass a full set of writing guardrails.

[![tests](https://github.com/malhotrasanyam1-rgb/seo-pilot/actions/workflows/ci.yml/badge.svg)](https://github.com/malhotrasanyam1-rgb/seo-pilot/actions/workflows/ci.yml)
![license](https://img.shields.io/badge/license-MIT-blue)

---

## New to SEO? Start here

Install (below), then tell Claude: **"I'm new to SEO. Help me get started with https://mysite.com"**.
The `seo-start` skill acts as your SEO coach and walks you through every step in order:
**set up > fix the basics > learn what people search > create the best answers > connect and earn trust > measure > grow**.
Full walkthrough: **[docs/getting-started.md](docs/getting-started.md)**.

## What it does

**Guide and expert**

| Skill | What you get |
|---|---|
| `seo-start` | A step-by-step SEO coach for beginners: where to start, what to do next, free path first, paid tools recommended only when they help |
| `seo-expert` | An up-to-date SEO expert that knows the latest Google core and spam updates and AI search changes, diagnoses traffic drops and sends you to the right skill |
| `seo-ai-search` | Get cited by AI: checks ChatGPT, Perplexity, Claude, Copilot and Google AI Overviews/AI Mode access, scores page readiness, tracks prompts |
| `seo-feedback` | Missing a feature or spotted a new Google update? Turns it into a ready-to-submit request for this repo |

**Do the work**

| # | Skill | What you get |
|---|---|---|
| 1 | `seo-setup` | Connects Search Console, GA4 and Sheets; captures your site profile (business, audience, voice, money pages, competitors, authors) |
| 2 | `seo-report` | Weekly (Monday) and monthly (1st) reports: clicks, impressions, CTR, position, top queries/pages, gainers/losers, new/lost keywords, sessions, conversions, AI assistant traffic, vs previous period and last year |
| 3 | `seo-audit` | Technical audit: status codes, redirects, canonicals, orphans, click depth, crawl traps, parameters, JavaScript rendering, images, Core Web Vitals, indexing; fixes ranked by impact x effort |
| 4 | `seo-schema` | Schema quality per page type (home, page, post, article, service, organization, local business, product...): required and recommended fields, match with visible content, rich-result eligibility, score and corrected JSON-LD |
| 5 | `seo-cannibalization` | Queries where your pages compete, the winner page and the fix (merge, redirect, canonical, re-angle), plus change tracking |
| 6 | `seo-keywords` | Clustering by SERP overlap, meaning and intent, scaling to thousands of keywords; primary keyword, intent, target page, priority |
| 7 | `seo-topical-map` | Pillars and clusters, topical coverage % against competitors, missing pages |
| 8 | `seo-internal-links` | Search Console-driven link suggestions for pages ranking 5-20: source, target, varied anchor, exact sentence; added only on approval |
| 9 | `seo-external-links` | Outbound link audit, free backlink profile, prospects (unlinked mentions, broken links, competitor gaps), outreach tracker |
| 10 | `seo-write` | You give the top 5 URLs; one research pass; outline, draft at your word count, rewrite until every guardrail passes; article, title, meta, slug, schema, links and scorecard |
| 11 | `seo-refresh` | Finds decaying and outdated pages and rewrites them with the same guardrails |
| 12 | `seo-monitor` | Weekly alerts: ranking drops, deindexed pages, new 404s, lost links, Core Web Vitals drops, schema errors; Alerts tab and email |

Every report is written to **both** a Google Sheet and an `.xlsx` file with the same tabs and columns.

## Install

In Claude Code:

```
/plugin marketplace add malhotrasanyam1-rgb/seo-pilot
/plugin install seo-pilot@seo-pilot
```

Then ask Claude: **"Set up seo-pilot for https://yoursite.com"**.

### Use it in the cloud (Claude Code on the web)
Add this to `.claude/settings.json` in your site's repo so every cloud session has the plugin:

```json
{
  "extraKnownMarketplaces": {
    "seo-pilot": { "source": { "source": "github", "repo": "malhotrasanyam1-rgb/seo-pilot" } }
  },
  "enabledPlugins": { "seo-pilot@seo-pilot": true }
}
```

Store your Google key as an environment secret (see [Google setup](docs/google-setup.md)).
Weekly and monthly runs happen on their own with GitHub Actions or a scheduled task ([Scheduling](docs/scheduling.md)).

## Requirements

- Claude Code
- Python 3.10+ (the launcher creates its own virtual environment on first run)
- A Google Cloud service account with access to your Search Console property, GA4 property and report Sheet

No paid API is needed. DataForSEO is optional and capped per month in your config.

## Data sources

Free: Search Console, GA4, Sheets, PageSpeed Insights + CrUX, Bing Webmaster Tools, IndexNow, Common Crawl,
the built-in crawler and Claude's web search. Optional paid: DataForSEO with a spend cap.
Details and limits: [docs/data-sources.md](docs/data-sources.md).

## Staying current

A dated [updates log](skills/seo-expert/references/google-updates.md) of Google core/spam updates and AI search changes
backs the expert advice. A weekly GitHub Action opens an issue when Google lists a new ranking update, and anyone can
report updates or request features through the [issue forms](https://github.com/malhotrasanyam1-rgb/seo-pilot/issues/new/choose).
See [docs/keeping-current.md](docs/keeping-current.md).

## Writing guardrails

The writer and refresh skills do not deliver until all of these pass (or a human input is clearly missing):

- **People-first**: adds what the top 5 lack; no mass-produced text, keyword stuffing, doorways or hidden text; format matches intent
- **E-E-A-T**: real named author with credentials; first-hand experience; every statistic sourced and dated; YMYL reviewer and disclaimer
- **Originality**: similarity check against the top 5; no AI filler phrases; brand voice
- **On-page**: one H1; title <= 60 chars with keyword near the start; meta 140-160 chars; keyword in first 100 words; clean slug; logical H2/H3; alt text; word count within 10%
- **Links**: 3-5 internal per 1000 words with varied anchors; 2-4 authoritative external sources, never competitors; correct rel; no broken links
- **AI / LLM citation**: 40-60 word answers under question headings; short paragraphs; lists and tables; named entities; FAQ; about grade 8
- **Schema**: right type with author, dates and publisher; matches the content; validates

Full rules: [skills/seo-write/references/guardrails.md](skills/seo-write/references/guardrails.md).
Passing every guardrail improves the odds; nobody can guarantee a top-5 position.

## Command line

The skills call a small Python CLI. You can run it yourself:

```bash
scripts/seo-pilot doctor                      # check secrets, config and Google access
scripts/seo-pilot setup --profile profile.json
scripts/seo-pilot report weekly               # or monthly
scripts/seo-pilot audit --max-pages 500
scripts/seo-pilot schema --url https://example.com/services/x/
scripts/seo-pilot cannibalization
scripts/seo-pilot keywords [--input keywords.csv] [--serp 200]
scripts/seo-pilot topical
scripts/seo-pilot internal-links
scripts/seo-pilot external-links [--prospects prospects.csv]
scripts/seo-pilot guardrails --article article.md --brief brief.json
scripts/seo-pilot refresh
scripts/seo-pilot monitor
scripts/seo-pilot scheduled                   # what GitHub Actions runs
scripts/seo-pilot ai-search [--prompts prompts.txt]
scripts/seo-pilot feedback feature --title "..." --summary "..."
scripts/seo-pilot indexnow https://example.com/updated-page/
```

## Project layout

```
.claude-plugin/        plugin + marketplace manifests
skills/<name>/         SKILL.md for each of the 16 skills, references/ loaded on demand
scripts/seo-pilot      launcher (creates a venv, runs the CLI)
scripts/seo_pilot/     Python helpers: crawler, Google APIs, Sheets/Excel output, checks, guardrails
tests/                 pytest suite (no network needed)
docs/                  getting started, Google setup, scheduling, data sources, keeping current
config/                example site config (no secrets)
.github/workflows/     tests, scheduled weekly/monthly runs, algorithm watch
.github/ISSUE_TEMPLATE/ feature, new skill, bug and algorithm-update forms
```

## Security

- Secrets only come from environment variables or cloud secrets. The config loader refuses files that contain keys.
- The crawler respects robots.txt and refuses private or local network addresses.
- Paid calls are priced before they run and blocked above your monthly cap.
- Links are added to your site and outreach emails sent only after you approve them.

## Development

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits

Original code, informed by studying several MIT-licensed SEO projects. See [CREDITS.md](CREDITS.md).

## License

[MIT](LICENSE)
