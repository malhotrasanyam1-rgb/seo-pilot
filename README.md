# seo-pilot

**Your SEO expert inside Claude Code.** Give it your website: it checks it, explains what it found in plain words,
and walks you through what to do, step by step. It uses free data first, runs in the cloud, and writes every
report to **Google Sheets and Excel**.

[![tests](https://github.com/malhotrasanyam1-rgb/seo-pilot/actions/workflows/ci.yml/badge.svg)](https://github.com/malhotrasanyam1-rgb/seo-pilot/actions/workflows/ci.yml)
![license](https://img.shields.io/badge/license-MIT-blue)

---

## Start here (2 minutes)

**1. Install** in Claude Code (desktop app, terminal or claude.ai/code). New to the terminal? Follow the **[terminal guide](docs/terminal.md)**: it covers installing Claude Code on Mac, Windows and Linux, and using seo-pilot without AI.

```
/plugin marketplace add malhotrasanyam1-rgb/seo-pilot
/plugin install seo-pilot@seo-pilot
```

**2. Start the guide:**

```
/seo-pilot:start
```

The guide asks for your website, checks it (no setup, about 2-5 minutes), and gives you:
- a **site overview**: whether you have a sitemap, how many pages your site has (posts, pages, categories...) and how many were checked (150 by default; ask for more)
- a **health score** and the **top 3 things to fix first**, with why each one matters
- a numbered **action plan** with do's and don'ts, saved as `reports/action-plan.md` and in Excel
- answers to any SEO question you ask along the way

**3. Come back any time:** `/seo-pilot:next` shows your next step. `/seo-pilot:ask <question>` asks the expert.

New to SEO? Read the [step-by-step getting started guide](docs/getting-started.md).

---

## Which skill do I use?

You don't need to remember names: say what you want and Claude picks the skill. This table shows what happens behind the scenes.

| If you want to... | Say something like | Skill |
|---|---|---|
| get started and be told what to do | "Help me with SEO for mysite.com" or `/seo-pilot:start` | `seo-guide` |
| follow a step-by-step learning path | "I'm new to SEO, what do I do first?" | `seo-start` |
| ask any SEO question | "Why did my traffic drop?" or `/seo-pilot:ask ...` | `seo-expert` |
| connect Google Search Console, GA4, Sheets | "Set up seo-pilot" | `seo-setup` |
| find technical and on-page problems | "Audit my site" | `seo-audit` |
| fix structured data / rich results | "Check my schema" | `seo-schema` |
| show up in ChatGPT, Perplexity, Google AI Overviews | "Can AI assistants cite my site?" | `seo-ai-search` |
| know what people search, grouped by topic | "Group my keywords" | `seo-keywords` |
| find topics and questions you're missing | "What content am I missing?" | `seo-content-gap` |
| see your topical coverage vs competitors | "Build my topical map" | `seo-topical-map` |
| compare yourself with competitors | "Audit my competitors" | `seo-competitors` |
| stop your own pages competing | "Are my pages competing?" | `seo-cannibalization` |
| write a page that can reach the top 5 | "Write an article for <keyword>" | `seo-write` |
| update pages that are losing traffic | "Which pages should I refresh?" | `seo-refresh` |
| link your pages together better | "Suggest internal links" | `seo-internal-links` |
| check backlinks and outbound links, plan outreach | "Check my backlinks" | `seo-external-links` |
| test whether an SEO change works | "Set up an SEO test for my titles" | `seo-ab-test` |
| get weekly and monthly reports | "Give me my weekly report" | `seo-report` |
| be warned when something breaks | "Check for SEO problems" | `seo-monitor` |
| ask for a missing feature or report an update | "seo-pilot should also do X" | `seo-feedback` |

Every skill explains itself in plain words: **why** it exists, **when** to use it, **how to run** it, **what you get** and
**what to look at next**. All 20 are in one place in the **[skills guide](docs/skills-guide.md)**.

---

## What it covers

| Area | Checks and features | Skill |
|---|---|---|
| **Site inventory** | sitemap found, total pages by type, pages checked vs the limit, sitemap pages not checked, crawled pages missing from the sitemap ("Site overview" tab) | `seo-guide`, `seo-audit` |
| **Crawling and indexing** | status codes (4xx/5xx), redirect chains and loops, links to redirects, robots.txt (missing, blocks site, no sitemap line), XML sitemap (missing, broken, non-200/redirected/noindexed/non-canonical URLs listed, indexable pages missing), noindex conflicts, canonicals (missing, pointing elsewhere or to broken pages), orphan pages, click depth, crawl traps and URL parameters, JavaScript rendering differences, Search Console indexing status | `seo-audit`, `seo-monitor` |
| **On-page** | titles (missing, too long, too short, duplicate), meta descriptions (missing, length, duplicate), H1 (missing, multiple), heading order, thin and duplicate content, **image alt text**, **broken images**, `lang`, hreflang return links | `seo-audit` |
| **Links** | **broken internal links**, **broken outbound links**, spammy or competitor outbound links, missing `rel="sponsored"`/`ugc`, insecure links, internal link suggestions, orphans | `seo-audit`, `seo-external-links`, `seo-internal-links` |
| **Mobile and speed** | mobile viewport, mixed (http) content, server response time, Core Web Vitals (LCP, INP, CLS) from real Chrome data and lab tests | `seo-audit`, `seo-monitor` |
| **Structured data** | right schema type per page type, required and recommended fields, matches visible content, rich-result eligibility (current Google status), corrected JSON-LD | `seo-schema` |
| **Off-page** | backlink profile and anchors (free Bing data; paid optional), lost links, unlinked mentions, broken-link building, competitor link gaps, outreach tracker | `seo-external-links`, `seo-monitor` |
| **Keywords and content** | clustering by SERP overlap, meaning and intent; topical map and coverage %; content gaps (Search Console, competitors, People Also Ask); cannibalization; guarded writing; content refresh | `seo-keywords`, `seo-topical-map`, `seo-content-gap`, `seo-cannibalization`, `seo-write`, `seo-refresh` |
| **Competitors** | side-by-side on-page, technical, schema, speed; search visibility and keyword overlap; AI citation share | `seo-competitors` |
| **AI search** | AI crawler access (ChatGPT, Perplexity, Claude, Copilot, Google), citation readiness per page, prompt tracker, AI referral traffic | `seo-ai-search`, `seo-report` |
| **Testing** | split-URL and time-based SEO A/B tests with a 95% range and roll-out/roll-back verdict | `seo-ab-test` |
| **Reporting and alerts** | weekly (Monday) and monthly (1st) reports vs previous period and last year; weekly alerts by email | `seo-report`, `seo-monitor` |
| **Staying current** | dated log of Google core/spam updates and AI search changes; weekly check for new Google updates; feedback forms | `seo-expert`, `seo-feedback` |

---

## Free first, paid when it helps

Everything above works with free data: Google Search Console, GA4, Sheets, PageSpeed Insights + CrUX, Bing Webmaster
Tools, IndexNow, the built-in crawler and Claude's web search. Paid data (DataForSEO) is optional and blocked above
the monthly cap you set. When a paid tool would genuinely help (keyword volumes for new topics, competitor backlinks,
daily rank tracking), `seo-start` recommends options by need: [tools](skills/seo-start/references/tools.md).
Details and limits: [data sources](docs/data-sources.md).

## Use it in the cloud

**Claude Code on the web:** add this to `.claude/settings.json` in your site's repo so every cloud session has the plugin:

```json
{
  "extraKnownMarketplaces": {
    "seo-pilot": { "source": { "source": "github", "repo": "malhotrasanyam1-rgb/seo-pilot" } }
  },
  "enabledPlugins": { "seo-pilot@seo-pilot": true }
}
```

**Connect Google** once ([Google setup](docs/google-setup.md), about 15 minutes; your key is stored as a secret, never in chat).
**Automatic runs:** weekly report and alerts every Monday, monthly report on the 1st, with GitHub Actions or a scheduled task ([scheduling](docs/scheduling.md)).

## Writing guardrails

The writer and refresh skills don't deliver until all of these pass (or a human input is clearly missing):

- **People-first:** adds what the top 5 lack; no mass-produced text, keyword stuffing, doorways or hidden text; format matches intent
- **E-E-A-T:** real named author with credentials; first-hand experience; every statistic sourced and dated; YMYL reviewer and disclaimer
- **Originality:** similarity check against the top 5; no AI filler phrases; brand voice
- **On-page:** one H1; title <= 60 chars with keyword near the start; meta 140-160 chars; keyword in first 100 words; clean slug; logical H2/H3; alt text; word count within 10%
- **Links:** 3-5 internal per 1000 words with varied anchors; 2-4 authoritative external sources, never competitors; correct rel; no broken links
- **AI / LLM citation:** 40-60 word answers under question headings; short paragraphs; lists and tables; named entities; FAQ; about grade 8
- **Schema:** right type with author, dates and publisher; matches the content; validates

Full rules: [guardrails](skills/seo-write/references/guardrails.md). Passing every guardrail improves the odds; nobody can guarantee a top-5 position.

## Staying current and asking for more

- A dated [Google updates log](skills/seo-expert/references/google-updates.md) backs the expert advice; the expert searches the web when it's more than 30 days old.
- A weekly GitHub Action opens an issue when Google lists a new ranking update.
- Missing something? Say "seo-pilot should also do X" (`seo-feedback`) or use the [issue forms](https://github.com/malhotrasanyam1-rgb/seo-pilot/issues/new/choose): feature, new skill, bug, or Google/AI update.
See [keeping current](docs/keeping-current.md).

## Command line (no AI needed)

The skills call a small Python CLI that you can also run yourself. It needs Python 3.10+ and git, and sets up its own
environment on first run. Step-by-step for Mac, Windows and Linux: **[terminal guide](docs/terminal.md)**.

```bash
git clone https://github.com/malhotrasanyam1-rgb/seo-pilot.git && cd seo-pilot
scripts/seo-pilot quickcheck mysite.com        # Windows: scripts\seo-pilot.cmd quickcheck mysite.com
```

All commands:

```bash
scripts/seo-pilot quickcheck mysite.com [--max-pages 2000]   # no setup: site overview + audit + step-by-step plan
scripts/seo-pilot progress [--done "<step>"]   # next step / mark a step done
scripts/seo-pilot doctor                       # check secrets, config and Google access
scripts/seo-pilot setup --profile profile.json
scripts/seo-pilot report weekly                # or monthly
scripts/seo-pilot audit --max-pages 500
scripts/seo-pilot schema --url https://mysite.com/services/x/
scripts/seo-pilot ai-search [--prompts prompts.txt]
scripts/seo-pilot keywords [--input keywords.csv] [--serp 200]
scripts/seo-pilot content-gap --competitor rival.com [--questions questions.txt]
scripts/seo-pilot topical
scripts/seo-pilot competitors --competitor rival.com [--serp serp.csv]
scripts/seo-pilot cannibalization
scripts/seo-pilot guardrails --article article.md --brief brief.json
scripts/seo-pilot refresh
scripts/seo-pilot internal-links
scripts/seo-pilot external-links [--prospects prospects.csv]
scripts/seo-pilot abtest plan|start|analyze --name <test> [--pages pages.txt]
scripts/seo-pilot monitor
scripts/seo-pilot scheduled                    # what GitHub Actions runs
scripts/seo-pilot feedback feature --title "..." --summary "..."
scripts/seo-pilot indexnow https://mysite.com/updated-page/
```

## Project layout

```
.claude-plugin/         plugin + marketplace manifests
agents/seo-guide.md     the guide bot
commands/               /seo-pilot:start, /seo-pilot:next, /seo-pilot:ask
hooks/                  welcome message pointing new users to the guide
skills/<name>/          SKILL.md for each of the 20 skills; references/ loaded on demand
scripts/seo-pilot       launcher (creates a venv, runs the CLI)
scripts/seo_pilot/      Python helpers: crawler, Google APIs, Sheets/Excel output, checks, guardrails, tests, plans
tests/                  pytest suite (no network needed)
docs/                   getting started, terminal guide, skills guide, Google setup, scheduling, data sources, keeping current
config/                 example site config (no secrets)
.github/                CI, scheduled runs, algorithm watch, issue forms
```

## Security

- Secrets only come from environment variables or cloud secrets; the config loader refuses files that contain keys.
- The crawler respects robots.txt and refuses private or local network addresses.
- Paid calls are priced before they run and blocked above your monthly cap.
- Links are added to your site, robots.txt is changed and outreach emails are sent only after you approve.

## Development

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

See [CONTRIBUTING.md](CONTRIBUTING.md). Original code, informed by studying several MIT-licensed SEO projects: [CREDITS.md](CREDITS.md). License: [MIT](LICENSE).
