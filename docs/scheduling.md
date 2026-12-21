# Automatic weekly and monthly runs

`seo-pilot scheduled` decides what to run from the date:
- **Monday**: weekly report (last Monday-Sunday) + monitor/alerts
- **1st of the month**: monthly report (last calendar month)

Pick one way to trigger it.

## Option A: GitHub Actions (free for public repos)
The workflow `.github/workflows/scheduled-seo.yml` is included.
1. Repo **Settings > Secrets and variables > Actions**:
   - Secrets: `GOOGLE_SERVICE_ACCOUNT_JSON` (required); `PAGESPEED_API_KEY`, `BING_WEBMASTER_API_KEY`, `SEO_PILOT_SMTP_URL` (optional).
   - Variables: `SEO_PILOT_CONFIG_JSON` = the full content of your `seo-pilot.config.json`.
     Kept as a variable so your site details are not committed to a public repo.
2. Actions tab > **scheduled-seo** > Run workflow (choose `weekly`) to test.
3. Reports land in your Google Sheet; Excel copies are attached to each run as artifacts (kept 90 days).
Snapshots for alerts and cannibalization changes are kept in the Actions cache between runs.

If you fork this repo for one site, the workflow does nothing until `SEO_PILOT_CONFIG_JSON` is set.

## Option B: Claude Code scheduled task (cloud)
Create a scheduled task on claude.ai/code for your site repo, weekly on Monday morning, with the prompt:

> Run `seo-pilot scheduled` for this site, then summarise the weekly report and any alerts in 8 lines.

Store the same secrets in the environment's settings. Claude adds a written summary on top of the sheet.

## Times
Search Console data settles about 2-3 days after the fact. Monday runs report the previous full week; the last
day or two can move slightly in later reports.
