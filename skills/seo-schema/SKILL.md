---
name: seo-schema
description: Check structured data (JSON-LD) quality per page type and produce corrected markup. Detects home, page, post/article, service, organization/company, local business, product, FAQ, event and more; checks the right type, required and recommended fields, match with visible content, and rich-result eligibility. Use for "check my schema", "structured data", "rich results", "JSON-LD".
---

# Schema quality

## In plain words
- **Why:** this skill checks the hidden structured data (schema) that tells Google what your business and pages are, and gives you corrected code to paste.
- **When:** after the audit, when adding new page types, and when Search Console reports schema errors.
- **How to run:** say "Check my schema on these pages: ..." or run `seo-pilot schema --url <page>`.
- **What you get:** a score per page with what's wrong, and ready-to-paste JSON-LD code.
- **What to look at next:** pages scoring under 70; fill in any TODO values, paste the code, then test it in Google's Rich Results Test.

## When to use
- The user asks about schema, rich results or structured data errors.
- After `seo-audit` shows low schema scores, or before publishing a new page.

## Inputs
- Config (business name, type, country, authors are used to fill corrected markup).
- URLs: one or more `--url`. Default is the home page. For a full site, use the Schema tab from `seo-audit`.

## Steps
1. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot schema --url <url> [--url <url> ...]`.
2. For each page, read: detected page type, types found, score (0-100), rich-result eligibility, findings.
3. If the page type was detected wrongly (e.g. a service page under /blog/), say so and judge it as the right type.
4. Review the **Corrected JSON-LD** tab. It keeps existing values, fills what the page and config prove, and marks
   anything unknown as `TODO`. Ask the user for the TODO values; never invent prices, ratings, addresses, dates or people.
5. Deliver the final JSON-LD per page and where to place it (one `<script type="application/ld+json">` in `<head>`).
6. Tell the user to confirm with Google's Rich Results Test and the Schema Markup Validator after publishing.

## Expected types by page type
See `references/schema-types.md` for required/recommended fields, Google rich-result status and sources.

| Page type | Expected |
|---|---|
| Home | Organization or LocalBusiness + WebSite |
| About / Contact | Organization or LocalBusiness (+ WebPage) |
| Service | Service (provider = your Organization) + BreadcrumbList |
| Blog post / article | Article, BlogPosting or NewsArticle + BreadcrumbList |
| Product | Product with Offer + BreadcrumbList |
| Category | CollectionPage + BreadcrumbList |
| Location | LocalBusiness (or a subtype such as Plumber, Dentist) |
| Author | ProfilePage with Person |
| FAQ | FAQPage (no Google rich result since May 2026; still useful for other engines and AI assistants) |
| Event / Job / Recipe | Event / JobPosting / Recipe |

## Output (Sheets tabs prefixed `Schema `, plus Excel)
- **Schema scores**: URL, page type, types found, score, rich-result eligibility, findings.
- **Corrected JSON-LD**: ready-to-paste markup per URL.

## Quality checklist
- [ ] Markup describes only what is visible on the page.
- [ ] No TODO left in delivered markup.
- [ ] Dates are ISO 8601; author is a Person with name and url; publisher references the Organization `@id`.
- [ ] Deprecated types (HowTo, SpecialAnnouncement, ClaimReview...) are flagged, not added.

## Missing data
- Page blocks the crawler or fails: report the status and skip scoring.
- Values the page does not show (price, hours, address): ask, or leave the field out. Never guess.
