import json

from seo_pilot import guardrails as g

GOOD = """# How to Unclog a Drain Safely

How to unclog a drain is the first job most homeowners face, and in our experience a plunger fixes most clogs in minutes. We tested five methods in our own kitchen sink over two weeks, and this guide shares what worked.

## What is the fastest way to unclog a drain?

The fastest way to unclog a drain is a cup plunger used with a tight seal and ten firm strokes. In our tests it cleared four of five sink clogs in under two minutes. If water still pools afterwards, move on to a drain snake rather than pouring chemicals, which can damage older pipes.

## Tools you need

- Cup plunger
- Drain snake from Ridgid or a similar brand
- Rubber gloves

See our [drain cleaning service](/services/drain-cleaning/) if you would rather call a pro, and read about [blocked toilets](/blog/blocked-toilet/) too.

## Step-by-step method

1. Remove the stopper.
2. Plunge ten times.
3. Run hot water.

The Environmental Protection Agency says a leaky home wastes about 10,000 gallons a year ([EPA, 2024](https://www.epa.gov/watersense/fix-leak-week)). Our plumber Jo Smith from Acme Plumbing in Leeds checks every method. Consumer Reports also rates plungers ([Consumer Reports](https://www.consumerreports.org/)).

| Method | Time |
|---|---|
| Plunger | 2 min |

Read the [pipe maintenance checklist](/blog/pipe-checklist/) to stop clogs coming back.

## FAQ

Short answers to common follow-up questions.
"""


def brief(**kw):
    base = dict(keyword="unclog a drain", target_words=320, title="Unclog a Drain: 3 Safe Methods We Tested",
                meta_description="Learn how to unclog a drain fast with a plunger, a snake and hot water. We tested five methods at home; here is what actually cleared the clog quickly.",
                slug="unclog-a-drain", site_domain="example.com", author_name="Jo Smith", author_bio="Licensed plumber, 20 years",
                competitor_texts=["Plumbing tips for homeowners about water heaters and boilers."],
                competitor_headings=[["Tools you need", "FAQ"]], competitor_domains=["rival.com"],
                schema={"@type": "BlogPosting", "headline": "How to Unclog a Drain Safely", "author": {"@type": "Person", "name": "Jo Smith"},
                        "datePublished": "2026-12-01", "dateModified": "2026-12-20", "publisher": {"@id": "x"}, "image": "https://e.com/a.jpg"},
                link_status={"https://www.epa.gov/watersense/fix-leak-week": 200})
    base.update(kw)
    return g.Brief(**base)


def results(md, b):
    return {c.name: c for c in g.check_all(md, b)}


def test_good_article_mostly_passes():
    res = results(GOOD, brief(target_words=g.word_count(GOOD)))
    must = ["Exactly one H1", "Title <= 60 chars, keyword near start", "Meta description 140-160 chars", "Keyword in first 100 words",
            "Clean slug", "No AI filler or banned phrases", "Every statistic sourced and dated", "No links to competitors",
            "Not too similar to any top-5 page", "First-hand experience shown", "Adds something the top 5 lack",
            "40-60 word answer under each question heading", "Right type (Article/BlogPosting)", "Schema matches content",
            "Uses lists or tables", "FAQ section", "Word count within +/-10% of target", "No hidden text"]
    failed = [m for m in must if not res[m].passed]
    assert not failed, {m: res[m].detail for m in failed}


def test_bad_article_fails():
    bad = "# A\n# B\n\nIn today's fast-paced world we delve into stuff. 75% of people agree.\n\n<div style=\"display:none\">kw kw</div>\n[x](https://rival.com/)"
    res = results(bad, brief(title="x" * 70, slug="Bad_Slug-2024", author_bio="", ymyl=True, schema=None))
    for name in ("Exactly one H1", "No AI filler or banned phrases", "Every statistic sourced and dated", "No hidden text",
                 "No links to competitors", "Title <= 60 chars, keyword near start", "Clean slug", "Named author with bio/credentials",
                 "YMYL: expert reviewer named", "YMYL: disclaimer present", "Article schema present"):
        assert not res[name].passed, name


def test_copied_content_detected():
    res = results(GOOD, brief(competitor_texts=[g.plain(GOOD)]))
    assert not res["Not too similar to any top-5 page"].passed


def test_scorecard():
    card = g.scorecard(g.check_all(GOOD, brief()))
    assert card["total"] >= 30 and "guarantee" in card["note"]
    assert set(card["rows"][0]) == {"group", "check", "result", "detail", "fix"}


def test_helpers():
    assert g.grade_level("The cat sat. The dog ran.") < 5
    assert g.links('[a](/x) <a href="https://y.com" rel="sponsored">b</a>') == [("a", "/x", ""), ("b", "https://y.com", "sponsored")]
    assert g.headings("# A\n## B") == [(1, "A"), (2, "B")]


def test_cli_guardrails(tmp_path, capsys):
    from seo_pilot.cli import main
    a, b = tmp_path / "a.md", tmp_path / "b.json"
    a.write_text(GOOD)
    br = brief().__dict__
    b.write_text(json.dumps(br))
    code = main(["--config", str(tmp_path / "none.json"), "guardrails", "--article", str(a), "--brief", str(b)])
    out = json.loads(capsys.readouterr().out)
    assert code in (0, 2) and out["total"] == len(out["rows"])
