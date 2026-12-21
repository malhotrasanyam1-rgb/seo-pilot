---
name: seo-internal-links
description: Internal link suggestions driven by Search Console. Finds pages ranking 5-20, other pages that already mention their queries, orphans, and proposes source page, target, varied anchor and the exact sentence; adds links only after approval. Use for "internal linking", "orphan pages", "help this page rank higher".
---

# Internal linking

## In plain words
- **Why:** this skill adds links between your own pages to help pages that are close to page one (positions 5-20) move up, and rescues pages nobody links to.
- **When:** monthly, and after publishing new content.
- **How to run:** say "Suggest internal links" or run `seo-pilot internal-links` (needs Search Console).
- **What you get:** a list of source page, target page, anchor text and the exact sentence to link, plus orphan pages.
- **What to look at next:** approve the suggestions you like (mark approved = yes); Claude adds only approved links.

## When to use
- Pages sit on positions 5-20 (striking distance) and need a push.
- After the audit finds orphans or deep pages, or after publishing a new article.

## How suggestions are chosen
1. **Targets**: pages with queries at average position 5-20 and 20+ impressions (90 days). Orphans and weakly linked pages go first.
2. **Sources**: other pages on the site, most topically related first (TF-IDF), that do **not** already link to the target.
3. **Sentence**: a sentence in the source that already contains the target query (exact, or all its words close together). No new text is invented.
4. **Anchor**: the matched words, varied per target (no repeated anchor to the same target). At most 5 new links per target and 3 per source page.

## Inputs
- Config with `gsc_property`. Optional `--max-pages` for the crawl (default 500).

## Steps
1. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot internal-links`.
2. Review the top 20 suggestions; remove any that read awkwardly or point users away from a conversion path.
3. Show the user the list (source, target, anchor, sentence) and ask them to approve: they can mark `approved = yes` in the sheet or say which rows in chat.
4. **Only after approval**, apply:
   - Site in this repo (Markdown/MDX/HTML): edit the source file, wrap the anchor in the sentence with a link
     (`apply_link` in `scripts/seo_pilot/internal_links.py` does exactly this), and commit on a branch.
   - CMS: give the user the exact edits, or use a CMS connector if one is connected and they agree.
5. For orphans with no natural sentence anywhere, suggest adding them to a hub page or the navigation.

## Output (Sheets tabs prefixed `Links `, plus Excel)
- **Link suggestions**: source page, target page, anchor, sentence, target query, position, impressions, relevance, target inbound links, approved.
- **Orphans**: pages with no internal links in.

## Quality checklist
- [ ] Anchors are descriptive and varied, never "click here".
- [ ] No link added without approval.
- [ ] Links point at final 200 URLs (not redirects).
- [ ] No more than 3 new links per source page in one pass.

## Missing data
- No Search Console: fall back to orphans + topical relevance only, and say so.
- No sentence mentions the query: the target appears in Orphans or is skipped; suggest new copy only if the user asks.
