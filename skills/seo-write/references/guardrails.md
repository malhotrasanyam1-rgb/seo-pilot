# Writing guardrails

All must pass before an article is delivered. `seo-pilot guardrails` checks the measurable ones; the rest are judged by Claude and shown in the scorecard.

Grounding: Google Search Central "Creating helpful, reliable, people-first content", the Search Quality Rater Guidelines
(E-E-A-T, YMYL), Google spam policies (scaled content abuse, keyword stuffing, hidden text, doorways, site reputation abuse)
and Google's guidance that AI-assisted content is fine when it is helpful and not made mainly to manipulate rankings.
Recent core updates (2025-2026) continued to demote scaled, commodity content and pages with fake or unverifiable
author profiles. Re-check https://developers.google.com/search/docs and https://status.search.google.com/ for the latest update notes.

## 1. People-first
| Rule | Check |
|---|---|
| Helps a real reader finish their task | Claude judgement against the brief |
| Adds what the top 5 lack (information gain) | at least one H2 not covered by any top-5 page |
| Format matches the intent of what ranks | intent check (comparison table, steps, pricing info...) |
| No mass-produced/templated text | no repeated boilerplate sentences |
| No keyword stuffing | keyword density <= 2.5% |
| No hidden text, no doorway pages | CSS/hidden-text scan; one page per real intent |

## 2. E-E-A-T
| Rule | Check |
|---|---|
| Named author with bio and credentials | Brief.author_name + author_bio |
| First-hand experience | experience markers ("we tested", "in our experience", data, photos) |
| Every statistic sourced and dated | each sentence with a number/percent has a link and a year |
| YMYL: qualified reviewer + disclaimer | Brief.reviewer, disclaimer text |

## 3. Originality
| Rule | Check |
|---|---|
| Not a rewrite of a top-5 page | TF-IDF similarity < 0.6 and 5-word shingle overlap < 5% with each |
| No AI filler phrases | phrase list in `guardrails.py` + brand-banned phrases |
| Brand voice | profile voice; banned phrases from config |

## 4. On-page
| Rule | Target |
|---|---|
| H1 | exactly one |
| Title | <= 60 characters, keyword in the first ~25 characters |
| Meta description | 140-160 characters |
| Keyword | in the first 100 words |
| Slug | lowercase, hyphens, <= 6 words, no dates |
| Headings | logical H2/H3, no skipped levels, 3+ H2s |
| Images | alt text on every informative image |
| Length | target word count +/-10% |

## 5. Links
| Rule | Target |
|---|---|
| Internal | 3-5 per 1000 words, varied descriptive anchors |
| External | 2-4 authoritative primary sources, never competitors |
| rel | `sponsored` for paid/affiliate, `ugc` for user content |
| Health | no broken links (status checked before delivery) |

## 6. AI / LLM citation readiness
| Rule | Target |
|---|---|
| Answer-first | 40-60 word direct answer under each question H2 |
| Paragraphs | short (<= 90 words) |
| Structure | lists or tables where useful |
| Entities | name specific tools, organisations, standards, places |
| FAQ | short FAQ section with real follow-up questions |
| Readability | about grade 8 (Flesch-Kincaid <= 9.5) |

## 7. Schema
Article or BlogPosting with headline (= H1 or title), author Person (= byline), datePublished, dateModified,
publisher (`@id` of the Organization), image; no TODO placeholders; ISO dates; validate in the Rich Results Test.

## Final scorecard
Group, check, PASS/FAIL, detail, fix. Close with: *Passing every guardrail improves the odds; nobody can guarantee a top-5 ranking.*
