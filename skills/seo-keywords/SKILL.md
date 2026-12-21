---
name: seo-keywords
description: Keyword research and clustering by SERP overlap, meaning and search intent, scaling to thousands of keywords. Produces a cluster sheet with primary keyword, intent, target page and priority. Use for "keyword research", "cluster keywords", "group these keywords", "which page should target this".
---

# Keywords and clustering

## In plain words
- **Why:** this skill groups the searches people make into topics so each page targets one clear topic and you know which topics matter most.
- **When:** when planning content, and every quarter.
- **How to run:** say "Group my keywords" (uses your Search Console searches) or give a CSV: `seo-pilot keywords --input keywords.csv`.
- **What you get:** a Clusters sheet: main keyword, search intent, the page that should target it (or NEW PAGE), and a priority score.
- **What to look at next:** the top 10 clusters by priority: improve the target page or create the NEW PAGE ones with `seo-write`.

## How clustering works
1. **Intent** per keyword: transactional, commercial, informational, navigational (rules + brand terms). Keywords with different explicit intents never share a cluster (commercial and transactional may).
2. **SERP overlap** (when SERP data exists): two keywords join when their Google top 10 share **4+ URLs**. When both have SERP data, Google's view decides.
3. **Meaning**: TF-IDF similarity of the keyword text (no paid model needed) when SERP data is missing.
4. Candidate pairs come from inverted indexes on shared words and shared URLs, so 10,000+ keywords cluster in seconds.
5. Primary keyword = highest demand (volume or impressions) in the cluster.
6. Target page = the page already ranking for most of the cluster, else the closest existing page, else **NEW PAGE**.
7. Priority = demand x intent weight x striking-distance bonus (best position 4-20) / difficulty.

## When to use
- Building or expanding content plans, before `seo-topical-map` and `seo-write`.
- The user supplies a keyword list, or wants to cluster their own Search Console queries.

## Inputs
- Either a CSV (`--input`) with column `keyword` (optional `volume`, `difficulty`, `position`, `page`, `serp` as `url1|url2|...`),
- or nothing: the command pulls 90 days of Search Console queries (`--min-impressions`, default 20).
- Optional `--serp N`: fetch top-10 SERPs for the first N keywords via DataForSEO, only if the user set a monthly cap.

## Steps
1. Ask whether to use Search Console queries, a list the user provides, or both. For new topics, generate seed keywords
   with web research (People Also Ask, related searches, competitor headings) and save them to a CSV.
2. Before any paid SERP fetch, state the estimated cost (about $0.002 per keyword) and the remaining monthly cap; proceed only if the user agrees.
3. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot keywords [--input kws.csv] [--serp 200]`.
4. Review the top 20 clusters. Fix obvious mistakes (e.g. split a cluster that mixes two products) and explain changes.
5. Summarise: number of clusters, top 10 by priority, which need new pages, which map to existing pages.

## Output (Sheets tabs prefixed `KW `, plus Excel; also `.seo-pilot/clusters.json` for the topical map)
- **Clusters**: cluster id, primary keyword, intent, keyword count, total demand, best position, target page, source, priority, supporting keywords.
- **Keywords**: every keyword with its cluster, intent and primary flag.

## Quality checklist
- [ ] One target page per cluster; no two clusters target the same page unless intended.
- [ ] Clusters marked NEW PAGE are real gaps, not existing pages with a different URL.
- [ ] Paid spend stayed under the cap.

## Missing data
- No volumes: demand falls back to impressions; for brand-new topics, say demand is unknown.
- No SERP data: clustering uses meaning + intent only; say so.
