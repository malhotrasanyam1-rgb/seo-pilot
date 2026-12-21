---
name: seo-setup
description: Set up seo-pilot for a website. Connect Search Console, GA4 and Google Sheets, then capture the site profile (business, audience, voice, money pages, competitors, authors). Use first, or when the user says "set up SEO", "connect Search Console" or changes site details.
---

# Setup

## In plain words
- **Why:** this skill connects your free Google data (Search Console, GA4, a Google Sheet) and records the basics about your business, so every other skill can use real numbers and write in your voice.
- **When:** once, at the start (about 15-20 minutes), and again if your site, money pages or competitors change.
- **How to run:** say "Set up seo-pilot for mysite.com". Claude checks your connections with `seo-pilot doctor`, asks a few questions, then runs `seo-pilot setup`.
- **What you get:** a config file (no passwords in it) and a **Site Profile** tab in your Sheet and Excel.
- **What to look at next:** run `seo-pilot doctor` until everything says ok, then turn on reports (`seo-report`) or run your first audit (`seo-audit`).

Creates `seo-pilot.config.json` (no secrets in it, ever) and a **Site Profile** tab in Google Sheets and Excel.
Every other skill reads this config.

## When to use
- First run on a new site, or `doctor` reports a config/credential problem.
- The user wants to change money pages, competitors, authors, voice or the report sheet.

## Inputs
| Input | Required | Where it comes from |
|---|---|---|
| Site URL | yes | user |
| Search Console property (`sc-domain:example.com` or URL prefix) | yes for reports | user / `doctor` lists the ones the credentials can see |
| GA4 property id (numeric) | recommended | GA4 Admin > Property details |
| Google Sheet id | recommended | the long id in the sheet URL |
| Business name, type, audience, brand voice, country, language | yes | ask the user, or draft from the home/about page and confirm |
| Money pages (3-10 URLs) | yes | user |
| Competitors (domains) | recommended | user, or top domains from Search Console queries |
| Authors (name, bio, credentials, profile URL) | needed for the writer | user; never invent people |
| YMYL (health, money, legal, safety)? | yes | ask |
| DataForSEO monthly cap (USD) | optional, default 0 = off | user |
| Alert email | optional | user |

## Steps
1. Check credentials: run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot doctor`.
   If Google secrets are missing, walk the user through `docs/google-setup.md` (service account, share
   Search Console + GA4 + the Sheet with its email, store the key as the cloud secret `GOOGLE_SERVICE_ACCOUNT_JSON`).
   Never ask the user to paste a key into the chat or a file in the repo.
2. Fetch the home and about pages to pre-fill business name, type, audience and voice. Show the draft and ask the user to confirm or correct it.
3. Ask for anything still missing from the table above. Ask once, in one message.
4. Write the profile to a temporary `profile.json` and run
   `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot setup --profile profile.json`.
5. Run `doctor` again and confirm Search Console, GA4 and Sheets all say ok.
6. Offer to turn on scheduled reports (see `docs/scheduling.md`).

## Output
- `seo-pilot.config.json` at the repo root.
- **Site Profile** tab in the Google Sheet and `reports/site-profile-<date>.xlsx`.
- A short summary: what is connected, what is missing, and the next skill to run (`seo-report` or `seo-audit`).

## Quality checklist
- [ ] No keys, tokens or passwords in the config or in chat.
- [ ] Search Console property string matches exactly what `doctor` lists.
- [ ] Money pages are full absolute URLs on this site and return 200.
- [ ] Authors are real people the user named.

## Missing data
- No GA4: reports still run; the GA4 and AI traffic tabs say "not connected".
- No Sheet id or Sheets access: everything still writes Excel; tell the user Sheets is off.
- No Search Console: only the audit, schema and writer skills can run. Say so plainly.
