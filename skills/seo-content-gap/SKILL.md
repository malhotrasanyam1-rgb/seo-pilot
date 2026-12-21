---
name: seo-content-gap
description: Content gap analysis. Finds topics, searches, questions and named entities that searchers and competitors cover but your site doesn't, using Search Console queries with no matching page, competitor pages and People Also Ask questions, and ranks what to write or add first. Use for "content gaps", "what should I write next", "what are competitors covering that I'm not".
---

# Content gap analysis

## In plain words
- **Why:** the fastest new traffic usually comes from (1) searches Google already shows you for but you have no proper page, and (2) questions your competitors answer and you don't.
- **When:** before planning content each month or quarter, and after `seo-keywords` / `seo-topical-map`.
- **How to run:** say "Find my content gaps against rival1.com and rival2.com", or run `seo-pilot content-gap --competitor rival1.com --competitor rival2.com --questions questions.txt`.
- **What you get:** a **Priorities** tab: each gap, where it came from, the evidence and what to do (new page, new section, or a direct answer), highest priority first.
- **What to look at next:** take the top 5 rows. Answer questions inside existing pages; give bigger topics their own page with `seo-write`.

## How it works
1. **Search Console gaps:** queries with 20+ impressions where your best position is worse than 20, or where the ranking page's title and headings barely match the query (no page really targets it).
2. **Competitor gaps:** crawls a sample of each competitor and lists question headings, named entities (products, standards, places, brands) and topic terms that appear on 2+ competitor sites but nowhere on yours.
3. **People Also Ask / customer questions:** you supply questions (from Google's "People also ask", sales calls, support emails, forums); each is matched against your pages as answered, partly answered or not answered.
4. **Prioritise:** Search Console gaps weighted by impressions; competitor questions by how many competitors cover them; unanswered questions next.

## Steps
1. Gather questions: run a web search for the main topics and copy the "People also ask" questions, and ask the user for real customer questions. Save one per line in `questions.txt`.
2. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot content-gap --competitor a.com --competitor b.com --questions questions.txt`
   (`--no-google` if Search Console isn't connected yet).
3. Review the top 20 priorities; remove off-topic items (things the business doesn't do).
4. For each kept gap, say whether it becomes: a new page (`seo-write`), a new section in an existing page (`seo-refresh`), or an FAQ answer.
5. Feed new pages into the topical map so they get internal links (`seo-internal-links`).

## Output (Sheets tabs prefixed `Gap `, plus Excel)
Priorities, Search Console gaps, Competitor questions, Missing entities, Missing topic terms, Unanswered questions.

## Quality checklist
- [ ] Every recommended page serves a real search intent the business can satisfy.
- [ ] No near-duplicate pages created for small query variations (that's scaled content, which Google penalises).
- [ ] Questions are answered where users expect them (often inside existing pages).

## Missing data
- No Search Console: competitor and question gaps still work.
- No competitors: Search Console and question gaps still work.
