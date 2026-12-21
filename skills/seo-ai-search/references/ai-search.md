---
last_checked: 2026-12-21
---

# Getting cited by AI search

## Google AI Overviews and AI Mode (official guidance, updated 2026-12-02)
Source: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- AI features use Google's normal ranking and quality systems. **Good SEO is the foundation.**
- Unique, non-commodity content with first-hand expertise; accurate, current facts; clear headings.
- Helpful images and video.
- Do **not** mass-produce pages for query variations (scaled content abuse).
- Technical: page indexed and **eligible to show a snippet** (no `nosnippet`), crawlable, good page experience,
  little duplicate content, site verified in Search Console, and **not opted out** with the Search Console
  "Search generative AI" control.
- Products and local: Merchant Center feeds and Google Business Profile.
- **Not needed** (Google says it ignores or does not require them): `llms.txt` or other AI-only files, special
  schema for AI, "chunking" content for AI, chasing inauthentic mentions.
- Measure: Search Console generative AI performance report (impressions; clicks and CTR from Dec 2026;
  query groups; AI impression share), plus analytics.

## ChatGPT search (OpenAI)
Source: https://developers.openai.com/api/docs/bots
| User agent | Purpose | If you block it |
|---|---|---|
| `OAI-SearchBot` | indexes pages for ChatGPT search answers | you will not appear in ChatGPT search answers (navigational links only) |
| `GPTBot` | collects data that may train OpenAI models | opts out of training; does not affect ChatGPT search |
| `ChatGPT-User` | fetches a page when a user asks ChatGPT to | user-initiated; robots.txt may not apply |
| `OAI-AdsBot` | checks landing pages of ChatGPT ads | only visits submitted ad pages |
Robots.txt changes take about 24 hours to apply.

## Other assistants (check each vendor's docs before changing robots.txt)
| Assistant | Search/answer crawler | Training crawler |
|---|---|---|
| Perplexity | `PerplexityBot` (`Perplexity-User` for user fetches) | n/a |
| Claude | `Claude-SearchBot` (`Claude-User` for user fetches) | `ClaudeBot` |
| Microsoft Copilot | `Bingbot` (Copilot answers come from the Bing index) | n/a |
| Google Gemini apps / Vertex grounding | `Googlebot` for Search | `Google-Extended` token controls training/grounding use outside Search |
| Apple | `Applebot` | `Applebot-Extended` |

Rule of thumb: **allow the search/answer crawlers** if you want citations; block training crawlers only if you
choose to. Make sure the site is indexed in **Bing** (Bing Webmaster Tools + IndexNow): Copilot uses it and
several assistants draw on it.

## What gets cited (consistent across assistants)
1. Being in the index of the engine the assistant uses (Google, Bing, own crawler).
2. Pages that answer the question directly near the top (40-60 word answer under a question heading).
3. Specific, verifiable facts: numbers with sources and dates, named entities, original data.
4. Clear structure: headings, lists, tables, FAQ sections.
5. Freshness for time-sensitive topics (visible updated date that reflects real changes).
6. Authority and corroboration: the brand mentioned on reputable third-party sites, reviews, forums and video
   (earned genuinely, never manufactured).
7. Fast, server-rendered HTML that bots can read without running JavaScript.

## Tracking citations
- Google: Search Console generative AI report.
- Others: a fixed list of 20-50 real customer prompts, checked monthly in each assistant (by hand or via each
  vendor's tools), recording whether the brand is mentioned, cited (linked) and which URL. GA4 AI referral
  traffic (seo-report "AI traffic" tab) shows the clicks.
