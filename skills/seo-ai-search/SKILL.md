---
name: seo-ai-search
description: Get cited by AI search. Checks whether AI crawlers can reach the site (ChatGPT, Perplexity, Claude, Copilot/Bing, Google AI Overviews and AI Mode), scores pages for citation readiness, and sets up a prompt tracker for AI mentions. Use for "AI Overviews", "AI Mode", "ChatGPT citations", "Perplexity", "GEO", "AEO", "LLM visibility", "show up in AI answers".
---

# AI search visibility

## In plain words
- **Why:** this skill makes sure AI assistants (Google AI Overviews and AI Mode, ChatGPT, Perplexity, Claude, Copilot) can read your pages and are likely to quote them.
- **When:** after the first audit, then every 1-3 months.
- **How to run:** say "Can AI assistants cite my site?" or run `seo-pilot ai-search --prompts prompts.txt`.
- **What you get:** which AI crawlers can reach you, a readiness score per page with fixes, and a prompt tracker to fill monthly.
- **What to look at next:** any blocked answer crawler (unblock it if you want citations) and pages scoring under 70.

Read `references/ai-search.md` first (dated guidance and crawler list). It separates Google's official statements from general practice.

## When to use
- The user wants to appear or be cited in AI answers, or AI referral traffic changed.
- After `seo-audit`, as part of Stage 2 in `seo-start`.

## Inputs
- Config (site, money pages). Optional `--url` pages and `--prompts prompts.txt` (one real customer question per line).

## Steps
1. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot ai-search [--url ...] [--prompts prompts.txt]`.
2. **AI bot access**: any "answers" crawler blocked means that assistant cannot cite those pages. Explain the
   difference between answer crawlers and training crawlers and let the user choose; never change robots.txt without approval.
3. **Google**: confirm pages are indexed, snippets allowed (no `nosnippet`), and the site is not opted out with the
   Search Console "Search generative AI" control. Point to the Search Console generative AI report for impressions,
   clicks and AI impression share. Do not recommend `llms.txt` or special AI markup for Google: Google says it ignores them.
4. **Bing**: confirm the site is verified in Bing Webmaster Tools with a sitemap and IndexNow (Copilot and several assistants rely on Bing).
5. **Page readiness**: for each failing check, give the exact fix on that page (answer-first paragraph, question headings,
   sourced dated facts, visible author and date, lists/tables, short paragraphs, server-rendered text).
   Use `seo-write`/`seo-refresh` to rewrite pages that score under 70.
6. **Prompt tracker**: if the user gave no prompts, draft 20-30 from Search Console queries and customer questions, confirm them,
   then rerun with `--prompts`. Explain how to check each prompt monthly in each assistant and fill in the sheet.
   Use web search to check what sources assistants cite for a few prompts when possible.
7. **Off-site**: list genuine ways to be mentioned where assistants look (reviews, industry lists, forums, video, press),
   never manufactured mentions.

## Output (Sheets tabs prefixed `AI `, plus Excel)
| Tab | Contents |
|---|---|
| AI bot access | user agent, used for, role, blocked paths, advice |
| Page readiness | URL, score, failed checks |
| Readiness checks | every check per URL with fix |
| Prompt tracker | prompt x assistant grid to fill monthly |

## Quality checklist
- [ ] Every recommendation is supported by a dated source or stated as general practice.
- [ ] No promises of citations; assistants change often.
- [ ] Robots.txt changes only with approval.

## Missing data
- No prompts: draft them and ask for confirmation.
- Site blocks our crawler: say so; readiness cannot be scored for those pages.
