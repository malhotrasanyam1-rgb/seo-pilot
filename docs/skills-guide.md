# Skills guide

Every seo-pilot skill in plain words: why it exists, when to use it, how to run it, what you get and what to do next.
You never have to remember commands: just say what you want in normal words and Claude picks the skill.

## SEO guide (start here) (`seo-guide`)

- **Why:** most people don't know where to start. The guide checks the website, then tells them exactly what to do, in order, and why.
- **When:** the first time, and any time they come back ("what's next?").
- **How to run:** type `/seo-pilot:start`, or say "Audit my website".
- **What you get:** a site overview (sitemap, how many pages you have by type, how many were checked), a health score, a short summary, and a numbered action plan (in chat, in `reports/action-plan.md`, and in Sheets/Excel), plus answers to any question.
- **What to look at next:** Step 1 of the plan. The guide walks through it with you, then moves to step 2.

Full instructions: [skills/seo-guide/SKILL.md](../skills/seo-guide/SKILL.md)

## Start here: SEO step by step (`seo-start`)

- **Why:** this skill gives beginners a clear, ordered path through SEO so they always know the next step and why.
- **When:** at the very beginning, and whenever you ask "what should I do next?".
- **How to run:** say "I'm new to SEO, help me get started with mysite.com" (or use the guide: `/seo-pilot:start`).
- **What you get:** your current stage, the steps for it, and progress saved for next time.
- **What to look at next:** the first unfinished step; do it with Claude's help, then move on.

Full instructions: [skills/seo-start/SKILL.md](../skills/seo-start/SKILL.md)

## SEO expert (`seo-expert`)

- **Why:** this skill answers any SEO question like an experienced consultant who follows every Google and AI search update.
- **When:** whenever you have a question, see a traffic change, or hear about a Google update.
- **How to run:** ask your question, e.g. "Why did my traffic drop last week?", or use `/seo-pilot:ask <question>`.
- **What you get:** a direct answer, the reason (with dated sources when it depends on recent changes) and numbered steps with the skill that does each.
- **What to look at next:** the first step in the answer; run the named skill.

Full instructions: [skills/seo-expert/SKILL.md](../skills/seo-expert/SKILL.md)

## Setup (`seo-setup`)

- **Why:** this skill connects your free Google data (Search Console, GA4, a Google Sheet) and records the basics about your business, so every other skill can use real numbers and write in your voice.
- **When:** once, at the start (about 15-20 minutes), and again if your site, money pages or competitors change.
- **How to run:** say "Set up seo-pilot for mysite.com". Claude checks your connections with `seo-pilot doctor`, asks a few questions, then runs `seo-pilot setup`.
- **What you get:** a config file (no passwords in it) and a **Site Profile** tab in your Sheet and Excel.
- **What to look at next:** run `seo-pilot doctor` until everything says ok, then turn on reports (`seo-report`) or run your first audit (`seo-audit`).

Full instructions: [skills/seo-setup/SKILL.md](../skills/seo-setup/SKILL.md)

## Technical audit (`seo-audit`)

- **Why:** this skill finds technical and on-page problems that stop Google from finding, understanding or ranking your pages, and ranks the fixes by impact and effort.
- **When:** at the start, after any redesign or migration, and every 1-3 months.
- **How to run:** say "Audit my site" or run `seo-pilot audit` (add `--max-pages 1000` for big sites). No setup needed: `seo-pilot quickcheck mysite.com`.
- **What you get:** a health score and Summary, Issues, Pages, Core Web Vitals, Schema and Fetch errors tabs.
- **What to look at next:** the Summary tab top to bottom: fix anything that blocks indexing first, then the quick wins (high impact, low effort).

Full instructions: [skills/seo-audit/SKILL.md](../skills/seo-audit/SKILL.md)

## Schema quality (`seo-schema`)

- **Why:** this skill checks the hidden structured data (schema) that tells Google what your business and pages are, and gives you corrected code to paste.
- **When:** after the audit, when adding new page types, and when Search Console reports schema errors.
- **How to run:** say "Check my schema on these pages: ..." or run `seo-pilot schema --url <page>`.
- **What you get:** a score per page with what's wrong, and ready-to-paste JSON-LD code.
- **What to look at next:** pages scoring under 70; fill in any TODO values, paste the code, then test it in Google's Rich Results Test.

Full instructions: [skills/seo-schema/SKILL.md](../skills/seo-schema/SKILL.md)

## AI search visibility (`seo-ai-search`)

- **Why:** this skill makes sure AI assistants (Google AI Overviews and AI Mode, ChatGPT, Perplexity, Claude, Copilot) can read your pages and are likely to quote them.
- **When:** after the first audit, then every 1-3 months.
- **How to run:** say "Can AI assistants cite my site?" or run `seo-pilot ai-search --prompts prompts.txt`.
- **What you get:** which AI crawlers can reach you, a readiness score per page with fixes, and a prompt tracker to fill monthly.
- **What to look at next:** any blocked answer crawler (unblock it if you want citations) and pages scoring under 70.

Full instructions: [skills/seo-ai-search/SKILL.md](../skills/seo-ai-search/SKILL.md)

## Keywords and clustering (`seo-keywords`)

- **Why:** this skill groups the searches people make into topics so each page targets one clear topic and you know which topics matter most.
- **When:** when planning content, and every quarter.
- **How to run:** say "Group my keywords" (uses your Search Console searches) or give a CSV: `seo-pilot keywords --input keywords.csv`.
- **What you get:** a Clusters sheet: main keyword, search intent, the page that should target it (or NEW PAGE), and a priority score.
- **What to look at next:** the top 10 clusters by priority: improve the target page or create the NEW PAGE ones with `seo-write`.

Full instructions: [skills/seo-keywords/SKILL.md](../skills/seo-keywords/SKILL.md)

## Content gap analysis (`seo-content-gap`)

- **Why:** the fastest new traffic usually comes from (1) searches Google already shows you for but you have no proper page, and (2) questions your competitors answer and you don't.
- **When:** before planning content each month or quarter, and after `seo-keywords` / `seo-topical-map`.
- **How to run:** say "Find my content gaps against rival1.com and rival2.com", or run `seo-pilot content-gap --competitor rival1.com --competitor rival2.com --questions questions.txt`.
- **What you get:** a **Priorities** tab: each gap, where it came from, the evidence and what to do (new page, new section, or a direct answer), highest priority first.
- **What to look at next:** take the top 5 rows. Answer questions inside existing pages; give bigger topics their own page with `seo-write`.

Full instructions: [skills/seo-content-gap/SKILL.md](../skills/seo-content-gap/SKILL.md)

## Topical map (`seo-topical-map`)

- **Why:** this skill shows which topics in your field you cover and which you're missing compared with competitors, so Google sees you as an authority.
- **When:** after keyword clustering, and every quarter.
- **How to run:** say "What topics am I missing?" or run `seo-pilot topical` after `seo-pilot keywords`.
- **What you get:** coverage % for you and each competitor, the full map (pillars and clusters) and a Missing pages list.
- **What to look at next:** the Missing pages tab: write the ones most competitors cover first.

Full instructions: [skills/seo-topical-map/SKILL.md](../skills/seo-topical-map/SKILL.md)

## Competitor audit (`seo-competitors`)

- **Why:** to see exactly what the sites beating you do better (more content, better titles, schema, speed, links, AI citations), so you copy the strategy, not the content.
- **When:** at the start, then every 3 months, or when a competitor suddenly overtakes you.
- **How to run:** say "Run a competitor audit against rival1.com and rival2.com", or run `seo-pilot competitors --competitor rival1.com --competitor rival2.com`.
- **What you get:** a side-by-side sheet (Sheets + Excel) with a "leader" column for every metric, plus search visibility, keyword overlap and AI citation share when that data exists.
- **What to look at next:** every row where you are "behind". Pick the 3 biggest gaps and use the skill named in the steps below to close them.

Full instructions: [skills/seo-competitors/SKILL.md](../skills/seo-competitors/SKILL.md)

## Cannibalization (`seo-cannibalization`)

- **Why:** this skill finds searches where two or more of your own pages compete, so neither ranks well, and tells you which page should win and what to do with the other.
- **When:** monthly, or when a page's ranking keeps jumping between URLs.
- **How to run:** say "Are any of my pages competing?" or run `seo-pilot cannibalization` (needs Search Console).
- **What you get:** a list of conflicts with the winner page and the fix (merge, redirect, canonical or re-angle), grouped by page pair.
- **What to look at next:** the By page pair tab: fix the top 3 pairs, then check again next month.

Full instructions: [skills/seo-cannibalization/SKILL.md](../skills/seo-cannibalization/SKILL.md)

## Writer (`seo-write`)

- **Why:** this skill writes a page or article designed to compete with the current top 5, and checks it against every quality and SEO rule before you get it.
- **When:** whenever you need a new page or article (one a week is a great rhythm).
- **How to run:** say "Write an article for <keyword>. Here are the top 5 URLs: ...". You give the top 5; Claude does one research pass, outlines, drafts and checks.
- **What you get:** the article, title, meta description, URL slug, schema code, link list and a pass/fail scorecard.
- **What to look at next:** the scorecard: anything waiting on you (real author bio, first-hand photos or data) must be added before publishing.

Full instructions: [skills/seo-write/SKILL.md](../skills/seo-write/SKILL.md)

## Content refresh (`seo-refresh`)

- **Why:** this skill finds pages that are losing traffic or are out of date and rewrites them to win it back.
- **When:** monthly, after the monthly report.
- **How to run:** say "Which pages should I refresh?" or run `seo-pilot refresh` (needs Search Console).
- **What you get:** a list of decaying pages with clicks lost and the likely cause, then a rewritten page for each one you pick.
- **What to look at next:** pages where rankings fell: refresh those first; pages where demand fell may just be seasonal.

Full instructions: [skills/seo-refresh/SKILL.md](../skills/seo-refresh/SKILL.md)

## Internal linking (`seo-internal-links`)

- **Why:** this skill adds links between your own pages to help pages that are close to page one (positions 5-20) move up, and rescues pages nobody links to.
- **When:** monthly, and after publishing new content.
- **How to run:** say "Suggest internal links" or run `seo-pilot internal-links` (needs Search Console).
- **What you get:** a list of source page, target page, anchor text and the exact sentence to link, plus orphan pages.
- **What to look at next:** approve the suggestions you like (mark approved = yes); Claude adds only approved links.

Full instructions: [skills/seo-internal-links/SKILL.md](../skills/seo-internal-links/SKILL.md)

## External links and backlinks (`seo-external-links`)

- **Why:** this skill checks links from your site to others (broken, spammy, missing labels) and helps you earn good links from other sites honestly.
- **When:** every 1-3 months.
- **How to run:** say "Check my backlinks and outbound links" or run `seo-pilot external-links`.
- **What you get:** an outbound link audit, your backlink profile (free Bing data), and an outreach tracker sheet.
- **What to look at next:** fix broken and spammy outbound links first; then work the outreach tracker a few prospects a week.

Full instructions: [skills/seo-external-links/SKILL.md](../skills/seo-external-links/SKILL.md)

## SEO A/B testing (`seo-ab-test`)

- **Why:** many SEO changes are guesses. A test shows whether a change (e.g. new title format) actually brought more clicks, so you roll out winners and undo losers.
- **When:** before changing a template used by many pages (product, category, location, blog posts), or to check a one-off change.
- **How to run:** say "Set up an SEO test for new product titles", then follow the 4 steps below. Commands: `seo-pilot abtest plan|start|analyze --name <test>`.
- **What you get:** a groups sheet (which pages to change), then a result sheet: expected clicks without the change, actual clicks, the effect with a 95% range, and the verdict.
- **What to look at next:** the verdict. **Positive:** roll out to all similar pages. **Negative:** undo it. **Inconclusive:** run longer (max 6 weeks) or test a bolder change.

Full instructions: [skills/seo-ab-test/SKILL.md](../skills/seo-ab-test/SKILL.md)

## Reports (`seo-report`)

- **Why:** this skill shows how your site is doing in Google every week and month: clicks, searches, top pages, what went up or down, and visits from AI assistants.
- **When:** automatically every Monday (weekly) and on the 1st (monthly) once scheduled; or any time you ask.
- **How to run:** say "Give me my weekly report" or run `seo-pilot report weekly` (or `monthly`).
- **What you get:** Summary, Queries, Pages, Gainers-Losers, New-Lost Keywords, GA4 and AI traffic tabs in Sheets and Excel, plus a short written summary.
- **What to look at next:** the Summary (is the trend up or down vs last period and last year?) and the biggest losers (fix those first with the suggested skill).

Full instructions: [skills/seo-report/SKILL.md](../skills/seo-report/SKILL.md)

## Monitor and alerts (`seo-monitor`)

- **Why:** this skill watches your site every week and warns you when something breaks: ranking drops, pages dropped from Google, new errors, lost links, slower pages, broken schema.
- **When:** automatically every Monday once scheduled; or after any big site change.
- **How to run:** say "Check for SEO problems" or run `seo-pilot monitor`. The first run saves a baseline.
- **What you get:** an Alerts tab (and an email if set up) with severity, page and what to do.
- **What to look at next:** critical alerts first (deindexed pages, server errors) the same day; high ones this week.

Full instructions: [skills/seo-monitor/SKILL.md](../skills/seo-monitor/SKILL.md)

## Feedback and updates (`seo-feedback`)

- **Why:** this skill lets anyone ask for a missing feature or report a new Google update, so seo-pilot keeps improving.
- **When:** whenever seo-pilot can't do something you need, something breaks, or Google changes something.
- **How to run:** say "seo-pilot should also do X" or run `seo-pilot feedback feature --title "..." --summary "..."`.
- **What you get:** a prefilled GitHub issue link; you check it and press Submit.
- **What to look at next:** nothing else: the maintainers see it in the repo's Issues.

Full instructions: [skills/seo-feedback/SKILL.md](../skills/seo-feedback/SKILL.md)
