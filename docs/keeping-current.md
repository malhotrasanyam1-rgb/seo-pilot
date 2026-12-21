# Keeping seo-pilot current

Search changes constantly. Three things keep the skills up to date:

1. **Updates log**: `skills/seo-expert/references/google-updates.md` lists Google core/spam updates, reporting and
   feature changes with dates and sources, plus a `last_checked` date. `seo-expert` searches the web before
   answering when the log is over 30 days old.
2. **algorithm-watch** (GitHub Action, weekly): compares Google's Search Status Dashboard with the log and opens an
   issue when a new ranking update appears.
3. **Your reports**: anyone can file a Google / AI search update, a feature request, a new skill idea or a bug from
   the [issue forms](https://github.com/malhotrasanyam1-rgb/seo-pilot/issues/new/choose) or by asking Claude
   (`seo-feedback` skill).

Maintainers: when an update lands, add it to the log, bump `last_checked`, and review the writing guardrails
(`skills/seo-write/references/guardrails.md`) and AI search guidance (`skills/seo-ai-search/references/ai-search.md`)
if Google or an AI vendor published new guidance.
