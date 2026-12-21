---
name: seo-topical-map
description: Build a topical map of pillars and clusters, measure topical coverage percent against competitors, and list missing pages. Use for "topical authority", "topical map", "content gaps", "what pages are we missing".
---

# Topical map

## When to use
- After `seo-keywords` has produced clusters (`.seo-pilot/clusters.json`).
- Planning a content calendar or proving where competitors cover more ground.

## Inputs
- `.seo-pilot/clusters.json` (from `seo-keywords`), or `--clusters` path.
- Competitors from config or `--competitor domain.com` (up to 5). `--max-pages` per site (default 200).

## Steps
1. If there are no clusters yet, run `seo-keywords` first (include competitor-informed seed keywords so gaps can show up).
2. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot topical`.
   It assigns pillars (the highest-demand cluster in each related group), crawls your site and competitors politely,
   and checks which clusters each site has a matching page for.
3. Review the result:
   - coverage % for you and each competitor
   - pillars with the biggest gaps
   - **Missing pages** ranked by how many competitors cover them
4. Propose the hub-and-spoke structure: each pillar page links to its cluster pages and back.
5. Hand the top missing pages to `seo-write` (one at a time, with the top 5 URLs for each).

## Output (Sheets tabs prefixed `Topics `, plus Excel)
| Tab | Contents |
|---|---|
| Coverage | coverage % per site |
| Topical map | cluster, topic, pillar, covered yes/no, our page, competitors covering, action |
| Missing pages | pillar, page to create, competitors covering, where to link from |

## Quality checklist
- [ ] Coverage is a match on page topics, not a promise of rankings; say so.
- [ ] Missing pages do not duplicate an existing page (check before recommending).

## Missing data
- A competitor blocks crawling: report it and exclude it from coverage.
- Fewer than 10 clusters: the map is thin; suggest broadening keyword research first.
