---
name: seo-feedback
description: Share feedback with the seo-pilot maintainers. Turns a missing feature, a bug, a new skill idea or news of a Google/AI search update into a ready-to-submit GitHub issue for the seo-pilot repo. Use when the user says "seo-pilot can't do X", "add a feature", "report a bug", "there's a new Google update", or when another skill finds something missing.
---

# Feedback and updates

## In plain words
- **Why:** this skill lets anyone ask for a missing feature or report a new Google update, so seo-pilot keeps improving.
- **When:** whenever seo-pilot can't do something you need, something breaks, or Google changes something.
- **How to run:** say "seo-pilot should also do X" or run `seo-pilot feedback feature --title "..." --summary "..."`.
- **What you get:** a prefilled GitHub issue link; you check it and press Submit.
- **What to look at next:** nothing else: the maintainers see it in the repo's Issues.

seo-pilot improves from what its users need. This skill drafts a clear issue; the user reviews and submits it.

## When to use
- The user asks for something no skill does (e.g. YouTube SEO, app store SEO, log-file analysis).
- A skill fails or gives wrong output.
- `seo-expert` finds a Google or AI search change that is missing from `skills/seo-expert/references/google-updates.md`.

## Steps
1. Pick the kind: `feature`, `skill` (a whole new skill), `bug` or `update` (algorithm/AI search news).
2. Ask only what's missing:
   - feature/skill: the goal, who it helps, example input and the output they'd want, free or paid data source ideas
   - bug: command run, what happened (error text), what they expected, seo-pilot version (`.claude-plugin/plugin.json`)
   - update: name, dates, official source link, what changed, which skills it affects
3. **Remove private details**: no site URLs, data, keys or emails unless the user explicitly wants them public. Issues on a public repo are visible to everyone.
4. Run `${CLAUDE_PLUGIN_ROOT}/scripts/seo-pilot feedback <kind> --title "..." --summary "..." --details "..."`.
   It returns a link to GitHub's new-issue form, prefilled with the right template. The user opens it, checks it and presses Submit.
5. If the user is a maintainer working in this repo and asks you to, you may implement the change directly instead
   (new skill in `skills/<name>/SKILL.md` with tests for any script), following CONTRIBUTING.md.

## Output
- The issue title and body, and the prefilled link.

## Quality checklist
- [ ] One request per issue.
- [ ] Concrete example included.
- [ ] Nothing private included without the user's say-so.
- [ ] Nothing submitted on the user's behalf without their approval.

## Missing data
- No GitHub account: give the user the title and body to send to the maintainer another way.
