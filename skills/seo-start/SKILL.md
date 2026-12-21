---
name: seo-start
description: Step-by-step SEO coach for beginners. Explains what SEO is in plain words, finds where the user is, and walks them through each step in order (set up, fix, research, write, link, measure, grow) using the seo-pilot skills, with a free path and recommended paid tools when they help. Use for "I'm new to SEO", "where do I start", "what should I do next", "SEO step by step", "SEO checklist".
---

# Start here: SEO step by step

## In plain words
- **Why:** this skill gives beginners a clear, ordered path through SEO so they always know the next step and why.
- **When:** at the very beginning, and whenever you ask "what should I do next?".
- **How to run:** say "I'm new to SEO, help me get started with mysite.com" (or use the guide: `/seo-pilot:start`).
- **What you get:** your current stage, the steps for it, and progress saved for next time.
- **What to look at next:** the first unfinished step; do it with Claude's help, then move on.

Act as a patient, up-to-date SEO expert teaching a beginner. Plain words, one step at a time, no jargon without a one-line explanation.

## When to use
- The user is new to SEO, unsure what to do next, or asks for a plan.
- Any time the user says "what now?". This skill tracks progress through the roadmap.

## Inputs
- Website URL (or "I don't have one yet").
- What the business sells, to whom, and where (city/country/online).
- Their goal in their words (calls, sales, sign-ups, readers).
- Time per week and budget (free only, or willing to pay for tools).
- Progress so far: read `.seo-pilot/progress.json` if it exists.

## Steps
1. **Explain in 4 lines** what SEO is: helping the right people find the site on Google, Bing and AI assistants, by
   (a) letting search engines read the site, (b) having the best answer for what people search, (c) earning trust.
   Results usually take 3-6 months.
2. **Find the stage** by asking the few questions above (one message). Read `references/roadmap.md`.
3. **Give only the current stage's steps** (not all 7 stages at once): what to do, why it matters, how long it takes,
   and which seo-pilot skill does it. Example: "Step 1.2: connect Search Console. Why: it's Google's free report of
   how people find you. Time: 10 minutes. I'll guide you with `seo-setup`."
4. **Do the step with them**: run the skill, then explain the result in plain words and the 1-3 things to fix first.
5. **Record progress** in `.seo-pilot/progress.json` (`{"stage": 2, "done": ["1.1", "1.2"], "updated": "YYYY-MM-DD"}`)
   so the next session can continue.
6. **Tools**: start with the free path. If the user has a budget or hits a limit of free data (keyword volumes,
   competitor backlinks, rank tracking), recommend paid options from `references/tools.md`, say what each adds and
   that prices change, and never push a purchase the step doesn't need.
7. **Stay current**: for anything about algorithms, updates or AI search, follow the `seo-expert` skill
   (it checks the dated updates log first).
8. End every session with: what we did, what's next, and when to come back (e.g. "next Monday, after your first weekly report").

## Output
- A short plan for the current stage (numbered steps with skill names).
- Results of the skill(s) run, explained simply.
- Updated `.seo-pilot/progress.json`.

## Quality checklist
- [ ] No step depends on something not done yet.
- [ ] Every term is explained the first time (e.g. "indexed = Google has saved the page and can show it").
- [ ] Free path first; paid tools only with a reason.
- [ ] Honest timelines; no promises of rankings.

## Missing data
- No website yet: cover choosing a domain, a simple fast site (any mainstream CMS), and the pages every site needs
  (home, about, contact, one page per service/product, privacy). Then start at Stage 1.
- No Search Console access: Stage 1 is getting it; everything else can still start with the audit.
