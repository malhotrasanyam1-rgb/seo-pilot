# Connect Google (Search Console, GA4, Sheets)

seo-pilot uses one **service account** (a robot Google account). You share your data with it, and store its key as a
cloud secret. The key never goes in the repo or the chat.

## 1. Create the service account (once, about 5 minutes)
1. Open https://console.cloud.google.com/ and create a project (e.g. `seo-pilot`).
2. **APIs & Services > Library**: enable
   - Google Search Console API
   - Google Analytics Data API
   - Google Sheets API
   - PageSpeed Insights API (optional, for a free key with more quota)
3. **IAM & Admin > Service Accounts > Create service account**. No roles needed.
4. Open it > **Keys > Add key > JSON**. A `.json` file downloads. Keep it private.

## 2. Share your data with it
Copy the service account email (`name@project.iam.gserviceaccount.com`):
- **Search Console**: Settings > Users and permissions > Add user > paste email > Restricted (read) is enough.
- **GA4**: Admin > Property access management > + > paste email > Viewer.
- **Google Sheet**: create a sheet for reports > Share > paste email > Editor. Copy the sheet id from its URL
  (`https://docs.google.com/spreadsheets/d/<THIS-PART>/edit`).

## 3. Store the key as a secret
- **Claude Code on the web**: environment settings > secrets / environment variables > add
  `GOOGLE_SERVICE_ACCOUNT_JSON` with the full JSON text.
- **GitHub Actions**: repo Settings > Secrets and variables > Actions > New repository secret
  `GOOGLE_SERVICE_ACCOUNT_JSON`.
- **On your own computer** (terminal): `export GOOGLE_SERVICE_ACCOUNT_JSON="$(cat key.json)"` on Mac/Linux, or
  `$env:GOOGLE_SERVICE_ACCOUNT_JSON = Get-Content -Raw key.json` in Windows PowerShell. Never commit `key.json`.
  See [terminal guide](terminal.md) step 5.

Then delete the downloaded file or keep it in a password manager.

## 4. Check
Run `seo-pilot doctor`. It lists the Search Console properties the key can see and whether the Sheet is reachable.

## Optional free extras
| Secret | Where | Unlocks |
|---|---|---|
| `PAGESPEED_API_KEY` | Cloud console > Credentials > API key | more PageSpeed/CrUX quota |
| `BING_WEBMASTER_API_KEY` | Bing Webmaster Tools > Settings > API access | backlink profile, lost-link alerts |
| `INDEXNOW_KEY` | any random 32-char hex; host it at `https://yoursite/<key>.txt` | instant re-crawl requests to Bing and others |
| `SEO_PILOT_SMTP_URL` | your mail provider, e.g. `smtps://user:app-password@smtp.gmail.com:465` | alert emails |

## Optional paid data
`DATAFORSEO_LOGIN` and `DATAFORSEO_PASSWORD`, plus `dataforseo_monthly_cap_usd` in the config (0 = off).
Each call is priced before it runs and refused if it would exceed the cap.

## OAuth instead of a service account
If your organisation blocks service account keys, set `GOOGLE_OAUTH_CLIENT_ID`, `GOOGLE_OAUTH_CLIENT_SECRET` and
`GOOGLE_OAUTH_REFRESH_TOKEN` (scopes: webmasters.readonly, analytics.readonly, spreadsheets).
