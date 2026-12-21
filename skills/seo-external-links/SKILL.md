---
name: seo-external-links
description: External links and backlinks. Audits outbound links (broken, spammy, missing rel tags, links to competitors), builds a free backlink profile from Bing Webmaster Tools, finds prospects (unlinked mentions, broken-link building, competitor gaps) and keeps an outreach tracker sheet. Use for "backlinks", "link building", "outbound links", "outreach".
---

# External links and backlinks

## In plain words
- **Why:** this skill checks links from your site to others (broken, spammy, missing labels) and helps you earn good links from other sites honestly.
- **When:** every 1-3 months.
- **How to run:** say "Check my backlinks and outbound links" or run `seo-pilot external-links`.
- **What you get:** an outbound link audit, your backlink profile (free Bing data), and an outreach tracker sheet.
- **What to look at next:** fix broken and spammy outbound links first; then work the outreach tracker a few prospects a week.

## When to use
- Checking outbound link hygiene, reviewing the backlink profile, or planning link building.

## Inputs
- Config (`competitors`, `business_name`).
- Secret `BING_WEBMASTER_API_KEY` (free) for the backlink profile.
- Optional `--prospects prospects.csv` to load or update the outreach tracker.
- Optional: a Search Console **Links** export (CSV) from the user; optional paid backlink data only under the spend cap.

## Steps
1. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot external-links`.
2. **Outbound audit**: list the problems by action (remove spam, fix broken, add `rel="sponsored"` / `rel="ugc"`, replace competitor links).
3. **Backlink profile**: referring domains, anchors and spam risks. Flag over-optimised anchors (exact-match money keywords above ~10%).
4. **Prospecting**:
   - Unlinked mentions: search the web for `"<brand>" -site:<domain>` and recent mentions; pass the URLs to
     `external_links.unlinked_mentions` to keep only pages without a link.
   - Broken-link building: find resource pages in the niche (`"<topic>" resources`, `"useful links"`), crawl them,
     run the outbound audit on them, and keep dead links you have a good replacement for.
   - Competitor gaps: domains linking to 2+ competitors but not to you (`link_gap`), using whatever link data is available.
5. Write prospects to a CSV with the tracker columns and rerun with `--prospects` so the **Outreach tracker** tab is updated.
6. Draft outreach emails from `references/outreach.md` on request. Never send email without the user's approval.

## Output (Sheets tabs prefixed `Ext `, plus Excel)
| Tab | Contents |
|---|---|
| Outbound audit | source page, external URL, anchor, rel, status, problems, action |
| Referring domains | domain, links, target pages, spam risk |
| Anchors | anchor text, links, share |
| Outreach tracker | prospect URL, domain, type, contact, our target URL, pitch angle, status, dates, reply, live link, notes |

## Quality checklist
- [ ] No buying links, link exchanges at scale or PBNs suggested (these break Google's spam policies).
- [ ] Every prospect has a real reason to link (mention, dead link, resource fit).
- [ ] Data source and its limits are stated (Bing sees a subset of the web).

## Missing data
- No Bing key: the profile tab says so; outbound audit and prospecting still run.
- Free data covers part of the link graph only. Say this instead of presenting it as complete.
