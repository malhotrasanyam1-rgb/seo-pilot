# Getting started: step by step

No SEO experience needed. Follow the steps in order; each one says what to type to Claude.

## Step 0. Install (2 minutes)
Using the terminal, or don't have Claude Code yet? Follow the [terminal guide](terminal.md) first.
In Claude Code (desktop, terminal or claude.ai/code):
```
/plugin marketplace add malhotrasanyam1-rgb/seo-pilot
/plugin install seo-pilot@seo-pilot
```

## Step 1. Run the guide (5 minutes)
Type **`/seo-pilot:start`** and give your website address.
**Why:** you get a free check of your site and a plan in plain words before connecting anything.
**What you get:** a health score, the top 3 fixes and a numbered action plan (`reports/action-plan.md` and Excel).
**Next:** do step 1 of the plan with the guide's help. Type `/seo-pilot:next` any time to see where you are.

## Step 2. Connect Google (15 minutes, once)
Say: **"Set up seo-pilot"**. Claude walks you through [Google setup](google-setup.md):
create a Google "robot" account, add it to Search Console, GA4 and a Google Sheet, and save its key as a secret.
You never paste keys into the chat.

## Step 3. Find and fix problems (30-60 minutes)
**Why:** problems like broken links, missing titles or blocked pages stop Google from showing you. Fix them before writing new content.
- **"Audit my site"**: problems ranked by how much they matter and how hard they are to fix.
- **"Check my schema"**: structured data per page, with corrected code to paste.
- **"Can AI assistants cite my site?"**: checks ChatGPT, Perplexity, Copilot and Google AI access and page readiness.

## Step 4. Know what people search (30 minutes)
**Why:** each page should target what real people type into Google.
- **"What content am I missing?"**: content gaps from Search Console, competitors and People Also Ask questions.
- **"Audit my competitors"**: see side by side where competitors beat you.
- **"Group my keywords"**: your Search Console searches grouped by topic and intent, each mapped to a page.
- **"What pages am I missing?"**: a topical map vs your competitors.
- **"Are any of my pages competing?"**: cannibalization check with fixes.

## Step 5. Create the best answers (weekly)
- **"Write an article for <keyword>. Here are the top 5 URLs: ..."**: researched, written and checked against every guardrail.
- **"Which old pages should I refresh?"**: decaying pages and rewrites.

## Step 6. Connect and earn trust (monthly)
- **"Suggest internal links"**: exact sentences and anchors; added only after you approve.
- **"Check my backlinks and outbound links"**: clean-up list and honest link-building prospects.

## Step 7. Test and let it run by itself
- **"Set up an SEO test for my titles"**: prove a change works on some pages before rolling it out to all.
Turn on [scheduled runs](scheduling.md): a weekly report and alerts every Monday, a monthly report on the 1st.

## Any time
- **"What should I do next?"**: `seo-start` continues from where you left off.
- **"Why did my traffic drop?"** or **"What changed in the latest Google update?"**: `seo-expert` checks the latest updates first.
- **"seo-pilot can't do X"**: `seo-feedback` drafts a request to the maintainers.

## Free or paid?
Everything above works with free Google and Bing data. If you want keyword volumes for new topics, competitor backlinks
or daily rank tracking, see the tool recommendations in [skills/seo-start/references/tools.md](../skills/seo-start/references/tools.md).
