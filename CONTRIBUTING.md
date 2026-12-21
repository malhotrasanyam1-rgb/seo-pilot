# Contributing

1. `pip install -r requirements-dev.txt`
2. `python -m pytest -q` must pass. Every module in `scripts/seo_pilot/` has tests in `tests/`; new code needs tests too.
3. Skills live in `skills/<name>/SKILL.md` with `name` and `description` frontmatter. Every skill starts with an
   **In plain words** block (Why, When, How to run, What you get, What to look at next) written for a complete
   beginner, then: When to use, Inputs, Steps, Output, Quality checklist, Missing data. Regenerate
   `docs/skills-guide.md` and add the skill to the README tables. Long reference material goes in
   `skills/<name>/references/` and is loaded only when needed.
4. Never commit keys, tokens or site configs with private data. Secrets come from environment variables only.
5. Free data first. Anything paid must go through `paid.py` so the monthly cap applies.
