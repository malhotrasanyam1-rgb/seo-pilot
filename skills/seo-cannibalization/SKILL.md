---
name: seo-cannibalization
description: Find keyword cannibalization in Search Console data, pick the winner page and recommend merge, redirect, canonical or re-angle, with ongoing monitoring. Use for "cannibalization", "two pages ranking for the same keyword", "pages competing", or rankings that flip between URLs.
---

# Cannibalization

## In plain words
- **Why:** this skill finds searches where two or more of your own pages compete, so neither ranks well, and tells you which page should win and what to do with the other.
- **When:** monthly, or when a page's ranking keeps jumping between URLs.
- **How to run:** say "Are any of my pages competing?" or run `seo-pilot cannibalization` (needs Search Console).
- **What you get:** a list of conflicts with the winner page and the fix (merge, redirect, canonical or re-angle), grouped by page pair.
- **What to look at next:** the By page pair tab: fix the top 3 pairs, then check again next month.

## Rule
Last **90 days** of Search Console query + page data. A query is flagged when:
1. it has **100+ impressions**, and
2. **two or more pages** each take **at least 15%** of its impressions, and
3. those pages sit at an **average position of 4 or worse** (a page already in the top 3 is not a problem to fix).

## When to use
- The user asks about cannibalization or competing pages.
- A query in the weekly report swaps between URLs or stalls on page 1-2.
- Monthly, as a standing check (the command keeps a snapshot and reports new and resolved conflicts).

## Inputs
- Config with `gsc_property` and `money_pages` (money pages win ties).
- Optional `--min-impressions` (default 100).

## Steps
1. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot cannibalization`.
2. Read **By page pair** first: most conflicts come from a few page pairs.
3. For the top 5 pairs, fetch both pages and judge intent:
   - Same intent and the competing page adds little: **merge** unique parts into the winner, **301** the other, update internal links.
   - Near-duplicates that must both stay live (e.g. filtered product lists): **rel=canonical** to the winner.
   - Different intents that both target the query: **re-angle** the competing page (new title/H1/primary keyword) and point internal links for this query at the winner.
   - A blog post outranking the money page: strengthen the money page, link from the post with the query as anchor, de-optimise the post's title.
4. Write the plan: pair, winner, action, exact title/H1/redirect changes, internal link changes.
5. Never redirect a page that earns links or conversions without telling the user first.

## Output (Sheets tabs prefixed `Cannibal `, plus Excel)
| Tab | Contents |
|---|---|
| Cannibalization | query, total impressions, winner page/clicks/position/share, competing page/clicks/position/share, severity 1-5, fix |
| By page pair | winner, competing page, number of queries, impressions, top queries, fix |
| Changes since last run | new and resolved conflicts |

The winner is the money page if one is involved, otherwise the page with the most clicks, then impressions, then best position.

## Quality checklist
- [ ] Each recommendation names the winner and what happens to the other URL.
- [ ] Redirect targets are 200 pages; no chains created.
- [ ] Brand queries and pages that are meant to share a query (home + about) are not "fixed" blindly.

## Missing data
- Fewer than 90 days of data: run anyway and say the window is shorter.
- No conflicts found: say so, and show the closest near-misses if the user wants (lower `--min-impressions`).
