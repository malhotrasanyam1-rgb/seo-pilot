---
name: seo-ab-test
description: SEO A/B testing. Plans and measures tests of titles, meta descriptions, content, internal links or schema using Search Console data: split-URL tests (control vs variant page groups) or time-based tests, with a minimum duration, a causal-impact style estimate with a 95% range, and a clear roll-out or roll-back decision. Use for "SEO test", "A/B test titles", "did my change work", "measure an SEO change".
---

# SEO A/B testing

## In plain words
- **Why:** many SEO changes are guesses. A test shows whether a change (e.g. new title format) actually brought more clicks, so you roll out winners and undo losers.
- **When:** before changing a template used by many pages (product, category, location, blog posts), or to check a one-off change.
- **How to run:** say "Set up an SEO test for new product titles", then follow the 4 steps below. Commands: `seo-pilot abtest plan|start|analyze --name <test>`.
- **What you get:** a groups sheet (which pages to change), then a result sheet: expected clicks without the change, actual clicks, the effect with a 95% range, and the verdict.
- **What to look at next:** the verdict. **Positive:** roll out to all similar pages. **Negative:** undo it. **Inconclusive:** run longer (max 6 weeks) or test a bolder change.

## How it works
Search results can't be split by visitor like a normal A/B test (Google sees one version of each URL), so SEO tests split **pages**:
- **Split-URL test (recommended):** take 20+ similar pages (same template), split them into **control** (unchanged) and **variant** (changed), balanced by traffic. Both groups face the same seasons, Google updates and demand, so the difference between them is the effect.
- **Time-based test:** change one page or all pages and compare after vs before. Simpler but weaker: anything else that changed at the same time (a Google update, a holiday) gets mixed in.
- **Analysis ("causal impact lite"):** using 4-8 weeks *before* the change, learn how variant clicks move with control clicks; predict what the variant would have done *without* the change; compare with what it actually did. The 95% range shows how sure we are: if it's entirely above zero, it worked.

## Steps
1. **Plan:** list similar page URLs in `pages.txt` (aim 20+; each group should get 30+ clicks a day combined for small effects to show). Decide ONE change and write down what you expect (e.g. "+10% clicks from adding the price to titles").
   Run `seo-pilot abtest plan --name price-titles --pages pages.txt` (or `--design time` for a single page).
2. **Change:** edit only the **variant** pages, all on the same day. Don't touch control pages or make other changes to these pages during the test. Request indexing for changed pages (Search Console URL Inspection) or use `seo-pilot indexnow`.
3. **Start the clock:** `seo-pilot abtest start --name price-titles --date YYYY-MM-DD` (the day the change went live).
4. **Wait** at least 21 days (Google needs to recrawl, and you need full weeks), then run
   `seo-pilot abtest analyze --name price-titles` (Search Console data lags 2-3 days). Use `--metric impressions` to test ranking effects; clicks (default) include CTR effects.
5. **Decide:** follow the verdict. Record the result (what changed, dates, effect) so the team learns; roll out winners with `seo-refresh` or your CMS.

## What to observe
- **Clicks** (main metric) and **impressions** (rankings/visibility); CTR and average position help explain why.
- The **Daily** tab: actual vs expected lines should overlap before the change and separate after it if it worked.
- Warnings: too few days, too few pages, low traffic, or no control group.
- External events during the test (Google core updates in `seo-expert/references/google-updates.md`, sales, outages).

## Output (Sheets tabs prefixed `Test <name> `, plus Excel)
Groups (plan); Result (design, pre/post days, actual, expected, effect, 95% range, lift %, verdict); Daily (actual vs expected per day).

## Quality checklist
- [ ] One change per test; groups balanced; changes made on one day.
- [ ] At least 21 days after and 28 days before.
- [ ] Verdict stated with its range, not just the point estimate.

## Missing data
- Search Console not connected: tests can't be measured; run `seo-setup` first.
- Fewer than 10 pages per group: run it, but treat results as a hint.
