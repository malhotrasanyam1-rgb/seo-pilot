---
name: seo-write
description: Write an SEO article that aims for the top 5. The user supplies the target keyword and the top 5 ranking URLs; one web research pass; analyse headings, topics, entities, depth, FAQs and schema; outline, draft at the target word count, then run every writing guardrail and rewrite until all pass. Delivers article, title, meta, slug, schema, link list and guardrail scorecard. Use for "write an article", "write a blog post", "content brief", "write a page to rank for".
---

# Writer

## In plain words
- **Why:** this skill writes a page or article designed to compete with the current top 5, and checks it against every quality and SEO rule before you get it.
- **When:** whenever you need a new page or article (one a week is a great rhythm).
- **How to run:** say "Write an article for <keyword>. Here are the top 5 URLs: ...". You give the top 5; Claude does one research pass, outlines, drafts and checks.
- **What you get:** the article, title, meta description, URL slug, schema code, link list and a pass/fail scorecard.
- **What to look at next:** the scorecard: anything waiting on you (real author bio, first-hand photos or data) must be added before publishing.

## Inputs (ask once for anything missing)
| Input | Required |
|---|---|
| Target keyword | yes |
| Top 5 URLs currently ranking (user supplies them) | yes |
| Target word count | yes (suggest the top-5 median +10-20% if the user is unsure) |
| Author (from config; must be a real person) | yes |
| Search intent / format (guide, how-to, comparison, service page...) | inferred from the top 5, confirm |
| First-hand material: tests, photos, data, client examples, quotes | strongly recommended; ask for it |
| YMYL reviewer (health, money, legal, safety) | required when the topic is YMYL |

Read `references/guardrails.md` before drafting. It is the full rule set and the reason behind each rule.

## Steps
1. **Profile**: load the site profile (voice, audience, authors, competitors, money pages) from the config.
2. **Analyse the top 5**: fetch each URL (`scripts/seo_pilot/crawler.py` `fetch_page`). Record for each:
   H1/H2/H3 outline, word count, topics and named entities covered, questions answered, FAQs, tables/lists,
   media, schema types, freshness date, and what each one is missing or gets wrong.
3. **One web research pass**: one round of searches for current facts, statistics (primary sources with dates),
   People Also Ask questions and anything that changed recently. Keep a source list with URLs and dates.
   Do not run more research rounds unless a guardrail fails for lack of a source.
4. **Brief and outline**: intent, angle, the **information gain** (what we add that the top 5 lack), H2/H3 outline
   with question-style H2s where natural, FAQ list, planned internal links (3-5 per 1000 words, pick targets from
   the site's pages and money pages, varied anchors), 2-4 authoritative external sources (never competitors),
   planned tables/lists. Show the outline to the user if they want to review it; otherwise continue.
5. **Draft** in Markdown at the target word count:
   - one H1; keyword in the first 100 words; answer-first: under each question H2, a direct **40-60 word** answer, then detail
   - short paragraphs (2-4 sentences), lists and tables where they help, specific named entities, about grade 8 reading level
   - first-hand experience in the author's voice using only material the user provided; never invent tests, clients or quotes
   - every statistic linked to its primary source with the year
   - brand voice from the profile; none of the banned filler phrases
6. **Metadata**: title (<= 60 chars, keyword near the start), meta description (140-160 chars), slug (short, lowercase, hyphens),
   Article/BlogPosting JSON-LD with author Person, datePublished, dateModified, publisher `@id`, image, headline = H1.
7. **Guardrails loop**: save `article.md` and `brief.json` (fields of `guardrails.Brief`, including the top-5 texts and
   headings, competitor domains, schema, and HTTP status of every link you checked), then run
   `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot guardrails --article article.md --brief brief.json`.
   Fix every FAIL and rerun until all pass (max 5 rounds). Some checks need human input (author bio, first-hand
   experience, YMYL reviewer): if they cannot pass, stop and ask the user rather than inventing it.
8. **Deliver** (and with `--publish`, the scorecard goes to Sheets + Excel):
   - the article (Markdown, or the site's format if it lives in this repo, on a branch)
   - title, meta description, slug
   - JSON-LD
   - link list: internal (anchor -> URL) and external (anchor -> source, why it is authoritative)
   - guardrail scorecard (all PASS, or what is waiting on the user)
   - the honest note: *passing every guardrail improves the odds; nobody can guarantee a top-5 position.*

## Quality checklist
- [ ] Every guardrail passes or is explicitly waiting on the user.
- [ ] Nothing fabricated: no invented experience, statistics, quotes, reviews or people.
- [ ] No copied phrasing from the top 5 (5-word shingle overlap < 5%).
- [ ] Intent and format match what ranks.

## Missing data
- Fewer than 5 URLs: work with what was given and note it; do not scrape search results without saying so.
- A top-5 URL blocks fetching: analyse the others and record which one failed.
- No author: stop before delivery and ask; E-E-A-T requires a real named author.
